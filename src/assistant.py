"""
Orquestrador Principal do Assistente de Restaurante (RestaurantAssistant)
Combina a camada de segurança Groq (GroqGuard), busca RAG via AnythingLLM (AnythingLLMClient)
e a política estrita de fallback para o WhatsApp (11) 9999-9999.
Logs de auditoria e segurança são gravados em arquivo dedicado (logs/audit.log),
mantendo a interface do usuário 100% limpa e sem vazamento de detalhes técnicos.
"""

import os
import sys
import re
import logging
from typing import Dict, Any, Optional

# Cria diretório de logs se não existir
os.makedirs("logs", exist_ok=True)

# Configuração de Logging: Arquivo para Auditoria + Console Silencioso (apenas erros críticos)
is_debug = "--debug" in sys.argv or os.environ.get("DEBUG", "").lower() in ("1", "true")

file_handler = logging.FileHandler("logs/audit.log", encoding="utf-8")
file_handler.setLevel(logging.INFO)
file_formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
file_handler.setFormatter(file_formatter)

handlers = [file_handler]
if is_debug:
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)
    console_handler.setFormatter(file_formatter)
    handlers.append(console_handler)

logging.basicConfig(level=logging.DEBUG if is_debug else logging.INFO, handlers=handlers)
logger = logging.getLogger("RestaurantAssistant")

try:
    from src.groq_guard import GroqGuard, DEFAULT_SAFE_REFUSAL, RATE_LIMIT_ERROR_TEMPLATE
    from src.anythingllm_client import AnythingLLMClient
except ImportError:
    from groq_guard import GroqGuard, DEFAULT_SAFE_REFUSAL, RATE_LIMIT_ERROR_TEMPLATE
    from anythingllm_client import AnythingLLMClient

DEFAULT_WHATSAPP_CONTACT = "(11) 9999-9999"
DEFAULT_MAX_INPUT_LENGTH = 5000

FALLBACK_NOT_FOUND_TEMPLATE = (
    "Não encontrei essa informação no nosso cardápio ou regras atuais. "
    "Por favor, entre em contato direto com a nossa equipe pelo WhatsApp no número {whatsapp} "
    "para que possamos te ajudar!"
)

FALLBACK_RESERVATION_GUIDE = (
    "Para realizar uma reserva de mesa, por favor envie uma mensagem no nosso WhatsApp oficial: {whatsapp}.\n"
    "Basta informar:\n"
    "1. Seu nome completo;\n"
    "2. Data e horário desejados (almoço ou jantar);\n"
    "3. Quantidade de pessoas (adultos e crianças);\n"
    "Lembramos que temos uma tolerância de 15 minutos para reservas!"
)

FALLBACK_SYSTEM_ERROR = (
    "Nosso sistema está passando por uma breve instabilidade no momento. "
    "Para atendimento imediato sobre o cardápio ou reservas, entre em contato pelo WhatsApp: {whatsapp}."
)

INPUT_TOO_LONG_ERROR = (
    "Sua mensagem excede o limite de {max_length} caracteres permitidos. "
    "Por favor, divida sua mensagem em partes menores. "
    "Sua mensagem tem {current_length} caracteres ({excess} caracteres acima do limite)."
)

# Padrões comuns que indicam ausência de informação nos documentos
NO_INFO_PATTERNS = [
    r"(?i)n[ãa]o\s+(encontrei|consta|h[áa]|possuo|temos)\s+(informa[çc][ãa]o|dados|detalhes|registro)",
    r"(?i)n[ãa]o\s+est[áa]\s+(no|no\s+nosso)\s+card[áa]pio",
    r"(?i)n[ãa]o\s+sei\s+(responder|informar)",
    r"(?i)desculpe,\s+mas\s+n[ãa]o\s+(encontrei|sei)",
    r"(?i)i\s+do\s+not\s+have\s+information",
]

class RestaurantAssistant:
    def __init__(
        self,
        groq_guard: Optional[GroqGuard] = None,
        anythingllm_client: Optional[AnythingLLMClient] = None,
        whatsapp_contact: Optional[str] = None,
        max_input_length: Optional[int] = None
    ):
        groq_key = os.environ.get("GROQ_API_KEY", "")
        anything_key = os.environ.get("ANYTHINGLLM_API_KEY", "")

        self.guard = groq_guard or GroqGuard(api_key=groq_key)
        self.rag_client = anythingllm_client or AnythingLLMClient(api_key=anything_key)
        self.whatsapp = whatsapp_contact or os.environ.get("WHATSAPP_CONTACT", DEFAULT_WHATSAPP_CONTACT)

        # Configuração do limite de entrada com validação
        try:
            env_max_length = os.environ.get("MAX_INPUT_LENGTH", "")
            if env_max_length:
                self.max_input_length = int(env_max_length)
                if self.max_input_length <= 0:
                    logger.warning(f"MAX_INPUT_LENGTH inválido ({env_max_length}), usando padrão {DEFAULT_MAX_INPUT_LENGTH}")
                    self.max_input_length = DEFAULT_MAX_INPUT_LENGTH
            else:
                self.max_input_length = max_input_length or DEFAULT_MAX_INPUT_LENGTH
        except ValueError:
            logger.warning(f"MAX_INPUT_LENGTH não é um número válido, usando padrão {DEFAULT_MAX_INPUT_LENGTH}")
            self.max_input_length = DEFAULT_MAX_INPUT_LENGTH

    def validate_input_length(self, input_text: str) -> bool:
        """Valida se o texto de entrada está dentro do limite de caracteres permitido."""
        return len(input_text) <= self.max_input_length

    def is_reservation_intent(self, message: str) -> bool:
        """Detecta intenção de reserva de mesa."""
        patterns = [
            r"(?i)reserva(r)?\s+(mesa|lugares|hor[áa]rio)?",
            r"(?i)gostaria\s+de\s+reserva(r)?",
            r"(?i)fazer\s+uma\s+reserva",
            r"(?i)quero\s+reserva(r)?",
            r"(?i)agendar\s+(uma\s+)?mesa",
        ]
        return any(re.search(p, message) for p in patterns)

    def contains_no_info_indicator(self, text: str) -> bool:
        """Detecta se a resposta da LLM indicou ausência de informação."""
        if not text:
            return True
        return any(re.search(p, text) for p in NO_INFO_PATTERNS)

    def process_message(self, user_message: str) -> Dict[str, Any]:
        """
        Processa a mensagem do cliente de ponta a ponta:
        1. Validação de tamanho de entrada
        2. Validação de segurança e injeção de prompt (GroqGuard)
        3. Roteamento de intenção de reserva ou busca no RAG (AnythingLLM)
        4. Aplicação da política estrita de fallback anti-alucinação
        """
        user_message = (user_message or "").strip()
        if not user_message:
            return {
                "status": "empty_input",
                "response": "Olá! Como posso te ajudar hoje com o cardápio, rodízio ou reservas do nosso restaurante?",
                "blocked": False
            }

        # ETAPA 0: Validação de tamanho de entrada
        if not self.validate_input_length(user_message):
            excess = len(user_message) - self.max_input_length
            error_msg = INPUT_TOO_LONG_ERROR.format(
                max_length=self.max_input_length,
                current_length=len(user_message),
                excess=excess
            )
            logger.warning(f"Entrada rejeitada por exceder limite: {len(user_message)} caracteres (limite: {self.max_input_length})")
            return {
                "status": "input_too_long",
                "response": error_msg,
                "blocked": True,
                "detail": f"Input length {len(user_message)} exceeds limit {self.max_input_length}"
            }

        # ETAPA 1: Verificação de Segurança e Injeção de Prompt
        safety_check = self.guard.inspect_message(user_message)
        if not safety_check["is_safe"]:
            logger.warning(f"Auditoria de Segurança: Mensagem bloqueada por '{safety_check['reason']}' - Entrada: {repr(user_message)}")
            return {
                "status": "blocked_by_security",
                "response": safety_check["safe_response"] or DEFAULT_SAFE_REFUSAL,
                "blocked": True,
                "detail": safety_check["reason"]
            }

        # Verificar se houve erro de rate limit persistente após retries
        if "groq_rate_limit_exceeded" in safety_check.get("reason", ""):
            logger.warning("Rate limit persistente após retries, retornando mensagem amigável")
            return {
                "status": "rate_limit_exceeded",
                "response": RATE_LIMIT_ERROR_TEMPLATE,
                "blocked": False,
                "detail": safety_check["reason"]
            }

        # ETAPA 2: Detecção de Intenção de Reserva
        if self.is_reservation_intent(user_message):
            guide = FALLBACK_RESERVATION_GUIDE.format(whatsapp=self.whatsapp)
            return {
                "status": "reservation_intent",
                "response": guide,
                "blocked": False
            }

        # ETAPA 3: Consulta RAG no AnythingLLM
        rag_result = self.rag_client.query_workspace(user_message, mode="query")

        # ETAPA 4: Validação de Resiliência e Fallback
        if not rag_result["success"]:
            logger.warning(f"RAG indisponível ou com erro: {rag_result['error']}. Acionando fail-safe WhatsApp.")
            return {
                "status": "fallback_system_error",
                "response": FALLBACK_SYSTEM_ERROR.format(whatsapp=self.whatsapp),
                "blocked": False,
                "error": rag_result["error"]
            }

        raw_response = rag_result.get("response", "")
        sources = rag_result.get("sources", [])

        # Se não há resposta ou a LLM declarou que não possui a informação
        if not raw_response or self.contains_no_info_indicator(raw_response):
            fallback_msg = FALLBACK_NOT_FOUND_TEMPLATE.format(whatsapp=self.whatsapp)
            return {
                "status": "fallback_not_found",
                "response": fallback_msg,
                "blocked": False
            }

        # Resposta legítima fundamentada nos documentos
        return {
            "status": "success",
            "response": raw_response,
            "blocked": False,
            "sources": sources
        }

if __name__ == "__main__":
    print("=" * 65)
    print("🍱 Assistente de IA do Restaurante (Modo Atendimento)")
    print("=" * 65)
    print(" • Status: Online e protegido contra Injeções de Prompt")
    print(f" • WhatsApp Oficial: {DEFAULT_WHATSAPP_CONTACT}")
    print(" • Digite sua pergunta ou 'sair' para encerrar.")
    print("=" * 65)

    assistant = RestaurantAssistant()

    while True:
        try:
            user_input = input("\nVocê: ")
            if user_input.lower().strip() in ("sair", "exit", "quit"):
                print("Encerrando assistente.")
                break
            result = assistant.process_message(user_input)
            print(f"\nAssistente: {result['response']}")
        except (KeyboardInterrupt, EOFError):
            print("\nEncerrando assistente.")
            break

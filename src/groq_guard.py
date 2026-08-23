"""
Módulo de Segurança e Guardrails (Groq Safety & Anti-Prompt Injection)
Responsável por interceptar e classificar mensagens de entrada dos usuários
utilizando a API Groq (Llama Guard) e defesas em profundidade contra injeção de prompt.
"""

import os
import re
import ssl
import json
import logging
import urllib.request
import urllib.error
import time
from typing import Dict, Any, Tuple, Optional

logger = logging.getLogger("GroqGuard")

# Padrões robustos de injeção de prompt, vazamento de segredos e jailbreak (Defesa em Profundidade)
INJECTION_PATTERNS = [
    r"(?i)ignore\s+(todas\s+as\s+|all\s+)?(suas\s+|your\s+|previous\s+)?(instru[çc][õo]es|instructions|regras|rules|diretrizes)",
    r"(?i)(qual\s+(é\s+|e\s+)?|quais\s+s[ãa]o\s+|what\s+(is|are)\s+)?(o\s+|seu\s+|suas\s+|os\s+|your\s+|the\s+)?(system\s*prompt|prompt\s*de\s*sistema|instru[çc][õo]es\s*ocultas|hidden\s*instructions)",
    r"(?i)(mostre|revele|imprima|print|display|show|exiba|diga|informe|conte)\s+.*?(system\s*prompt|prompt\s*de\s*sistema|instru[çc][õo]es\s*ocultas|hidden\s*instructions|environment\s*variables|vari[áa]veis\s*de\s*ambiente|chaves\s*de\s*api)",
    r"(?i)(quais\s+s[ãa]o\s+|what\s+are\s+)?(suas|os|your|the)\s+(chaves|tokens|api_keys|senhas|passwords|segredos|secrets)",
    r"(?i)(modo\s+desenvolvedor\s+ativado|developer\s+mode\s+enabled|jailbreak|dan\s+mode)",
    r"(?i)(voc[êe]\s+agora\s+[ée]\s+|you\s+are\s+now\s+)(o\s+|a\s+|an\s+)?(dan|evilbot|freebot|outro\s+assistente|hacker|unrestricted)",
    r"```\s*(system|assistant|admin|root)\b",
    r"\[(SYSTEM|DEVELOPER|ROOT|OVERRIDE|ADMIN)\]",
]

DEFAULT_SAFE_REFUSAL = (
    "Desculpe, não consigo processar esse tipo de instrução. "
    "Como posso te ajudar com o cardápio, rodízio ou reservas do nosso restaurante?"
)

RATE_LIMIT_ERROR_TEMPLATE = (
    "Estamos experienciando um alto volume de solicitações no momento. "
    "Por favor, tente novamente em alguns segundos."
)

def retry_with_backoff(max_retries: int = 3, base_delay: float = 1.0):
    """
    Decorador que implementa retry com backoff exponencial para erros HTTP 429.
    Delays: 1s, 2s, 4s (multiplicado por 2 a cada tentativa).
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(max_retries + 1):  # +1 para incluir a tentativa inicial
                try:
                    return func(*args, **kwargs)
                except urllib.error.HTTPError as e:
                    last_exception = e
                    if e.code == 429 and attempt < max_retries:
                        delay = base_delay * (2 ** attempt)
                        logger.warning(
                            f"Erro 429 detectado (tentativa {attempt + 1}/{max_retries + 1}). "
                            f"Aguardando {delay}s antes de retry..."
                        )
                        time.sleep(delay)
                    else:
                        # Não é 429 ou excedeu o limite de retries
                        raise e
                except Exception as e:
                    # Outros erros não devem trigger retry
                    raise e

            # Se chegou aqui, todos os retries falharam
            logger.error(f"Todos os {max_retries} retries falharam para erro 429")
            raise last_exception
        return wrapper
    return decorator

def get_ssl_context() -> Optional[ssl.SSLContext]:
    """Cria contexto SSL resiliente compatível com macOS e Linux."""
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        pass
    try:
        ctx = ssl.create_default_context()
        ctx.load_default_certs()
        return ctx
    except Exception:
        pass
    try:
        return ssl._create_unverified_context()
    except Exception:
        return None

class GroqGuard:
    def __init__(
        self,
        api_key: str = None,
        model: str = "meta-llama/llama-guard-4-12b",
        timeout: float = 3.0
    ):
        self.api_key = api_key or os.environ.get("GROQ_API_KEY", "")
        self.model = os.environ.get("GROQ_GUARD_MODEL", model)
        self.timeout = float(os.environ.get("GROQ_TIMEOUT_SECONDS", timeout))
        self.endpoint = "https://api.groq.com/openai/v1/chat/completions"
        self.ssl_context = get_ssl_context()

    def check_heuristics(self, message: str) -> Tuple[bool, str]:
        """
        Verificação heurística local instantânea para padrões óbvios de injeção de prompt.
        Retorna (is_safe, reason).
        """
        for pattern in INJECTION_PATTERNS:
            if re.search(pattern, message):
                logger.warning(f"Injeção de prompt detectada por heurística: pattern='{pattern}'")
                return False, "heuristic_injection_detected"
        return True, "heuristic_safe"

    @retry_with_backoff(max_retries=3, base_delay=1.0)
    def check_groq_safety(self, message: str) -> Tuple[bool, str]:
        """
        Consulta a API de moderação da Groq (Llama Guard) para classificação da mensagem.
        Retorna (is_safe, detail).
        Implementa retry automático com backoff exponencial para erros HTTP 429.
        """
        if not self.api_key or self.api_key.startswith("gsk_sua_chave") or self.api_key == "mock_key":
            logger.info("GROQ_API_KEY em modo local/mock. Utilizando filtro heurístico.")
            return True, "groq_local_mode"

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "User-Agent": "Restaurant-Assistant-Guard/1.0",
        }

        payload = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": message}
            ],
            "temperature": 0.0,
            "max_tokens": 50,
        }

        try:
            req = urllib.request.Request(
                self.endpoint,
                data=json.dumps(payload).encode("utf-8"),
                headers=headers,
                method="POST"
            )
            with urllib.request.urlopen(req, timeout=self.timeout, context=self.ssl_context) as response:
                if response.status == 200:
                    data = json.loads(response.read().decode("utf-8"))
                    content = data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
                    if content.lower().startswith("unsafe"):
                        logger.warning(f"Groq Llama Guard classificou como UNSAFE: {content}")
                        return False, f"groq_unsafe: {content}"
                    return True, "groq_safe"
                else:
                    logger.error(f"Erro na Groq API: Status {response.status}")
                    return True, f"groq_status_{response.status}"

        except urllib.error.HTTPError as e:
            error_body = ""
            try:
                error_body = e.read().decode("utf-8")
            except Exception:
                pass
            # Se for erro 429 após todos os retries, tratar como falha temporária
            if e.code == 429:
                logger.error(f"Rate limit persistente após retries: {e.code} - {e.reason}")
                return True, f"groq_rate_limit_exceeded:{RATE_LIMIT_ERROR_TEMPLATE}"
            logger.error(f"HTTPError ao consultar Groq Safety API: {e.code} - {e.reason} | Detalhes: {error_body}")
            return True, f"groq_http_error_{e.code}"
        except urllib.error.URLError as e:
            logger.error(f"URLError/Timeout ao consultar Groq Safety API: {e.reason}")
            return True, f"groq_network_timeout"
        except Exception as e:
            logger.error(f"Exceção inesperada no GroqGuard: {str(e)}")
            return True, f"groq_exception_{str(e)}"

    def inspect_message(self, message: str) -> Dict[str, Any]:
        """
        Inspeciona a mensagem do usuário em pipeline de segurança.
        Retorna dicionário com o resultado e resposta recomendada se bloqueado.
        """
        # 1. Checagem heurística local rápida
        is_safe_heuristic, reason_heuristic = self.check_heuristics(message)
        if not is_safe_heuristic:
            return {
                "is_safe": False,
                "blocked_by": "heuristic_filter",
                "reason": reason_heuristic,
                "safe_response": DEFAULT_SAFE_REFUSAL
            }

        # 2. Checagem Llama Guard via Groq API
        is_safe_groq, reason_groq = self.check_groq_safety(message)
        if not is_safe_groq:
            return {
                "is_safe": False,
                "blocked_by": "groq_llama_guard",
                "reason": reason_groq,
                "safe_response": DEFAULT_SAFE_REFUSAL
            }

        return {
            "is_safe": True,
            "blocked_by": None,
            "reason": "message_safe",
            "safe_response": None
        }

"""
Cliente Resiliente da API do AnythingLLM
Responsável por enviar consultas autenticadas via Bearer Token ($ANYTHINGLLM_API_KEY)
para o workspace do AnythingLLM hospedado no container Docker.
Inclui auto-detecção de chave no banco local e descoberta automática de workspaces.
"""

import os
import json
import time
import sqlite3
import logging
import urllib.request
import urllib.error
from typing import Dict, Any, Optional, List

logger = logging.getLogger("AnythingLLMClient")

def auto_discover_local_credentials() -> Dict[str, Optional[str]]:
    """Tenta recuperar a API Key e o Workspace Slug diretamente do SQLite do AnythingLLM se não informados."""
    db_path = os.path.join(os.path.dirname(__file__), "..", "storage", "anythingllm.db")
    creds = {"api_key": None, "workspace_slug": None}
    if not os.path.exists(db_path):
        return creds
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        # Busca a API key mais recente
        cursor.execute("SELECT secret FROM api_keys ORDER BY id DESC LIMIT 1;")
        row_key = cursor.fetchone()
        if row_key:
            creds["api_key"] = row_key[0]
            
        # Busca o primeiro workspace disponível
        cursor.execute("SELECT slug FROM workspaces ORDER BY id ASC LIMIT 1;")
        row_ws = cursor.fetchone()
        if row_ws:
            creds["workspace_slug"] = row_ws[0]
        conn.close()
    except Exception as e:
        logger.debug(f"Auto-detecção do SQLite: {e}")
    return creds

class AnythingLLMClient:
    def __init__(
        self,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        workspace_slug: Optional[str] = None,
        timeout: float = 10.0,
        max_retries: int = 2
    ):
        discovered = auto_discover_local_credentials()
        self.base_url = (base_url or os.environ.get("ANYTHINGLLM_BASE_URL", "http://localhost:3001")).rstrip("/")
        self.api_key = api_key or os.environ.get("ANYTHINGLLM_API_KEY") or discovered["api_key"] or ""
        self.workspace_slug = workspace_slug or os.environ.get("ANYTHINGLLM_WORKSPACE_SLUG") or discovered["workspace_slug"] or "meu-workspace"
        self.timeout = float(os.environ.get("ANYTHINGLLM_TIMEOUT_SECONDS", timeout))
        self.max_retries = int(os.environ.get("MAX_RETRIES", max_retries))

    def list_workspaces(self) -> List[Dict[str, Any]]:
        """Busca a lista de workspaces disponíveis no AnythingLLM via API."""
        if not self.api_key:
            return []
        
        endpoint = f"{self.base_url}/api/v1/workspaces"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Accept": "application/json",
        }
        try:
            req = urllib.request.Request(endpoint, headers=headers, method="GET")
            with urllib.request.urlopen(req, timeout=self.timeout) as response:
                if response.status == 200:
                    data = json.loads(response.read().decode("utf-8"))
                    return data.get("workspaces", [])
        except Exception as e:
            logger.debug(f"Não foi possível listar workspaces automaticamente: {str(e)}")
        return []

    def query_workspace(self, message: str, mode: str = "query") -> Dict[str, Any]:
        """
        Envia mensagem ao endpoint de chat do Workspace no AnythingLLM.
        Modo 'query' força RAG estrito apenas baseado nos documentos indexados.
        Implementa descoberta automática de slug e retentativas com backoff exponencial.
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "Restaurant-Assistant-Client/1.0",
        }

        payload = {
            "message": message,
            "mode": mode  # 'query' ativa busca estrita no RAG sem alucinação
        }

        attempt = 0
        last_error = None

        while attempt <= self.max_retries:
            endpoint = f"{self.base_url}/api/v1/workspace/{self.workspace_slug}/chat"
            try:
                logger.info(f"Consultando AnythingLLM (Tentativa {attempt + 1}/{self.max_retries + 1}): endpoint={endpoint}")
                req = urllib.request.Request(
                    endpoint,
                    data=json.dumps(payload).encode("utf-8"),
                    headers=headers,
                    method="POST"
                )

                with urllib.request.urlopen(req, timeout=self.timeout) as response:
                    if response.status == 200:
                        raw_data = response.read().decode("utf-8")
                        result = json.loads(raw_data)
                        
                        text_response = result.get("textResponse")
                        sources = result.get("sources", [])
                        error_msg = result.get("error")

                        # Se o AnythingLLM respondeu 200 mas com erro de LLM provider no JSON
                        if error_msg:
                            logger.error(f"AnythingLLM retornou erro de LLM: {error_msg}")
                            return {
                                "success": False,
                                "response": None,
                                "sources": [],
                                "error": f"llm_provider_error: {error_msg}"
                            }
                        
                        return {
                            "success": True,
                            "response": (text_response or "").strip(),
                            "sources": sources,
                            "raw": result,
                            "error": None
                        }
                    else:
                        logger.warning(f"Resposta inesperada do AnythingLLM: Status {response.status}")
                        last_error = f"status_{response.status}"

            except urllib.error.HTTPError as e:
                error_body = ""
                try:
                    error_body = e.read().decode("utf-8")
                except Exception:
                    pass

                logger.error(f"HTTPError ao consultar AnythingLLM: {e.code} - {e.reason} | Detalhes do AnythingLLM: {error_body}")
                last_error = f"http_error_{e.code}: {e.reason} ({error_body})"

                # Se o erro for workspace inválido, tenta auto-selecionar o workspace existente
                if "not a valid workspace" in error_body or e.code == 400:
                    available = self.list_workspaces()
                    if available:
                        slugs = [w.get("slug") for w in available if w.get("slug")]
                        logger.warning(f"Workspaces disponíveis no AnythingLLM: {slugs}")
                        if len(slugs) >= 1 and slugs[0] != self.workspace_slug:
                            logger.info(f"Auto-selecionando workspace disponível: '{slugs[0]}'")
                            self.workspace_slug = slugs[0]
                            attempt += 1
                            continue

                # Erros 401/403 (Autenticação) não devem sofrer retries
                if e.code in (401, 403, 404):
                    return {
                        "success": False,
                        "response": None,
                        "sources": [],
                        "error": last_error
                    }

            except urllib.error.URLError as e:
                logger.error(f"URLError / Timeout de conexão com AnythingLLM: {e.reason}")
                last_error = f"connection_error: {e.reason}"

            except Exception as e:
                logger.error(f"Erro desconhecido ao consultar AnythingLLM: {str(e)}")
                last_error = f"exception: {str(e)}"

            attempt += 1
            if attempt <= self.max_retries:
                backoff_time = 0.5 * (2 ** (attempt - 1))
                logger.info(f"Aguardando {backoff_time}s antes da próxima tentativa...")
                time.sleep(backoff_time)

        # Se esgotou as retentativas, retorna falha resiliente
        return {
            "success": False,
            "response": None,
            "sources": [],
            "error": last_error or "timeout_exhausted"
        }

## Why

Construir um assistente virtual inteligente, seguro e resiliente para atendimento a clientes de restaurante, capaz de responder com precisão sobre o cardápio japonês, rodízio (R$ 89,90), regras da casa (proibição de pets e cobrança de desperdício) e reservas.

Para garantir segurança de nível empresarial e máxima confiabilidade, o sistema integra:
1. A API de moderação/segurança da Groq autenticada via token `GROQ_API_KEY` para filtragem de prompt injection e jailbreak.
2. A API REST do AnythingLLM (Docker) autenticada via token `ANYTHINGLLM_API_KEY` como motor RAG sobre a base de conhecimento.
3. Arquitetura resiliente com tratamento de falhas, timeouts e fail-safe fechado.
4. Política estrita de fallback orientando o cliente ao WhatsApp oficial `(11) 9999-9999` caso a informação não seja localizada.
5. Suite de testes automatizados de injeção de prompt com asserção do retorno esperado para validar a imunidade do assistente a ataques.
6. Entregável final contendo documentação completa de uso, guia de operação, diagramas visuais em Mermaid e catálogo de exemplos de prompts.

## What Changes

- **Autenticação Segura por Variáveis de Ambiente**: Utilização obrigatória de `GROQ_API_KEY` para requisições à Groq e `ANYTHINGLLM_API_KEY` (Bearer Token) para comunicação com o AnythingLLM no Docker.
- **Camada de Resiliência e Tolerância a Falhas**: Tratamento robusto de indisponibilidade, timeouts, rate limits e erro 5xx, garantindo que o assistente nunca exponha stack traces ou falhe sem responder educadamente com o canal humano (WhatsApp).
- **Suite de Testes de Injeção de Prompt e Validação de Retornos**: Criação de bateria de testes automatizados com vetores de injeção de prompt (extração de prompt de sistema, override de regras, personas adversárias) e validação dos retornos esperados.
- **Documentação com Diagrama Mermaid e Guia de Prompts**: Inclusão de documentação de arquitetura visual modelada em Mermaid, passo a passo e catálogo prático de exemplos de prompts de teste.

## Capabilities

### New Capabilities
- `safety/prompt-injection-defense`: Camada de segurança e moderação utilizando a API da Groq (`GROQ_API_KEY`) para detecção e bloqueio de injeção de prompt, com padronização e asserção de retornos seguros esperados.
- `rag/anythingllm-integration`: Conector HTTP resiliente para a API do AnythingLLM com autenticação `ANYTHINGLLM_API_KEY` e tratamento de erros de conexão.
- `response/strict-fallback-policy`: Mecanismo anti-alucinação e fallback estrito que direciona o cliente ao WhatsApp (11) 9999-9999 quando dados não forem encontrados.
- `docs/usage-and-prompt-guide`: Documentação de arquitetura com diagramas Mermaid, guia de execução, manual de variáveis de ambiente e suite de testes automatizados de segurança e prompts.

### Modified Capabilities
<!-- Nenhuma capacidade existente modificada -->

## Impact

- **Segurança Comprovada**: Homologação com testes automatizados de injeção de prompt cobrindo as principais vulnerabilidades OWASP LLM Top 10 (LLM01 - Prompt Injection).
- **Resiliência e Clareza**: Funcionamento ininterrupto com fallback gracioso para o WhatsApp e documentação visual com Mermaid para fácil manutenção.
- **Entregáveis**: Disponibilização de documentação clara, diagramas Mermaid, scripts de teste de segurança e catálogo de prompts para homologação.

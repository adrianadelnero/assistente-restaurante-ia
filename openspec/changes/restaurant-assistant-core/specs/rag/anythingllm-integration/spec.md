## Purpose

Prover recuperação semântica de informações (RAG) consultando a base de conhecimento do restaurante no AnythingLLM em container Docker, com autenticação via `ANYTHINGLLM_API_KEY` e alta resiliência a falhas de rede.

## ADDED Requirements

### Requirement: Autenticação e Consulta Segura no AnythingLLM
O sistema SHALL conectar-se à API REST do AnythingLLM (ex: `http://localhost:3001/api/v1/workspace/{slug}/chat`) enviando o cabeçalho HTTP de autorização `Authorization: Bearer $ANYTHINGLLM_API_KEY` para buscar contexto nos documentos indexados (cardápio, rodízio R$ 89,90, sobremesas, pets, desperdício e reservas).

#### Scenario: Consulta com Autenticação Válida
- **WHEN** uma requisição de consulta é enviada com a chave `ANYTHINGLLM_API_KEY` válida
- **THEN** o AnythingLLM autentica a requisição e retorna a resposta contextualizada baseada nos documentos do restaurante.

#### Scenario: Resiliência contra Indisponibilidade do Container Docker
- **WHEN** o container do AnythingLLM estiver iniciando, inacessível ou retornar erro HTTP 5xx / Timeout
- **THEN** o conector executa até 2 tentativas com backoff exponencial e, persistindo a falha, degrada com elegância retornando a mensagem de suporte com o WhatsApp oficial `(11) 9999-9999` sem expor erros técnicos ao cliente.

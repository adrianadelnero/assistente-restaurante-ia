## Purpose

Implementar resiliência contra erros transitórios de rate limit da API Groq através de retry automático com backoff exponencial.

## ADDED Requirements

### Requirement: Retry Automático para Erro 429 da API Groq
O sistema SHALL implementar retry automático com backoff exponencial quando a API Groq retornar erro HTTP 429 (Too Many Requests).

#### Scenario: Erro 429 com Retry Bem-Sucedido
- **WHEN** a API Groq retorna erro HTTP 429
- **THEN** o sistema SHALL aguardar um período crescente (backoff exponencial) e tentar novamente a requisição
- **AND** o sistema SHALL realizar até 3 tentativas automáticas antes de falhar definitivamente

#### Scenario: Erro 429 com Falha Após Retries
- **WHEN** a API Groq retorna erro HTTP 429 em todas as 3 tentativas de retry
- **THEN** o sistema SHALL retornar uma mensagem de erro amigável ao usuário informando sobre a limitação temporária
- **AND** o sistema SHALL recomendar que o usuário tente novamente após alguns segundos

#### Scenario: Backoff Exponencial
- **WHEN** um erro 429 ocorre e requer retry
- **THEN** o sistema SHALL implementar backoff exponencial com delays de 1s, 2s e 4s entre as tentativas
- **AND** o delay SHALL ser multiplicado por 2 a cada tentativa subsequente

#### Scenario: Outros Erros Não Devem Trigger Retry
- **WHEN** a API Groq retorna erros diferentes de 429 (ex: 400, 401, 500)
- **THEN** o sistema SHALL NÃO aplicar a lógica de retry automático
- **AND** o erro SHALL ser tratado de acordo com sua natureza específica

### Requirement: Monitoramento de Retries
O sistema SHALL registrar e monitorar tentativas de retry para fins de observabilidade e diagnóstico.

#### Scenario: Log de Retry Executado
- **WHEN** um retry é executado devido a erro 429
- **THEN** o sistema SHALL registrar o número da tentativa, o timestamp e o delay aplicado
- **AND** o log SHALL incluir informações suficientes para troubleshooting

#### Scenario: Log de Falha após Retries
- **WHEN** todas as tentativas de retry falharem
- **THEN** o sistema SHALL registrar o erro final e o total de tentativas realizadas
- **AND** o log SHALL indicar que o limite de retries foi excedido

### Requirement: Testes Unitários para Retry 429
O sistema SHALL incluir testes unitários que validem o comportamento de retry para erro 429.

#### Scenario: Teste de Retry Bem-Sucedido
- **WHEN** o teste simula um erro 429 seguido de sucesso na segunda tentativa
- **THEN** o teste SHALL validar que o retry foi executado corretamente
- **AND** o teste SHALL verificar que o backoff exponencial foi aplicado

#### Scenario: Teste de Falha após Retries
- **WHEN** o teste simula erros 429 consecutivos além do limite de retries
- **THEN** o teste SHALL validar que o sistema falha gracefulmente após o limite
- **AND** o teste SHALL verificar que a mensagem de erro apropriada é retornada

#### Scenario: Teste de Outros Erros
- **WHEN** o teste simula erros HTTP diferentes de 429
- **THEN** o teste SHALL validar que a lógica de retry NÃO é aplicada
- **AND** o teste SHALL verificar que o erro é tratado corretamente

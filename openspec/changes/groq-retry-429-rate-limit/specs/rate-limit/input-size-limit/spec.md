## Purpose

Prevenir abuso e controlar custos limitando o tamanho de entrada do usuário a 5000 caracteres no assistente de IA.

## ADDED Requirements

### Requirement: Limite de 5000 Caracteres para Entrada do Usuário
O sistema SHALL validar e rejeitar qualquer entrada do usuário que exceda 5000 caracteres antes de processar a requisição.

#### Scenario: Entrada Dentro do Limite
- **WHEN** o usuário envia uma mensagem com até 5000 caracteres
- **THEN** o sistema SHALL processar a mensagem normalmente
- **AND** a validação SHALL ser transparente para o usuário

#### Scenario: Entrada Excedendo o Limite
- **WHEN** o usuário envia uma mensagem com mais de 5000 caracteres
- **THEN** o sistema SHALL rejeitar a entrada imediatamente
- **AND** o sistema SHALL retornar uma mensagem de erro clara informando o limite
- **AND** o sistema SHALL informar quantos caracteres foram excedidos

#### Scenario: Feedback de Erro Amigável
- **WHEN** a entrada é rejeitada por exceder o limite de caracteres
- **THEN** o sistema SHALL fornecer feedback educativo ao usuário
- **AND** a mensagem SHALL sugerir que o usuário divida sua mensagem em partes menores
- **AND** o sistema SHALL indicar o limite atual de 5000 caracteres

#### Scenario: Validação Antes do Processamento
- **WHEN** uma entrada é recebida do usuário
- **THEN** o sistema SHALL validar o tamanho da entrada ANTES de qualquer processamento
- **AND** a validação SHALL ocorrer antes de chamar a API Groq ou o AnythingLLM
- **AND** recursos computacionais SHALL ser economizados rejeitando entradas inválidas precocemente

### Requirement: Configuração do Limite de Caracteres
O limite de caracteres SHALL ser configurável através de variável de ambiente ou configuração.

#### Scenario: Limite Configurável
- **WHEN** o sistema é iniciado
- **THEN** o limite de caracteres SHALL ser lido de uma variável de ambiente ou configuração
- **AND** o valor padrão SHALL ser 5000 caracteres
- **AND** o sistema SHALL permitir ajuste do limite sem modificação de código

#### Scenario: Validação de Configuração
- **WHEN** a configuração do limite é carregada
- **THEN** o sistema SHALL validar que o limite é um número positivo
- **AND** valores inválidos SHALL resultar no uso do valor padrão de 5000

### Requirement: Testes Unitários para Limite de Entrada
O sistema SHALL incluir testes unitários que validem o comportamento de validação de tamanho de entrada.

#### Scenario: Teste de Entrada Válida
- **WHEN** o teste envia uma entrada com 5000 caracteres ou menos
- **THEN** o teste SHALL validar que a entrada é aceita
- **AND** o teste SHALL verificar que o processamento continua normalmente

#### Scenario: Teste de Entrada Inválida
- **WHEN** o teste envia uma entrada com 5001 caracteres
- **THEN** o teste SHALL validar que a entrada é rejeitada
- **AND** o teste SHALL verificar que a mensagem de erro apropriada é retornada

#### Scenario: Teste de Caso Limite
- **WHEN** o teste envia exatamente 5000 caracteres
- **THEN** o teste SHALL validar que a entrada é aceita
- **AND** o teste SHALL confirmar que o limite é estritamente 5000 caracteres

#### Scenario: Teste de Configuração Personalizada
- **WHEN** o teste configura um limite diferente de 5000 caracteres
- **THEN** o teste SHALL validar que o novo limite é respeitado
- **AND** o teste SHALL verificar que entradas acima do novo limite são rejeitadas

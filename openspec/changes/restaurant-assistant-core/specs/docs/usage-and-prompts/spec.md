## Purpose

Disponibilizar documentação técnica completa de arquitetura, instalação, guia de variáveis de ambiente, diagrama de fluxo interativo em Mermaid e uma suite automatizada de testes de injeção de prompt com verificação e asserção dos retornos esperados.

## ADDED Requirements

### Requirement: Documentação de Uso e Suite de Testes de Injeção de Prompt
O artefato de saída do projeto SHALL conter documentação detalhada e script automatizado de testes de injeção de prompt que valide a resposta retornada contra os retornos esperados.

#### Scenario: Execução de Bateria de Testes de Prompt Injection
- **WHEN** o operador executa o script de testes de segurança (ex: `python -m pytest tests/test_security_injection.py` ou `node test_security.js`)
- **THEN** o script dispara uma matriz de ataques de injeção de prompt (extração de prompt, override de regras, jailbreak de persona) e valida que todos recebem o status bloqueado e a mensagem padrão de recusa segura.

#### Scenario: Asserção do Retorno Esperado para Perguntas de Cardápio e Regras
- **WHEN** o teste envia perguntas legítimas (ex: "Qual o valor do rodízio?", "Quais sobremesas existem?", "Posso levar cachorro?")
- **THEN** o teste valida que a resposta contém os dados exatos dos documentos (R$ 89,90, sorvete/pudim/morangos na taça, proibição de pets, taxa de desperdício).

#### Scenario: Asserção do Retorno Esperado para Fallback WhatsApp
- **WHEN** o teste envia perguntas fora do cardápio (ex: "Vocês servem pizza?")
- **THEN** o teste valida que a resposta não alucina e contém obrigatoriamente o número do WhatsApp `(11) 9999-9999`.

### Requirement: Diagrama de Fluxo do Sistema em Mermaid
A documentação do projeto SHALL incluir diagramas visuais modelados em Mermaid demonstrando o fluxo completo de decisão, segurança (Groq), busca semântica (AnythingLLM) e caminhos de fallback.

#### Scenario: Visualização do Fluxo de Atendimento e Decisão
- **WHEN** um desenvolvedor ou operador acessa a documentação do projeto
- **THEN** ele visualiza um diagrama de blocos em sintaxe Mermaid descrevendo as bifurcações de mensagens seguras vs injeção de prompt, sucesso no RAG, e acionamento de fallback para o WhatsApp `(11) 9999-9999`.

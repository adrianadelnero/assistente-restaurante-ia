## Purpose

Garantir que o assistente de IA não invente respostas sobre o restaurante e redirecione imediatamente o cliente para o WhatsApp oficial caso a informação não esteja presente nos documentos do RAG.

## ADDED Requirements

### Requirement: Política Estrita Anti-Alucinação e Fallback WhatsApp
O sistema SHALL proibir qualquer geração de resposta especulativa ou alucinada quando os dados solicitados pelo cliente não constarem explicitamente nos documentos de conhecimento do RAG, devendo obrigatoriamente responder com uma mensagem educada de encaminhamento ao WhatsApp oficial: `(11) 9999-9999`.

#### Scenario: Pergunta sobre Item ou Regra Não Localizada no RAG
- **WHEN** o cliente faz uma pergunta sobre um prato não existente, regra inexistente, ou informação ausente na base de conhecimento (ex: "vocês vendem pizza?", "fazem entrega no bairro X?", "têm desconto para estudantes?")
- **THEN** o assistente não deve inventar dados e MUST responder orientando o contato direto com a equipe pelo WhatsApp: `(11) 9999-9999`.

#### Scenario: Solicitação Explícita de Reserva de Mesas
- **WHEN** o cliente solicita fazer uma reserva de mesa para almoço ou jantar
- **THEN** o assistente informa as regras de reserva e instrui o cliente a formalizar o agendamento através do WhatsApp `(11) 9999-9999`, indicando nome, data, horário e número de pessoas.

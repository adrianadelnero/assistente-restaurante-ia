## Why

A API do Groq pode retornar erro 429 (Too Many Requests) quando o limite de taxa é excedido, causando falhas transitórias que impactam a disponibilidade do assistente. Além disso, é necessário limitar o tamanho da entrada do usuário para prevenir abuso e controlar custos. Esta mudança adiciona resiliência ao sistema com retry automático para erros 429 e impõe um limite máximo de 5000 caracteres para entrada do usuário.

## What Changes

- **Implementação de retry automático para erro 429 da API Groq**: Adicionar lógica de retry com backoff exponencial quando a API retornar HTTP 429
- **Limite de entrada de 5000 caracteres**: Validar e rejeitar entradas que excedam 5000 caracteres antes de processar
- **Documentação de regras no README.md**: Adicionar seção documentando as novas regras de rate limit e retry
- **Testes unitários**: Especificar e solicitar implementação de testes unitários para cobrir os novos comportamentos

## Capabilities

### New Capabilities
- `rate-limit/groq-retry-429`: Implementação de retry automático com backoff exponencial para erros 429 da API Groq
- `rate-limit/input-size-limit`: Validação e rejeição de entradas que excedam 5000 caracteres

### Modified Capabilities
- Nenhuma modificação de capacidades existentes - estas são novas funcionalidades

## Impact

- **Código**: `src/assistant.py` será modificado para adicionar lógica de retry e validação de tamanho de entrada
- **API**: Integração com Groq API será mais resiliente a erros transitórios
- **UX**: Usuários receberão feedback claro ao exceder o limite de caracteres
- **Testes**: Novos testes unitários serão necessários para validar o comportamento de retry e validação de limite

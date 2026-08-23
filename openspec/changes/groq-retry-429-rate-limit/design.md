## Context

O sistema atual utiliza a API Groq para moderação de conteúdo com o modelo `llama-guard-3-8b`. Não há implementação de retry para erros transitórios como 429, nem validação de tamanho de entrada. A arquitetura existente já utiliza timeouts e retentativas básicas, mas não aborda especificamente erros de rate limit da API Groq. Veja proposal.md - Why para motivação.

## Goals / Non-Goals

**Goals:**
- Implementar retry automático com backoff exponencial específico para erros HTTP 429 da API Groq
- Adicionar validação de tamanho de entrada (limite de 5000 caracteres) antes do processamento
- Garantir que testes unitários cubram os novos comportamentos
- Manter a interface do usuário com feedback claro e educativo

**Non-Goals:**
- Implementação de rate limiting do lado do servidor (escopo futuro)
- Modificação de outros tipos de erro além de 429
- Alteração do limite de timeout existente
- Implementação de fila de mensagens para rate limiting

## Decisions

### 1. Estratégia de Retry com Backoff Exponencial
**Decisão:** Implementar retry com backoff exponencial usando a biblioteca `tenacity` ou implementação customizada com delays de 1s, 2s, 4s (máximo 3 tentativas).

**Racional:**
- O backoff exponencial é padrão da indústria para lidar com rate limiting
- A biblioteca `tenacity` é bem estabelecida no ecossistema Python e oferece configuração declarativa
- 3 tentativas é um equilíbrio entre resiliência e tempo de resposta aceitável
- Delays crescentes (1s, 2s, 4s) dão tempo suficiente para a API recuperar

**Alternativas consideradas:**
- Retry linear (mesmo delay entre tentativas): Menos eficaz para rate limiting que pode persistir
- Retry infinito: Pode causar delays excessivos para o usuário
- Circuit breaker: Adiciona complexidade desnecessária para o caso atual

### 2. Validação de Tamanho de Entrada
**Decisão:** Validar tamanho de entrada no início do fluxo de processamento, antes de qualquer chamada externa, usando uma função simples de verificação de comprimento.

**Racional:**
- Economiza recursos computacionais e de API rejeitando entradas inválidas precocemente
- Feedback imediato ao usuário melhora a experiência
- Implementação simples e eficiente (O(1) para verificação de comprimento)

**Alternativas consideradas:**
- Validação no nível de API/endpoint: Adiciona complexidade sem benefício significativo
- Validação assíncrona: Introduz latência desnecessária
- Limites baseados em tokens em vez de caracteres: Mais complexo e menos previsível para o usuário

### 3. Configuração via Variável de Ambiente
**Decisão:** Tornar o limite de caracteres configurável através da variável de ambiente `MAX_INPUT_LENGTH` com valor padrão de 5000.

**Racional:**
- Permite ajuste sem modificação de código
- Segue o padrão existente do projeto (já usa variáveis de ambiente para configurações)
- Flexibilidade para diferentes ambientes (desenvolvimento, produção)

**Alternativas consideradas:**
- Arquivo de configuração: Adiciona complexidade de gerenciamento de arquivos
- Hardcoded: Remove flexibilidade necessária
- Configuração via banco de dados: Overengineering para este caso

### 4. Estrutura de Testes
**Decisão:** Implementar testes unitários usando pytest com mocks para simular respostas da API Groq e validar comportamentos de retry e validação.

**Racional:**
- pytest é o framework de testes padrão no ecossistema Python
- Mocks permitem testar cenários de erro controladamente
- Testes unitários são rápidos e isolados

**Alternativas consideradas:**
- Testes de integração com API real: Indicado para complemento, não substituição
- Testes manuais: Não escaláveis e não automatizados

## Risks / Trade-offs

### Riscos
[Risco] Backoff exponencial pode aumentar tempo de resposta em casos de rate limit persistente → Mitigação: Limite de 3 tentativas mantém tempo total aceitável (~7s máximo)

[Risco] Validação de tamanho pode rejeitar entradas legítimas longas → Mitigação: Feedback claro ao usuário com sugestão de dividir mensagem

[Risco] Configuração via variável de ambiente pode ser esquecida em novos ambientes → Mitigação: Valor padrão robusto de 5000 caracteres

### Trade-offs
[Trade-off] Resiliência vs Latência: Retry adiciona latência em casos de erro, mas melhora confiabilidade geral → Aceitável dado o ganho em resiliência

[Trade-off] Flexibilidade vs Simplicidade: Configuração via ambiente adiciona flexibilidade, mas requer documentação → Aceitável dado o padrão existente no projeto

## Migration Plan

1. **Fase 1 - Implementação:**
   - Adicionar dependência `tenacity` (se escolhida) ao projeto
   - Implementar função de validação de tamanho de entrada
   - Implementar decorador/função de retry para chamadas da API Groq
   - Adicionar logs para monitoramento de retries

2. **Fase 2 - Testes:**
   - Escrever testes unitários para validação de tamanho
   - Escrever testes unitários para retry de erro 429
   - Escrever testes para cenários de limite e casos extremos

3. **Fase 3 - Documentação:**
   - Atualizar README.md com novas regras
   - Documentar variável de ambiente `MAX_INPUT_LENGTH`
   - Adicionar exemplos de uso e comportamento esperado

4. **Fase 4 - Deploy:**
   - Deploy em ambiente de desenvolvimento
   - Validação de comportamento
   - Deploy em produção com monitoramento

**Rollback Strategy:** Reverter para versão anterior do código caso problemas sejam detectados, removendo validação e retry mantendo comportamento original.

## Open Questions

Nenhuma questão em aberto identificada que possa impactar a implementação ou os requisitos especificados.

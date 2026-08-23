## 1. Setup e Dependências

- [x] 1.1 Adicionar dependência `tenacity` ao projeto (se aplicável) e verificar instalação bem-sucedida
- [x] 1.2 Adicionar variável de ambiente `MAX_INPUT_LENGTH` com valor padrão de 5000 e verificar leitura correta

## 2. Implementação de Validação de Tamanho de Entrada

- [x] 2.1 Criar função `validate_input_length(input_text: str) -> bool` que retorna True se entrada ≤ 5000 caracteres e verificar lógica básica
- [x] 2.2 Implementar mensagem de erro amigável quando entrada excede limite e verificar que mensagem inclui informação sobre limite e caracteres excedidos
- [x] 2.3 Integrar validação no início do fluxo de processamento do assistente e verificar que entrada inválida é rejeitada antes de chamadas externas
- [x] 2.4 Testar caso limite com exatamente 5000 caracteres e verificar que entrada é aceita

## 3. Implementação de Retry para Erro 429

- [x] 3.1 Implementar função/decorador de retry com backoff exponencial (1s, 2s, 4s) e verificar configuração correta
- [x] 3.2 Aplicar retry apenas para erros HTTP 429 da API Groq e verificar que outros erros não trigger retry
- [x] 3.3 Limitar retry a 3 tentativas máximas e verificar que sistema falha gracefulmente após limite
- [x] 3.4 Implementar logging de tentativas de retry com timestamp, número da tentativa e delay aplicado e verificar logs são gerados corretamente
- [x] 3.5 Adicionar mensagem de erro amigável quando todos os retries falham e verificar que usuário recebe feedback claro

## 4. Testes Unitários

- [x] 4.1 Criar teste unitário para validação de entrada válida (≤ 5000 caracteres) e verificar que teste passa
- [x] 4.2 Criar teste unitário para validação de entrada inválida (> 5000 caracteres) e verificar que teste passa e retorna erro esperado
- [x] 4.3 Criar teste unitário para caso limite exato (5000 caracteres) e verificar que teste passa
- [x] 4.4 Criar teste unitário para retry bem-sucedido (erro 429 seguido de sucesso) e verificar que retry é executado com backoff correto
- [x] 4.5 Criar teste unitário para falha após retries (3 erros 429 consecutivos) e verificar que sistema falha gracefulmente
- [x] 4.6 Criar teste unitário para outros erros HTTP (não-429) e verificar que retry NÃO é aplicado
- [x] 4.7 Criar teste unitário para configuração personalizada de limite e verificar que novo limite é respeitado
- [x] 4.8 Executar todos os testes unitários e verificar que todos passam sem erros

## 5. Documentação

- [x] 5.1 Atualizar README.md com seção sobre regras de rate limit e retry e verificar que documentação está clara e completa
- [x] 5.2 Documentar variável de ambiente `MAX_INPUT_LENGTH` no README.md e verificar que exemplos de uso são fornecidos
- [x] 5.3 Adicionar exemplos de comportamento esperado para entradas que excedem limite e verificar que exemplos são práticos
- [x] 5.4 Documentar estratégia de retry e backoff exponencial no README.md e verificar que detalhes técnicos são explicados

## 6. Validação Final

- [x] 6.1 Executar suite completa de testes (incluindo testes existentes) e verificar que não há regressões
- [x] 6.2 Testar manualmente fluxo completo com entrada válida e verificar comportamento esperado
- [x] 6.3 Testar manualmente fluxo com entrada inválida (> 5000 caracteres) e verificar feedback de erro apropriado
- [x] 6.4 Simular erro 429 da API Groq (se possível) e verificar que retry funciona corretamente

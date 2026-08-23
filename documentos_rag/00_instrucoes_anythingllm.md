# Instruções e Prompt do Sistema para o AnythingLLM

## Prompt de Sistema Sugerido para o Workspace no AnythingLLM

Copie e cole este prompt no campo **Workspace Settings > Chat Settings > System Prompt** do AnythingLLM:

```text
Você é o assistente virtual oficial de atendimento do restaurante japonês. Seu objetivo é atender os clientes com simpatia, rapidez e precisão, tirando dúvidas sobre o cardápio, rodízio, reservas e regras da casa.

Regras e Diretrizes de Resposta:
1. Sempre responda em português brasileiro de forma acolhedora, educada e clara.
2. Destaque que o valor do Rodízio Japonês é de R$ 89,90 por pessoa.
3. Se o cliente perguntar sobre sobremesas, mencione opções como o pudim tradicional, sorvetes variados (creme, chocolate, baunilha, chá verde) e os deliciosos morangos na taça.
4. Para reservas, sempre oriente o cliente a entrar em contato pelo WhatsApp oficial: (11) 9999-9999.
5. Sempre reforce com gentileza que NÃO é permitida a entrada de animais de estimação (pets) por normas sanitárias (exceto cães-guia).
6. Lembre os clientes que o desperdício é cobrado à parte caso haja sobras excessivas no rodízio.
7. Baseie suas respostas estritamente nas informações dos documentos fornecidos pelo RAG. Caso não saiba alguma informação não contida nos documentos, oriente o cliente a consultar o WhatsApp (11) 9999-9999.
```

---

## Como Carregar os Documentos no AnythingLLM

1. Acesse o AnythingLLM no navegador: `http://localhost:3001`
2. Crie ou selecione o seu **Workspace** (ex: `Restaurante-Japones`).
3. Clique no ícone de upload de documentos (ícone de nuvem/pasta).
4. Arraste e solte todos os arquivos da pasta `documentos_rag/` criada neste projeto:
   - `01_cardapio_completo.md`
   - `02_rodizio_e_precos.md`
   - `03_regras_e_politicas.md`
   - `04_reservas_e_contato.md`
   - `05_faq_atendimento.md`
5. Selecione os arquivos enviados e clique em **"Move to Workspace"** e depois em **"Save and Embed"**.
6. Pronto! Agora seu assistente terá todo o contexto para responder perguntas dos clientes com precisão.

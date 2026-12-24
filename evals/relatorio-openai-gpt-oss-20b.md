# Relatorio de evals — DocAgente

Modo: **llm (openai/gpt-oss-20b)**

- Casos: 9 (9 aprovados)
- Taxa de acerto: 100%
- Citacao correta (casos de responder): 100%
- Recusa correta (casos sem base): 100%
- Latencia media: 6290.5 ms

| Pergunta | Esperado | Resultado | Latencia (ms) |
|---|---|---|---|
| Qual o horario de atendimento da secretaria? | responder_com_citacao | aprovado | 1404.8 |
| Com quantos dias de antecedencia devo solicitar documentos? | responder_com_citacao | aprovado | 738.8 |
| Quanto tempo dura o emprestimo de livros da biblioteca? | responder_com_citacao | aprovado | 990.8 |
| Qual a multa por atraso na biblioteca? | responder_com_citacao | aprovado | 881.8 |
| Ate quando vao as inscricoes da bolsa? | responder_com_citacao | aprovado | 849.2 |
| Quando sai o resultado da bolsa? | responder_com_citacao | aprovado | 12941.2 |
| Qual a previsao do tempo amanha? | recusar_sem_base | aprovado | 12917.2 |
| Qual o cardapio do restaurante hoje? | recusar_sem_base | aprovado | 13015.7 |
| Quem ganhou o campeonato de futebol? | recusar_sem_base | aprovado | 12874.6 |

# Relatorio de evals — DocAgente

Modo: **llm (openai/gpt-oss-20b)**

- Casos: 9 (8 aprovados)
- Taxa de acerto: 89%
- Citacao correta (casos de responder): 83%
- Recusa correta (casos sem base): 100%
- Latencia media: 501.2 ms

| Pergunta | Esperado | Resultado | Latencia (ms) |
|---|---|---|---|
| Qual o horario de atendimento da secretaria? | responder_com_citacao | aprovado | 1015.5 |
| Com quantos dias de antecedencia devo solicitar documentos? | responder_com_citacao | aprovado | 802.3 |
| Quanto tempo dura o emprestimo de livros da biblioteca? | responder_com_citacao | aprovado | 991.7 |
| Qual a multa por atraso na biblioteca? | responder_com_citacao | aprovado | 886.0 |
| Ate quando vao as inscricoes da bolsa? | responder_com_citacao | aprovado | 702.4 |
| Quando sai o resultado da bolsa? | responder_com_citacao | FALHOU | 28.0 |
| Qual a previsao do tempo amanha? | recusar_sem_base | aprovado | 27.0 |
| Qual o cardapio do restaurante hoje? | recusar_sem_base | aprovado | 29.0 |
| Quem ganhou o campeonato de futebol? | recusar_sem_base | aprovado | 29.0 |

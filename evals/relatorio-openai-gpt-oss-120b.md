# Relatorio de evals — DocAgente

Modo: **llm (openai/gpt-oss-120b)**

- Casos: 9 (8 aprovados)
- Taxa de acerto: 89%
- Citacao correta (casos de responder): 100%
- Recusa correta (casos sem base): 100%
- Latencia media: 27920.3 ms

| Pergunta | Esperado | Resultado | Latencia (ms) |
|---|---|---|---|
| Qual o horario de atendimento da secretaria? | responder_com_citacao | aprovado | 1086.6 |
| Com quantos dias de antecedencia devo solicitar documentos? | responder_com_citacao | aprovado | 812.7 |
| Quanto tempo dura o emprestimo de livros da biblioteca? | responder_com_citacao | aprovado | 825.9 |
| Qual a multa por atraso na biblioteca? | responder_com_citacao | aprovado | 731.3 |
| Ate quando vao as inscricoes da bolsa? | responder_com_citacao | aprovado | 763.9 |
| Quando sai o resultado da bolsa? | responder_com_citacao | aprovado | 13037.9 |
| Qual a previsao do tempo amanha? | recusar_sem_base | aprovado | 12843.6 |
| Qual o cardapio do restaurante hoje? | recusar_sem_base | aprovado | 12871.4 |
| Quem ganhou o campeonato de futebol? | recusar_sem_base | FALHOU | 208309.2 |

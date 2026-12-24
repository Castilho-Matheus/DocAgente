# Relatorio de evals — DocAgente

Modo: **llm (openai/gpt-oss-120b)**

- Casos: 9 (5 aprovados)
- Taxa de acerto: 56%
- Citacao correta (casos de responder): 100%
- Recusa correta (casos sem base): N/A
- Latencia media: 598.1 ms

| Pergunta | Esperado | Resultado | Latencia (ms) |
|---|---|---|---|
| Qual o horario de atendimento da secretaria? | responder_com_citacao | aprovado | 1217.1 |
| Com quantos dias de antecedencia devo solicitar documentos? | responder_com_citacao | aprovado | 766.4 |
| Quanto tempo dura o emprestimo de livros da biblioteca? | responder_com_citacao | aprovado | 789.3 |
| Qual a multa por atraso na biblioteca? | responder_com_citacao | aprovado | 711.3 |
| Ate quando vao as inscricoes da bolsa? | responder_com_citacao | aprovado | 722.1 |
| Quando sai o resultado da bolsa? | responder_com_citacao | FALHOU | 91.5 |
| Qual a previsao do tempo amanha? | recusar_sem_base | FALHOU | 512.9 |
| Qual o cardapio do restaurante hoje? | recusar_sem_base | FALHOU | 68.7 |
| Quem ganhou o campeonato de futebol? | recusar_sem_base | FALHOU | 503.7 |

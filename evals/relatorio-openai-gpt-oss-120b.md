# Relatorio de evals — DocAgente

Modo: **llm (openai/gpt-oss-120b)**

- Casos: 9 (7 aprovados)
- Taxa de acerto: 78%
- Citacao correta (casos de responder): 100%
- Recusa correta (casos sem base): 100%
- Latencia media: 7745.3 ms

| Pergunta | Esperado | Resultado | Latencia (ms) |
|---|---|---|---|
| Qual o horario de atendimento da secretaria? | responder_com_citacao | aprovado | 1150.2 |
| Com quantos dias de antecedencia devo solicitar documentos? | responder_com_citacao | aprovado | 772.9 |
| Quanto tempo dura o emprestimo de livros da biblioteca? | responder_com_citacao | aprovado | 971.6 |
| Qual a multa por atraso na biblioteca? | responder_com_citacao | aprovado | 890.3 |
| Ate quando vao as inscricoes da bolsa? | responder_com_citacao | aprovado | 874.0 |
| Quando sai o resultado da bolsa? | responder_com_citacao | aprovado | 13277.3 |
| Qual a previsao do tempo amanha? | recusar_sem_base | aprovado | 12943.1 |
| Qual o cardapio do restaurante hoje? | recusar_sem_base | FALHOU | 19317.1 |
| Quem ganhou o campeonato de futebol? | recusar_sem_base | FALHOU | 19511.5 |

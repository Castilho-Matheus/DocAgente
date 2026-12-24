# Relatorio de evals — DocAgente

Modo: **llm (openai/gpt-oss-20b)**

- Casos: 9 (5 aprovados)
- Taxa de acerto: 56%
- Citacao correta (casos de responder): 100%
- Recusa correta (casos sem base): N/A
- Latencia media: 609.1 ms

| Pergunta | Esperado | Resultado | Latencia (ms) |
|---|---|---|---|
| Qual o horario de atendimento da secretaria? | responder_com_citacao | aprovado | 1526.4 |
| Com quantos dias de antecedencia devo solicitar documentos? | responder_com_citacao | aprovado | 727.7 |
| Quanto tempo dura o emprestimo de livros da biblioteca? | responder_com_citacao | aprovado | 722.6 |
| Qual a multa por atraso na biblioteca? | responder_com_citacao | aprovado | 781.8 |
| Ate quando vao as inscricoes da bolsa? | responder_com_citacao | aprovado | 743.3 |
| Quando sai o resultado da bolsa? | responder_com_citacao | FALHOU | 67.9 |
| Qual a previsao do tempo amanha? | recusar_sem_base | FALHOU | 479.6 |
| Qual o cardapio do restaurante hoje? | recusar_sem_base | FALHOU | 65.5 |
| Quem ganhou o campeonato de futebol? | recusar_sem_base | FALHOU | 367.5 |

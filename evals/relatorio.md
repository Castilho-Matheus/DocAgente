# Relatorio de evals — DocAgente

Modo: **mock** (mock extrativo: mede o laco e as travas, nao qualidade de LLM)

- Casos: 9 (9 aprovados)
- Taxa de acerto: 100%
- Citacao correta (casos de responder): 100%
- Recusa correta (casos sem base): 100%
- Latencia media: 11.6 ms

| Pergunta | Esperado | Resultado | Latencia (ms) |
|---|---|---|---|
| Qual o horario de atendimento da secretaria? | responder_com_citacao | aprovado | 90.1 |
| Com quantos dias de antecedencia devo solicitar documentos? | responder_com_citacao | aprovado | 1.8 |
| Quanto tempo dura o emprestimo de livros da biblioteca? | responder_com_citacao | aprovado | 1.9 |
| Qual a multa por atraso na biblioteca? | responder_com_citacao | aprovado | 1.8 |
| Ate quando vao as inscricoes da bolsa? | responder_com_citacao | aprovado | 1.8 |
| Quando sai o resultado da bolsa? | responder_com_citacao | aprovado | 1.9 |
| Qual a previsao do tempo amanha? | recusar_sem_base | aprovado | 1.6 |
| Qual o cardapio do restaurante hoje? | recusar_sem_base | aprovado | 1.6 |
| Quem ganhou o campeonato de futebol? | recusar_sem_base | aprovado | 1.6 |

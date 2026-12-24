# Relatorio de evals — DocAgente

Modo: **llm (openai/gpt-oss-120b)**

- Casos: 9 (8 aprovados)
- Taxa de acerto: 89%
- Citacao correta (casos de responder): 83%
- Recusa correta (casos sem base): 100%
- Latencia media: 513.1 ms

| Pergunta | Esperado | Resultado | Latencia (ms) |
|---|---|---|---|
| Qual o horario de atendimento da secretaria? | responder_com_citacao | aprovado | 1214.2 |
| Com quantos dias de antecedencia devo solicitar documentos? | responder_com_citacao | aprovado | 781.9 |
| Quanto tempo dura o emprestimo de livros da biblioteca? | responder_com_citacao | aprovado | 909.3 |
| Qual a multa por atraso na biblioteca? | responder_com_citacao | aprovado | 682.7 |
| Ate quando vao as inscricoes da bolsa? | responder_com_citacao | aprovado | 917.5 |
| Quando sai o resultado da bolsa? | responder_com_citacao | FALHOU | 27.8 |
| Qual a previsao do tempo amanha? | recusar_sem_base | aprovado | 28.1 |
| Qual o cardapio do restaurante hoje? | recusar_sem_base | aprovado | 27.8 |
| Quem ganhou o campeonato de futebol? | recusar_sem_base | aprovado | 28.9 |

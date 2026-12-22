# Evals

Conjunto de perguntas com comportamento esperado, separado dos testes
unitários. Mede: acerto, citação do chunk esperado, termos esperados na
resposta, recusa quando não há base e latência.

```bash
python -m evals.rodar_evals        # mock (padrão, sem chave nem custo)
python -m evals.rodar_evals --llm  # provedor real configurado por env
```

Gera `relatorio.md` e `relatorio.json` nesta pasta e sai com código
diferente de zero se algum caso falhar. A suíte em mock também roda no
CI via `tests/test_evals.py`.

Resultado atual em mock (9 casos: 6 responder + 3 recusar): 100% de
acerto, citação e recusa. O mock é extrativo — esses números medem o
laço do agente e as travas, não a qualidade de um LLM.

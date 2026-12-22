FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY app ./app
COPY mcp_server ./mcp_server
COPY evals ./evals
COPY data ./data
COPY scripts ./scripts
RUN pip install --no-cache-dir . && python scripts/gerar_exemplo_pdf.py
EXPOSE 8000
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]

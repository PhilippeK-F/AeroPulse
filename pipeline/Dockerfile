FROM python:3.11-slim
WORKDIR /app
COPY pyproject.toml .
RUN pip install --no-cache-dir -e .
COPY pipeline/ pipeline/
COPY ingest/ ingest/
CMD ["python", "-m", "pipeline.main"]

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends pandoc && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml README.md ./
COPY src ./src
COPY evals ./evals
COPY tests ./tests
COPY reports ./reports

RUN pip install --no-cache-dir .

VOLUME ["/app/reports"]
EXPOSE 8000

CMD ["uvicorn", "agentops_foundry.api:app", "--host", "0.0.0.0", "--port", "8000"]

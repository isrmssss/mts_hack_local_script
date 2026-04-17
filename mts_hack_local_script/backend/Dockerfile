FROM python:3.10-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY wait_for_ollama.py ./
COPY src ./src
COPY config ./config
COPY data ./data

ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1
ENV OLLAMA_HOST=http://ollama:11434

EXPOSE 8000

CMD ["sh", "-c", "python wait_for_ollama.py && uvicorn src.main:app --host 0.0.0.0 --port 8000"]
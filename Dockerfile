FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY pyproject.toml ./
COPY facesearch ./facesearch
COPY scripts ./scripts
RUN pip install --no-cache-dir . \
    && bash scripts/download_models.sh /app/models

ENV DATA_DIR=/data MODELS_DIR=/app/models PYTHONUNBUFFERED=1
VOLUME /data
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s CMD curl -fs http://localhost:8000/healthz || exit 1
CMD ["python", "-m", "facesearch", "serve"]

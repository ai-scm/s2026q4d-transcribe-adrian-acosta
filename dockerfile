
FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1
ENV HF_HOME=/models
ENV HF_HUB_OFFLINE=1

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

COPY pyproject.toml ./
COPY src ./src

RUN uv pip install --system .

# Download model during image construction.
# No model download is required at runtime.
ARG MODEL_SIZE=small

RUN HF_HUB_OFFLINE=0 python -c \
    "from faster_whisper import WhisperModel; \
    WhisperModel('${MODEL_SIZE}', device='cpu', compute_type='int8')"

RUN mkdir -p /media

CMD ["sleep", "infinity"]

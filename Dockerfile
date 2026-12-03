FROM python:3.11-slim AS whisper-cpu

ARG WHISPER_VULKAN=OFF

ENV PYTHONUNBUFFERED=1
ENV WHISPER_MODELS_DIR=/models
ENV WHISPER_VULKAN_ENABLED=${WHISPER_VULKAN}
ENV PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential cmake git curl ca-certificates ffmpeg \
    && if [ "${WHISPER_VULKAN}" = "ON" ]; then \
        apt-get install -y --no-install-recommends \
            libvulkan-dev glslc spirv-headers \
            libvulkan1 mesa-vulkan-drivers vulkan-tools; \
    fi \
    && rm -rf /var/lib/apt/lists/*

# CPU is the default; WHISPER_VULKAN=ON enables the Vulkan backend.
ARG WHISPER_CPP_REF=master
RUN git clone --depth 1 --branch "${WHISPER_CPP_REF}" \
    https://github.com/ggml-org/whisper.cpp.git /opt/whisper.cpp \
    && cmake -S /opt/whisper.cpp -B /opt/whisper.cpp/build \
        -DCMAKE_BUILD_TYPE=Release \
        -DGGML_NATIVE=OFF \
        -DGGML_CUDA=OFF \
        -DGGML_HIP=OFF \
        -DGGML_VULKAN="${WHISPER_VULKAN}" \
        -DGGML_SYCL=OFF \
    && cmake --build /opt/whisper.cpp/build -j"$(nproc)" --target whisper-cli \
    && install -m 0755 /opt/whisper.cpp/build/bin/whisper-cli /usr/local/bin/whisper-cli

ARG MODEL_SIZE=small
RUN mkdir -p /models \
    && curl -fL --retry 5 --retry-delay 3 \
        "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-${MODEL_SIZE}.bin" \
        -o "/models/ggml-${MODEL_SIZE}.bin"

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
COPY pyproject.toml README.md ./
COPY src ./src
RUN uv pip install --system .

RUN mkdir -p /media
CMD ["sleep", "infinity"]

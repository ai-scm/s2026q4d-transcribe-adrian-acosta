# Whisper local transcriptor

Transcripción local de archivos `.mp4` y `.mp3` con whisper.cpp. El contenedor incluye
FFmpeg, el ejecutable CPU de whisper.cpp y el modelo elegido durante la construcción.
No se necesitan APIs externas ni dependencias Python en el host.

## Inicio rápido

```bash
docker compose up -d --build
docker compose exec whisper transcribir /media/pelicula.mp4
docker compose exec whisper transcribir /media/reunion.mp3 --language es
docker compose exec whisper transcribir /media/pelicula.mp4 --force
```

La transcripción crea `/media/pelicula.sub` junto al archivo de entrada. El resultado usa
SubViewer 2.0, no MicroDVD. Al terminar, el CLI muestra el tiempo total de procesamiento.

## Opciones

```text
transcribir INPUT [--language es] [--model small] [--device auto]
             [--chunk-seconds 300] [--force]
```

- `--language`: idioma hablado; español es el valor predeterminado.
- `--model`: `tiny`, `base`, `small`, `medium` o `large-v3`.
- `--device`: `auto`, `cpu`, `cuda`, `hip`, `vulkan` o `sycl`.
- `--chunk-seconds`: duración objetivo de cada fragmento; mínimo 30 segundos.
- `--force`: sobrescribe el `.sub` sin preguntar.

## Construcción

La configuración predeterminada construye el backend CPU y descarga el modelo `small`:

```bash
docker compose up -d --build
```

Para elegir otro modelo:

```bash
docker compose build --build-arg MODEL_SIZE=medium
docker compose up -d
```

Los modelos se descargan durante la construcción. El CLI no los descarga en ejecución.
Montar contenido local en `/models` permite operar sin crear cachés remotas en tiempo de
transcripción. Los archivos se montan en `/media` mediante Docker Compose.

## Aceleración GPU

El MVP activo usa CPU. `--device auto` selecciona la opción disponible y cae a CPU. Los
detalles de NVIDIA, AMD e Intel requieren imágenes Docker específicas con el backend GGML
correspondiente y controladores compatibles en el host. Un fabricante detectado no implica
que el contenedor tenga acceso usable al dispositivo. Estas variantes deben verificarse con
hardware real antes de declararlas compatibles.

## Procesamiento de archivos largos

FFprobe obtiene la duración y FFmpeg decodifica cada fragmento a PCM mono de 16 kHz.
Cada fragmento se procesa por separado y solo se conserva temporalmente mientras se escribe
el `.sub`. Existe un solapamiento de un segundo para preservar palabras en los límites;
el motor descarta segmentos cuyo punto medio esté fuera del intervalo asignado. Los
timestamps se compensan con el desplazamiento del fragmento.

## Pruebas

```bash
python -m pip install -e ".[test]"
python -m pytest -q
```

La ejecución real requiere montar un MP3/MP4 con audio y el modelo correspondiente.
Comprueba al menos un archivo corto, uno de varios minutos y uno largo; además revisa
timestamps, ausencia de texto vacío, sustitución con `--force`, cancelación y memoria.
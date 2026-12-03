import json
import subprocess
import tempfile
import shutil
from pathlib import Path

from transcriber.backends.base import TranscriptSegment, TranscriptionBackend
from transcriber.hardware import detect_devices


SUPPORTED_MODELS = {"tiny", "base", "small", "medium", "large-v3"}


class WhisperCppBackend(TranscriptionBackend):
    def __init__(
        self,
        model_size: str,
        models_dir: Path,
        executable: str = "whisper-cli",
        threads: int | None = None,
        backend: str = "cpu",
    ):
        if model_size not in SUPPORTED_MODELS:
            raise ValueError(
                f"Unsupported model '{model_size}'. "
                f"Choose one of: {', '.join(sorted(SUPPORTED_MODELS))}"
            )

        self.model_path = models_dir / f"ggml-{model_size}.bin"
        self.executable = executable
        self.threads = threads if threads is not None else 8
        self.backend = backend

        if not self.model_path.is_file():
            raise FileNotFoundError(
                f"Whisper model is not available: {self.model_path}. "
                "Build the image with that model or mount /models containing it."
            )
        if backend == "vulkan" and not detect_devices()["vulkan"]:
            raise RuntimeError(
                "Vulkan is not enabled or /dev/dri/renderD128 is unavailable. "
                "Use docker-compose.vulkan.yml and rebuild the image."
            )
        if Path(executable).is_absolute() and not Path(executable).is_file():
            raise FileNotFoundError("whisper-cli was not found")
        if not Path(executable).is_absolute() and shutil.which(executable) is None:
            raise FileNotFoundError("whisper-cli was not found in PATH")

    def transcribe(self, chunk: Path, language: str) -> list[TranscriptSegment]:
        with tempfile.TemporaryDirectory(prefix="whisper-json-") as temp_dir:
            base = Path(temp_dir) / "result"
            command = [
                self.executable,
                "-m", str(self.model_path),
                "-f", str(chunk),
                "-l", language,
                "-t", str(self.threads),
                "-bs", "5",
                "-tp", "0",
                "-nf",
                "-sns",
                "--no-prints",
                "-oj",
                "-of", str(base),
            ]
            if self.backend == "cpu":
                command.append("-ng")

            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=3600,
            )
            if result.returncode != 0:
                details = result.stderr.strip() or result.stdout.strip()
                raise RuntimeError(f"whisper-cli failed: {details}")

            json_path = base.with_suffix(".json")
            if not json_path.is_file():
                details = result.stderr.strip() or result.stdout.strip()
                message = "whisper-cli did not produce its JSON result"
                if details:
                    message = f"{message}: {details}"
                raise RuntimeError(message)

            data = json.loads(json_path.read_text(encoding="utf-8"))

        segments: list[TranscriptSegment] = []
        for item in data.get("transcription", []):
            text = str(item.get("text", "")).strip()
            offsets = item.get("offsets", {})
            start_ms = offsets.get("from")
            end_ms = offsets.get("to")

            if start_ms is None or end_ms is None:
                continue

            start = float(start_ms) / 1000.0
            end = float(end_ms) / 1000.0
            if text and end > start:
                segments.append(TranscriptSegment(start=start, end=end, text=text))

        return segments

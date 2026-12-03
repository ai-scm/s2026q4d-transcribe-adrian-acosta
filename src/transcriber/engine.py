import subprocess
import tempfile
from pathlib import Path

from transcriber.backends.whisper_cpp import WhisperCppBackend
from transcriber.subtitles import write_header, write_segment


def get_duration(path: Path) -> float:
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    duration = float(result.stdout.strip())
    if duration <= 0:
        raise ValueError("Empty or invalid audio file")
    return duration


def extract_chunk(source: Path, destination: Path, offset: float, duration: float) -> None:
    subprocess.run(
        [
            "ffmpeg", "-nostdin", "-v", "error",
            "-ss", str(offset), "-i", str(source),
            "-t", str(duration), "-vn", "-ac", "1", "-ar", "16000",
            "-c:a", "pcm_s16le", "-y", str(destination),
        ],
        capture_output=True,
        text=True,
        check=True,
    )


def transcribe_file(
    source: Path,
    output: Path,
    model_size: str = "small",
    language: str = "es",
    device: str = "cpu",
    compute_type: str | None = None,
    chunk_seconds: int = 300,
) -> None:
    del compute_type
    backend = WhisperCppBackend(
        model_size=model_size,
        models_dir=Path("/models"),
        backend=device,
    )
    total_duration = get_duration(source)
    overlap_seconds = 1.0
    previous_end = 0.0

    with tempfile.TemporaryDirectory(prefix="whisper-chunks-") as temp_dir:
        temp_path = Path(temp_dir)
        with output.open("w", encoding="utf-8") as subtitle_file:
            write_header(subtitle_file)
            offset = 0.0
            while offset < total_duration:
                chunk_start = max(0.0, offset - overlap_seconds)
                chunk_duration = min(
                    chunk_seconds + (offset - chunk_start),
                    total_duration - chunk_start,
                )
                chunk_path = temp_path / f"chunk-{int(offset):09d}.wav"
                extract_chunk(source, chunk_path, chunk_start, chunk_duration)
                chunk_end = min(offset + chunk_seconds, total_duration)
                segments = backend.transcribe(chunk_path, language)

                for segment in segments:
                    absolute_start = chunk_start + segment.start
                    absolute_end = chunk_start + segment.end
                    midpoint = (absolute_start + absolute_end) / 2
                    if midpoint < offset or midpoint >= chunk_end:
                        continue
                    absolute_start = max(absolute_start, previous_end)
                    absolute_end = min(absolute_end, total_duration)
                    if absolute_end <= absolute_start:
                        continue
                    write_segment(
                        subtitle_file, absolute_start, absolute_end, segment.text
                    )
                    previous_end = absolute_end

                subtitle_file.flush()
                print(
                    f"Processed {chunk_end:.1f} / {total_duration:.1f} seconds",
                    flush=True,
                )
                offset += chunk_seconds

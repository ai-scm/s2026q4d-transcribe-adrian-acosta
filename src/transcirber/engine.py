
import subprocess
import tempfile
from pathlib import Path

from faster_whisper import WhisperModel

from transcriber.subtitles import (
    write_header,
    write_segment,
)


def get_duration(path: Path) -> float:
    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )

    return float(result.stdout.strip())


def extract_chunk(
    source: Path,
    destination: Path,
    offset: float,
    duration: float,
):
    subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-v", "error",
            "-ss", str(offset),
            "-i", str(source),
            "-t", str(duration),
            "-vn",
            "-ac", "1",
            "-ar", "16000",
            "-c:a", "pcm_s16le",
            "-y",
            str(destination),
        ],
        check=True,
    )


def transcribe_file(
    source: Path,
    output: Path,
    model_size="small",
    language="es",
    device="cpu",
    compute_type="int8",
    chunk_seconds=300,
):
    model = WhisperModel(
        model_size,
        device=device,
        compute_type=compute_type,
    )

    total_duration = get_duration(source)

    if total_duration <= 0:
        raise ValueError("Empty or invalid audio file")

    previous_end = 0.0

    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)

        with output.open("w", encoding="utf-8") as subtitle_file:
            write_header(subtitle_file)

            offset = 0.0

            while offset < total_duration:
                # One second of overlap helps preserve words
                # at the boundaries of adjacent chunks.
                chunk_start = max(0.0, offset - 1.0)

                chunk_duration = min(
                    chunk_seconds + (offset - chunk_start),
                    total_duration - chunk_start,
                )

                chunk_path = temp_path / "chunk.wav"

                extract_chunk(
                    source,
                    chunk_path,
                    chunk_start,
                    chunk_duration,
                )

                segments, info = model.transcribe(
                    str(chunk_path),
                    language=language,
                    beam_size=5,
                    vad_filter=True,
                    condition_on_previous_text=False,
                    temperature=0,
                )

                chunk_end = min(
                    offset + chunk_seconds,
                    total_duration,
                )

                for segment in segments:
                    absolute_start = chunk_start + segment.start
                    absolute_end = chunk_start + segment.end

                    # Keep each subtitle in its assigned
                    # non-overlapping time window.
                    midpoint = (absolute_start + absolute_end) / 2

                    if midpoint < offset or midpoint >= chunk_end:
                        continue

                    absolute_start = max(absolute_start, previous_end)
                    absolute_end = min(absolute_end, total_duration)

                    if absolute_end <= absolute_start:
                        continue

                    if not segment.text.strip():
                        continue

                    write_segment(
                        subtitle_file,
                        absolute_start,
                        absolute_end,
                        segment.text,
                    )

                    previous_end = absolute_end

                subtitle_file.flush()

                print(
                    f"Processed {chunk_end:.1f} / "
                    f"{total_duration:.1f} seconds"
                )

                offset += chunk_seconds

import argparse
import sys
import time
from pathlib import Path

from transcriber.engine import transcribe_file
from transcriber.hardware import select_device


def format_elapsed_time(elapsed_seconds: float) -> str:
    total_seconds = round(max(0.0, elapsed_seconds))
    hours, remainder = divmod(total_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Local Whisper transcription")
    parser.add_argument("input", type=Path)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--language", default="es")
    parser.add_argument("--model", default="small")
    parser.add_argument(
        "--device",
        choices=["auto", "cpu", "vulkan"],
        default="auto",
    )
    parser.add_argument("--chunk-seconds", type=int, default=300)
    args = parser.parse_args()

    source = args.input.resolve()
    if not source.is_file():
        parser.error("Input file does not exist")
    if source.suffix.lower() not in {".mp3", ".mp4"}:
        parser.error("Only MP3 and MP4 are supported")
    if args.chunk_seconds < 30:
        parser.error("Chunk duration must be at least 30 seconds")

    output = source.with_suffix(".sub")
    if output.exists() and not args.force:
        answer = input(f"{output} already exists. Overwrite? [y/N]: ")
        if answer.strip().lower() not in {"y", "yes", "s", "si", "sí"}:
            print("Operation cancelled.")
            return

    print(f"Input: {source}")
    print(f"Output: {output}")
    started_at = time.perf_counter()
    try:
        selected_device = select_device(args.device)
        print(f"Device: {selected_device}")
        transcribe_file(
            source=source,
            output=output,
            model_size=args.model,
            language=args.language,
            device=selected_device,
            chunk_seconds=args.chunk_seconds,
        )
        print(str(output))
        print("Transcription completed.")
    except Exception as error:
        print(f"Transcription failed: {error}", file=sys.stderr)
        if output.exists():
            output.unlink()
        sys.exit(1)
    finally:
        elapsed = time.perf_counter() - started_at
        print(f"Total processing time: {format_elapsed_time(elapsed)}")


if __name__ == "__main__":
    main()


import argparse
import sys
from pathlib import Path

from transcriber.engine import transcribe_file


def main():
    parser = argparse.ArgumentParser(
        description="Local Whisper transcription"
    )

    parser.add_argument("input", type=Path)

    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing subtitle file",
    )

    parser.add_argument(
        "--language",
        default="es",
    )

    parser.add_argument(
        "--model",
        default="small",
    )

    parser.add_argument(
        "--device",
        choices=["cpu", "cuda"],
        default="cpu",
    )

    parser.add_argument(
        "--compute-type",
        default=None,
    )

    parser.add_argument(
        "--chunk-seconds",
        type=int,
        default=300,
    )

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
        answer = input(
            f"{output} already exists. Overwrite? [y/N]: "
        )

        if answer.lower() not in {"y", "yes", "s", "si", "sí"}:
            print("Operation cancelled.")
            return

    compute_type = args.compute_type

    if compute_type is None:
        compute_type = (
            "float16" if args.device == "cuda" else "int8"
        )

    print(f"Input: {source}")
    print(f"Output: {output}")

    try:
        transcribe_file(
            source=source,
            output=output,
            model_size=args.model,
            language=args.language,
            device=args.device,
            compute_type=compute_type,
            chunk_seconds=args.chunk_seconds,
        )

        print("Transcription completed.")

    except Exception as error:
        print(f"Transcription failed: {error}", file=sys.stderr)

        if output.exists():
            output.unlink()

        sys.exit(1)


if __name__ == "__main__":
    main()

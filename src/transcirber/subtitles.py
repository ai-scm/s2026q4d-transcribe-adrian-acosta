
def format_timestamp(seconds: float) -> str:
    milliseconds = round(seconds * 1000)

    hours, remainder = divmod(milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    seconds, milliseconds = divmod(remainder, 1000)

    return (
        f"{hours:02d}:{minutes:02d}:"
        f"{seconds:02d}.{milliseconds:03d}"
    )


def write_header(file):
    file.write("[INFORMATION]\n")
    file.write("[TITLE]\n")
    file.write("Whisper Transcription\n")
    file.write("[SUBTITLE]\n")


def write_segment(file, start, end, text):
    text = text.strip()

    if not text:
        return

    if start < 0 or end <= start:
        raise ValueError("Invalid subtitle timestamps")

    file.write(
        f"{format_timestamp(start)},"
        f"{format_timestamp(end)}\n"
    )
    file.write(text + "\n\n")

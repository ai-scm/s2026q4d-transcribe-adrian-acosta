def format_timestamp(seconds: float) -> str:
    if seconds < 0:
        raise ValueError("Timestamp cannot be negative")
    milliseconds = round(seconds * 1000)
    hours, remainder = divmod(milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    whole_seconds, milliseconds = divmod(remainder, 1000)
    return f"{hours:02d}:{minutes:02d}:{whole_seconds:02d}.{milliseconds:03d}"


def write_header(file) -> None:
    file.write("[INFORMATION]\n[TITLE]\nWhisper Transcription\n[SUBTITLE]\n")


def write_segment(file, start: float, end: float, text: str) -> None:
    text = text.strip()
    if not text:
        return
    if start < 0 or end <= start:
        raise ValueError("Invalid subtitle timestamps")
    file.write(f"{format_timestamp(start)},{format_timestamp(end)}\n")
    file.write(text + "\n\n")

from transcriber.backends.base import TranscriptSegment
from transcriber.subtitles import format_timestamp


def test_chunk_segment_can_be_shifted():
    chunk_start = 300.0
    segment = TranscriptSegment(start=1.25, end=3.50, text="hola")
    assert format_timestamp(chunk_start + segment.start) == "00:05:01.250"

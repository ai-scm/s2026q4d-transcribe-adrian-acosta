from io import StringIO

import pytest

from transcriber.subtitles import format_timestamp, write_segment


def test_format_timestamp():
    assert format_timestamp(1.234) == "00:00:01.234"
    assert format_timestamp(3661.005) == "01:01:01.005"


def test_write_segment_rejects_invalid_range():
    output = StringIO()
    with pytest.raises(ValueError):
        write_segment(output, 2.0, 1.0, "invalid")

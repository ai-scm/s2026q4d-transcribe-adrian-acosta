import sys

from transcriber import cli


def test_main_prints_total_processing_time(tmp_path, monkeypatch, capsys):
    source = tmp_path / "sample.mp3"
    source.touch()
    monkeypatch.setattr(sys, "argv", ["transcribir", str(source)])
    monkeypatch.setattr(cli, "select_device", lambda _: "cpu")
    monkeypatch.setattr(cli, "transcribe_file", lambda **_: None)

    elapsed_values = iter([10.0, 72.6])
    monkeypatch.setattr(cli.time, "perf_counter", lambda: next(elapsed_values))

    cli.main()

    assert "Total processing time: 00:01:03" in capsys.readouterr().out

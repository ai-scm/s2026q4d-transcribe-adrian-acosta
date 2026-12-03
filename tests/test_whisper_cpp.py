import subprocess

import pytest

from transcriber.backends.whisper_cpp import WhisperCppBackend


def test_transcribe_uses_supported_no_prints_flag_and_reports_output(
    tmp_path, monkeypatch
):
    model_path = tmp_path / "ggml-small.bin"
    model_path.touch()
    executable = tmp_path / "whisper-cli"
    executable.touch()
    chunk = tmp_path / "chunk.wav"
    chunk.touch()

    backend = WhisperCppBackend(
        model_size="small",
        models_dir=tmp_path,
        executable=str(executable),
    )
    command = []

    def run_cli(args, **kwargs):
        command.extend(args)
        return subprocess.CompletedProcess(
            args, 0, stdout="error: unknown argument", stderr=""
        )

    monkeypatch.setattr("transcriber.backends.whisper_cpp.subprocess.run", run_cli)

    with pytest.raises(RuntimeError, match="unknown argument"):
        backend.transcribe(chunk, "es")

    assert "--no-prints" in command
    assert "-no-prints" not in command
    assert command[command.index("-t") + 1] == "8"

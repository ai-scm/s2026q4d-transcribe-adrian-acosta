from transcriber import hardware
from transcriber.hardware import select_device


def test_explicit_device_is_preserved():
    assert select_device("cpu") == "cpu"
    assert select_device("vulkan") == "vulkan"


def test_auto_uses_vulkan_when_enabled_and_render_node_is_accessible(
    tmp_path, monkeypatch
):
    render_node = tmp_path / "renderD128"
    render_node.touch()
    monkeypatch.setattr(hardware, "VULKAN_RENDER_NODE", render_node)
    monkeypatch.setattr(hardware.os, "access", lambda *_: True)
    monkeypatch.setenv("WHISPER_VULKAN_ENABLED", "ON")

    assert select_device("auto") == "vulkan"


def test_auto_falls_back_to_cpu_without_vulkan_device(tmp_path, monkeypatch):
    monkeypatch.setattr(
        hardware, "VULKAN_RENDER_NODE", tmp_path / "missing-render-node"
    )
    monkeypatch.setenv("WHISPER_VULKAN_ENABLED", "ON")

    assert select_device("auto") == "cpu"

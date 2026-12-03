from transcriber.hardware import select_device


def test_explicit_device_is_preserved():
    assert select_device("cpu") == "cpu"
    assert select_device("cuda") == "cuda"

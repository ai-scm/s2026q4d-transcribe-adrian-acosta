import shutil


def detect_devices() -> dict[str, bool]:
    """Report only host/container-visible acceleration devices."""
    return {
        "cuda": shutil.which("nvidia-smi") is not None,
        "hip": shutil.which("rocm-smi") is not None,
        "intel": shutil.which("sycl-ls") is not None,
    }


def select_device(requested: str = "auto") -> str:
    if requested != "auto":
        return requested
    devices = detect_devices()
    if devices["cuda"]:
        return "cuda"
    if devices["hip"]:
        return "hip"
    if devices["intel"]:
        return "sycl"
    return "cpu"

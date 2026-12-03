import os
from pathlib import Path


VULKAN_RENDER_NODE = Path("/dev/dri/renderD128")


def detect_devices() -> dict[str, bool]:
    """Report GPU backends that are built and available to this container."""
    return {
        "vulkan": (
            os.environ.get("WHISPER_VULKAN_ENABLED") == "ON"
            and VULKAN_RENDER_NODE.exists()
            and os.access(VULKAN_RENDER_NODE, os.R_OK | os.W_OK)
        ),
    }


def select_device(requested: str = "auto") -> str:
    if requested != "auto":
        return requested
    return "vulkan" if detect_devices()["vulkan"] else "cpu"

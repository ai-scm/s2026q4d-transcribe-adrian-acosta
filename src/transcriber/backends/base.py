from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class TranscriptSegment:
    start: float
    end: float
    text: str


class TranscriptionBackend(ABC):
    @abstractmethod
    def transcribe(self, chunk: Path, language: str) -> list[TranscriptSegment]:
        """Transcribe one decoded WAV chunk and return timestamps in seconds."""

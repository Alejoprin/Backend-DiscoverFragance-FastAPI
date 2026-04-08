from abc import ABC, abstractmethod


class VisionClient(ABC):
    @abstractmethod
    async def analyze(self, image_bytes: bytes, mime_type: str, prompt: str) -> str:
        pass

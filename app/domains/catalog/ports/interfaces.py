from abc import ABC, abstractmethod
from typing import List

from app.domains.catalog.api.schemas import Perfume


class PerfumeRepository(ABC):
    @abstractmethod
    def find_all(self) -> List[Perfume]:
        pass


class LlmClient(ABC):
    @abstractmethod
    async def generate(self, prompt: str) -> str:
        pass

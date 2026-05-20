from abc import ABC, abstractmethod

class BaseAIProvider(ABC):
    @abstractmethod
    async def generate(self, prompt: str, system_instruction: str = None) -> str:
        pass

    @abstractmethod
    def get_name(self) -> str:
        pass

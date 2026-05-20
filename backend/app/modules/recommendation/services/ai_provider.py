from abc import ABC, abstractmethod


class AIProvider(ABC):

    @abstractmethod
    async def generate_insight(
        self,
        payload: dict
    ):
        pass
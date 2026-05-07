from abc import ABC, abstractmethod


class BaseLLMProvider(ABC):
    @abstractmethod
    def call(self, system: str, user: str) -> str:
        pass

    @abstractmethod
    def name(self) -> str:
        pass

from typing import Protocol

class ILLMAdapter(Protocol):
    def generate(self, prompt: str, **params) -> str: ...

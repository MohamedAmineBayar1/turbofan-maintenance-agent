"""Provider-neutral turns. Keep native model parts for Gemini thought signatures."""

import os
from dataclasses import dataclass, field
from typing import Protocol

from pydantic import BaseModel


class Usage(BaseModel):
    input_tokens: int | None = None
    output_tokens: int | None = None
    total_tokens: int | None = None


@dataclass
class Call:
    name: str
    args: dict


@dataclass
class Reply:
    text: str = ""
    calls: list[Call] = field(default_factory=list)
    usage: Usage = field(default_factory=Usage)
    native: object = None


@dataclass
class Observation:
    name: str
    data: str


type Message = str | Reply | Observation


class LLM(Protocol):
    async def generate(
        self, system: str, messages: list[Message], tools: list[dict]
    ) -> Reply: ...


class FakeLLM:
    def __init__(self, *replies: Reply):
        self.script = iter(replies)
        self.requests = []

    async def generate(self, system, messages, tools):
        self.requests.append((system, messages.copy(), tools))
        return next(self.script)


class ProviderError(Exception):
    """Safe for display. Never forward raw SDK errors or request headers."""


def configured() -> LLM:
    provider = os.getenv("TMA_PROVIDER", "gemini")
    if provider == "ollama":
        from .ollama import Ollama

        return Ollama()
    if provider == "gemini":
        from .gemini import Gemini

        return Gemini()
    raise ProviderError("Unknown TMA_PROVIDER")

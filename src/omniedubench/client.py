from __future__ import annotations

import asyncio
import random
from dataclasses import dataclass

from openai import AsyncOpenAI


@dataclass(frozen=True)
class ClientConfig:
    model: str
    api_key: str
    base_url: str | None = None
    temperature: float = 0.0
    max_tokens: int = 1024
    timeout: float = 120.0
    max_retries: int = 3


class ChatClient:
    def __init__(self, config: ClientConfig) -> None:
        self.config = config
        kwargs: dict[str, object] = {"api_key": config.api_key, "timeout": config.timeout}
        if config.base_url:
            kwargs["base_url"] = config.base_url
        self.client = AsyncOpenAI(**kwargs)

    async def complete(self, system: str, user: str) -> str:
        for attempt in range(self.config.max_retries + 1):
            try:
                response = await self.client.chat.completions.create(
                    model=self.config.model,
                    messages=[
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                    temperature=self.config.temperature,
                    max_tokens=self.config.max_tokens,
                )
                content = response.choices[0].message.content or ""
                return _strip_thinking(content).strip()
            except Exception:
                if attempt >= self.config.max_retries:
                    raise
                delay = min(10.0, 2**attempt) * random.uniform(0.8, 1.2)
                await asyncio.sleep(delay)
        raise RuntimeError("unreachable")


def _strip_thinking(text: str) -> str:
    marker = "</think>"
    return text.split(marker, maxsplit=1)[-1] if marker in text else text

"""NVIDIA NIM client (OpenAI-compatible API) with streaming."""
from __future__ import annotations

from typing import Iterator

from openai import OpenAI

from . import config
from .files import build_context
from .settings import Settings


class MissingApiKey(RuntimeError):
    pass


def stream_reply(history: list[dict], settings: Settings, documents: list[dict] | None = None) -> Iterator[str]:
    """Yield text chunks for the assistant reply to `history`."""
    if not config.NVIDIA_API_KEY:
        raise MissingApiKey("NVIDIA_API_KEY is not set. Copy .env.example to .env and add your key.")

    client = OpenAI(base_url=config.NVIDIA_BASE_URL, api_key=config.NVIDIA_API_KEY)
    system = settings.system_prompt
    if documents:
        system += (
            "\n\nThe user uploaded the documents below. Use them to answer, and say so "
            "when the answer is not in them.\n\n" + build_context(documents)
        )
    messages = [
        {"role": "system", "content": system},
        *({"role": m["role"], "content": m["content"]} for m in history),
    ]
    stream = client.chat.completions.create(
        model=settings.model,
        messages=messages,
        temperature=settings.temperature,
        max_tokens=settings.max_tokens,
        stream=True,
    )
    for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content

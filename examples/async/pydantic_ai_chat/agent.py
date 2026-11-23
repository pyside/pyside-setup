# Copyright (C) 2026 The Qt Company Ltd.
# SPDX-License-Identifier: LicenseRef-Qt-Commercial OR BSD-3-Clause
from __future__ import annotations

import asyncio
import os
from collections.abc import AsyncIterator

from pydantic_ai import Agent
from pydantic_ai.messages import ModelMessage, ModelRequest, UserPromptPart
from pydantic_ai.models.function import AgentInfo, FunctionModel
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider

# The backend of the chat

WORD_DELAY = 0.05  # Seconds between two streamed words
OLLAMA_BASE_URL = "http://localhost:11434/v1"
OLLAMA_MODEL_ENV = "PYDANTIC_AI_CHAT_OLLAMA_MODEL"
OLLAMA_BASE_URL_ENV = "PYDANTIC_AI_CHAT_OLLAMA_BASE_URL"


def _last_prompt(messages: list[ModelMessage]) -> str:
    for message in reversed(messages):
        if isinstance(message, ModelRequest):
            for part in message.parts:
                if isinstance(part, UserPromptPart) and isinstance(part.content, str):
                    return part.content
    return ""


async def _demo_stream(messages: list[ModelMessage], info: AgentInfo) -> AsyncIterator[str]:
    """Stand in for a language model: stream a canned reply word by word."""
    turn = sum(isinstance(message, ModelRequest) for message in messages)
    reply = (f'This is turn {turn} of the conversation. You wrote: "{_last_prompt(messages)}". '
             "The reply comes from the FunctionModel of Pydantic AI, so the example needs "
             "no network and no API key. Each word is streamed on its own, the same way "
             "a real model streams its answer.")
    for word in reply.split():
        await asyncio.sleep(WORD_DELAY)
        yield word + " "


def create_agent() -> Agent:
    if model_name := os.environ.get(OLLAMA_MODEL_ENV):
        provider = OpenAIProvider(
            base_url=os.environ.get(OLLAMA_BASE_URL_ENV, OLLAMA_BASE_URL))
        return Agent(OpenAIChatModel(model_name, provider=provider))
    return Agent(FunctionModel(stream_function=_demo_stream))

import re
from typing import Any

import httpx

from app.core.config import get_settings
from app.core.logging import logger


def _strip_think_tags(text: str) -> str:
    """Remove <think>...</think> reasoning blocks emitted by thinking models."""
    return re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()


class LLMProvider:
    """Provider-agnostic LLM interface supporting Groq, NVIDIA NIM, OpenAI-compatible APIs, Ollama, and deterministic fallback."""

    def __init__(self) -> None:
        self.settings = get_settings()

    async def generate(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        fallback_answer: str,
        provider_override: str | None = None,
    ) -> tuple[str, str]:
        provider = provider_override or self.settings.AI_PROVIDER

        if provider == "groq" and self.settings.GROQ_API_KEY:
            try:
                text = await self._call_groq(system_prompt, user_prompt)
                return text, f"groq:{self.settings.GROQ_MODEL}"
            except Exception as exc:  # noqa: BLE001
                logger.warning("Groq call failed, falling back to DB-grounded response: %s", exc)

        if provider == "nvidia" and self.settings.NVIDIA_API_KEY:
            try:
                text = await self._call_nvidia(system_prompt, user_prompt)
                return text, f"nvidia:{self.settings.NVIDIA_MODEL}"
            except Exception as exc:  # noqa: BLE001
                logger.warning("NVIDIA NIM call failed, falling back to DB-grounded response: %s", exc)

        if provider == "hosted_openai" and self.settings.OPENAI_API_KEY:
            try:
                text = await self._call_openai_compatible(system_prompt, user_prompt)
                return text, f"hosted_openai:{self.settings.OPENAI_MODEL}"
            except Exception as exc:  # noqa: BLE001
                logger.warning("Hosted OpenAI call failed, falling back to DB-grounded response: %s", exc)

        if provider == "ollama":
            try:
                text = await self._call_ollama(system_prompt, user_prompt)
                return text, f"ollama:{self.settings.OLLAMA_MODEL}"
            except Exception as exc:  # noqa: BLE001
                logger.warning("Ollama call failed, falling back to DB-grounded response: %s", exc)

        return fallback_answer, "database_grounded_fallback"

    async def _call_groq(self, system_prompt: str, user_prompt: str) -> str:
        url = f"{self.settings.GROQ_BASE_URL.rstrip('/')}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.settings.GROQ_API_KEY}",
            "Content-Type": "application/json",
        }
        payload: dict[str, Any] = {
            "model": self.settings.GROQ_MODEL,
            "temperature": 0.2,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            raw = data["choices"][0]["message"]["content"]
            return _strip_think_tags(raw)

    async def _call_nvidia(self, system_prompt: str, user_prompt: str) -> str:
        url = f"{self.settings.NVIDIA_BASE_URL.rstrip('/')}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.settings.NVIDIA_API_KEY}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        }
        payload: dict[str, Any] = {
            "model": self.settings.NVIDIA_MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "max_tokens": self.settings.NVIDIA_MAX_TOKENS,
            "seed": self.settings.NVIDIA_SEED,
            "stream": False,
            "reasoning_effort": self.settings.NVIDIA_REASONING_EFFORT,
        }
        async with httpx.AsyncClient(timeout=45.0) as client:
            resp = await client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"].strip()

    async def _call_openai_compatible(self, system_prompt: str, user_prompt: str) -> str:
        url = f"{self.settings.OPENAI_BASE_URL.rstrip('/')}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.settings.OPENAI_API_KEY}",
            "Content-Type": "application/json",
        }
        payload: dict[str, Any] = {
            "model": self.settings.OPENAI_MODEL,
            "temperature": 0.1,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"].strip()

    async def _call_ollama(self, system_prompt: str, user_prompt: str) -> str:
        url = f"{self.settings.OLLAMA_BASE_URL.rstrip('/')}/api/chat"
        payload = {
            "model": self.settings.OLLAMA_MODEL,
            "stream": False,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        async with httpx.AsyncClient(timeout=45.0) as client:
            resp = await client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
            return data["message"]["content"].strip()

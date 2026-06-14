"""
AI Provider Abstraction Layer
─────────────────────────────
Primary  : Ollama (local Llama model, no API key needed)
Fallback : Any OpenAI-compatible cloud API

To switch providers, change PROVIDER in config/settings.py.
"""

from __future__ import annotations

import json
import time
import logging
from abc import ABC, abstractmethod
from typing import Optional

import requests

logger = logging.getLogger(__name__)


# ──────────────────────────────────────────────────────────────
# Base interface
# ──────────────────────────────────────────────────────────────

class BaseProvider(ABC):
    """All providers implement this single method."""

    @abstractmethod
    def complete(self, system_prompt: str, user_prompt: str) -> str:
        """Send a completion request and return the assistant's text."""
        ...


# ──────────────────────────────────────────────────────────────
# 1. Ollama  (PRIMARY — local, free, no key required)
# ──────────────────────────────────────────────────────────────

class OllamaProvider(BaseProvider):
    """
    Talks to a locally running Ollama instance.
    Start Ollama with:  ollama serve
    Pull a model with:  ollama pull llama3.1:8b
    """

    def __init__(
        self,
        model: str = "llama3.1:8b",
        base_url: str = "http://localhost:11434",
        timeout: int = 300,
        max_retries: int = 3,
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries

    def complete(self, system_prompt: str, user_prompt: str) -> str:
        url = f"{self.base_url}/api/chat"
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_prompt},
            ],
            "stream": False,
            "options": {
                "temperature": 0.3,   # low temp for consistent summaries
                "num_ctx": 32768,     # large context for 22k-word files
            },
        }

        for attempt in range(1, self.max_retries + 1):
            try:
                response = requests.post(url, json=payload, timeout=self.timeout)
                response.raise_for_status()
                data = response.json()
                return data["message"]["content"].strip()
            except requests.exceptions.ConnectionError:
                raise RuntimeError(
                    "Cannot connect to Ollama. Make sure it's running: `ollama serve`"
                )
            except requests.exceptions.Timeout:
                if attempt == self.max_retries:
                    raise RuntimeError(
                        f"Ollama timed out after {self.timeout}s on attempt {attempt}."
                    )
                wait = 10 * attempt
                logger.warning(f"Timeout on attempt {attempt}, retrying in {wait}s…")
                time.sleep(wait)
            except Exception as e:
                if attempt == self.max_retries:
                    raise
                logger.warning(f"Error on attempt {attempt}: {e}. Retrying…")
                time.sleep(5)

        return ""  # unreachable but satisfies type checker


# ──────────────────────────────────────────────────────────────
# 2. Generic OpenAI-compatible API  (cloud fallback)
#    Works with: OpenAI, Groq, Together AI, Anyscale, etc.
# ──────────────────────────────────────────────────────────────

class OpenAICompatibleProvider(BaseProvider):
    """
    Connects to any OpenAI-compatible /v1/chat/completions endpoint.

    Examples
    --------
    # OpenAI
    OpenAICompatibleProvider(
        api_key="sk-...",
        base_url="https://api.openai.com/v1",
        model="gpt-4o",
    )

    # Groq  (very fast inference)
    OpenAICompatibleProvider(
        api_key="gsk_...",
        base_url="https://api.groq.com/openai/v1",
        model="llama-3.1-70b-versatile",
    )

    # Together AI
    OpenAICompatibleProvider(
        api_key="...",
        base_url="https://api.together.xyz/v1",
        model="meta-llama/Llama-3-70b-chat-hf",
    )
    """

    def __init__(
        self,
        api_key: str,
        base_url: str,
        model: str,
        timeout: int = 120,
        max_retries: int = 3,
    ):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout
        self.max_retries = max_retries

    def complete(self, system_prompt: str, user_prompt: str) -> str:
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_prompt},
            ],
            "temperature": 0.3,
            "max_tokens": 4096,
        }

        for attempt in range(1, self.max_retries + 1):
            try:
                response = requests.post(
                    url, headers=headers, json=payload, timeout=self.timeout
                )
                response.raise_for_status()
                return response.json()["choices"][0]["message"]["content"].strip()
            except requests.exceptions.HTTPError as e:
                if response.status_code == 429:          # rate limit
                    wait = 30 * attempt
                    logger.warning(f"Rate limited. Waiting {wait}s…")
                    time.sleep(wait)
                elif attempt == self.max_retries:
                    raise
                else:
                    time.sleep(5 * attempt)
            except Exception as e:
                if attempt == self.max_retries:
                    raise
                logger.warning(f"Error on attempt {attempt}: {e}. Retrying…")
                time.sleep(5)

        return ""


# ──────────────────────────────────────────────────────────────
# 3. Google Gemini  (commented out — uncomment to enable)
# ──────────────────────────────────────────────────────────────

# class GeminiProvider(BaseProvider):
#     """
#     Uses Google's Gemini API via the generativeai SDK.
#     Install:  pip install google-generativeai
#     """
#     def __init__(self, api_key: str, model: str = "gemini-1.5-pro"):
#         import google.generativeai as genai
#         genai.configure(api_key=api_key)
#         self._model = genai.GenerativeModel(
#             model_name=model,
#             generation_config={"temperature": 0.3, "max_output_tokens": 4096},
#         )
#
#     def complete(self, system_prompt: str, user_prompt: str) -> str:
#         full_prompt = f"{system_prompt}\n\n{user_prompt}"
#         response = self._model.generate_content(full_prompt)
#         return response.text.strip()


# ──────────────────────────────────────────────────────────────
# Provider factory — used by settings.py
# ──────────────────────────────────────────────────────────────

def get_provider(config: dict) -> BaseProvider:
    """
    Instantiate the correct provider from a config dictionary.
    config["provider"] must be one of: "ollama", "openai", "groq",
    "together", or "gemini".
    """
    provider_name = config.get("provider", "ollama").lower()

    if provider_name == "ollama":
        return OllamaProvider(
            model=config.get("model", "llama3.1:8b"),
            base_url=config.get("base_url", "http://localhost:11434"),
        )

    if provider_name in ("openai", "groq", "together", "anyscale"):
        return OpenAICompatibleProvider(
            api_key=config["api_key"],
            base_url=config["base_url"],
            model=config["model"],
        )

    # if provider_name == "gemini":
    #     return GeminiProvider(api_key=config["api_key"], model=config.get("model", "gemini-1.5-pro"))

    raise ValueError(f"Unknown provider: {provider_name!r}")

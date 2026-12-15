from __future__ import annotations

import importlib.util
import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Mapping, Sequence

from .config import Config, resolve_model_path, validate_gguf_shards


class LLMError(RuntimeError):
    """Raised when a model backend cannot be loaded or called."""


@dataclass
class Generation:
    text: str
    usage: dict[str, Any]
    elapsed_seconds: float
    backend: str


class ChatClient:
    """One small chat client with a direct GGUF backend and an HTTP backend."""

    def __init__(self, cfg: Config, backend: str | None = None):
        self.cfg = cfg
        self.backend = self._resolve_backend(cfg, backend)
        if self.backend not in {"llama_cpp", "openai"}:
            raise LLMError(f"Unsupported backend: {self.backend}")
        self._llm: Any = None

    @staticmethod
    def _resolve_backend(cfg: Config, requested: str | None) -> str:
        if requested and requested != "auto":
            return requested
        if requested is None and cfg.backend != "auto":
            return cfg.backend
        return "llama_cpp" if importlib.util.find_spec("llama_cpp") else "openai"

    def generate(
        self,
        messages: Sequence[Mapping[str, str]],
        *,
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> Generation:
        max_tokens = self.cfg.max_tokens if max_tokens is None else max_tokens
        temperature = self.cfg.temperature if temperature is None else temperature
        if self.backend == "llama_cpp":
            return self._generate_llama(messages, max_tokens, temperature)
        return self._generate_openai(messages, max_tokens, temperature)

    def _get_llama(self) -> Any:
        if self._llm is not None:
            return self._llm
        try:
            from llama_cpp import Llama
        except ImportError as exc:
            raise LLMError(
                "llama_cpp is not installed. Install a CUDA-enabled llama-cpp-python "
                "or start llama-server and use --backend openai."
            ) from exc

        model_path = resolve_model_path(self.cfg.model_path)
        validate_gguf_shards(model_path)
        kwargs: dict[str, Any] = {
            "model_path": str(model_path),
            "n_gpu_layers": self.cfg.n_gpu_layers,
            "n_ctx": self.cfg.n_ctx,
            "verbose": False,
        }
        if self.cfg.n_threads is not None:
            kwargs["n_threads"] = self.cfg.n_threads
        try:
            self._llm = Llama(**kwargs)
        except Exception as exc:
            raise LLMError(f"Failed to load GGUF model {model_path}: {exc}") from exc
        return self._llm

    def _generate_llama(
        self,
        messages: Sequence[Mapping[str, str]],
        max_tokens: int,
        temperature: float,
    ) -> Generation:
        llm = self._get_llama()
        start = time.perf_counter()
        try:
            response = llm.create_chat_completion(
                messages=list(messages),
                max_tokens=max_tokens,
                temperature=temperature,
            )
        except Exception as exc:
            raise LLMError(f"llama_cpp generation failed: {exc}") from exc
        elapsed = time.perf_counter() - start

        choices = response.get("choices") or []
        if not choices:
            raise LLMError("llama_cpp returned no choices")
        message = choices[0].get("message") or {}
        return Generation(
            text=message.get("content") or "",
            usage=dict(response.get("usage") or {}),
            elapsed_seconds=elapsed,
            backend=self.backend,
        )

    def _generate_openai(
        self,
        messages: Sequence[Mapping[str, str]],
        max_tokens: int,
        temperature: float,
    ) -> Generation:
        url = self.cfg.api_base.rstrip("/") + "/chat/completions"
        payload = {
            "model": self.cfg.api_model,
            "messages": list(messages),
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False,
        }
        headers = {"Content-Type": "application/json"}
        api_key = os.environ.get(self.cfg.api_key_env)
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        request = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )

        start = time.perf_counter()
        try:
            with urllib.request.urlopen(request, timeout=self.cfg.request_timeout) as response:
                body = response.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")[:1000]
            raise LLMError(f"HTTP {exc.code} from {url}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise LLMError(
                f"Could not reach {url}: {exc.reason}. "
                "Start llama-server/vLLM or use --backend llama_cpp."
            ) from exc
        except TimeoutError as exc:
            raise LLMError(f"Timed out waiting for {url}") from exc
        elapsed = time.perf_counter() - start

        try:
            data = json.loads(body)
            choices = data["choices"]
            text = choices[0]["message"]["content"]
        except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
            raise LLMError(f"Unexpected response from {url}: {body[:1000]}") from exc
        return Generation(
            text=text or "",
            usage=dict(data.get("usage") or {}),
            elapsed_seconds=elapsed,
            backend=self.backend,
        )

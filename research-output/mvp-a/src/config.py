from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, fields
from pathlib import Path
from typing import Any, Optional


MVP_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = MVP_DIR.parents[1]
DEFAULT_CONFIG_PATH = MVP_DIR / "configs" / "smoke.json"

_ENV_PREFIX = "MVP_A_"
_SPLIT_RE = re.compile(r"^(.*)-(\d{5})-of-(\d{5})\.gguf$")


@dataclass
class Config:
    backend: str = "auto"
    model_path: str = "models/qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf"
    n_gpu_layers: int = -1
    n_ctx: int = 4096
    n_threads: Optional[int] = None
    temperature: float = 0.0
    max_tokens: int = 128
    api_base: str = "http://127.0.0.1:8000/v1"
    api_model: str = "qwen2.5-7b-instruct"
    api_key_env: str = "OPENAI_API_KEY"
    request_timeout: float = 120.0

    @classmethod
    def from_file(cls, path: str | Path | None = None) -> "Config":
        cfg_path = Path(path).expanduser() if path else DEFAULT_CONFIG_PATH
        data: dict[str, Any] = json.loads(cfg_path.read_text(encoding="utf-8"))
        known = {field.name for field in fields(cls)}
        unknown = sorted(set(data) - known)
        if unknown:
            raise ValueError(f"Unknown config key(s) in {cfg_path}: {', '.join(unknown)}")
        cfg = cls(**data)
        cfg.apply_env()
        return cfg

    def apply_env(self) -> None:
        for field in fields(self):
            raw = os.environ.get(_ENV_PREFIX + field.name.upper())
            if raw is not None:
                setattr(self, field.name, _coerce_env_value(field.name, raw))


def _coerce_env_value(name: str, value: str) -> Any:
    if name in {"n_gpu_layers", "n_ctx", "max_tokens"}:
        return int(value)
    if name == "n_threads":
        return None if value.strip() == "" else int(value)
    if name in {"temperature", "request_timeout"}:
        return float(value)
    return value


def resolve_model_path(raw: str | Path) -> Path:
    """Resolve a GGUF file or directory and normalize it to the first shard."""
    path = Path(os.path.expandvars(str(raw))).expanduser()
    if not path.is_absolute():
        repo_candidate = REPO_ROOT / path
        path = repo_candidate if repo_candidate.exists() else Path.cwd() / path

    match = _SPLIT_RE.match(path.name)
    if match and match.group(2) != "00001":
        path = path.with_name(f"{match.group(1)}-00001-of-{match.group(3)}.gguf")

    if path.is_dir():
        first_shards = sorted(path.glob("*-00001-of-*.gguf"))
        if len(first_shards) == 1:
            path = first_shards[0]
        elif len(first_shards) > 1:
            names = ", ".join(item.name for item in first_shards)
            raise ValueError(f"Multiple split GGUF models in {path}: {names}")
        else:
            ggufs = sorted(path.glob("*.gguf"))
            if len(ggufs) == 1:
                path = ggufs[0]
            elif not ggufs:
                raise FileNotFoundError(f"No .gguf model found in {path}")
            else:
                names = ", ".join(item.name for item in ggufs)
                raise ValueError(f"Multiple .gguf files in {path}: {names}")

    if not path.exists():
        raise FileNotFoundError(f"GGUF model not found: {path}")
    return path


def split_gguf_shards(first_shard: Path) -> list[Path]:
    match = _SPLIT_RE.match(first_shard.name)
    if not match:
        return [first_shard]
    base = match.group(1)
    total = int(match.group(3))
    return [
        first_shard.with_name(f"{base}-{index:05d}-of-{total:05d}.gguf")
        for index in range(1, total + 1)
    ]


def validate_gguf_shards(first_shard: Path) -> list[Path]:
    shards = split_gguf_shards(first_shard)
    missing = [item for item in shards if not item.exists()]
    if missing:
        names = ", ".join(item.name for item in missing)
        raise FileNotFoundError(f"Missing GGUF shard(s): {names}")
    return shards

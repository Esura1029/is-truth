#!/usr/bin/env python3
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


MVP_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MVP_DIR))

from src.config import Config, resolve_model_path, validate_gguf_shards
from src.data import load_claims
from src.llm_client import ChatClient


def _check(
    checks: list[dict[str, Any]],
    name: str,
    status: str,
    detail: str,
    *,
    critical: bool = False,
) -> None:
    checks.append(
        {
            "name": name,
            "status": status,
            "detail": detail,
            "critical": critical,
        }
    )


def _package_version(name: str) -> str:
    try:
        from importlib import metadata

        return metadata.version(name)
    except Exception:
        return "not installed"


def _check_api(api_base: str, api_key_env: str) -> tuple[bool, str]:
    url = api_base.rstrip("/") + "/models"
    headers: dict[str, str] = {}
    api_key = os.environ.get(api_key_env)
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=3) as response:
            if 200 <= response.status < 300:
                return True, f"HTTP {response.status} from {url}"
            return False, f"HTTP {response.status} from {url}"
    except urllib.error.HTTPError as exc:
        return False, f"HTTP {exc.code} from {url}"
    except Exception as exc:
        return False, f"{type(exc).__name__}: {exc}"


def _check_gpu(checks: list[dict[str, Any]]) -> None:
    nvidia_smi = shutil.which("nvidia-smi")
    if not nvidia_smi:
        _check(checks, "gpu", "warn", "nvidia-smi not found")
        return
    try:
        completed = subprocess.run(
            [
                nvidia_smi,
                "--query-gpu=name,memory.total,memory.used",
                "--format=csv,noheader",
            ],
            check=True,
            capture_output=True,
            text=True,
            timeout=5,
        )
    except Exception as exc:
        _check(checks, "gpu", "warn", f"nvidia-smi failed: {exc}")
        return
    lines = [line.strip() for line in completed.stdout.splitlines() if line.strip()]
    _check(checks, "gpu", "ok" if lines else "warn", "; ".join(lines) or "no GPU rows")


def build_report(
    cfg: Config,
    *,
    backend: str | None,
    data_path: Path,
) -> tuple[list[dict[str, Any]], bool]:
    checks: list[dict[str, Any]] = []
    _check(
        checks,
        "python",
        "ok" if sys.version_info >= (3, 10) else "fail",
        f"{sys.version.split()[0]} ({platform.system()} {platform.release()})",
        critical=True,
    )
    _check(
        checks,
        "cpu",
        "ok",
        f"{os.cpu_count() or 'unknown'} logical CPUs",
    )

    disk = shutil.disk_usage(MVP_DIR)
    _check(
        checks,
        "disk",
        "ok",
        f"{disk.free / 1024**3:.1f} GiB free at {MVP_DIR}",
    )

    packages = ["llama_cpp", "torch", "transformers", "datasets", "huggingface_hub", "openai"]
    details = [f"{name}={_package_version(name)}" for name in packages]
    _check(checks, "python_packages", "info", "; ".join(details))

    _check_gpu(checks)

    try:
        client = ChatClient(cfg, backend=backend)
        selected = client.backend
    except Exception as exc:
        selected = "unknown"
        _check(checks, "backend", "fail", f"could not select backend: {exc}", critical=True)
    else:
        if selected == "llama_cpp":
            if importlib.util.find_spec("llama_cpp") is None:
                _check(
                    checks,
                    "backend",
                    "warn",
                    "llama_cpp selected but llama-cpp-python is not installed",
                    critical=True,
                )
            else:
                _check(checks, "backend", "ok", "llama_cpp (direct GGUF) selected", critical=True)
        else:
            api_ok, detail = _check_api(cfg.api_base, cfg.api_key_env)
            _check(
                checks,
                "backend",
                "ok" if api_ok else "warn",
                f"openai-compatible server: {detail}",
                critical=True,
            )

    try:
        model_path = resolve_model_path(cfg.model_path)
        shards = validate_gguf_shards(model_path)
        total_gib = sum(path.stat().st_size for path in shards) / 1024**3
        _check(
            checks,
            "model",
            "ok",
            f"{model_path} ({len(shards)} shard(s), {total_gib:.2f} GiB)",
            critical=True,
        )
    except Exception as exc:
        _check(checks, "model", "warn", str(exc), critical=True)

    try:
        claims = load_claims(data_path)
        n_true = sum(1 for claim in claims if claim["label"] == 1)
        n_false = len(claims) - n_true
        _check(
            checks,
            "data",
            "ok" if n_true and n_false else "warn",
            f"{data_path} ({len(claims)} claims: {n_true} true, {n_false} false)",
            critical=True,
        )
    except Exception as exc:
        _check(checks, "data", "fail", str(exc), critical=True)

    ready = all(item["status"] == "ok" for item in checks if item["critical"])
    return checks, ready


def main() -> int:
    parser = argparse.ArgumentParser(description="Check the local MVP A test environment.")
    parser.add_argument("--config", default=None, help="path to config JSON")
    parser.add_argument("--backend", choices=["auto", "llama_cpp", "openai"], default=None)
    parser.add_argument("--model", default=None, help="override model_path or first shard")
    parser.add_argument("--api-base", default=None, help="override OpenAI-compatible base URL")
    parser.add_argument("--api-model", default=None, help="override API model name")
    parser.add_argument(
        "--data",
        default=None,
        help="claim JSONL used for the data check (default: data/smoke_claims.jsonl)",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="return exit code 1 when a required check is not ok",
    )
    parser.add_argument("--json", action="store_true", help="print a JSON report")
    args = parser.parse_args()

    cfg = Config.from_file(args.config)
    if args.model:
        cfg.model_path = args.model
    if args.api_base:
        cfg.api_base = args.api_base
    if args.api_model:
        cfg.api_model = args.api_model

    data_path = Path(args.data).expanduser() if args.data else MVP_DIR / "data" / "smoke_claims.jsonl"
    if not data_path.is_absolute():
        candidate = Path.cwd() / data_path
        data_path = candidate if candidate.exists() else MVP_DIR / data_path

    checks, ready = build_report(cfg, backend=args.backend, data_path=data_path)

    if args.json:
        print(
            json.dumps(
                {
                    "ready": ready,
                    "checks": checks,
                    "config": cfg.__dict__,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        for item in checks:
            required = " (required)" if item["critical"] else ""
            print(f"[{item['status'].upper()}]{required} {item['name']}: {item['detail']}")
        print(f"ready={ready}")

    return 0 if ready or not args.strict else 1


if __name__ == "__main__":
    raise SystemExit(main())

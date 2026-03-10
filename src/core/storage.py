"""Simple JSON-file output storage.

Stores each task execution result as a JSON file under ``data/outputs/``.
Provides append + list + get operations.  Good enough for MVP; swap for
SQLite or Postgres later without changing the interface.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any


_OUTPUT_DIR = Path("data/outputs")


def _ensure_dir() -> None:
    _OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def save_output(
    request_id: str,
    task: str,
    status: str,
    data: dict[str, Any],
    metadata: dict[str, Any],
) -> dict[str, Any]:
    _ensure_dir()
    record = {
        "request_id": request_id,
        "task": task,
        "status": status,
        "data": data,
        "metadata": metadata,
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    path = _OUTPUT_DIR / f"{request_id}.json"
    path.write_text(json.dumps(record, indent=2, default=str), encoding="utf-8")
    return record


def list_outputs(limit: int = 50) -> list[dict[str, Any]]:
    _ensure_dir()
    files = sorted(_OUTPUT_DIR.glob("*.json"), key=os.path.getmtime, reverse=True)
    results: list[dict[str, Any]] = []
    for f in files[:limit]:
        try:
            results.append(json.loads(f.read_text(encoding="utf-8")))
        except (json.JSONDecodeError, OSError):
            continue
    return results


def get_output(request_id: str) -> dict[str, Any] | None:
    _ensure_dir()
    path = _OUTPUT_DIR / f"{request_id}.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))

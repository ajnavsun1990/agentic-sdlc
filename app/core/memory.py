"""
Module: app.core.memory

Purpose
  Lightweight persistence helpers for per-iteration JSONL logs and
  a simple state.json per project.

Exposed API
  - append_jsonl(path: Path, obj: dict) -> None
  - load_state(path: Path) -> dict
  - save_state(path: Path, state: dict) -> None
"""
import json
from pathlib import Path
from datetime import datetime


def append_jsonl(path: Path, obj: dict) -> None:
    """Append a single JSON object to a JSONL file with a UTC timestamp.

    Ensures parent directories exist.

    Args:
        path: Destination .jsonl file path.
        obj: Arbitrary JSON-serializable dictionary to append.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a', encoding='utf-8') as f:
        f.write(json.dumps({'ts': datetime.utcnow().isoformat(), **obj}) + '\n')


def load_state(path: Path) -> dict:
    """Load a JSON state file if present; otherwise return empty dict."""
    if path.exists():
        return json.loads(path.read_text())
    return {}


def save_state(path: Path, state: dict) -> None:
    """Persist a JSON-serializable state mapping to disk (pretty-printed)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding='utf-8')

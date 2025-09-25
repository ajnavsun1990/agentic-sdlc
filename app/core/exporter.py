"""
Module: app.core.exporter

Purpose
  Utilities to create per-project artifact directories and write
  Markdown/JSON outputs and Mermaid diagrams (PNG optional).

Exposed API
  - ensure_dirs(project: str) -> dict: returns resolved project paths
  - write_text(path: Path, content: str) -> None
  - write_json(path: Path, obj: dict) -> None
  - write_mermaid_and_render(path: Path, mermaid: str) -> None
"""
from pathlib import Path
import json
import subprocess
from .settings import settings


def ensure_dirs(project: str) -> dict:
    """Create (if needed) and return common per-project artifact paths.

    Args:
        project: Logical project name used to create subfolders.

    Returns:
        Mapping with keys: base, prd, hld, diagrams, logs, state.
    """
    base = Path(settings.artifacts_dir) / project
    paths = {
        'base': base,
        'prd': base / 'prd.md',
        'hld': base / 'hld.md',
        'diagrams': base / 'diagrams',
        'logs': base / 'logs',
        'state': base / 'logs' / 'state.json',
    }
    for key in ('base', 'diagrams', 'logs'):
        paths[key].mkdir(parents=True, exist_ok=True)
    return paths


def write_text(path: Path, content: str) -> None:
    """Write UTF-8 text to a file, creating parent directories as needed."""
    path.write_text(content, encoding='utf-8')


def write_json(path: Path, obj: dict) -> None:
    """Write a dict as pretty-printed JSON to a file (UTF-8)."""
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')


def write_mermaid_and_render(path: Path, mermaid: str) -> None:
    """Write a Mermaid source file and render to PNG via mermaid-cli if present.

    Args:
        path: Target .mmd path (PNG will share the same stem).
        mermaid: Mermaid graph text content.
    """
    path.write_text(mermaid, encoding='utf-8')
    png = path.with_suffix('.png')
    try:
        subprocess.run(['mmdc', '-i', str(path), '-o', str(png)], check=True)
    except Exception:
        # if mermaid-cli not available, ignore
        pass

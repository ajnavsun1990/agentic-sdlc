"""
Module: app.core.kb

Purpose
  Loads authoring templates and scoring rubrics from the local `data/`
  directory. Acts as a thin knowledge provider for agents.

Exposed API
  - class KnowledgeBase:
      • get_template(name: str) -> dict: returns template dict
      • get_rubric(name: str) -> dict: returns rubric dict
      • context() -> str: optional RAG context (empty in MVP)
"""
from pathlib import Path
from typing import Dict, Any
import yaml

class KnowledgeBase:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.templates = self._load_templates()
        self.rubrics = self._load_rubrics()

    def _load_templates(self) -> Dict[str, Dict[str, Any]]:
        tdir = self.data_dir / 'templates'
        tdir.mkdir(parents=True, exist_ok=True)
        out: Dict[str, Dict[str, Any]] = {}
        for p in tdir.glob('*.tmpl.yaml'):
            with p.open('r', encoding='utf-8') as f:
                out[p.stem] = yaml.safe_load(f) or {}
        return out

    def _load_rubrics(self) -> Dict[str, Any]:
        rdir = self.data_dir / 'rubrics'
        rdir.mkdir(parents=True, exist_ok=True)
        out: Dict[str, Any] = {}
        for p in rdir.glob('*.yaml'):
            with p.open('r', encoding='utf-8') as f:
                out[p.stem] = yaml.safe_load(f) or {}
        return out

    def get_template(self, name: str) -> Dict[str, Any]:
        return self.templates.get(name, {})

    def get_rubric(self, name: str) -> Dict[str, Any]:
        return self.rubrics.get(name, {})

    def context(self) -> str:
        # For MVP, no RAG; return empty or brief description
        return ""

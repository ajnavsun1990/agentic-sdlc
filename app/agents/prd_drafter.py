"""
Module: app.agents.prd_drafter

Purpose
  Draft a PRD JSON + Markdown given a problem brief and KB context.
  Validates and repairs JSON to meet PRDModel schema.

Exposed API
  - class PRDDrafter:
      • run(brief: str, kb_context: str = "") -> dict
"""
import json
from ..core.llm_client import LLMClient
from ..core.schemas import PRDModel
from ..core.utils import validate_or_repair
from ..core.kb import KnowledgeBase

class PRDDrafter:
    def __init__(self, llm: LLMClient, template: dict):
        self.llm = llm
        self.template = template

    def _render_prompt(self, brief: str, kb_context: str) -> str:
        system = self.template.get('system', '')
        user = self.template.get('user', '').replace('{{ brief }}', brief).replace('{{ context }}', kb_context)
        return f"{system}\n\n{user}"

    def run(self, brief: str, kb_context: str = "") -> dict:
        prompt = self._render_prompt(brief, kb_context)
        raw = self.llm.generate(prompt, model='gpt-4o', temperature=0.7)
        return validate_or_repair(raw, PRDModel)

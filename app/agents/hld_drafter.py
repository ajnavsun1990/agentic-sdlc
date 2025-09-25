"""
Module: app.agents.hld_drafter

Purpose
  Draft an HLD JSON + Markdown using the approved PRD as context.
  Validates and repairs JSON to meet HLDModel schema.

Exposed API
  - class HLDDrafter:
      • run(brief: str, prd_json: dict, kb_context: str = "") -> dict
"""
import json
from ..core.llm_client import LLMClient
from ..core.schemas import HLDModel
from ..core.utils import validate_or_repair

class HLDDrafter:
    def __init__(self, llm: LLMClient, template: dict):
        """Initialize HLD Drafter with an LLM client and prompt template."""
        self.llm = llm
        self.template = template
    def _render_prompt(self, brief: str, prd_json: dict, kb_context: str) -> str:
        """Render the final prompt by injecting brief, PRD JSON, and KB context."""
        system = self.template.get('system', '')
        user = self.template.get('user', '')
        user = user.replace('{{ brief }}', brief).replace('{{ prd }}', json.dumps(prd_json)).replace('{{ context }}', kb_context)
        return f"{system}\n\n{user}"
    def run(self, brief: str, prd_json: dict, kb_context: str = "") -> dict:
        """Draft an HLD and return a dict conforming to HLDModel."""
        prompt = self._render_prompt(brief, prd_json, kb_context)
        raw = self.llm.generate(prompt, model='gpt-4o', temperature=0.6)
        return validate_or_repair(raw, HLDModel)

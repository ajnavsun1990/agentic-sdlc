"""
Module: app.agents.architecture_critic

Purpose
  Evaluate an HLD against the architecture rubric and produce a
  CriticResponse (score, issues, delta requests).

Exposed API
  - class ArchitectureCritic:
      • run(hld_json: dict, rubrics: dict) -> dict
"""
import json
from ..core.llm_client import LLMClient
from ..core.schemas import CriticResponse
from ..core.utils import validate_or_repair

class ArchitectureCritic:
    def __init__(self, llm: LLMClient, template: dict):
        """Initialize Architecture Critic with an LLM client and template."""
        self.llm = llm
        self.template = template
    def _render_prompt(self, hld_json: dict, rubrics: dict) -> str:
        """Render the final prompt by injecting HLD JSON and rubrics."""
        system = self.template.get('system', '')
        user = self.template.get('user', '')
        user = user.replace('{{ hld }}', json.dumps(hld_json)).replace('{{ rubrics }}', json.dumps(rubrics))
        return f"{system}\n\n{user}"
    def run(self, hld_json: dict, rubrics: dict) -> dict:
        """Score an HLD and return a CriticResponse-like dictionary."""
        prompt = self._render_prompt(hld_json, rubrics)
        raw = self.llm.generate(prompt, model='gpt-4o-mini', temperature=0.2)
        return validate_or_repair(raw, CriticResponse)

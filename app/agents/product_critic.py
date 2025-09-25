"""
Module: app.agents.product_critic

Purpose
  Evaluate a PRD against the rubric and produce a CriticResponse with
  an overall score, issues, and delta requests to iterate.

Exposed API
  - class ProductCritic:
      • run(prd_json: dict, rubrics: dict) -> dict
"""
import json
from ..core.llm_client import LLMClient
from ..core.schemas import CriticResponse
from ..core.utils import validate_or_repair

class ProductCritic:
    def __init__(self, llm: LLMClient, template: dict):
        """Initialize Product Critic with an LLM client and prompt template."""
        self.llm = llm
        self.template = template

    def _render_prompt(self, prd_json: dict, rubrics: dict) -> str:
        """Render the final prompt by injecting PRD JSON and rubrics."""
        system = self.template.get('system', '')
        user = self.template.get('user', '').replace('{{ prd }}', json.dumps(prd_json)).replace('{{ rubrics }}', json.dumps(rubrics))
        return f"{system}\n\n{user}"

    def run(self, prd_json: dict, rubrics: dict) -> dict:
        """Score a PRD and return a CriticResponse-like dictionary."""
        prompt = self._render_prompt(prd_json, rubrics)
        raw = self.llm.generate(prompt, model='gpt-4o-mini', temperature=0.2)
        return validate_or_repair(raw, CriticResponse)

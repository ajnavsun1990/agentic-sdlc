import json
import pytest

from app.agents.prd_drafter import PRDDrafter
from app.agents.product_critic import ProductCritic
from app.agents.hld_drafter import HLDDrafter
from app.agents.architecture_critic import ArchitectureCritic


class FakeLLMRepairable:
    def __init__(self, payload: str):
        self.payload = payload
    def generate(self, prompt, model, temperature=0.7, max_tokens=4096):
        # Return a malformed but repairable JSON payload (missing outer braces)
        return self.payload


class FakeLLMStatic:
    def __init__(self, payload: dict):
        self.payload = json.dumps(payload)
    def generate(self, prompt, model, temperature=0.7, max_tokens=4096):
        return self.payload


def test_prd_drafter_repairs_missing_braces():
    llm = FakeLLMRepairable('"prd": {"vision": "v"}, "render": {"markdown": "# PRD"}')
    t = {"system": "s", "user": "Problem brief:\n{{ brief }}\nContext:\n{{ context }}"}
    agent = PRDDrafter(llm, t)
    out = agent.run('brief', 'ctx')
    assert out['render']['markdown'].startswith('# PRD')


def test_product_critic_repairs_missing_braces():
    llm = FakeLLMRepairable('"score": 0.91, "issues": [], "delta_requests": []')
    t = {"system": "s", "user": "PRD:\n{{ prd }}\nRubrics:\n{{ rubrics }}"}
    agent = ProductCritic(llm, t)
    out = agent.run({"prd": {}}, {"completeness": 1})
    assert out['score'] >= 0.9


def test_hld_drafter_repairs_missing_braces():
    llm = FakeLLMRepairable('"hld": {"components": []}, "render": {"markdown": "# HLD"}')
    t = {"system": "s", "user": "Problem brief:\n{{ brief }}\nPRD (for context):\n{{ prd }}"}
    agent = HLDDrafter(llm, t)
    out = agent.run('brief', {'prd': {}}, 'ctx')
    assert out['render']['markdown'].startswith('# HLD')


def test_architecture_critic_repairs_missing_braces():
    llm = FakeLLMRepairable('"score": 0.92, "issues": [], "delta_requests": []')
    t = {"system": "s", "user": "HLD:\n{{ hld }}\nRubrics:\n{{ rubrics }}"}
    agent = ArchitectureCritic(llm, t)
    out = agent.run({'hld': {}}, {"reliability_slos": 1})
    assert out['score'] >= 0.9


def test_product_critic_raises_when_missing_required_fields():
    # Missing 'score' cannot be repaired into valid CriticResponse
    llm = FakeLLMStatic({"issues": [], "delta_requests": []})
    t = {"system": "s", "user": "PRD:\n{{ prd }}\nRubrics:\n{{ rubrics }}"}
    agent = ProductCritic(llm, t)
    with pytest.raises(Exception):
        agent.run({"prd": {}}, {"completeness": 1})


def test_prd_drafter_handles_large_brief():
    llm = FakeLLMStatic({"prd": {"vision": "v"}, "render": {"markdown": "# PRD"}})
    t = {"system": "s", "user": "Problem brief:\n{{ brief }}\nContext:\n{{ context }}"}
    agent = PRDDrafter(llm, t)
    big_brief = 'x' * 50000
    out = agent.run(big_brief, 'ctx')
    assert out['prd']['vision'] == 'v'

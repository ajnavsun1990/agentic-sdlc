import json
from app.orch.workflow import prd_loop, AgentsBundle
from app.core.kb import KnowledgeBase
from app.core.settings import settings

class FakeLLMDraft:
    def generate(self, prompt, model, temperature=0.7, max_tokens=4096):
        return json.dumps({"prd": {"vision": "v"}, "render": {"markdown": "# PRD"}})

class FakeLLMCritic:
    def generate(self, prompt, model, temperature=0.7, max_tokens=4096):
        return json.dumps({"score": 0.95, "issues": [], "delta_requests": []})

from app.agents.prd_drafter import PRDDrafter
from app.agents.product_critic import ProductCritic

def test_prd_loop_unit(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, 'artifacts_dir', str(tmp_path))
    kb = KnowledgeBase()
    drafter = PRDDrafter(FakeLLMDraft(), {"system": "", "user": "Problem brief:\n{{ brief }}\nContext:\n{{ context }}"})
    critic = ProductCritic(FakeLLMCritic(), {"system": "", "user": "PRD:\n{{ prd }}\nRubrics:\n{{ rubrics }}"})
    state = prd_loop('proj', 'brief', kb, AgentsBundle(drafter, critic))
    assert state.get('prd_score', 0) >= 0.9

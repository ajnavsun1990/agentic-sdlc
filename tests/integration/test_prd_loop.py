import json
from app.core.kb import KnowledgeBase
from app.orch.workflow import prd_loop, AgentsBundle
from app.agents.prd_drafter import PRDDrafter
from app.agents.product_critic import ProductCritic

class FakeLLM:
    def __init__(self, responses):
        self._responses = responses
        self._i = 0
    def generate(self, prompt, model, temperature=0.7, max_tokens=4096):
        r = self._responses[self._i]
        self._i = min(self._i + 1, len(self._responses)-1)
        return r

def test_prd_loop_converges(tmp_path, monkeypatch):
    prd_json = json.dumps({"prd": {"vision": "v"}, "render": {"markdown": "# PRD"}})
    crit1 = json.dumps({"score": 0.7, "issues": [], "delta_requests": ["Add exceptions"]})
    crit2 = json.dumps({"score": 0.92, "issues": [], "delta_requests": []})
    llm = FakeLLM([prd_json, crit1, prd_json, crit2])

    kb = KnowledgeBase()
    prd_t = {"system": "", "user": """Problem brief:
{{ brief }}
Context:
{{ context }}"""}
    critic_t = {"system": "", "user": """PRD:
{{ prd }}
Rubrics:
{{ rubrics }}"""}

    drafter = PRDDrafter(llm, prd_t)
    critic = ProductCritic(llm, critic_t)
    agents = AgentsBundle(drafter, critic)

    state = prd_loop(project="test-proj", brief="brief", kb=kb, agents=agents)
    assert state.get("prd_score", 0) >= 0.9

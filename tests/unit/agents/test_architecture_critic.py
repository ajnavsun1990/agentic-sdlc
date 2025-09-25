import json
from app.agents.architecture_critic import ArchitectureCritic

class FakeLLM:
    def generate(self, prompt, model, temperature=0.2, max_tokens=4096):
        return json.dumps({"score": 0.93, "issues": [], "delta_requests": []})

def test_architecture_critic_runs():
    t = {"system": "s", "user": "HLD:\n{{ hld }}\nRubrics:\n{{ rubrics }}"}
    agent = ArchitectureCritic(FakeLLM(), t)
    out = agent.run({"hld": {}}, {"reliability_slos": 1})
    assert out['score'] >= 0.9

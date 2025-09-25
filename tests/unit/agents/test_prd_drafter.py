import json
from app.agents.prd_drafter import PRDDrafter

class FakeLLM:
    def generate(self, prompt, model, temperature=0.7, max_tokens=4096):
        return json.dumps({"prd": {"vision": "v"}, "render": {"markdown": "# PRD"}})

def test_prd_drafter_runs():
    t = {"system": "s", "user": "Problem brief:\n{{ brief }}\nContext:\n{{ context }}"}
    agent = PRDDrafter(FakeLLM(), t)
    out = agent.run('b', 'c')
    assert out['prd']['vision'] == 'v'

import json
from app.agents.hld_drafter import HLDDrafter

class FakeLLM:
    def generate(self, prompt, model, temperature=0.6, max_tokens=4096):
        return json.dumps({"hld": {"components": []}, "render": {"markdown": "# HLD"}})

def test_hld_drafter_runs():
    t = {"system": "s", "user": "Problem brief:\n{{ brief }}\nPRD (for context):\n{{ prd }}"}
    agent = HLDDrafter(FakeLLM(), t)
    out = agent.run('b', {"prd": {}}, 'c')
    assert out['render']['markdown'].startswith('# HLD')

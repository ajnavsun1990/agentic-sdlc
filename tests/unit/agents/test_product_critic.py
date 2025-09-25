import json
from app.agents.product_critic import ProductCritic

class FakeLLM:
    def generate(self, prompt, model, temperature=0.2, max_tokens=4096):
        return json.dumps({"score": 0.91, "issues": [], "delta_requests": []})

def test_product_critic_runs():
    t = {"system": "s", "user": "PRD:\n{{ prd }}\nRubrics:\n{{ rubrics }}"}
    agent = ProductCritic(FakeLLM(), t)
    out = agent.run({"prd": {}}, {"clarity": 1})
    assert out['score'] >= 0.9

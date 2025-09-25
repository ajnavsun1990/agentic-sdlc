import json
from pathlib import Path
from app.orch.workflow import export_all, hld_loop, AgentsBundleFull
from app.core.settings import settings
from app.core.exporter import ensure_dirs

class FakeHLDDrafter:
    def run(self, brief, prd_json, kb_context=""):
        return {"hld": {"components": []}, "render": {"markdown": "# HLD"}, "diagrams": {"mermaid": {"component": "graph TD; X-->Y;"}}}

class FakeArchCritic:
    def __init__(self, scores):
        self.scores = scores
        self.i = 0
    def run(self, hld_json, rubrics):
        s = self.scores[self.i]
        self.i = min(self.i + 1, len(self.scores)-1)
        return {"score": s, "issues": [], "delta_requests": []}

class FakeKB:
    def context(self):
        return ""
    def get_rubric(self, name):
        return {"x": 1}

class Dummy:
    pass


def test_export_all_with_diagrams(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, 'artifacts_dir', str(tmp_path))
    state = {"prd": {"render": {"markdown": "# PRD"}}, "hld": {"render": {"markdown": "# HLD"}, "diagrams": {"mermaid": {"component": "graph TD; A-->B;"}}}}
    export_all('p', state)
    paths = ensure_dirs('p')
    assert (paths['prd']).exists() and (paths['hld']).exists()
    # diagram source should be written
    assert (paths['diagrams'] / 'components.mmd').exists()


def test_hld_loop_branches(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, 'artifacts_dir', str(tmp_path))
    # set up state prerequisites
    from app.core.memory import save_state
    paths = ensure_dirs('p2')
    save_state(paths['state'], {"project": "p2", "brief": "b", "prd": {"render": {"markdown": "# PRD"}}, "prd_score": 0.95, "prd_approved": True})

    kb = FakeKB()
    drafter = FakeHLDDrafter()
    critic = FakeArchCritic([0.7, 0.92])
    # Build bundle; PRD agents not used
    bundle = AgentsBundleFull(Dummy(), Dummy(), drafter, critic)
    st = hld_loop('p2', 'b', kb, bundle)
    assert st.get('hld_score', 0) >= 0.9

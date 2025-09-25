from typer.testing import CliRunner
from app.cli.main import app
from app.core.settings import settings

class FakeLLMStart:
    def __init__(self):
        self.calls = 0
    def generate(self, prompt, model, temperature=0.7, max_tokens=4096):
        self.calls += 1
        if self.calls == 1:
            return '{"prd": {"vision": "v"}, "render": {"markdown": "# PRD"}}'
        return '{"score": 0.95, "issues": [], "delta_requests": []}'

class FakeLLMHLD:
    def __init__(self):
        self.calls = 0
    def generate(self, prompt, model, temperature=0.7, max_tokens=4096):
        self.calls += 1
        if self.calls == 1:
            return '{"hld": {"components": []}, "render": {"markdown": "# HLD", "extra": "ok"}, "diagrams": {"mermaid": {"component": "graph TD; A-->B;"}}}'
        return '{"score": 0.96, "issues": [], "delta_requests": []}'

def test_cli_start_approve_continue(tmp_path, monkeypatch):
    # Redirect artifacts to temp
    monkeypatch.setattr(settings, 'artifacts_dir', str(tmp_path))
    # Monkeypatch LLMClient used in CLI to FakeLLM
    import app.cli.main as cli
    monkeypatch.setattr(cli, 'LLMClient', lambda: FakeLLMStart())

    runner = CliRunner()
    # Start PRD phase
    r1 = runner.invoke(app, ['start', 'proj', 'brief'])
    assert r1.exit_code == 0
    # Approve PRD
    r2 = runner.invoke(app, ['approve-prd', 'proj'])
    assert r2.exit_code == 0
    # Continue HLD
    # switch LLM to HLD sequence for continue
    monkeypatch.setattr(cli, 'LLMClient', lambda: FakeLLMHLD())
    r3 = runner.invoke(app, ['continue-hld', 'proj', 'brief'])
    assert r3.exit_code == 0
    # Export
    r4 = runner.invoke(app, ['export', 'proj'])
    assert r4.exit_code == 0

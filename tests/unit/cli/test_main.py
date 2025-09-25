from typer.testing import CliRunner
from app.cli.main import app

def test_cli_status_runs(tmp_path, monkeypatch):
    runner = CliRunner()
    result = runner.invoke(app, ['status', 'p'])
    assert result.exit_code == 0

def test_cli_export_runs(tmp_path, monkeypatch):
    runner = CliRunner()
    result = runner.invoke(app, ['export', 'p'])
    # Should not crash even if state is empty
    assert result.exit_code in (0,)

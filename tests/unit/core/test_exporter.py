from app.core.exporter import ensure_dirs, write_text, write_json
from app.core.settings import settings
from pathlib import Path

def test_exporter_ensure_dirs_and_write(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, 'artifacts_dir', str(tmp_path))
    paths = ensure_dirs('p')
    assert paths['base'].exists()
    write_text(paths['prd'], '# PRD')
    assert paths['prd'].read_text().startswith('# PRD')

from app.core.exporter import write_json, write_mermaid_and_render
import pytest
from pathlib import Path

def test_write_json_non_serializable_raises(tmp_path):
    p = tmp_path / 'x.json'
    with pytest.raises(TypeError):
        write_json(p, {'bad': set([1,2])})

def test_mermaid_render_fallback(tmp_path):
    p = tmp_path / 'graph.mmd'
    # Should not raise even if mermaid-cli is not installed
    write_mermaid_and_render(p, 'graph TD; A-->B;')
    assert p.exists()

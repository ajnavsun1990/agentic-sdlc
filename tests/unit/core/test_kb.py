from pathlib import Path
from app.core.kb import KnowledgeBase
import yaml

def test_kb_loads_templates_and_rubrics(tmp_path):
    data_dir = tmp_path / 'data'
    (data_dir / 'templates').mkdir(parents=True)
    (data_dir / 'rubrics').mkdir(parents=True)
    (data_dir / 'templates' / 't.tmpl.yaml').write_text('system: ""\nuser: "u"')
    (data_dir / 'rubrics' / 'r.yaml').write_text('k: 1')
    kb = KnowledgeBase(str(data_dir))
    assert 't.tmpl' in kb.templates
    assert 'r' in kb.rubrics

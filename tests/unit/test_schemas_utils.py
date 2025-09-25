import json
from app.core.schemas import PRDModel, HLDModel
from app.core.utils import validate_or_repair, redact_pii

def test_validate_or_repair_prd():
    raw = json.dumps({"prd": {"vision": "v"}, "render": {"markdown": "# PRD"}})
    data = validate_or_repair(raw, PRDModel)
    assert data["prd"]["vision"] == "v"
    assert data["render"]["markdown"].startswith("# PRD")

def test_validate_or_repair_hld():
    raw = json.dumps({"hld": {"components": []}, "render": {"markdown": "# HLD"}})
    data = validate_or_repair(raw, HLDModel)
    assert data["render"]["markdown"].startswith("# HLD")

def test_redact_pii():
    txt = "email me at john.doe@example.com"
    red = redact_pii(txt)
    assert "[REDACTED]" in red

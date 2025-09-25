import json
from app.core.schemas import PRDModel
from app.core.utils import validate_or_repair, redact_pii

def test_validate_or_repair_minimal():
    raw = json.dumps({"prd": {"vision": "v"}, "render": {"markdown": "# PRD"}})
    data = validate_or_repair(raw, PRDModel)
    assert data['prd']['vision'] == 'v'

def test_redact_pii_masks_email():
    assert '[REDACTED]' in redact_pii('a@b.com')

from pydantic import ValidationError
from app.core.utils import attempt_repair, validate_or_repair
from app.core.schemas import PRDModel

def test_attempt_repair_adds_braces():
    raw = '"prd": {}'
    repaired = attempt_repair(raw)
    assert repaired.startswith('{') and repaired.endswith('}')


def test_validate_or_repair_raises_on_incompatible():
    # An array cannot be coerced into PRDModel even after naive repair
    bad = '[]'
    try:
        validate_or_repair(bad, PRDModel)
    except Exception as e:
        assert isinstance(e, Exception)
    else:
        raise AssertionError('Expected validation to fail for incompatible JSON')

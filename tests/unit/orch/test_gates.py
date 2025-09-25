from app.orch.gates import no_high_or_critical

def test_no_high_or_critical():
    assert no_high_or_critical({'issues': [{'severity': 'low'}]}) is True
    assert no_high_or_critical({'issues': [{'severity': 'critical'}]}) is False

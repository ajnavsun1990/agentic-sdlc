from app.core.settings import settings

def test_settings_defaults():
    assert settings.prd_threshold == 0.9
    assert settings.hld_threshold == 0.9
    assert settings.max_iters == 3

from app.core.telemetry import init_otel

def test_init_otel_noop_if_missing():
    # Should not raise even if OTel packages are not fully available
    init_otel('agentic-sdlc-test')

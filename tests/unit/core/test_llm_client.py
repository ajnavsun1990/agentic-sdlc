from app.core.llm_client import LLMClient

def test_llm_client_fallback_returns_string():
    client = LLMClient()
    out = client.generate("{}", model="gpt-4o")
    assert isinstance(out, str)

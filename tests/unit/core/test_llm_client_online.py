from app.core.llm_client import LLMClient

class Msg:
    def __init__(self, content):
        self.content = content
class Choice:
    def __init__(self, content):
        self.message = Msg(content)
class Resp:
    def __init__(self, content):
        self.choices = [Choice(content)]
class FakeClient:
    class chat:
        class completions:
            @staticmethod
            def create(model, temperature, messages, response_format):
                return Resp('{"ok": true}')

def test_llm_client_generate_online(monkeypatch):
    c = LLMClient()
    # monkeypatch internal client to our fake
    monkeypatch.setattr(c, '_client', FakeClient())
    out = c.generate('prompt', model='gpt-4o')
    assert 'ok' in out

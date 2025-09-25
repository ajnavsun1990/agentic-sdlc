from app.core.memory import append_jsonl, load_state, save_state

def test_memory_jsonl_and_state(tmp_path):
    logs = tmp_path / 'logs'
    state = tmp_path / 'state.json'
    append_jsonl(logs / 'x.jsonl', {'a': 1})
    assert (logs / 'x.jsonl').exists()
    save_state(state, {'k': 'v'})
    assert load_state(state)['k'] == 'v'

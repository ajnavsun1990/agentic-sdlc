setup:
	python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
start:
	python -m app.cli.main start --project sample --brief "My idea..."
lint:
	python -m pip check || true
test:
	pytest -q
demo:
	./scripts/run_demo.sh demo data/samples/briefs/demo.txt


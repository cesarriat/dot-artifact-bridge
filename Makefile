.PHONY: install test serve run demo
install:
	python -m pip install -e '.[test]'
test:
	python -m pytest -q
serve:
	python -m uvicorn dot_artifact_bridge.service:app --host 127.0.0.1 --port 8000
run: serve
demo:
	python examples/run_local_demo.py

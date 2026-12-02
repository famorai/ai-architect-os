.PHONY: install test run lint
install:
	python -m pip install -e ".[dev]"
test:
	pytest -q
run:
	uvicorn ai_architect_os.api.main:app --reload
lint:
	ruff check src tests

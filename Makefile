# Makefile for Agentic ALM Project

# you can run the make commands by e.g. typing 'make test' into your terminal

.DEFAULT_GOAL := help
PYTHON := .venv/bin/python
STREAMLIT := .venv/bin/streamlit
PYTEST := .venv/bin/pytest

.PHONY: help setup run test lint format check clean

help:
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-15s\033[0m %s\n", $$1, $$2}'

setup:
	python3 -m venv .venv
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -e ".[dev]"
	.venv/bin/pre-commit install

run:
	$(STREAMLIT) run src/app.py

test:
	$(PYTEST) -v tests/

format:
	.venv/bin/black src/ tests/

lint:
	$(PYTHON) -m flake8 src/ tests/ --max-line-length=88 --ignore=F841 --ignore=W503 --ignore=E402
	$(PYTHON) -m mypy src/

check:
	$(PYTEST) -v tests/
	pre-commit run --all-files

clean:
	rm -rf .pytest_cache .mypy_cache __pycache__ src/__pycache__ tests/__pycache__

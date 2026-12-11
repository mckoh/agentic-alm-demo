# Standardziel, wenn nur "make" eingegeben wird
.DEFAULT_GOAL := help

# Python-Interpreter aus der virtuellen Umgebung nutzen
PYTHON := .venv/bin/python
STREAMLIT := .venv/bin/streamlit
PYTEST := .venv/bin/pytest

.PHONY: help setup run test lint format check clean

help: ## Zeigt alle verfügbaren Befehle an
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-15s\033[0m %s\n", $$1, $$2}'

setup: ## Erstellt .venv, installiert Abhängigkeiten und aktiviert pre-commit
	python3 -m venv .venv
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -e ".[dev]"
	.venv/bin/pre-commit install

run: ## Startet die Streamlit-App lokal
	$(STREAMLIT) run src/app.py

test: ## Führt alle Unit-Tests mit pytest aus
	$(PYTEST) -v tests/

format: ## Formatiert den Code automatisch mit black
	.venv/bin/black src/ tests/

lint: ## Prüft Code-Stil (flake8) und Typen (mypy)
	.venv/bin/flake8 src/ tests/
	.venv/bin/mypy src/

check: lint test ## Führt vollständiges Qualitäts-Gate (Linter + Typen + Tests) aus

clean: ## Entfernt temporäre Cache-Dateien
	rm -rf .pytest_cache .mypy_cache __pycache__ src/__pycache__ tests/__pycache__
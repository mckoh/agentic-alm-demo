# TODO Manager - Makefile

.PHONY: help venv install test format lint typecheck run clean

help:
	@echo "TODO Manager - Entwicklungsaufgaben"
	@echo ""
	@echo "  venv    - Virtuelles Environment erstellen"
	@echo "  install - Abhängigkeiten installieren"
	@echo "  test    - Tests ausführen"
	@echo "  format  - Code formatieren (black)"
	@echo "  lint    - Linting (flake8)"
	@echo "  typecheck - Typ-Checking (mypy)"
	@echo "  run     - App starten"
	@echo "  clean   - Temporäre Dateien löschen"

venv:
	python -m venv .venv
	@source .venv/bin/activate && pip install -r requirements.txt

install:
	source .venv/bin/activate && pip install -r requirements.txt

test:
	pytest tests/ -v

format:
	black src/ tests/

lint:
	flake8 src/ tests/

typecheck:
	mypy src/

run:
	streamlit run src/app.py

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete

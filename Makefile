.DEFAULT_GOAL := help
PYTHON ?= python3

.PHONY: help format check

help:
	@echo "make format   Format all Python files with Ruff"
	@echo "make check    Check lint, formatting, and the skill package"

format:
	$(PYTHON) -m ruff format .

check:
	$(PYTHON) -m ruff check .
	$(PYTHON) -m ruff format --check .
	$(PYTHON) scripts/validate.py

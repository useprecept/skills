.DEFAULT_GOAL := help
PYTHON ?= python3
VENV ?= .venv
DEV_PYTHON := $(VENV)/bin/python

.PHONY: help setup format check

help:
	@echo "make setup    Create .venv and install dev dependencies"
	@echo "make format   Format all Python files with Ruff"
	@echo "make check    Check lint, formatting, and the skill package"

setup: $(VENV)/.dev-deps
	@echo "Dev environment ready in $(VENV)."

$(DEV_PYTHON):
	$(PYTHON) -m venv "$(VENV)"

$(VENV)/.dev-deps: requirements-dev.txt Makefile $(DEV_PYTHON)
	"$(DEV_PYTHON)" -m pip install -r requirements-dev.txt
	touch "$@"

format: $(VENV)/.dev-deps
	"$(DEV_PYTHON)" -m ruff format .

check: $(VENV)/.dev-deps
	"$(DEV_PYTHON)" -m ruff check .
	"$(DEV_PYTHON)" -m ruff format --check .
	"$(DEV_PYTHON)" scripts/validate.py

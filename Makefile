# Repository interface for the standards repository. Each core target follows
# the contract in standards/make.md. Tooling lives in .venv, created by setup.

.DEFAULT_GOAL := help
.PHONY: help setup build test lint format format-check typecheck check-docs check verify ci clean install-pre-push site-build site-test

PYTHON ?= python3
VENV := .venv
PY := $(VENV)/bin/python
RUFF := $(VENV)/bin/ruff
MYPY := $(VENV)/bin/mypy
STAMP := $(VENV)/.stamp
# override makes DIST immune to command-line values, so `make clean DIST=.` cannot widen the delete.
override DIST := dist

help:
	@printf '%s\n' \
	  'Hypertrial Standards: Markdown standards, checker and index builder.' \
	  '' \
	  'Prerequisites: Python 3.12+ (set PYTHON= to choose), network for setup,' \
	  '  Node.js and npm for verify (examples/Makefile suite), git for install-pre-push.' \
	  '  Website build uses the pinned Markdown renderer installed by setup.' \
	  'Side effects: setup writes .venv/; build and verify write dist/; clean removes dist/;' \
	  '  format rewrites scripts/*.py; install-pre-push sets git config core.hooksPath.' \
	  '' \
	  'help             List commands and changes nothing' \
	  'setup            Create .venv and install requirements-dev.txt (uses network)' \
	  'build            Write dist/standards.json' \
	  'test             Run every test_*.py unit suite (no Node.js needed)' \
	  'lint             Run ruff check on scripts/ without fixes' \
	  'format           Run ruff format on scripts/ (rewrites files)' \
	  'format-check     Run ruff format --check on scripts/ without edits' \
	  'typecheck        Run mypy --strict on scripts/' \
	  'check-docs       Run scripts/check.py on the standards documents' \
	  'check            Run format-check, lint, typecheck, test, check-docs, site-test and shared file checks' \
	  'verify           Run check-docs, index reproducibility and every *_suite.py (needs Node.js and npm)' \
	  'ci               Run build, check and verify (also the pre-push gate)' \
	  'clean            Remove dist/ only; keeps .venv' \
	  'install-pre-push Point git core.hooksPath at .githooks (changes git config)' \
	  'site-build       Build the released static website in dist/site (extension)' \
	  'site-test        Run static website tests in temporary directories (extension)'

setup: $(STAMP)

$(PY):
	@$(PYTHON) -c 'import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)' || { echo 'Python 3.12+ is required; set PYTHON=/path/to/python3.12' >&2; exit 1; }
	$(PYTHON) -m venv $(VENV)

$(STAMP): requirements-dev.txt $(PY)
	$(PY) -m pip install --disable-pip-version-check --requirement requirements-dev.txt
	touch $(STAMP)

build: $(STAMP)
	$(PY) scripts/build_index.py --output $(DIST)/standards.json

test: $(STAMP)
	$(PY) -m unittest discover -s scripts -p 'test_*.py'

lint: $(STAMP)
	$(RUFF) check scripts

format: $(STAMP)
	$(RUFF) format scripts

format-check: $(STAMP)
	$(RUFF) format --check scripts

typecheck: $(STAMP)
	$(MYPY) --strict scripts

check-docs: $(STAMP)
	$(PY) scripts/check.py

site-build: $(STAMP)
	$(PY) publication/build.py

site-test: $(STAMP)
	$(PY) -m unittest discover -s publication -p 'test_*.py'

check: format-check lint typecheck test check-docs site-test
	$(PY) publication/sync_shared.py

verify: check-docs
	mkdir -p $(DIST)/verify
	$(PY) scripts/build_index.py --output $(DIST)/verify/first.json
	$(PY) scripts/build_index.py --output $(DIST)/verify/second.json
	cmp $(DIST)/verify/first.json $(DIST)/verify/second.json
	$(PY) -m unittest discover -s scripts -p '*_suite.py'
	node publication/test-search.cjs

ci: build check verify

clean:
	rm -rf $(DIST)

install-pre-push:
	git config core.hooksPath .githooks
	@echo 'Git now runs .githooks/pre-push (make ci) before each push.'

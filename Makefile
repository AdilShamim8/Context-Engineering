# Development tasks for the Context-Engineering repository.
# Standard-library-first: everything below runs on a plain Python 3.10+.

PYTHON ?= python3
export PYTHONPATH := src

.PHONY: help install test unittest cli links curriculum checks clean build

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

install: ## Install in editable mode with the dev extras
	$(PYTHON) -m pip install -e ".[dev]"

test: ## Run the full test suite with pytest
	$(PYTHON) -m pytest tests/ -q

unittest: ## Run the suite with unittest (no pytest needed)
	$(PYTHON) -m unittest discover

cli: ## Run the CLI smoke checks (budget, inspect, evaluate, ask)
	$(PYTHON) -m context_engineering.cli budget > /dev/null
	$(PYTHON) -m context_engineering.cli inspect > /dev/null
	$(PYTHON) -m context_engineering.cli evaluate
	$(PYTHON) -m context_engineering.cli ask "How many remote days per week are allowed?"

links: ## Check every internal Markdown link resolves
	$(PYTHON) scripts/check_links.py

curriculum: ## Check CURRICULUM.md matches the files on disk
	$(PYTHON) scripts/check_curriculum.py

checks: links curriculum ## Run both repository checks

all-checks: test cli links curriculum ## Everything CI runs, locally

build: ## Build sdist + wheel and check metadata
	$(PYTHON) -m pip install --quiet build twine
	$(PYTHON) -m build
	$(PYTHON) -m twine check dist/*

clean: ## Remove build artifacts
	rm -rf build dist *.egg-info src/*.egg-info
	find . -type d -name __pycache__ -prune -exec rm -rf {} +

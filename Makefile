RUN_VENV := poetry run

# Virtual environments
.make.install.prod: poetry.lock
	poetry install --no-dev
	rm -f .make.install.*
	touch $@

.make.install.dev: poetry.lock
	poetry install
	rm -f .make.install.*
	touch $@

.PHONY: install
install: .make.install.prod

.PHONY: install-dev
install-dev: .make.install.dev

poetry.lock: pyproject.toml
	poetry lock --no-update
	touch $@

# Testing
.PHONY: tests
tests: test-lint test-unit

.PHONY: test-unit
test-unit: .make.install.dev
	$(RUN_VENV) pytest --cov=src -s tests

.PHONY: test-lint
test-lint: .make.install.dev
	$(RUN_VENV) flake8 --config=pyproject.toml src/ tests/

# Cleaning
.PHONY: clean
clean:
	rm -rf .make.* .venv src/s3cache/__pycache__ tests/__pycache__


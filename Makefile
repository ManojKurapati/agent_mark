# agent-mark — developer entrypoints
# Every target is idempotent. Prefer these over raw commands.

SHELL := /usr/bin/env bash
.SHELLFLAGS := -eu -o pipefail -c
.DEFAULT_GOAL := help

UV ?= uv
COMPOSE ?= docker compose -f infra/docker-compose.yml

# ---------------------------------------------------------------------------
# Help
# ---------------------------------------------------------------------------
.PHONY: help
help: ## Show this help.
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_.-]+:.*?## / {printf "  \033[36m%-22s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------
.PHONY: install
install: ## Sync the uv workspace and install pre-commit.
	$(UV) sync --all-packages --all-extras
	$(UV) run pre-commit install --install-hooks

.PHONY: lock
lock: ## Refresh uv.lock.
	$(UV) lock

.PHONY: lock-check
lock-check: ## Verify uv.lock is up to date (CI gate).
	$(UV) lock --check

# ---------------------------------------------------------------------------
# Local infra
# ---------------------------------------------------------------------------
.PHONY: dev
dev: ## Boot the full local stack (Postgres, Redpanda, Temporal, Qdrant, MinIO, Langfuse, Grafana).
	$(COMPOSE) up -d
	@echo "Stack up. Temporal UI: http://localhost:8080  Langfuse: http://localhost:3001  Grafana: http://localhost:3000"

.PHONY: dev-down
dev-down: ## Stop the local stack.
	$(COMPOSE) down

.PHONY: dev-clean
dev-clean: ## Stop the local stack and remove volumes (DESTRUCTIVE).
	$(COMPOSE) down -v

.PHONY: dev-logs
dev-logs: ## Tail logs from the local stack.
	$(COMPOSE) logs -f

# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------
.PHONY: migrate
migrate: ## Run alembic migrations to head.
	$(UV) run alembic -c migrations/alembic.ini upgrade head

.PHONY: migrate-rev
migrate-rev: ## Generate a new alembic revision (M=message).
	@test -n "$(M)" || (echo "Usage: make migrate-rev M='describe change'"; exit 1)
	$(UV) run alembic -c migrations/alembic.ini revision --autogenerate -m "$(M)"

.PHONY: seed
seed: ## Seed one demo brand + persona (idempotent).
	$(UV) run python -m am_core.scripts.seed_demo

# ---------------------------------------------------------------------------
# Quality gates (mirrors CI)
# ---------------------------------------------------------------------------
.PHONY: lint
lint: ## Ruff lint + format check.
	$(UV) run ruff check .
	$(UV) run ruff format --check .

.PHONY: fmt
fmt: ## Ruff format + autofix.
	$(UV) run ruff check --fix .
	$(UV) run ruff format .

.PHONY: typecheck
typecheck: ## Pyright strict.
	$(UV) run pyright

.PHONY: arch
arch: ## Architectural import contracts.
	$(UV) run lint-imports

.PHONY: test
test: ## Run unit + contract tests with coverage.
	$(UV) run pytest -m "not integration and not eval and not live" --cov --cov-report=term --cov-report=xml -n auto

.PHONY: test-int
test-int: ## Run integration tests (requires `make dev`).
	$(UV) run pytest -m integration

.PHONY: test-contract
test-contract: ## Run contract tests.
	$(UV) run pytest -m contract

.PHONY: eval
eval: ## Run LLM eval suite in replay (cassette) mode.
	$(UV) run pytest -m eval

.PHONY: eval-live
eval-live: ## Run LLM eval suite against the real Anthropic API (cost-capped).
	EVAL_LIVE=1 $(UV) run pytest -m "eval and live"

.PHONY: record-cassettes
record-cassettes: ## Re-record LLM cassettes (uses real API key).
	RECORD_CASSETTES=1 $(UV) run pytest -m eval

.PHONY: security
security: ## Security scans: pip-audit, bandit (via ruff S), gitleaks.
	$(UV) run pip-audit --strict
	$(UV) run ruff check --select S .
	gitleaks detect --no-banner --redact -v

.PHONY: sbom
sbom: ## Generate CycloneDX SBOM.
	$(UV) run cyclonedx-py environment -o sbom.cdx.json

.PHONY: ci
ci: lock-check lint typecheck arch test ## Run the full CI gate locally.

.PHONY: pre-commit
pre-commit: ## Run pre-commit on all files.
	$(UV) run pre-commit run --all-files

# ---------------------------------------------------------------------------
# Hygiene
# ---------------------------------------------------------------------------
.PHONY: clean
clean: ## Remove caches and build artifacts.
	rm -rf .ruff_cache .pytest_cache .pyright .coverage coverage.xml htmlcov dist build
	find . -type d -name __pycache__ -prune -exec rm -rf {} +

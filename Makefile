# AirCode — developer targets (GPU-free tests by default)
#
#   make help
#   make install test demo ci-local VENV=/tmp/aircode-venv
#
# Prefer a venv outside Cursor Project store if the store FS blocks symlinks:
#   make install VENV=/tmp/aircode-venv && make test VENV=/tmp/aircode-venv

PYTHON ?= python3
VENV ?= /tmp/aircode-venv
PIP := $(VENV)/bin/pip
PYTEST := $(VENV)/bin/pytest
RUFF := $(VENV)/bin/ruff
GATEWAY := apps/gateway

.DEFAULT_GOAL := help

.PHONY: help venv install test lint fmt ci-local up down logs phonehome-check tree demo bake sbom harden readiness release version model-pack-verify

help:
	@echo "AirCode $$(cat VERSION 2>/dev/null || echo '?') — common targets"
	@echo ""
	@echo "  Setup & quality"
	@echo "    make install          Create venv + install gateway dev deps"
	@echo "    make test             GPU-free unit tests (gateway, image, evals)"
	@echo "    make lint / fmt       Ruff check / auto-fix"
	@echo "    make ci-local         install + lint + test + phonehome + readiness + model-pack"
	@echo ""
	@echo "  Demo & release"
	@echo "    make demo             scripts/demo.sh (AIRCODE_DEMO_MOCK)"
	@echo "    make readiness        scripts/check-readiness.py"
	@echo "    make bake             Rootfs overlay tarball"
	@echo "    make sbom             Offline SPDX SBOM (no Syft required)"
	@echo "    make harden           Host harden dry-run"
	@echo "    make release          Offline software release tarball"
	@echo "    make phonehome-check  Never-phone-home regressions"
	@echo "    make model-pack-verify  Lint manifests + fixture verify (no weights/network)"
	@echo ""
	@echo "  Compose"
	@echo "    make up / down / logs Docker Compose gateway stack"
	@echo ""
	@echo "  Misc"
	@echo "    make version          Print VERSION"
	@echo "    make tree             Show top of repo tree"
	@echo ""
	@echo "Override venv:  make test VENV=/tmp/aircode-venv"

version:
	@cat VERSION

venv:
	$(PYTHON) -m venv $(VENV)

install: venv
	$(PIP) install -U pip
	$(PIP) install -r $(GATEWAY)/requirements-dev.txt

test:
	cd $(GATEWAY) && $(PYTEST) -q
	cd image/tests && $(PYTEST) -q
	cd evals/coding-tasks && $(PYTEST) -q

lint:
	RUFF_CACHE_DIR=/tmp/aircode-ruff-cache $(RUFF) check $(GATEWAY)/aircode_gateway $(GATEWAY)/tests image/tests

fmt:
	RUFF_CACHE_DIR=/tmp/aircode-ruff-cache $(RUFF) check --fix $(GATEWAY)/aircode_gateway $(GATEWAY)/tests

ci-local: install lint test phonehome-check readiness model-pack-verify

demo:
	bash scripts/demo.sh

bake:
	bash scripts/bake-rootfs.sh /tmp/aircode-rootfs-overlay.tgz

sbom:
	python3 packages/sbom/generate.py -o /tmp/aircode-sbom.spdx.json

harden:
	DRY_RUN=1 bash scripts/harden-host.sh

readiness:
	python3 scripts/check-readiness.py

release:
	bash scripts/make-release.sh

model-pack-verify:
	python3 scripts/verify-model-pack.py
	@# Fixture path covered by pytest test_model_pack_verify.py (make test)
	@test -f models/packs/qwen25-coder-14b.manifest.json
	@test -f docs/operations/model-packs.md
	@grep -q 'AIRCODE_DEV_TETHER' scripts/fetch-model-pack.sh
	@echo "model-pack-verify OK"

phonehome-check:
	@grep -q '"ALLOW_ANONYMOUS_TELEMETRY": false' apps/desk/continue/config.json
	@! grep -E 'api\.openai\.com|telemetry\.continue\.dev|api\.anthropic\.com' apps/desk/continue/config.json
	@! grep -E 'fonts\.googleapis\.com|fonts\.gstatic\.com' apps/desk-web/index.html
	@grep -q 'PHONE_HOME=0' image/rootfs-overlay/etc/aircode/phone-home.env
	@grep -q 'inet aircode' scripts/egress-deny.sh
	@EGRESS_DENY_DRY_RUN=1 bash scripts/egress-deny.sh >/dev/null
	@echo "phonehome-check OK"

up:
	docker compose up -d --build

down:
	docker compose down

logs:
	docker compose logs -f gateway

tree:
	@find . -path ./.git -prune -o -path './.venv' -prune -o -path '*/__pycache__' -prune -o -path '*/.ruff_cache' -prune -o -print | head -n 200

# AirCode — common developer targets (GPU-free tests by default)

PYTHON ?= python3
# Prefer a venv outside Cursor Project store if the store FS blocks symlinks:
#   make install VENV=/tmp/aircode-venv && make test VENV=/tmp/aircode-venv
VENV ?= /tmp/aircode-venv
PIP := $(VENV)/bin/pip
PYTEST := $(VENV)/bin/pytest
RUFF := $(VENV)/bin/ruff
GATEWAY := apps/gateway

.PHONY: help venv install test lint fmt ci-local up down logs phonehome-check tree demo bake sbom harden

help:
	@echo "AirCode v1.1 targets:"
	@echo "  make install   - create venv + install gateway deps"
	@echo "  make test      - GPU-free unit tests"
	@echo "  make demo      - one-command funder demo (mock, no GPU)"
	@echo "  make bake      - assemble rootfs overlay tarball"
	@echo "  make sbom      - generate offline SPDX-lite SBOM"
	@echo "  make harden    - dry-run host harden checklist"
	@echo "  make lint / ci-local / up / down / phonehome-check"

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

ci-local: install lint test phonehome-check

demo:
	bash scripts/demo.sh

bake:
	bash scripts/bake-rootfs.sh /tmp/aircode-rootfs-overlay.tgz

sbom:
	python3 packages/sbom/generate.py -o /tmp/aircode-sbom.spdx.json

harden:
	DRY_RUN=1 bash scripts/harden-host.sh

phonehome-check:
	@grep -q '"ALLOW_ANONYMOUS_TELEMETRY": false' apps/desk/continue/config.json
	@! grep -E 'api\.openai\.com|telemetry\.continue\.dev|api\.anthropic\.com' apps/desk/continue/config.json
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
	@find . -path ./.git -prune -o -path './.venv' -prune -o -print | head -n 200

# Developer shortcuts. GNU make on Linux or WSL2; run from the repo root.
# bash + pipefail so `odoo ... | tee log` still fails when Odoo fails.
SHELL := /bin/bash
.SHELLFLAGS := -o pipefail -ec

# Odoo turns its CSS right-to-left (Arabic) with the external rtlcss program, found
# on PATH. `make rtlcss` (part of `make setup`) installs it in .tools/; this puts it
# on PATH for every target, so Arabic pages are never silently left-to-right.
RTLCSS_BIN := $(CURDIR)/.tools/node_modules/.bin
export PATH := $(RTLCSS_BIN):$(PATH)

PYTHON   := venv/bin/python
ODOO_BIN := $(PYTHON) odoo-src/odoo/odoo-bin
ODOO     := $(ODOO_BIN) -c odoo.conf
MODULE   := real_estate_eg
# v1.1: the backend and the customer portal API addon, installed and tested together
MODULES  := real_estate_eg,real_estate_eg_portal
TEST_TAGS := /real_estate_eg,/real_estate_eg_portal
DB       ?= re_dev
TEST_DB  ?= re_test
TEST_LOG := odoo-test.log
DEMO_DB  ?= re_demo
DEMO_LOG := odoo-demo.log
ARGS     ?=
CI_COMPOSE := docker compose -f docker/docker-compose.ci.yml
CI_LOG   := odoo-ci.log
CI_DEMO_LOG := odoo-ci-demo.log
# Postgres role from odoo.conf, so dropdb connects as the same user as Odoo
DB_USER   = $(shell sed -n 's/^db_user *= *//p' odoo.conf)

.PHONY: help setup rtlcss run test test-ci demo demo-ci coverage shell lint release-apps

help: ## List targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-12s %s\n", $$1, $$2}'

rtlcss: ## Install rtlcss in .tools/ (Odoo needs it for right-to-left CSS, e.g. Arabic)
	@rtlcss --version > /dev/null 2>&1 || { \
		npm=$$(command -v npm); \
		case "$$npm" in \
			""|/mnt/*) \
				echo "WARNING: no Linux npm found (a Windows npm under /mnt does not work here)."; \
				echo "         Install Node.js inside Linux/WSL, then run make rtlcss."; \
				echo "         Without rtlcss, Arabic pages are shown left to right." ;; \
			*) npm install --prefix .tools rtlcss ;; \
		esac; }

setup: rtlcss ## Clone Odoo 19, create venv, install requirements, create odoo.conf, install rtlcss
	[ -d odoo-src/odoo ] || git clone --depth 1 --branch 19.0 https://github.com/odoo/odoo.git odoo-src/odoo
	[ -d venv ] || python3 -m venv venv
	venv/bin/pip install -r odoo-src/odoo/requirements.txt -r requirements-dev.txt
	[ -f odoo.conf ] || { cp odoo.conf.example odoo.conf; chmod 600 odoo.conf; echo "odoo.conf created: set admin_passwd in it"; }
	venv/bin/pre-commit install

run: ## Start Odoo on database $(DB) (extra options: ARGS="...")
	@rtlcss --version > /dev/null 2>&1 || echo "WARNING: rtlcss not found (make rtlcss): Arabic pages will be left to right."
	$(ODOO) -d $(DB) $(ARGS)

test: ## Fresh $(TEST_DB), install the module, run its tests, check the log
	dropdb -U $(DB_USER) --if-exists --force $(TEST_DB)
	@echo "Installing $(MODULES) in a fresh $(TEST_DB) and running its tests (full log: $(TEST_LOG)) ..."
	@status=0; $(ODOO) -d $(TEST_DB) -i $(MODULES) --test-tags $(TEST_TAGS) --stop-after-init $(ARGS) > $(TEST_LOG) 2>&1 || status=$$?; \
	grep -E 'odoo\.tests\.result|post-tests in' $(TEST_LOG) | tail -n 2 || true; \
	scripts/check_odoo_log.sh $(TEST_LOG) && exit $$status

demo: ## Fresh $(DEMO_DB) with demo data (Nile Heights + portal customers) and Arabic loaded, then check the log
	dropdb -U $(DB_USER) --if-exists --force $(DEMO_DB)
	@echo "Installing $(MODULES) with demo data in a fresh $(DEMO_DB) (full log: $(DEMO_LOG)) ..."
	@status=0; $(ODOO) -d $(DEMO_DB) -i $(MODULES) --with-demo --stop-after-init $(ARGS) > $(DEMO_LOG) 2>&1 || status=$$?; \
	if [ $$status -eq 0 ]; then \
		echo "Loading Arabic (a second language, so the portal language button shows) ..."; \
		$(ODOO) -d $(DEMO_DB) --load-language=ar_001 --stop-after-init $(ARGS) >> $(DEMO_LOG) 2>&1 || status=$$?; \
	fi; \
	scripts/check_odoo_log.sh $(DEMO_LOG) --no-tests && exit $$status

coverage: ## Same as make test, measured by coverage.py (.coveragerc); prints the module's coverage
	dropdb -U $(DB_USER) --if-exists --force $(TEST_DB)
	@echo "Running the tests under coverage (full log: $(TEST_LOG)) ..."
	@status=0; venv/bin/coverage run odoo-src/odoo/odoo-bin -c odoo.conf -d $(TEST_DB) -i $(MODULES) --test-tags $(TEST_TAGS) --stop-after-init $(ARGS) > $(TEST_LOG) 2>&1 || status=$$?; \
	grep -E 'odoo\.tests\.result' $(TEST_LOG) | tail -n 1 || true; \
	scripts/check_odoo_log.sh $(TEST_LOG) && venv/bin/coverage report && exit $$status

test-ci: ## Same test run as GitHub CI: Postgres + official Odoo 19 image in Docker
	@echo "Running the tests in Docker (full log: $(CI_LOG)) ..."
	@status=0; $(CI_COMPOSE) run --build --rm odoo > $(CI_LOG) 2>&1 || status=$$?; \
	$(CI_COMPOSE) down -v --remove-orphans > /dev/null 2>&1 || true; \
	grep -E 'odoo\.tests\.result|post-tests in' $(CI_LOG) | tail -n 2 || true; \
	scripts/check_odoo_log.sh $(CI_LOG) && exit $$status

demo-ci: ## Same as make demo, in the CI Docker image: both addons with demo data, clean log
	@echo "Installing with demo data in Docker (full log: $(CI_DEMO_LOG)) ..."
	@status=0; $(CI_COMPOSE) run --build --rm odoo odoo --database=re_demo \
		--init=$(MODULES) --with-demo --stop-after-init --http-interface=127.0.0.1 \
		> $(CI_DEMO_LOG) 2>&1 || status=$$?; \
	$(CI_COMPOSE) down -v --remove-orphans > /dev/null 2>&1 || true; \
	scripts/check_odoo_log.sh $(CI_DEMO_LOG) --no-tests && exit $$status

# "shell" is an odoo-bin subcommand: it must come before -c, so $(ODOO) is not used here.
shell: ## Odoo Python shell on database $(DB)
	$(ODOO_BIN) shell -c odoo.conf -d $(DB) $(ARGS)

lint: ## Run every pre-commit check on all files
	venv/bin/pre-commit run --all-files

release-apps: ## Rebuild and push the 19.0 branch the Odoo Apps store reads (DRY_RUN=1 to only build)
	scripts/release_apps.sh

.DEFAULT_GOAL := setup

.PHONY: setup bootstrap pull verify check help

setup: ## Install Git LFS (if missing) and download all plugin media
	@bash ./bootstrap.sh

bootstrap: setup ## Alias for setup

pull: ## Refresh LFS media for the current checkout (git-lfs must be installed)
	@git lfs pull

verify: ## Fail if any tracked LFS file is still an unresolved pointer stub
	@bash ./bootstrap.sh --verify

check: ## Validate repo invariants (LFS coverage, duplicates, manifests, ignore hygiene)
	@python3 ./scripts/check.py

help: ## Show available targets
	@awk 'BEGIN {FS = ":.*## "; printf "Usage: make <target>\n\n"} /^[a-zA-Z_0-9-]+:/ && NF == 2 {printf "  %-12s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

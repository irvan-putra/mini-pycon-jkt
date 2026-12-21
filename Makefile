UV ?= uv
PYTHON ?= $(UV) run --frozen python
.PHONY: sync build check serve release-check
sync:
	$(UV) sync --frozen
build:
	$(PYTHON) -m pelican content -s pelicanconf.py --delete-output-directory
check: build
	$(PYTHON) scripts/check.py
serve: check
	$(PYTHON) -m http.server 8000 --directory dist --bind 127.0.0.1
release-check: build
	$(PYTHON) scripts/check.py --release

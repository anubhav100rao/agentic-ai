PY ?= python3

.PHONY: test lint check

test:
	$(PY) -m pytest -q

lint:
	$(PY) scripts/lint.py

check: lint test
	$(PY) scripts/stamp.py

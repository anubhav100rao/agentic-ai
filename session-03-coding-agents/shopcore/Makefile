PY ?= python3

.PHONY: test lint check demo reset-db

test:
	$(PY) -m pytest -q

lint:
	$(PY) scripts/house_rules.py

# Run this before calling any change done.
check: lint test

demo:
	$(PY) -m shopcore demo

reset-db:
	./scripts/reset_db.sh

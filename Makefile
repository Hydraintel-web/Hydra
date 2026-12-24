.PHONY: install dev test lint run
install:
	python -m pip install .
dev:
	python -m pip install -e ".[dev,agents]"
test:
	pytest
lint:
	ruff check .
run:
	streamlit run app.py

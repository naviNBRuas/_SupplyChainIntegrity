.PHONY: install test lint clean build

install:
	pip install -e .

test:
	PYTHONPATH=src python3 -m unittest discover tests

clean:
	rm -rf build dist src/*.egg-info .pytest_cache
	find . -name "__pycache__" -delete
	find . -name "*.pyc" -delete

build:
	python3 -m build

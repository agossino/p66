test:
	pytest tests/

changelog:
	git log --oneline --decorate --color

clean:
	find . -name '*.pyc' -execdir rm -f {} +
	find . -type d -name '__pycache__' -execdir rm -rf {} +
	find . -name '*.log' -execdir rm -f {} +
	python setup clean --all

black:
	black -l 80 p66/
	black -l 80 tests/

build:
	python setup.py sdist bdist_wheel

.PHONY: test clean black build

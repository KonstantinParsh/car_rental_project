.PHONY: install init check integrity

install:
	pip install -e .

init:
	python -m src.car_rental.init_db

check:
	python -m scripts.check_db

integrity:
	python -m scripts.check_integrity
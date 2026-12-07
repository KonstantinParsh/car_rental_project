.PHONY: install init check integrity

install:
	pip install -e .

init:
	python -m src.car_rental.init_db

check:
	python -m scripts.check_db

integrity:
	python -m scripts.check_integrity

seed:
	python -m scripts.seed_data

try_create:
	python -m scripts.try_create

show:
	python -m scripts.show_data

try_ud:
	python -m scripts.try_ud
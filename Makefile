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
	python -m scripts.crud_test_scripts.seed_data

try_create:
	python -m scripts.crud_test_scripts.try_create

show:
	python -m scripts.crud_test_scripts.show_data

try_ud:
	python -m scripts.crud_test_scripts.try_ud

try_search:
	python -m scripts.crud_test_scripts.try_search

injection:
	python -m scripts.test_injection

app:
	python -m scripts.app
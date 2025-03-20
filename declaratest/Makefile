CONTAINER_RT ?= sudo podman
#REPO ?= slaclab/ansible-test-container
#TAG ?= latest
#CONTAINER_REGISTRY ?= localhost

default: pytest

coverage_html:
	echo "running pytest with html coverage output"

venv:
	python3 -m venv ./.venv

pip: venv
	./.venv/bin/pip3 install --upgrade pip
	./.venv/bin/pip3 install -e ./

pytest: pip
	echo "running pytest coverage (no console output, parallelized n auto workers)"
	./.venv/bin/pytest --cov=sdf_ansible_pytest.data_handler --cov-report term-missing -v -n auto ./

pytest-debug: pip
	echo "running pytest (with console output, not parallelized)"
	./.venv/bin/pytest -vv -s ./

quick-pytest: # venv pre-existing
	echo "running pytest (skip pip install, normal console output, parallelized n auto workers)"
	./.venv/bin/pytest --cov=sdf_ansible_pytest.data_handler --cov-report term-missing -v -n auto ./

quick-pytest-data_handler: # venv pre-existing
	echo "running pytest with coverage for data_handler.py only (skip pip install)"
	./.venv/bin/pytest --cov=sdf_ansible_pytest.data_handler --cov-report term-missing -v -n 5 ./test_data_handler.py

black:
	./.venv/bin/black ./

clean:
	rm -rf __pycache__
	rm -rf .pytest_cache__
	rm -rf ANSIBLE_DIR_PATH
	rm -rf sdf_ansible_pytest.egg-info
	rm -rf actual_data/
	rm -rf data_handler_test_data/dumper_test_data/actual_output/

bootstrap:
	./.venv/bin/python util/bootstrap_expected_data -f method_inventory.yaml -d bootstrapped_expected_data

#build:
#	$(CONTAINER_RT) build -t $(CONTAINER_REGISTRY)/$(REPO):$(TAG) .
#
#build_and_run_interactive: build
#	$(CONTAINER_RT) run -it $(CONTAINER_REGISTRY)/$(REPO):$(TAG) bash

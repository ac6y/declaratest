#!/usr/env/python3
"""
Test module for sdf_ansible
"""
### standard imports

# Note pkg_resources is deprecated in Python 3.12
# now use importlib.resources ; see https://importlib-resources.readthedocs.io/en/latest/using.html
from importlib.resources import files

import json
import os
from pathlib import PosixPath
import pprint
import subprocess

### testing imports
# import functools
import sys
import pytest
import tempfile

# from unittest.mock import MagicMock, patch

import ansible_runner


### local helper modules to be pulled out into separate pkg
from .auto_test_gen import AutoTestGen
from . import data_handler

### domain-specific testing functions
from . import methods

from .methods import all_groupnames, hostname_to_groupnames, inventoryname_to_inventory

# TODO determine best way to pass fixtures to test generator
from .conftest import ansible_dir

PYTEST_FIXTURES = [ansible_dir]

EXPECTED_DATA_DIR = files("sdf_ansible_pytest").joinpath("expected_data/")

# strings names in TEST_METHODS list represent and must identically match:
# - methods.py function name
# - corresponding directory name under sdf_ansible_pytest/expected_data/

TEST_METHODS = [
    all_groupnames,
    hostname_to_groupnames,
    inventoryname_to_inventory,
]


###################################################################################
# TODO
# Fix this so we can pull out AutoTestGen successfully!
###################################################################################
#
# auto_test_generator = AutoTestGen(
#    pytest_fixtures=PYTEST_FIXTURES,
#    expected_data_dir=EXPECTED_DATA_DIR,
#    test_method_prefix="test_auto",
# )
## Call generate_tests() for every method_name, to generate one test function for
## each method_name for each expected_data file under expected_data/<method_name>
# for method in TEST_METHODS:
#
#    return_dict = auto_test_generator.generate_tests(PYTEST_FIXTURES, method)
#    # add callable to module namespace
#
#    for method_name, method_callable in return_dict.items():
#        setattr(sys.modules[__name__], method_name, method_callable)
#
#
###################################################################################
# TODO
# will pull generate_tests function below out into_test_gen.py module with class
# for similar use, and pull that out into separate importable package
###################################################################################
def generate_tests(method):
    """
    Generate parametrized test methods given a simple function.

     For the provided method <method>, one pytest function will be generated
     coressponding to each individual yaml file found under:
         sdf_ansible_pytest/expected_data/<method_name>/
     which asserts that:
        - given the value of the "input" item in the yaml file as input,
        - the output of the method matches the value of the "output" item of the same yaml file.

     The name of the test function will be:
     "test_<method_name>__<input>", similar to a paramatrized pytest function

     With this approach, we have a bit more control, and the function can also be used to generate
     expected data via switch (TODO), and used interactively by importing it, eg in ipython
     via:
     >>> from sdf_ansible_pytest.test_ansible import <function_name>
    """
    test_method = method
    method_name = method.__name__
    data_dir = EXPECTED_DATA_DIR / method_name

    expected_data = data_handler.load_data_directory(data_dir)
    for test_input, expected_output in expected_data:

        def _callable(ansible_dir):
            f"""
            Test that {test_method} called with {test_input} results in expected output.
            """
            actual_output = test_method(ansible_dir, test_input)
            print(
                f"\n########  actual output of {test_method.__name__}({repr(test_input)})##########"
            )
            print(actual_output)
            print("###########  ###### #############")
            assert actual_output == expected_output

        # add callable to module namespace
        setattr(
            sys.modules[__name__], f"test_dyn_{method_name}__{test_input}", _callable
        )


# Call generate_tests() for every method_name, to generate one test function for
# each method_name for each expected_data file under expected_data/<method_name>
for method_name in TEST_METHODS:
    generate_tests(method_name)


#######################################################################################
#######################################################################################
### POC programatic test generators below will be removed after confirming they behave
### identically to new programatically generated programatic test generators for ultimate
### DRY declarative test declarations;  ####


### all_groupnames
# generate all_groupnames tests (this one is a singular test)
def generate_all_groupnames_tests():
    test_method = methods.all_groupnames
    data_dir = EXPECTED_DATA_DIR / "all_groupnames/"

    expected_data = data_handler.load_data_directory(data_dir)
    for test_input, expected_output in expected_data:

        def _callable(ansible_dir):
            # note in this particular test, test_input is always None
            actual = test_method(ansible_dir, test_input)
            print("\n###########  actual #############")
            print(actual)
            print("###########  ###### #############")
            assert actual == expected_output

        # add callable to module namespace
        setattr(sys.modules[__name__], f"test_all_groupnames__{test_input}", _callable)


# only creates a single test, unlike all the others).
generate_all_groupnames_tests()


### hostname_to_groupnames
# generate hostname_to_groupnames tests
def generate_hostname_to_groupnames_tests():
    test_method = methods.hostname_to_groupnames
    data_dir = EXPECTED_DATA_DIR / "hostname_to_groupnames/"

    expected_data = data_handler.load_data_directory(data_dir)
    for test_input, expected_output in expected_data:

        def _callable(ansible_dir):
            actual = test_method(ansible_dir, test_input)
            print("\n###########  actual #############")
            print(actual)
            print("###########  ###### #############")
            assert actual == expected_output

        # add callable to module namespace
        setattr(
            sys.modules[__name__],
            f"test_hostname_to_groupnames__{test_input}",
            _callable,
        )


generate_hostname_to_groupnames_tests()


### inventoryname_to_inventory
def generate_inventoryname_to_inventory_tests():
    test_method = methods.inventoryname_to_inventory
    data_dir = EXPECTED_DATA_DIR / "inventoryname_to_inventory/"

    expected_data = data_handler.load_data_directory(data_dir)
    for test_input, expected_output in expected_data:

        def _callable(ansible_dir):
            actual = test_method(ansible_dir, test_input)
            print("\n###########  actual #############")
            print(actual)
            print("###########  ###### #############")
            assert actual == expected_output

        # add callable to module namespace
        setattr(
            sys.modules[__name__],
            f"test_inventory_name_to_inventory__{test_input}",
            _callable,
        )


generate_inventoryname_to_inventory_tests()

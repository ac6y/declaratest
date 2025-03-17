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
from . import data_handler

### domain-specific testing functions
from . import methods

from .methods import (
    all_groups,
    all_groupnames,
    groupname_to_hostnames,
    hostname_to_groupnames,
    inventoryname_to_inventory,
)

EXPECTED_DATA_DIR = files("sdf_ansible_pytest").joinpath("expected_data/")
ACTUAL_DATA_DIR = files("sdf_ansible_pytest").joinpath("actual_data/")

# names of TEST_METHODS list represent and must identically match:
# - methods.py function name
# - corresponding directory name under sdf_ansible_pytest/expected_data/

TEST_METHODS = [
    all_groups,
    all_groupnames,
    groupname_to_hostnames,
    hostname_to_groupnames,
    inventoryname_to_inventory,
]


def generate_test(
    method, test_input, expected_output, current_filename_index, actual_data_dir
):
    """
    Generate and return parametrized test method callable given a simple function.

    """

    #####################################################################################
    #  This is the actual test function. It will be given a name and added to the       #
    #  namespace of the module, test_ansible.py, where a pytest call will find it,      #
    #  and from which it can be used interactively from a python repl.                  #
    #####################################################################################
    def __callable(
        ansible_dir,
        actual_output_data_dir=actual_data_dir,
        output_filename_index=current_filename_index,
    ):
        f"""
        Test that {method.__name__} called with {test_input} results in expected output.
        Writes actual data to actual_output_data param, default {actual_data_dir}.
        To suppress writing of data, set actual_output_data_dir=None

        Parameters:
            ansible_dir (pytest_fixture):
                pytest fixture that sets env vars and yield a
                PosixPath to the ansible directory
            actual_output_data_dir (PosixPath):
                PosixPath to write actual output to (regardless whether it matches
                expected output.  To suppress writing output, set actual_output_data
                to None or False
            output_filename_index (int): default {current_filename_index}.  Files written will have
                filenames like <filename_index>.yaml 
        """
        # for interactive use, allow a string path
        ansible_dir = PosixPath(ansible_dir)
        actual_output = method(ansible_dir, test_input)
        print(
            f"\n########  actual output of {method.__name__}({repr(test_input)})##########"
        )
        # pprint.pprint(actual_output)
        print("###########  ###### #############")
        # write actual_dataset unless suppressed
        if actual_output_data_dir:
            actual_dataset = [(test_input, actual_output)]
            data_handler.dump_data_directory(
                actual_dataset,
                actual_output_data_dir,
                file_index=output_filename_index,
            )
            print(f"###### method: {method.__name__} ##########")
            print(f"###### test_input: {repr(test_input)} ##########")
            print(
                f"###### data written to {actual_output_data_dir}/{output_filename_index}.yaml"
            )
        assert actual_output == expected_output

    return __callable


# TODO allow specify json/yaml and formatting options per-method..
def generate_all_tests(
    expected_data_dir=EXPECTED_DATA_DIR, actual_data_dir=ACTUAL_DATA_DIR
):
    """
    Call generate_tests() for every method_name, to generate one test function for
    each method_name for each expected_data file under expected_data/<method_name>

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
    for method in TEST_METHODS:
        method_name = method.__name__

        actual_method_data_dir = ACTUAL_DATA_DIR / method_name
        expected_method_data_dir = EXPECTED_DATA_DIR / method_name
        expected_method_data = data_handler.load_data_directory(
            expected_method_data_dir
        )

        # starting index for prefix of actual output filenames like 0.yaml
        current_filename_index = 0
        for test_input, expected_output in expected_method_data:

            _callable = generate_test(
                method,
                test_input,
                expected_output,
                current_filename_index,
                actual_method_data_dir,
            )
            # set a usable callable name for interactive use and debugging failures
            # TODO need to revisit naming for non-string inputs
            callable_name = (
                f"test_dyn_{method_name}__{str(test_input).replace('.','_')}"
            )
            # add callable to module namespace
            setattr(sys.modules[__name__], callable_name, _callable)
            current_filename_index += 1


# actually generate the tests and add them to the namespace, where pytest will find them.
generate_all_tests(expected_data_dir=EXPECTED_DATA_DIR, actual_data_dir=ACTUAL_DATA_DIR)

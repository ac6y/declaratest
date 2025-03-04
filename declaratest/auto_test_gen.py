"""
Automated test generator functionality based on data structures provided by data_handler.py.
"""

### maybe we don't always want to make pytests.. - this would just be for annotation.
# import pytest

import sys
from pathlib import PosixPath
from collections.abc import Callable
from typing import List

from . import data_handler


class AutoTestGen:
    def __init__(
        # *pytest_fixtures: List,
        #        method: Callable = None,
        self,
        expected_data_dir: PosixPath = None,
        test_method_prefix: str = "test_auto",
    ):
        """
                Initialize an AutoTestGen instance with
                Provide any required pytest fixtures as args.

                kwarg required parameters:

        #            method (Callable[obj]->obj):
        #                the method to generate tests parametrized with (input,expected_output) tuples from
        #                data in the expected_data_directory.  The method must take a single input object
        #                and output an expected output object.
        #
                    expected_data_directory (PosixPath):
                        a directory path, (eg one under ./expected_data/) containing 1 or more yaml files

                kwarg optional parameter:
                    test_method_prefix (str): default: "test_auto".
                        A string with which the automatically generated test callable functions will be
                        named
        """
        # if not (method and expected_data_dir):
        if expected_data_dir is None:
            raise ValueError(
                "an expected_data_dir PosixPath (or string) kwarg is required"
            )
        self.expected_data_dir = expected_data_dir
        self.test_method_prefix = test_method_prefix

    def generate_tests(self, pytest_fixtures: List[str], method):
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
        # TODO just for testing
        return_dict = {}

        method_name = method.__name__
        data_dir = self.expected_data_dir / method_name
        test_method_prefix = self.test_method_prefix

        expected_data = data_handler.load_data_directory(data_dir)
        for test_input, expected_output in expected_data:

            def _callable(
                pytest_fixtures: List[str] = None, test_method: Callable = None
            ):
                f"""
                Test that {test_method} called with {test_input} results in expected output.

                Pass in any required pytest fixtures names (str) as positional args.

                Pass in the required test_method callable as a kwarg.

                kwarg required parameters:

                    test_method (Callable[obj]->obj):
                        the method to generate tests parametrized with (input,expected_output) tuples from
                        data in the expected_data_directory.  The method must take a single input object
                        and output an expected output object.
                """
                if test_method is None:
                    raise ValueError(
                        "an expected_data_dir PosixPath (or string) kwarg is required"
                    )

                fixtures = [
                    sys.modules[__name__][fixture] for fixture in pytest_fixtures
                ]
                actual_output = test_method(*fixtures, test_input)

                print(
                    "\n########  actual output of {test_method}({test_input})##########"
                )
                print(actual_output)
                print("###########  ###### #############")
                assert actual_output == expected_output

                # TODO
                # - finish namespace manipulation from within class method via pep-3155 (>=py3.3)
                # - determine best way to pass through pytest fixtures, eg
                #        - by ref after import conftest?
                #        - by name string ?
                #        - by obj ref after import conftest?
                #        - by magic pytest import reference like usual from within the generated
                #          callable (ie like the demo generator we're removing from test_ansible)?

                # https://peps.python.org/pep-3155/
                # __qualname__

                #            # add callable to module namespace
                #            setattr(
                #                sys.modules[__name__],
                #                f"{test_method_prefix}_{method_name}__{test_input}",
                #                _callable,
                #            )
                # TODO just for testing
                return_dict[f"{test_method_prefix}_{method_name}__{test_input}"] = (
                    _callable
                )

            # print(type(self).__qualname__)
            print(type(self).__qualname__)
            print(f"{test_method_prefix}_{method_name}__{test_input}")
            return return_dict

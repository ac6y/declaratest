"""
Automated test generator functionality based on data structures provided by data_handler.py.
"""

from pathlib import PosixPath
from collections.abc import Callable

from . import data_handler


class AutoTestGen:
    def __init__(
        *pytest_fixtures, method: Callable = None, expected_data_dir: PosixPath = None
    ):
        if not (method and expected_data_dir):
            raise ValueError("a method and expected_data_dir kwargs are required")
        self.method = method
        self.expected_data_dir = expected_data_dir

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
        data_dir = expected_data_dir / method_name

        expected_data = data_handler.load_data_directory(data_dir)
        for test_input, expected_output in expected_data:

            def _callable(*pytest_fixtures):
                f"""
                Test that {test_method} called with {test_input} results in expected output.
                """
                actual_output = test_method(*pytest_fixtures, test_input)
                print(
                    "\n########  actual output of {test_method}({test_input})##########"
                )
                print(actual_output)
                print("###########  ###### #############")
                assert actual_output == expected_output

            # add callable to module namespace
            setattr(
                sys.modules[__name__],
                f"test_dyn_{method_name}__{test_input}",
                _callable,
            )

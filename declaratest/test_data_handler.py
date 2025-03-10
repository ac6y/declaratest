"""
tests for data_loader.py to ensure test-data loader helper module itself works as expected
"""

from pathlib import PosixPath
import pytest
import pprint
import tempfile
import inspect

# module under test
from . import data_handler

TEST_DIRECTORY = PosixPath(__file__).parent / "data_handler_test_data/"


@pytest.fixture
def loader_test_data_dir():
    return TEST_DIRECTORY / "loader_test_data/"


@pytest.fixture
def dumper_test_data_expected_output_dir():
    return TEST_DIRECTORY / "dumper_test_data/" / "expected_output/"


@pytest.fixture
def dumper_test_data_actual_output_dir():
    return TEST_DIRECTORY / "dumper_test_data/" / "actual_output/"


@pytest.fixture
def test_data_structure():
    # express expected data structure represented by data in TEST_DIRECTORY
    return [
        (
            "test-input",
            {
                "test-output-item-dictionary": {"this": "is a dictionary"},
                "test-output-item-float": 3.14159,
                "test-output-item-multi-dimensional": {
                    "item-1": {
                        "sub-item-1": "foo",
                        "sub-item-2": {"sub-sub-item-1": "bar"},
                    }
                },
                "test-output-item-string": "this is a string",
            },
        ),
        (
            "test-input2",
            {
                "test2-output-item-dictionary": {"this2": "is a dictionary"},
                "test2-output-item-float": 3.14159,
                "test2-output-item-multi-dimensional": {
                    "item-1-2": {
                        "sub-item-1-2": "foo",
                        "sub-item-2-2": {"sub-sub-item-1-2": "bar"},
                    }
                },
                "test2-output-item-string": "this is a string",
            },
        ),
        (
            "test-json-input2",
            {
                "test2-json-output-item-dictionary": {"this2": "is a dictionary"},
                "test2-json-output-item-float": 3.14159,
                "test2-json-output-item-multi-dimensional": {
                    "item-1-2": {
                        "sub-item-1-2": "foo",
                        "sub-item-2-2": {"sub-sub-item-1-2": "bar"},
                    }
                },
                "test2-json-output-item-string": "this is a string",
            },
        ),
        (
            "test-json-input",
            {
                "test-json-output-item-dictionary": {"this": "is a dictionary"},
                "test-json-output-item-float": 3.14159,
                "test-json-output-item-multi-dimensional": {
                    "item-1": {
                        "sub-item-1": "foo",
                        "sub-item-2": {"sub-sub-item-1": "bar"},
                    }
                },
                "test-json-output-item-string": "this is a string",
            },
        ),
    ]


def test_load_data_directory(test_data_structure, loader_test_data_dir):
    """
    Test that load_data_directory call.
    Assert that call on test data directory with set of files results in
    expected list of data structures.
    """
    expected = test_data_structure
    actual = data_handler.load_data_directory(loader_test_data_dir)
    print("\n###########  actual #############")
    pprint.pprint(actual)
    print("###########  ###### #############")
    assert actual == expected


# TODO also test claimed behavior of dump_data_directory():
#
#        - If the path does not exist, the directory will be created
#        - behavior with format_options 'json', 'yaml'


def test_dump_data_directory_default_file_index(
    test_data_structure,
    dumper_test_data_expected_output_dir,
    dumper_test_data_actual_output_dir,
):
    """
    Test dump_data_directory call with list of data structures and no file_index specified.
    Assert that call results in directory being written with expected set of files.
    """
    # test_directory = PosixPath(tempfile.gettempdir())

    _test_method_name = inspect.currentframe().f_code.co_name

    expected_output_dir = dumper_test_data_expected_output_dir / _test_method_name
    actual_output_dir = dumper_test_data_actual_output_dir / _test_method_name

    ### Actual test call ###
    data_handler.dump_data_directory(test_data_structure, actual_output_dir)

    with open(expected_output_dir / "0.yaml", "r") as f:
        expected_test_file_0_yaml = f.read()
    with open(expected_output_dir / "1.yaml", "r") as f:
        expected_test_file_1_yaml = f.read()

    with open(actual_output_dir / "0.yaml", "r") as f:
        actual_test_file_0_yaml = f.read()
    with open(actual_output_dir / "1.yaml", "r") as f:
        actual_test_file_1_yaml = f.read()

    assert actual_test_file_0_yaml == expected_test_file_0_yaml
    assert actual_test_file_1_yaml == expected_test_file_1_yaml


def test_dump_data_directory_with_file_index_101(
    test_data_structure,
    dumper_test_data_expected_output_dir,
    dumper_test_data_actual_output_dir,
):
    """
    Test dump_data_directory call with list of data structures with param file_index=101.
    Assert that call results in directory being written with expected set of files.
    """
    _test_method_name = inspect.currentframe().f_code.co_name

    expected_output_dir = dumper_test_data_expected_output_dir / _test_method_name
    actual_output_dir = dumper_test_data_actual_output_dir / _test_method_name

    ### Actual test call ###
    data_handler.dump_data_directory(
        test_data_structure, actual_output_dir, file_index=101
    )

    with open(expected_output_dir / "101.yaml", "r") as f:
        expected_test_file_101_yaml = f.read()
    with open(expected_output_dir / "102.yaml", "r") as f:
        expected_test_file_102_yaml = f.read()

    with open(actual_output_dir / "101.yaml", "r") as f:
        actual_test_file_101_yaml = f.read()
    with open(actual_output_dir / "102.yaml", "r") as f:
        actual_test_file_102_yaml = f.read()

    print("\n###########  actual_test_file_101_yaml  #############")
    print(actual_test_file_101_yaml)
    print("###########  ###### #############")

    print("\n###########  actual_test_file_102_yaml  #############")
    print(actual_test_file_102_yaml)
    print("###########  ###### #############")

    assert actual_test_file_101_yaml == expected_test_file_101_yaml
    assert actual_test_file_102_yaml == expected_test_file_102_yaml

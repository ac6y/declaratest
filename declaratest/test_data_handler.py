"""
tests for data_loader.py to ensure test-data loader helper module itself works as expected
"""

from pathlib import PosixPath
import pytest
import pprint
import tempfile

# module under test
from . import data_handler

TEST_DIRECTORY = PosixPath(__file__).parent / "data_handler_test_data/"

# read in content of test data files
with open(TEST_DIRECTORY / "0.yaml", "r") as f:
    TEST_FILE_0_YAML = f.read()
with open(TEST_DIRECTORY / "1.yaml", "r") as f:
    TEST_FILE_1_YAML = f.read()

# express expected data structure represented by data in TEST_DIRECTORY
TEST_DATA_STRUCTURE = [
    (
        "test-input",
        {
            "test-output-item-dictionary": {"this": "is a dictionary"},
            "test-output-item-string": "this is a string",
            "test-output-item-float": 3.14159,
            "test-output-item-multi-dimensional": {
                "item-1": {
                    "sub-item-1": "foo",
                    "sub-item-2": {"sub-sub-item-1": "bar"},
                }
            },
        },
    ),
    (
        "test-input2",
        {
            "test2-output-item-dictionary": {"this2": "is a dictionary"},
            "test2-output-item-string": "this is a string",
            "test2-output-item-float": 3.14159,
            "test2-output-item-multi-dimensional": {
                "item-1-2": {
                    "sub-item-1-2": "foo",
                    "sub-item-2-2": {"sub-sub-item-1-2": "bar"},
                }
            },
        },
    ),
]


def test_load_data_directory():
    """
    Test that load_data_directory call.
    Assert that call on test data directory with set of files results in
    expected list of data structures.
    """
    expected = TEST_DATA_STRUCTURE
    actual = data_handler.load_data_directory(TEST_DIRECTORY)
    print("\n###########  actual #############")
    pprint.pprint(actual)
    print("###########  ###### #############")
    assert actual == expected


# TODO also test claimed behavior of dump_data_directory():
#
#        - If the path does not exist, the directory will be created
#        - behavior with format_options 'json', 'yaml'


@pytest.mark.xfail(
    reason="need to resolve data_handler.dump_data_directory() yaml representation format"
)
def test_dump_data_directory_with_file_index_101():
    """
    Test dump_data_directory call with list of data structures with param file_index=101.
    Assert that call results in directory being written with expected set of files.
    """
    test_data = TEST_DATA_STRUCTURE
    test_directory = PosixPath(tempfile.gettempdir())

    expected_test_file_101_yaml = TEST_FILE_0_YAML
    expected_test_file_102_yaml = TEST_FILE_1_YAML

    data_handler.dump_data_directory(test_data, test_directory)

    with open(test_directory / "101.yaml", "r") as f:
        actual_test_file_101_yaml = f.read()
    with open(test_directory / "102.yaml", "r") as f:
        actual_test_file_102_yaml = f.read()

    print("\n###########  actual_test_file_101_yaml  #############")
    pprint.pprint(actual_test_file_101_yaml)
    print("###########  ###### #############")

    print("\n###########  actual_test_file_102_yaml  #############")
    pprint.pprint(actual_test_file_102_yaml)
    print("###########  ###### #############")

    assert actual_test_file_101_yaml == expected_test_file_101_yaml
    assert actual_test_file_102_yaml == expected_test_file_102_yaml


@pytest.mark.xfail(
    reason="need to resolve data_handler.dump_data_directory() yaml representation format"
)
def test_dump_data_directory():
    """
    Test dump_data_directory call with list of data structures.
    Assert that call results in directory being written with expected set of files.
    """
    test_data = TEST_DATA_STRUCTURE
    test_directory = PosixPath(tempfile.gettempdir())

    expected_test_file_0_yaml = TEST_FILE_0_YAML
    expected_test_file_1_yaml = TEST_FILE_1_YAML

    data_handler.dump_data_directory(test_data, test_directory)

    with open(test_directory / "0.yaml", "r") as f:
        actual_test_file_0_yaml = f.read()
    with open(test_directory / "1.yaml", "r") as f:
        actual_test_file_1_yaml = f.read()

    print("\n###########  actual_test_file_0_yaml  #############")
    pprint.pprint(actual_test_file_0_yaml)
    print("###########  ###### #############")

    print("\n###########  actual_test_file_1_yaml  #############")
    pprint.pprint(actual_test_file_1_yaml)
    print("###########  ###### #############")

    assert actual_test_file_0_yaml == expected_test_file_0_yaml
    assert actual_test_file_1_yaml == expected_test_file_1_yaml

"""
tests for data_loader.py to ensure test-data loader helper module itself works as expected
"""

from pathlib import PosixPath
import pytest
import pprint

# module under test
from . import data_handler

TEST_DIRECTORY = PosixPath(__file__).parent / "data_handler_test_data/"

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


def test_dump_data_directory():
    """
    Test dump_data_directory call with list of data structures.
    Assert that call results in directory being written with expected set of files.
    """

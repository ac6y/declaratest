"""
tests for data_loader.py to ensure test-data loader helper module itself works as expected
"""

from pathlib import PosixPath
import pytest
import pprint

# module under test
from . import data_handler

TEST_DIRECTORY = PosixPath(__file__).parent / "data_handler_test_data/"


def test_load_data_directory():
    actual = data_handler.load_data_directory(TEST_DIRECTORY)
    print("actual:")
    pprint.pprint(actual)
    expected = [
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
        )
    ]
    assert actual == expected

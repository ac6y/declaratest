"""
tests for data_loader.py to ensure test-data loader helper module itself works as expected
"""

from contextlib import ExitStack
from pathlib import PosixPath
import pytest
import pprint
import tempfile
import inspect

# module under test
from . import data_handler

TEST_DIRECTORY = PosixPath(__file__).parent / "data_handler_test_data/"
PERSISTENT_TEST_OUTPUT_DIR = False


@pytest.fixture
def loader_test_data_dir():
    return TEST_DIRECTORY / "loader_test_data/"


@pytest.fixture
def dumper_test_data_expected_output_dir():
    return TEST_DIRECTORY / "dumper_test_data/" / "expected_output/"


@pytest.fixture
def dumper_test_data_actual_output_dir(tmpdir):
    """
    Switch between pytest's tmpdir (auto-deleted, per-test subdirs) and a
    *persistent* actual_output
    (beware that persistent actual_output not normally desireable, because files not
    actually written by a failing test case may still be found there!)
    """
    if PERSISTENT_TEST_OUTPUT_DIR:
        yield TEST_DIRECTORY / "dumper_test_data/" / "actual_output/"
    else:
        yield PosixPath(tmpdir)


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


def test_dump_data_directory_default_file_index_json_default(
    test_data_structure,
    dumper_test_data_expected_output_dir,
    dumper_test_data_actual_output_dir,
):
    """
    Test dump_data_directory call with list of data structures and no file_index specified.
    Tests default "json" format_option behavior.
    Assert that call results in directory being written with expected set of files.
    """
    # test_directory = PosixPath(tempfile.gettempdir())

    _test_method_name = inspect.currentframe().f_code.co_name

    expected_output_dir = dumper_test_data_expected_output_dir / _test_method_name
    actual_output_dir = dumper_test_data_actual_output_dir / _test_method_name

    ### Actual test call ###
    data_handler.dump_data_directory(test_data_structure, actual_output_dir)

    ### Note we assert identical actual text content, not just object equivalence
    # TODO cp full 4-file content to other expected dirs and tests;
    # load all programatically from a glob output, but not using our loader func so we
    # keep tests decoupled

    # load *everything*, as there should be *nothing* but expected data here
    # Note we load as full text to assert complete formatted content rather than object equiv

    expected_filepaths_sorted_list = sorted(list(expected_output_dir.glob("*")))
    actual_filepaths_sorted_list = sorted(list(actual_output_dir.glob("*")))

    expected_filenames_sorted_list = [
        path.name for path in expected_filepaths_sorted_list
    ]
    actual_filenames_sorted_list = [path.name for path in actual_filepaths_sorted_list]

    with ExitStack() as stack:
        expected_output_content = [
            stack.enter_context(open(f)).read() for f in expected_filepaths_sorted_list
        ]
    with ExitStack() as stack:
        actual_output_content = [
            stack.enter_context(open(f)).read() for f in actual_filepaths_sorted_list
        ]

    # Assert actual, expected ordered lists of textual file data content are exact match
    assert actual_output_content == expected_output_content

    # Assert actual, expected ordered lists of filenames found are exact match
    assert expected_filenames_sorted_list == actual_filenames_sorted_list

    with open(expected_output_dir / "0.json", "r") as f:
        expected_test_file_0_json = f.read()
    with open(expected_output_dir / "1.json", "r") as f:
        expected_test_file_1_json = f.read()
    with open(expected_output_dir / "2.json", "r") as f:
        expected_test_file_2_json = f.read()
    with open(expected_output_dir / "3.json", "r") as f:
        expected_test_file_3_json = f.read()

    with open(actual_output_dir / "0.json", "r") as f:
        actual_test_file_0_json = f.read()
    with open(actual_output_dir / "1.json", "r") as f:
        actual_test_file_1_json = f.read()
    with open(actual_output_dir / "2.json", "r") as f:
        actual_test_file_2_json = f.read()
    with open(actual_output_dir / "3.json", "r") as f:
        actual_test_file_3_json = f.read()

    assert actual_test_file_0_json == expected_test_file_0_json
    assert actual_test_file_1_json == expected_test_file_1_json
    assert actual_test_file_2_json == expected_test_file_2_json
    assert actual_test_file_3_json == expected_test_file_3_json


def test_dump_data_directory_with_file_index_101_json_default(
    test_data_structure,
    dumper_test_data_expected_output_dir,
    dumper_test_data_actual_output_dir,
):
    """
    Test dump_data_directory call with list of data structures with param file_index=101.
    Tests default "json" format_option behavior.
    Assert that call results in directory being written with expected set of files.
    """
    _test_method_name = inspect.currentframe().f_code.co_name

    expected_output_dir = dumper_test_data_expected_output_dir / _test_method_name
    actual_output_dir = dumper_test_data_actual_output_dir / _test_method_name

    ### Actual test call ###
    data_handler.dump_data_directory(
        test_data_structure, actual_output_dir, file_index=101
    )

    ### Note we assert identical actual text content, not just object equivalence
    with open(expected_output_dir / "101.json", "r") as f:
        expected_test_file_101_json = f.read()
    with open(expected_output_dir / "102.json", "r") as f:
        expected_test_file_102_json = f.read()

    with open(actual_output_dir / "101.json", "r") as f:
        actual_test_file_101_json = f.read()
    with open(actual_output_dir / "102.json", "r") as f:
        actual_test_file_102_json = f.read()

    print("\n###########  actual_test_file_101_json  #############")
    print(actual_test_file_101_json)
    print("###########  ###### #############")

    print("\n###########  actual_test_file_102_json  #############")
    print(actual_test_file_102_json)
    print("###########  ###### #############")

    assert actual_test_file_101_json == expected_test_file_101_json
    assert actual_test_file_102_json == expected_test_file_102_json


def test_dump_data_directory_default_file_index_yaml(
    test_data_structure,
    dumper_test_data_expected_output_dir,
    dumper_test_data_actual_output_dir,
):
    """
    Test dump_data_directory call with list of data structures and no file_index specified.
    Tests custom "yaml" format_option behavior.
    Assert that call results in directory being written with expected set of files.
    """
    # test_directory = PosixPath(tempfile.gettempdir())

    _test_method_name = inspect.currentframe().f_code.co_name

    expected_output_dir = dumper_test_data_expected_output_dir / _test_method_name
    actual_output_dir = dumper_test_data_actual_output_dir / _test_method_name

    ### Actual test call ###
    data_handler.dump_data_directory(
        test_data_structure, actual_output_dir, format_option="yaml"
    )

    ### Note we assert identical actual text content, not just object equivalence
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


def test_dump_data_directory_with_file_index_101_yaml(
    test_data_structure,
    dumper_test_data_expected_output_dir,
    dumper_test_data_actual_output_dir,
):
    """
    Test dump_data_directory call with list of data structures with param file_index=101.
    Tests custom "yaml" format_option behavior.
    Assert that call results in directory being written with expected set of files.
    Assert that call results in directory being written with expected set of files.
    """
    _test_method_name = inspect.currentframe().f_code.co_name

    expected_output_dir = dumper_test_data_expected_output_dir / _test_method_name
    actual_output_dir = dumper_test_data_actual_output_dir / _test_method_name

    ### Actual test call ###
    data_handler.dump_data_directory(
        test_data_structure, actual_output_dir, file_index=101, format_option="yaml"
    )

    ### Note we assert identical actual text content, not just object equivalence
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

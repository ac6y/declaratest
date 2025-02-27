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

### local helper modules
from . import data_loader
from . import methods

EXPECTED_DATA_DIR = files("sdf_ansible_pytest").joinpath("expected_data/")


### all_groupnames
# generate all_groupnames tests (this one is a singular test)
def generate_all_groupnames_tests():
    test_method = methods.all_groupnames
    data_dir = EXPECTED_DATA_DIR / "all_groupnames/"

    expected_data = data_loader.load_data_directory(data_dir)
    for test_input, expected_output in expected_data:

        def _callable(ansible_dir):
            # note in this particular test, test_input is always None
            assert (test_method(ansible_dir, test_input)) == expected_output

        # add callable to module namespace
        setattr(sys.modules[__name__], f"test_all_groupnames{test_input}", _callable)


# only creates a single test, unlike all the others).
generate_all_groupnames_tests()


### hostname_to_groupnames
# generate hostname_to_groupnames tests
def generate_hostname_to_groupnames_tests():
    test_method = methods.hostname_to_groupnames
    data_dir = EXPECTED_DATA_DIR / "hostname_to_groupnames/"

    expected_data = data_loader.load_data_directory(data_dir)
    for test_input, expected_output in expected_data:

        def _callable(ansible_dir):
            # note in this particular test, test_input is always None
            assert (test_method(ansible_dir, test_input)) == expected_output

        # add callable to module namespace
        setattr(
            sys.modules[__name__], f"test_hostname_to_groupnames{test_input}", _callable
        )


generate_hostname_to_groupnames_tests()


### inventoryname_to_inventory
def generate_inventoryname_to_inventory_tests():
    test_method = methods.inventoryname_to_inventory
    data_dir = EXPECTED_DATA_DIR / "inventoryname_to_inventory/"

    expected_data = data_loader.load_data_directory(data_dir)
    for test_input, expected_output in expected_data:

        def _callable(ansible_dir):
            # note in this particular test, test_input is always None
            assert (test_method(ansible_dir, test_input)) == expected_output

        # add callable to module namespace
        setattr(
            sys.modules[__name__], f"test_inventory_name_to_inventory{test_input}", _callable
        )


generate_inventoryname_to_inventory_tests()

#########################################################################
# prototype POC methods below will be replaced with auto-gen test methods
#########################################################################
#@pytest.mark.xfail(
#    reason="command may need correction: 'ansible <hostname> -m debug -a var=group_names'"
#)
#@pytest.mark.parametrize(
#    "hostname,expected_groups",
#    [
#        (
#            "sdfauthtest001",
#            (),
#        )
#    ],
#)
#def test_groups(ansible_dir, hostname, expected_groups):
#    """
#    Placeholder runner inventory fixture test
#    """
#    expected = expected_groups
#
#    # res = ansible_runner.interface.run_command(
#    #    executable_cmd="ansible",
#    #    private_data_dir=ansible_dir.as_posix(),
#    #    cmdline_args=[hostname, "-m debug", '-a "var=group_names"'],
#    # )
#
#    # TODO this fails until we get the right command
#    # actual = json.loads(res[0])
#    # we should be able to use ansible_runner though...
#
#    res: subprocess.CompletedProcess = subprocess.run(
#        ["ansible", hostname, "-m", "debug", "-a", "var=group_names"],
#        capture_output=True,
#        cwd=ansible_dir,
#    )
#
#    res.check_returncode()
#    actual = res.stdout
#    print(repr(actual))
#    assert actual == expected
#
#
#@pytest.mark.parametrize(
#    "inventory_name,expected_inventory",
#    [
#        (
#            "testing",
#            {
#                "_meta": {"hostvars": {}},
#                "all": {"children": ["testing", "testingauth", "ungrouped"]},
#                "testing": {
#                    "children": ["testingback", "testingcontainerd", "testinglb"]
#                },
#                "testingauth": {
#                    "hosts": [
#                        "sdfauthtest001.sdf.slac.stanford.edu",
#                        "sdfauthtest002.sdf.slac.stanford.edu",
#                        "sdfauthtest003.sdf.slac.stanford.edu",
#                        "sdfauthtest004.sdf.slac.stanford.edu",
#                        "sdfauthtest005.sdf.slac.stanford.edu",
#                    ]
#                },
#                "testingback": {
#                    "hosts": [
#                        "sdfbackend001.sdf.slac.stanford.edu",
#                        "sdfbackend002.sdf.slac.stanford.edu",
#                        "sdfbackend003.sdf.slac.stanford.edu",
#                    ]
#                },
#                "testinglb": {
#                    "hosts": [
#                        "sdflb001.sdf.slac.stanford.edu",
#                        "sdflb002.sdf.slac.stanford.edu",
#                    ]
#                },
#            },
#        )
#    ],
#)
#def test_inventory(ansible_dir, inventory_name, expected_inventory):
#    """
#    Placeholder runner inventory fixture test
#    """
#    expected = expected_inventory
#    inventories_path = ansible_dir / "inventories" / f"{inventory_name}.yml"
#    res = ansible_runner.interface.get_inventory(
#        "list",
#        # host=hostname,
#        private_data_dir=ansible_dir.as_posix(),
#        inventories=[inventories_path.as_posix()],
#    )
#
#    actual = json.loads(res[0])
#    pprint.pprint(actual)
#    assert actual == expected
#
#
#@pytest.mark.parametrize(
#    "groupname,expected_hosts",
#    [
#        (
#            "testing",
#            (
#                b"  hosts (5):\n"
#                b"    sdflb001.sdf.slac.stanford.edu\n"
#                b"    sdflb002.sdf.slac.stanford.edu\n"
#                b"    sdfbackend001.sdf.slac.stanford.edu\n"
#                b"    sdfbackend002.sdf.slac.stanford.edu\n"
#                b"    sdfbackend003.sdf.slac.stanford.edu\n"
#            ),
#        )
#    ],
#)
#def test_group_hostnames(ansible_dir, groupname, expected_hosts):
#    """
#    Test that a group contains expected set of hostnames.
#    """
#    expected = expected_hosts
#
#    #    res = ansible_runner.interface.run_command(
#    #        executable_cmd="ansible",
#    #        private_data_dir=ansible_dir.as_posix(),
#    #        cmdline_args=[groupname, "--list-hosts"],
#    #    )
#    # TODO this fails until we get the right command
#    # actual = json.loads(res[0])
#
#    # we should be able to use ansible_runner though...
#    res: subprocess.CompletedProcess = subprocess.run(
#        ["ansible", groupname, "--list-hosts"], capture_output=True, cwd=ansible_dir
#    )
#
#    res.check_returncode()
#
#    actual = res.stdout
#    print(repr(actual))
#    assert actual == expected

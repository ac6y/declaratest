"""
Ansible function calls for use by test methods
These should all be "pure functions" considering a simple input variable combined with the Ansible
configuration directory as their input, each having a consistent response data structure as output.

We may tweak the output data structure before finalizing them, at which point we will add function
output type hints.
"""

import json
import os
from pathlib import PosixPath
import subprocess
from types import NoneType
import ansible_runner


### helper functions ###


def extract_task_0_result(ansible_raw_json_output: str) -> object:
    """
    Parse raw Ansible json stdout and return only the first item of "tasks"l result list.

    Paramameters:
    ansible_json_output (str):
        Raw Ansible string representation of json object.
        Expected format matches the output of ansible binary calls when the env vars
            ANSIBLE_LOAD_CALLBACK_PLUGINS = "True"
            ANSIBLE_STDOUT_CALLBACK = "json"
            ANSIBLE_BIN_ANSIBLE_CALLBACKS= "True"
        have been set.

    Returns:
    decoded object:
        Object decoded from the first object of the list in the value of the "tasks" item from
        the first object in the value of the "plays" item.

        The object will generally be a dict or a list.
    """
    raw_obj_str = ansible_raw_json_output.decode()
    raw_obj = json.loads(raw_obj_str)
    ret_val = raw_obj["plays"][0]["tasks"][0]
    return ret_val


def recursively_sort_all_lists(data_dict: dict) -> dict:
    """
    Sorts recursively and modifies in-place all lists found in values of a dict or sub-dict values
    to eliminate issues caused by irrelevant nondeterministic ordering.

    The data_dict is modified in place.

    No value is returned.

    If Ansible is ever expected to return objects of depth > {sys.getrecursionlimit()},
    this will need to be re-implemented non-recursively, or sys.setrecursionlimit() will
    need to be set appropriately for the expected environment.

    On Python 3.12 on an iana node on 2025-03-04, sys.getrecursionlimit() == 3000.
    """
    for key, value in data_dict.items():
        if type(value) is list:
            data_dict[key] = sorted(value)
        if type(value) is dict:
            recursively_sort_all_lists(value)


def process_data_dict(data_dict: dict) -> dict:
    """
    Applies general required conditioning functions in-place to a dictionary such as that
    constructed from the response object decoded from json stdout of an ansible command.

    Functionality to correct non-deterministic behavior should be added here as needed,
    with a brief explanation of why it's required.

    Test methods defined below must invoke this themselves when needed to guarantee that
    they remain pure functions of the input parameter and the content of the ansible directory

    The data_dict is modified in place.

    No value is returned.

    Current functionality:
        - Convert all lists to sets (Ansible seems to return json arrays in
          nondetermistic ordering
    """
    recursively_sort_all_lists(data_dict)


##################################################################################################
### Define test methods that will be automatically parametrized with (input, expected_output)    #
### from data in expected_data/<test_method_name>/*.yaml                                         #
###                                                                                              #
### All methods must be pure (deterministic) functions of the content of the ansible_dir and     #
### their input parameter and their input parameter object(s)                                    #
##################################################################################################


def hostname_to_groupnames(ansible_dir: PosixPath, hostname: str):
    """
    Given an ansible directory and a hostname, output groupnames to which the hostname belongs.
    """
    res: subprocess.CompletedProcess = subprocess.run(
        ["ansible", hostname, "-m", "debug", "-a", "var=group_names"],
        capture_output=True,
        cwd=ansible_dir,
    )
    res.check_returncode()
    return_obj = extract_task_0_result(res.stdout)["hosts"]
    process_data_dict(return_obj)
    return return_obj


def groupname_to_hostnames(ansible_dir: PosixPath, groupname: str):
    """
    Given an ansible directory and a group name, output hostnames belonging to the group.
    """
    res: subprocess.CompletedProcess = subprocess.run(
        ["ansible", groupname, "--list-hosts"], capture_output=True, cwd=ansible_dir
    )
    res.check_returncode()
    ## TODO need to determine how best to get pure json from this command
    # return_obj = extract_task_0_result(res.stdout)
    # process_data_dict(return_obj)
    # return return_obj

    # Handle output as text for now until we determine how to get JSON obj instead
    return_string = res.stdout.decode()
    # TODO ansible seems to be returning in unsorted *and* nondeterministic order
    # and let's return a sorted list of lines for better json readability & test determinism.
    host_split = return_string.split(":")  # separate "hosts" title line
    # each host on separate line, sorted alphabetically, removing empty lines
    host_split[1] = [line for line in sorted(host_split[1].split("\n")) if line]
    return host_split


def all_groupnames(ansible_dir: PosixPath, input: NoneType = None):
    """
    Given no input, output all known group names.
    """
    if input:
        raise ValueError(
            "This all_groupnames method takes no input beyond the ansible_dir"
        )
    res: subprocess.CompletedProcess = subprocess.run(
        ["ansible", "localhost", "-m debug", "-a", "var=groups.keys()"],
        capture_output=True,
        cwd=ansible_dir,
    )
    res.check_returncode()
    return_obj = extract_task_0_result(res.stdout)["hosts"]["localhost"]
    process_data_dict(return_obj)
    return return_obj


def all_groups(ansible_dir: PosixPath, input: NoneType = None):
    """
    Given no input, output all known groups with membership.
    """
    if input:
        raise ValueError(
            "This all_groupnames method takes no input beyond the ansible_dir"
        )
    res: subprocess.CompletedProcess = subprocess.run(
        ["ansible", "localhost", "-m debug", "-a", "var=groups"],
        capture_output=True,
        cwd=ansible_dir,
    )
    res.check_returncode()
    return_obj = extract_task_0_result(res.stdout)["hosts"]["localhost"]
    process_data_dict(return_obj)
    return return_obj


# not sure this is useful or needed?  May not provide any more info than the inventory file itself.
def inventoryname_to_inventory(ansible_dir: PosixPath, inventory_file: str):
    """
    Given an ansible directory and an inventory name, output the inventory content.
    """
    inventories_path = ansible_dir / "inventories" / f"{inventory_file}"
    res = ansible_runner.interface.get_inventory(
        "list",
        # host=hostname,
        private_data_dir=ansible_dir.as_posix(),
        inventories=[inventories_path.as_posix()],
    )

    return_obj = json.loads(res[0])
    ## this returns lists of dicts which we don't want to try to sort
    ## unless order proves nondeterministic

    # order observed to be nondeterministic, generally stays the same when executed
    # repeatedly on a single machine, though.
    process_data_dict(return_obj)
    return return_obj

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
    return res.stdout.decode()


def groupname_to_hostnames(ansible_dir: PosixPath, groupname: str):
    """
    Given an ansible directory and a group name, output hostnames belonging to the group.
    """
    res: subprocess.CompletedProcess = subprocess.run(
        ["ansible", groupname, "--list-hosts"], capture_output=True, cwd=ansible_dir
    )
    res.check_returncode()
    return res.stdout.decode()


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
    return res.stdout.decode()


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
    return res.stdout.decode()


# not sure this is useful or needed?  May not provide any more info than the inventory file itself.
def inventoryname_to_inventory(ansible_dir: PosixPath, inventory_name: str):
    """
    Given an ansible directory and an inventory name, output the inventory content.
    """
    inventories_path = ansible_dir / "inventories" / f"{inventory_name}.yml"
    res = ansible_runner.interface.get_inventory(
        "list",
        # host=hostname,
        private_data_dir=ansible_dir.as_posix(),
        inventories=[inventories_path.as_posix()],
    )

    return json.loads(res[0])

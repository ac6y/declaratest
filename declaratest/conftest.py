"""
conftest for test_ansible.py
"""

import ansible_runner
from pathlib import PosixPath
import os
import pytest

ANSIBLE_DIR_PATH = (
    os.environ.get("ANSIBLE_DIR_PATH") or PosixPath(__file__).parent.parent
)
ANSIBLE_CONFIG_PATH = ANSIBLE_DIR_PATH / "ansible.cfg"


@pytest.fixture()
def ansible_dir() -> PosixPath:
    """
    Fixture: Main ansible root directory
    """
    # set Ansible callback env vars to produce pure json on stdout
    os.environ["ANSIBLE_LOAD_CALLBACK_PLUGINS"] = "True"
    os.environ["ANSIBLE_STDOUT_CALLBACK"] = "json"
    os.environ["ANSIBLE_BIN_ANSIBLE_CALLBACKS"] = "True"
    return ANSIBLE_DIR_PATH


@pytest.fixture(name="ansible_config", scope="module")
def ansible_config() -> tuple:
    """
    Fixture: ansible config
    """
    ansible_conf = ansible_runner.get_ansible_config(
        config_file=ANSIBLE_CONFIG_PATH.as_posix(), action="dump"
    )
    yield ansible_conf


@pytest.fixture(scope="module")
def runner_config() -> ansible_runner.config.runner.RunnerConfig:
    """
    Fixture: ansible runner config
    """
    rc = ansible_runner.config.runner.RunnerConfig(ANSIBLE_DIR_PATH.as_posix())
    yield rc


@pytest.fixture(scope="module")
def runner() -> ansible_runner.runner.Runner:
    """
    Fixture: ansible Runner
    """
    r = ansible_runner.runner.Runner(config=runner_config)
    yield r

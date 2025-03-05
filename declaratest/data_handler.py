"""
Data handling functions to load and dump expected data structures for Ansible tests
which are organized by test method type, and are:
* represented by data files under ./expected_data/<test_type>/
* used to parameterize or dynamically generated pytest methods in test_ansible.py, leveraging the
  matching ansible method in methods.py to generate actual output data to compare with the expected data.
"""

from contextlib import ExitStack
import os
from pathlib import Path, PosixPath
import yaml


def load_data_directory(data_directory: PosixPath) -> list[tuple]:
    """
    Loads data from *.yaml files found under `data_directory`.

    # TODO consider supporting filters, such as a list of specific filenames to load

    Parameters:
    data_directory (PosixPath):
        a directory path, (eg one under ./expected_data/) containing 1 or more yaml files
        representing input expected output data for test parametrization.
        A path-like string supported.

        Notes:
        - The files must  have suffix `.yaml`
        - The files must contain valid yaml
        - The files must represent a mapping with two keys:
            - "input"
            - "expected_output"
        - The value mapped by the "input" key will generally be a string, but this is not required.
        - The value mapped by "expected_output" key will generally represent a multidimensional
          python dictionary, where every key in the dictionary is a string and every value in
          the dictionary is a standard python object.

          The value is not *required* to be a dictionary, however, and may in some cases represent
          a simple python type such as an integer or string, or a list of simple objects.

        - The file names (besides the required `.yaml` suffix) will be irrelevantrder.

        - yaml file syntax:
          For ease of understanding and ease of use, we will probably aim for yaml representations
          in which the objects that define python dictionaries (ie most of the values mapped by
          "output" keys) are represented in their json compatible yaml syntax, as the json form
          of yaml is most visually similar and recognizably representative of a python dict, while
          the yaml format representing top level 'input' and 'expected_output' keeps the overall
          file a bit more readable.

          The precise yaml syntax used may vary depending on needs and user feedback,.

    Returns:
    list:
        a list of 2-tuples: (input, output)

        Notes:
        - each tuple will contain the python objects represented by the values mapped by the
          "input" and "output" keys expressed dictionary defined by one individual file found
          under the PosixPath supplied by the input.

        - The order of the list returned representing their content will not be guaranteed, but
          will likely simply follow the glob output listing order for the directory supplied.

    """
    # just be nice and support path strings etc too
    data_directory = PosixPath(data_directory)

    with ExitStack() as stack:
        files = [
            yaml.safe_load(stack.enter_context(open(filename)))
            for filename in list(data_directory.glob("*.yaml"))
        ]

    return [(f["input"], f["output"]) for f in files]


def dump_data_directory(
    data_set: list[tuple], data_directory: PosixPath, file_index=0
) -> None:
    """
    Inverse of load_data_directory function.  Formats and writes yaml files as described in
    load_data_directory.__docstring__ given a list of 2-tuples of form (input, output)

    Parameters:
    data_set (list[tuple]): list of 2-tuples as described in load_data_directory.__docstring__
    data_directory (PosixPath): PosixPath of directory to write to.
        - If the path does not exist, the directory will be created
    file_index (int): default 0.  Files written will have filenames like 0.yaml starting at the
        provided index.

    Writes files to data_directory/{n}.yaml where {n} starts at 0 and increments per item
    in data_set.

    TODO: If output  is a data structure, write it represented in pretty-printt format

    Returns: None

    """
    # just be nice and support path strings etc too
    data_directory = PosixPath(data_directory)
    data_directory.mkdir(parents=True, exist_ok=True)

    with ExitStack() as stack:
        i = file_index
        for input, output in data_set:
            yaml_data = {"input": input, "output": output}
            yaml.dump(
                yaml_data, stack.enter_context(open(data_directory / f"{i}.yaml", "wt"))
            )
            i += 1

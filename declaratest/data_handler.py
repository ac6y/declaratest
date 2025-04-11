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
import json

# TODO define dataclass or pydantic class for each data structure used in inputs and outputs
# for these functions


def load_data_directory(data_directory: PosixPath) -> list[tuple]:
    """
    Loads data from *.yaml and *.json files found under `data_directory`.

    # TODO consider supporting filters, such as a list of specific filenames to load

    Parameters:
    data_directory (PosixPath):
        a directory path, (eg one under ./expected_data/) containing 1 or more yaml files
        representing input expected output data for test parametrization.
        A path-like string supported.

        Notes:
        - The files must  have suffix `.yaml` or `.json`
        - The files must contain valid yaml or json according to filename suffix.
        - The files must represent a mapping with two keys:
            - "input"
            - "expected_output"
        - The value mapped by the "input" key will generally be a string, but this is not required.
          The python object represented by the serialized data is intended to be passed unchanged
          as a the generalized test method input parameter.
        - The value mapped by "expected_output" key will generally represent a multidimensional
          python dictionary, where every key in the dictionary is a string and every value in
          the dictionary is a standard python object.

          The value is not *required* to be a dictionary, however, and may in some cases represent
          a simple python type such as an integer or string, or a list of simple objects.

        - The file names (besides the required `.yaml` or `.json` suffix) will be irrelevant.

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

        - The order of the list returned representing is ordered by filename to help attain
          matching indices for actual_data output.

        - We might want to consider preserving filenames explicitly, as well, and/or providing
          the option for auto-naming by input string when a method supports it (eg during
          data bootstrapping).

    """
    # just be nice and support path strings etc too
    data_directory = PosixPath(data_directory)

    # sort all files alphabetically so we can load and dump datasets easily in same order
    all_filenames = sorted(
        list(data_directory.glob("*.json")) + list(data_directory.glob("*.yaml"))
    )

    with ExitStack() as stack:
        all_files = [
            yaml.safe_load(stack.enter_context(open(filename)))
            for filename in all_filenames
        ]

    return [(f["input"], f["output"]) for f in all_files]


def dump_data_directory(
    data_set: list[tuple], data_directory: PosixPath, file_index=0, format_option="json"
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
    format_option (str): default 'json'.  Specify 'yaml' for regular yaml output.  We may
        add additional options or formatter functions depending on needs/use-cases as described
        below

    Writes files to data_directory/{n}.yaml where {n} starts at 0 and increments per item
    in data_set.

    TODO: If output  is a data structure, write it represented in pretty-printt format
    TODO: Decide if we want a pure yaml format of some style, pure json, or if there's
          a need for the fancier format considered initially (where primary keys are yaml
          and multi-dimensional return objects are expressed in json compatible format)
          We may no longer need this since we decided to standardize on using json callbacks
          for all ansible calls, which should eliminate the need for representing large string
          blocks in a readable format, which was one of the use cases for the fancy format.
    TODO: We might want to consider preserving filenames explicitly, as well, and/or providing
          the option for auto-naming by input string when a method supports it (eg during
          data bootstrapping).

    Returns: None

    """
    # just be nice and support path strings etc too
    data_directory = PosixPath(data_directory)
    data_directory.mkdir(parents=True, exist_ok=True)

    with ExitStack() as stack:
        i = file_index
        for input, output in data_set:
            yaml_data = {"input": input, "output": output}

            if format_option == "json":
                json.dump(
                    yaml_data,
                    stack.enter_context(
                        open(data_directory / f"{str(i).zfill(4)}.json", "wt")
                    ),
                    sort_keys=True,
                    indent=4,
                )

            elif format_option == "yaml":
                yaml.safe_dump(
                    yaml_data,
                    stack.enter_context(
                        open(data_directory / f"{str(i).zfill(4)}.yaml", "wt")
                    ),
                    sort_keys=True,
                )
            i += 1


################################################################################
# higher level data handling utilities to be invoked by Makefile eg for
# bootstrapping data input set directory trees.
################################################################################
def bootstrap_expected_data(
    method_inventory_file: PosixPath, output_dir: PosixPath
) -> str:
    """
    Params:

    method_inventory_file (PosixPath) - the json or yaml inventory file representing a list of
    dictionaries of the form:
        [
            {
                "method_name": <method_name>,
                "method_inputs": ["input1", "input2"....]
            },
            ...
        ]

    output_dir (PosixPath) - the directory to write bootstrapped expected_data directory.  One
        file of the form {"input":<input_object>, "expected_output":<expected_output_object>} will
        be written in a directory <output_dir>/<method_name>/<N>.yaml where N increments from

            TODO (pass through file_index or just default to  0)

       for each input value found in each list of method_name[input] represented by values
       of the method_name key found in the method_inventory dict.

    TODO: We might want to consider preserving filenames explicitly, as well, and/or providing
          the option for auto-naming by input string when a method supports it (eg during
          data bootstrapping).


    """
    with open(method_inventory_file) as f:
        method_inventory_list = yaml.safe_load(f)

    method_inventory_dict = load_method_inventory(method_inventory_list)

    for method_name, method_data_set in method_inventory_dict.items():
        # TODO we sort the method inputs here, but if we create inputs that aren't
        # sortable objects, we will need to support a way to specify the sort order
        # or, we can make sure to create method_inventory.json itself in the desired order
        dump_data_directory(sorted(method_data_set), f"{output_dir}/{method_name}")


def load_method_inventory(method_inventory_list: list[dict]) -> dict:
    """
    Given a method_inventory_list  as represented by a method_inventory.yaml file,
    which is of the form:
    [
        {
            "method_name": <method_name>,
            "method_inputs": ["input1", "input2"....]
        },
        ...
    ]
    output a dict of form
    {
        <method_name>:
        [
            ("input1", None),
            ("input2", None)...
        ]
    }
    for each input in each method of the method_inventory_dict.

    Each value of this dict is an appropriate data structure to use as a `data_set`
    input to dump_data_directory(), to bootstrap input files with null expected_output
    ready to run to generate actual_output that can be used to boostrap an intial expected_output
    directory tree.

    Intended to be used as helper for bootstrap_expected_data().

    TODO: We might want to consider preserving filenames explicitly, as well, and/or providing
          the option for auto-naming by input string when a method supports it (eg during
          data bootstrapping).

    """
    output_data_dict = {
        method["method_name"]: [(input, None) for input in method["method_inputs"]]
        for method in method_inventory_list
    }
    return output_data_dict

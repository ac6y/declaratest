#!/usr/bin/env python

import click
import data_handler


@click.command(no_args_is_help=True)
@click.option(
    "-f",
    "--method_inventory_file",
    type=click.Path(),
    help="Path to method inventory file",
)
@click.option(
    "-d",
    "--output_directory",
    type=click.Path(),
    help="Path to desired output_directory.  Note existing files will be overwritten!  If the path doesn't exist, the directory will be created",
)
def write_bootstrapped_expected_data_directory(method_inventory_file, output_directory):
    data_handler.bootstrap_expected_data(method_inventory_file, output_directory)


if __name__ == "__main__":
    write_bootstrapped_expected_data_directory()

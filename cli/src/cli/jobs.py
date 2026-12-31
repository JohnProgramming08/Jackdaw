import logging
import os
import shutil
from pathlib import Path

import typer
from rich import print
from rich.panel import Panel
from rich.table import Table

from cli.helpers.jobs import format_differences, get_job_path, parse_job_file

jobs_app = typer.Typer()
base_dir = os.path.join(Path.cwd(), ".jackdaw/")
jobs_dir = os.path.join(base_dir, "jobs/")
logger = logging.getLogger("cli")


@jobs_app.command()
def create_job(path: Path):
    """
    Create a job using the metadata stored in a jackdaw.yaml file.
    The path should point to the jackdaw.yaml file.
    """
    try:
        job_data = parse_job_file(path)
    except (ValueError, OSError, KeyError, FileNotFoundError):
        return

    # Set up the job directory
    job_dir = os.path.join(jobs_dir, job_data.name + "/", job_data.version + "/")
    if os.path.exists(job_dir):
        shutil.rmtree(job_dir)
    if not os.path.exists(os.path.join(jobs_dir, job_data.name + "/")):
        os.makedirs(os.path.join(jobs_dir, job_data.name + "/"))
    os.makedirs(job_dir)

    # Copy relevant files to the job directory
    shutil.copyfile(path, os.path.join(job_dir, "jackdaw.yml"))
    shutil.copyfile(
        job_data.entrypoint, os.path.join(job_dir, job_data.entrypoint.name)
    )
    if job_data.runtime_dependencies is not None:
        shutil.copyfile(
            job_data.runtime_dependencies,
            os.path.join(job_dir, job_data.runtime_dependencies.name),
        )

    print("[green]The jackdaw job has been created.[/green]")


@jobs_app.command()
def get_jobs():
    """
    Get summaries of all jobs currently stored by jackdaw.
    """
    if not os.path.exists(base_dir):
        print("[red]Jackdaw project not initialized![/red]")
        return
    if not os.path.exists(jobs_dir):
        print("[red]Jackdaw jobs directory does not exist![/red]")
        return
    jobs = os.listdir(jobs_dir)

    table = Table("Name", "Versions")
    for job_name in jobs:
        job_dir = os.path.join(jobs_dir, job_name + "/")
        versions = os.listdir(job_dir)
        table.add_row(job_name, ", ".join(versions))

    print(table)


@jobs_app.command()
def delete_job(name: str, version: str | None = None):
    """
    Delete a specific job.
    If version is not specified then all versions will be deleted.
    """
    try:
        job_dir = get_job_path(name, version)
    except FileNotFoundError:
        return

    shutil.rmtree(job_dir)
    if version is not None:
        message = f"Job {name} {version} has been deleted."
    else:
        message = f"Job {name} has been deleted."

    print(f"[green]{message}")


@jobs_app.command()
def get_job_details(name: str, version: str | None = None):
    """
    Get all of the metadata stored by jackdaw about a specific job.
    Defaults to the latest version.
    """
    try:
        job_dir = get_job_path(name, version)
        if version is None:
            versions = os.listdir(job_dir)
            versions.sort(reverse=True)
            job_dir = os.path.join(job_dir, versions[0])
    except FileNotFoundError:
        return

    with open(os.path.join(job_dir, "jackdaw.yml"), "r") as file:
        print(Panel(file.read()))


@jobs_app.command()
def compare_versions(name: str, version1: str, version2: str):
    """
    Show the differences between each version of a given job.
    """
    job_dir1 = get_job_path(name, version1)
    job_file1 = os.path.join(job_dir1, "jackdaw.yml")
    job_dir2 = get_job_path(name, version2)
    job_file2 = os.path.join(job_dir2, "jackdaw.yml")

    if not os.path.exists(base_dir):
        print("[red]Jackdaw project not initialized![/red]")
        return
    elif not os.path.exists(job_dir1):
        print(f"[red]Job {name} {version1} does not exist.")
        logger.error(f"Failed to compare jobs: {name} {version1} and {name} {version2}")
        return
    elif not os.path.exists(job_dir2):
        print(f"[red]Job {name} {version2} does not exist.")
        logger.error(f"Failed to compare jobs: {name} {version1} and {name} {version2}")
        return

    # Get the config of each version
    try:
        with open(job_file1, "r") as file:
            config1 = file.read()
        with open(job_file2, "r") as file:
            config2 = file.read()
    except OSError:
        print(f"[red]Failed to load config files of {name}.")
        logger.error(f"Failed to load the config files of {name}")
        return

    # Get the script of each version
    script_path1 = os.path.join(
        job_dir1, parse_job_file(Path(job_file1)).entrypoint.name
    )
    script_path2 = os.path.join(
        job_dir2, parse_job_file(Path(job_file2)).entrypoint.name
    )
    try:
        with open(script_path1, "r") as file:
            script1 = file.read()
        with open(script_path2, "r") as file:
            script2 = file.read()
    except OSError:
        print(f"[red]Entrypoint of {name} is unreachable.")
        logger.error(f"Failed to reach entrypoint of {name}")
        return

    table = Table.grid(expand=True)
    table.add_column(ratio=1)
    table.add_column(ratio=1)

    config1, config2 = format_differences(config1, config2)
    script1, script2 = format_differences(script1, script2)

    table.add_row(
        Panel(config1, title=f"{version1} Config"),
        Panel(config2, title=f"{version2} Config"),
    )
    table.add_row(
        Panel(script1, title=f"{version1} Script"),
        Panel(script2, title=f"{version2} Script"),
    )

    print(table)

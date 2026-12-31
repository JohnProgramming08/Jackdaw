import logging
import os
import shutil
from pathlib import Path

import typer
from rich import print
from rich.panel import Panel
from rich.table import Table

from cli.helpers.jobs import (
    differences_table,
    get_job_path,
    get_raw_job_config,
    get_raw_job_script,
    parse_job_file,
)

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

    # Ensure relevant files exist
    if not os.path.exists(os.path.join(Path.cwd(), job_data.entrypoint)):
        print("[red]Invalid entrypoint to job.")
        logger.error("Failed creating a job, invalid entrypoint")
        return
    if job_data.runtime_dependencies is not None and not os.path.exists(
        os.path.join(Path.cwd(), job_data.runtime_dependencies)
    ):
        print("[red]Invalid dependencies file")
        logger.error("Failed creating a job, invalid dependencies file")
        return

    if (
        not job_data.name
        or not job_data.version
        or Path(job_data.name).parent != Path(".")
        or job_data.name in (".", "..")
        or Path(job_data.version).parent != Path(".")
        or job_data.version in (".", "..")
    ):
        print("[red]Job name and version must be single path components.[/red]")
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
    if version is not None and len(os.listdir(Path(job_dir).parent)) == 0:
        os.rmdir(Path(job_dir).parent)

    if version is not None:
        message = f"Job {name} {version} has been deleted."
    else:
        message = f"Job {name} has been deleted."

    print(f"[green]{message}")


@jobs_app.command()
def get_job_details(name: str, version: str | None = None):
    """
    Get all of the metadata stored by jackdaw about a specific job.
    Defaults to the lexicographically latest version.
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
    try:
        job_dir1 = Path(get_job_path(name, version1))
        job_dir2 = Path(get_job_path(name, version2))
        config1 = get_raw_job_config(job_dir1)
        config2 = get_raw_job_config(job_dir2)
        script1 = get_raw_job_script(job_dir1)
        script2 = get_raw_job_script(job_dir2)
    except (FileNotFoundError, OSError):
        return

    print(differences_table([config1, config2, script1, script2], (version1, version2)))

import logging
import os
import shutil
from pathlib import Path

import typer
from rich import print
from rich.panel import Panel
from rich.table import Table

from cli.constants import BASE_DIR, ERRORS, JOBS_DIR, LOGS_DIR
from cli.helpers.jobs import (
    differences_table,
    get_job_path,
    get_raw_job_config,
    get_raw_job_script,
    parse_job_file,
    setup_job_directory,
    validate_job_config,
)

jobs_app = typer.Typer()
logger = logging.getLogger("cli")


@jobs_app.command()
def create_job(path: Path):
    """
    Create a job using the metadata stored in a yaml file.
    You cannot create a job version that already exists.
    """
    if os.path.exists(LOGS_DIR):
        logger.debug(f"create_job(path: {path})")

    try:
        job_data = parse_job_file(path)
    except (ValueError, OSError, KeyError, FileNotFoundError):
        raise typer.Exit(code=1)

    try:
        validate_job_config(job_data, path)
    except (ValueError, FileNotFoundError) as e:
        logger.error(f"Failed creating a jackdaw job: {e}")
        raise typer.Exit(code=1)

    setup_job_directory(job_data, path)

    logger.info(f"Jackdaw job {job_data.name} {job_data.version} created")
    print(f"[green]The {job_data.name} {job_data.version} job has been created.")


@jobs_app.command()
def get_jobs():
    """
    Get summaries of all jobs currently stored by jackdaw.
    """
    if os.path.exists(LOGS_DIR):
        logger.debug("get_jobs()")

    if not os.path.exists(BASE_DIR):
        print(ERRORS.JACKDAW_UNINITIALISED)
        raise typer.Exit(code=1)
    if not os.path.exists(JOBS_DIR):
        print(ERRORS.NO_JOBS_DIRECTORY)
        if os.path.exists(LOGS_DIR):
            logger.error("failed getting job summaries: no job directory")
        raise typer.Exit(code=1)
    jobs = os.listdir(JOBS_DIR)

    table = Table("Name", "Versions")
    for job_name in jobs:
        job_dir = os.path.join(JOBS_DIR, job_name)
        versions = os.listdir(job_dir)
        table.add_row(job_name, ", ".join(versions))

    logger.info("All jackdaw jobs listed")
    print(table)


@jobs_app.command()
def delete_job(name: str, version: str | None = None):
    """
    Delete a specific job.
    If version is not specified then all versions will be deleted.
    """
    if os.path.exists(LOGS_DIR):
        logger.debug(f"delete_job(name: {name}, version: {version})")

    try:
        job_dir = get_job_path(name, version)
    except FileNotFoundError:
        raise typer.Exit(code=1)

    shutil.rmtree(job_dir)
    if version is not None and len(os.listdir(Path(job_dir).parent)) == 0:
        os.rmdir(Path(job_dir).parent)

    if version is not None:
        message = f"Job {name} {version} has been deleted."
    else:
        message = f"Job {name} has been deleted."

    logger.info(f"Jackdaw job {name} {version} deleted")
    print(f"[green]{message}")


@jobs_app.command()
def get_job_details(name: str, version: str | None = None):
    """
    Get all of the metadata stored by jackdaw about a specific job.
    Defaults to the lexicographically latest version.
    """
    if os.path.exists(LOGS_DIR):
        logger.debug(f"get_job_details(name: {name}, version: {version})")

    try:
        job_dir = get_job_path(name, version)
        if version is None:
            versions = os.listdir(job_dir)
            versions.sort(reverse=True)
            job_dir = os.path.join(job_dir, versions[0])
    except FileNotFoundError:
        raise typer.Exit(code=1)

    with open(os.path.join(job_dir, "config.yml"), "r") as file:
        print(Panel(file.read()))

    logger.info(f"Job {name} {version} details accessed")


@jobs_app.command()
def compare_versions(name: str, version1: str, version2: str):
    """
    Show the differences between each version of a given job.
    """
    if os.path.exists(LOGS_DIR):
        logger.debug(
            f"compare_versions(name: {name}, version1: {version1}, version2: {version2})"
        )

    try:
        job_dir1 = Path(get_job_path(name, version1))
        job_dir2 = Path(get_job_path(name, version2))
        config1 = get_raw_job_config(job_dir1)
        config2 = get_raw_job_config(job_dir2)
        script1 = get_raw_job_script(job_dir1)
        script2 = get_raw_job_script(job_dir2)
    except (FileNotFoundError, OSError):
        raise typer.Exit(code=1)

    logger.info(f"Comparison table made for job {name}: {version1}, {version2}")
    print(differences_table([config1, config2, script1, script2], (version1, version2)))

import logging
import os
import shutil
from pathlib import Path

import typer
from rich import print
from rich.table import Table

from cli.helpers.jobs import parse_job_file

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
    # Ensure the jackdaw prjoect is correctly initialized
    if not os.path.exists(base_dir):
        print("[red]Jackdaw project not initialized![/red]")
        return
    if not os.path.exists(jobs_dir):
        print("[red]Jackdaw jobs directory does not exist![/red]")
        return

    jobs = os.listdir(jobs_dir)
    try:
        job_dir = os.path.join(jobs_dir, jobs[jobs.index(name)])
    except ValueError:
        print(f"[red]A job of name: {name} does not exist.")
        logger.error(f"Failed to delete job: {name}")
        return

    if version is not None:
        version_dir = os.path.join(job_dir, version)
        if not os.path.exists(version_dir):
            print(f"[red]Job {name} {version} does not exist.")
            logger.error(f"Failed to delete job: {name} {version}")
            return

        shutil.rmtree(os.path.join(job_dir, version))
        message = f"Job {name} {version} has been deleted."
    else:
        shutil.rmtree(job_dir)
        message = f"Job {name} has been deleted."

    print(f"[green]{message}")


@jobs_app.command()
def get_job_details(name: str, version: str | None = None):
    """
    Get all of the metadata stored by jackdaw about a specific job.
    """
    raise NotImplementedError

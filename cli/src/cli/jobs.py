from pathlib import Path

import typer

jobs_app = typer.Typer()


@jobs_app.command()
def create_job(path: Path):
    """
    Create a job using the metadata stored in a jackdaw.yaml file.
    The path should point to the jackdaw.yaml file.
    """
    raise NotImplementedError


@jobs_app.command()
def get_jobs():
    """
    Get summaries of all jobs currently stored by jackdaw.
    """
    raise NotImplementedError


@jobs_app.command()
def delete_job(name: str, version: str | None = None):
    """
    Delete a specific job.
    If version is not specified then the latest version will be deleted.
    """
    raise NotImplementedError


@jobs_app.command()
def get_job_details(name: str, version: str | None = None):
    """
    Get all of the metadata stored by jackdaw about a specific job.
    """
    raise NotImplementedError

import random
import logging
import os
import shutil
from enum import Enum
from pathlib import Path
from typing import Any

import yaml
from cli.constants import BASE_DIR, ERRORS, LOGS_DIR, JOBS_DIR
from pydantic import BaseModel
from rich import print
from rich.panel import Panel
from rich.table import Table

logger = logging.getLogger("cli")


class RuntimeType(Enum):
    PYTHON = "python"


class JobData(BaseModel):
    name: str
    version: str
    description: str

    runtime_type: RuntimeType
    runtime_version: str
    runtime_dependencies: Path | None = None

    entrypoint: Path
    args: list | None
    timeout_seconds: int

    max_retries: int
    retry_delay_seconds: int


def parse_job_file(path: Path) -> JobData:
    """
    Parse a given yaml job file and return all of the job metadata.
    """
    # Ensure necessary paths exist
    if not os.path.exists(BASE_DIR):
        print(ERRORS.JACKDAW_UNINITIALISED)
        raise FileNotFoundError
    elif not os.path.exists(JOBS_DIR):
        print(ERRORS.NO_JOBS_DIRECTORY)
        if os.path.exists(LOGS_DIR):
            logger.error("Failed job config file parsing: No jackdaw jobs directory")
        raise FileNotFoundError
    elif not os.path.isfile(path):
        print("[red]The given path to the job config file does not exist!")
        logger.error("Failed job config file parsing: Job config path invalid")
        raise FileNotFoundError
    elif path.name.split(".")[-1] not in ["yml", "yaml"]:
        print("[red]The given job config file is not in yaml format!")
        logger.error("Failed job config file parsing: File is not in yaml format")
        raise ValueError

    # Parse the confirmed yaml file
    try:
        with open(path, "r") as file:
            data: dict[str, Any] = yaml.safe_load(file)

        return JobData(
            name=data["name"],
            version=data["version"],
            description=data["description"],
            runtime_type=RuntimeType(data["runtime"]["type"]),
            runtime_version=data["runtime"]["version"],
            runtime_dependencies=data["runtime"].get("dependencies"),
            entrypoint=data["entrypoint"],
            args=data.get("args"),
            timeout_seconds=data["timeout_seconds"],
            max_retries=data["retry"]["max_retries"],
            retry_delay_seconds=data["retry"]["delay_seconds"],
        )

    except (KeyError, TypeError, yaml.YAMLError) as e:
        print("[red]The yaml file provided is not correct.")
        logger.error(f"Failed to parse job config file: {e}")
        raise KeyError

    except OSError as e:
        print("[red]There was an error reading the job config file.")
        logger.error(f"Failed to read the job config file: {e}")
        raise OSError


def get_job_path(name: str, version: str | None = None) -> str:
    """
    Get the path to a given jobs directory, with a version that can be specified.
    If no version is specified then the lexicographically latest version is chosen.
    """
    # Ensure the jackdaw project is correctly initialized
    if not os.path.exists(BASE_DIR):
        print(ERRORS.JACKDAW_UNINITIALISED)
        raise FileNotFoundError
    if not os.path.exists(JOBS_DIR):
        print(ERRORS.NO_JOBS_DIRECTORY)
        if os.path.exists(LOGS_DIR):
            logger.error("Failed to get the job path: jobs directory does not exist")
        raise FileNotFoundError

    jobs = os.listdir(JOBS_DIR)
    try:
        job_dir = os.path.join(JOBS_DIR, jobs[jobs.index(name)])
    except ValueError:
        print(f"[red]Job {name} does not exist")
        logger.error(f"Failed to get job path: Job {name} does not exist")
        raise FileNotFoundError

    if version is not None:
        if Path(version).parent != Path(".") or version in (".", ".."):
            print(f"[red]Job {name} {version} does not exist.")
            logger.error(f"Failed to fetch job {name} {version}: invalid name/version")
            raise FileNotFoundError

        version_dir = os.path.join(job_dir, version)
        if not os.path.exists(version_dir):
            print(f"[red]Job {name} {version} does not exist.")
            logger.error(f"Failed to fetch job {name} {version}: job does not exist")
            raise FileNotFoundError

        return version_dir

    return job_dir


def format_differences(text1: str, text2: str) -> tuple[str, str]:
    """
    Format the given texts.
    Mark each non-matching line as yellow.
    """
    text1_lines = text1.split("\n")
    text2_lines = text2.split("\n")

    line_number_length = len(str(max(len(text2_lines), len(text1_lines))))
    for i, line1 in enumerate(text1_lines):
        line_number = ((line_number_length - len(str(i + 1))) * "0") + str(i + 1)
        if i >= len(text2_lines):
            text1_lines[i] = f"[bold]{line_number}[/bold]  [yellow]{line1}[/yellow]"
            continue

        line2 = text2_lines[i]
        if line1 != line2:
            text1_lines[i] = f"[yellow]{line1}[/yellow]"
            text2_lines[i] = f"[yellow]{line2}[/yellow]"

        text1_lines[i] = f"[bold]{line_number}[/bold]  {text1_lines[i]}"
        text2_lines[i] = f"[bold]{line_number}[/bold]  {text2_lines[i]}"
    i += 1

    while i < len(text2_lines):
        line = text2_lines[i]
        line_number = ((line_number_length - len(str(i + 1))) * "0") + str(i + 1)
        text2_lines[i] = f"[bold]{line_number}[/bold]  [yellow]{line}[/yellow]"
        i += 1

    return "\n".join(text1_lines), "\n".join(text2_lines)


def differences_table(texts: list[str], headers: tuple[str, str]) -> Table:
    """
    Take an even length list of texts and produce a formatted output.
    Each pair of texts are placed side by side in columns.
    Each pair is formatted to highlight differences.
    """
    if len(texts) % 2 != 0:
        logger.error("Failed to produce differences table: Odd length of texts given")
        raise ValueError

    table = Table.grid(expand=True)
    table.add_column(ratio=1)
    table.add_column(ratio=1)

    for i in range(0, len(texts), 2):
        text1, text2 = format_differences(texts[i], texts[i + 1])
        table.add_row(Panel(text1, title=headers[0]), Panel(text2, title=headers[1]))

    return table


def get_raw_job_config(job_dir: Path) -> str:
    """
    Return the raw job config of a job at a given path.
    """
    config_path = os.path.join(job_dir, "config.yml")
    if not os.path.isfile(config_path):
        print("[red]Failed to load config file.")
        logger.error(f"Failed to load job config file: {config_path} is not a file")
        raise FileNotFoundError

    try:
        with open(config_path, "r") as file:
            return file.read()

    except OSError as e:
        print("[red]Failed to load config file")
        logger.error(f"Failed to load job config file: {e}")
        raise OSError


def get_raw_job_script(job_dir: Path) -> str:
    """
    Return the raw script of a job at a given path.
    """
    config_path = os.path.join(job_dir, "config.yml")
    relative_script_path = parse_job_file(Path(config_path)).entrypoint.name
    script_path = os.path.join(job_dir, relative_script_path)

    if not os.path.isfile(script_path):
        print("[red]Failed to load script file.")
        logger.error(f"Failed to load job script file: {script_path} is not a file")
        raise FileNotFoundError

    try:
        with open(script_path, "r") as file:
            return file.read()

    except OSError as e:
        print("[red]Failed to load script file")
        logger.error(f"Failed to load job script file: {e}")
        raise OSError


def setup_job_directory(job_data: JobData, config_path: Path):
    """
    Setup the jackdaw directory for a job based on the given job data.
    """
    # Copy relevant files to temp directory
    try:
        temp_dir = os.path.join(BASE_DIR, str(random.randint(100000, 999999)))
        parent_dir = config_path.resolve().parent
        os.mkdir(temp_dir)
        shutil.copyfile(config_path, os.path.join(temp_dir, "config.yml"))
        entrypoint_path = os.path.join(parent_dir, job_data.entrypoint.name)
        shutil.copyfile(
            entrypoint_path, os.path.join(temp_dir, job_data.entrypoint.name)
        )
        if job_data.runtime_dependencies is not None:
            shutil.copyfile(
                os.path.join(parent_dir, job_data.runtime_dependencies.name),
                os.path.join(temp_dir, job_data.runtime_dependencies.name),
            )

        # Copy files from temp directory to job directory and clean up
        job_dir = os.path.join(JOBS_DIR, job_data.name, job_data.version)
        if not os.path.exists(Path(job_dir).parent):
            os.mkdir(Path(job_dir).parent)
        os.rename(temp_dir, job_dir)

    finally:
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)


def validate_job_config(job_data: JobData, config_path: Path):
    """
    Validate the yaml values in a job config.
    """
    if (
        not job_data.name
        or not job_data.version
        or Path(job_data.name).parent != Path(".")
        or job_data.name in (".", "..")
        or Path(job_data.version).parent != Path(".")
        or job_data.version in (".", "..")
    ):
        print("[red]Job name and version must be single path components.")
        raise ValueError("Job name and version must be single path components")

    parent_dir = config_path.resolve().parent

    for path in (job_data.entrypoint, job_data.runtime_dependencies):
        if path is None:
            continue

        if os.path.isabs(path):
            print("[red]File paths must be relative.")
            raise ValueError("File paths must be relative")
        if path.name not in os.listdir(parent_dir) or path.parent != Path("."):
            print("[red]File paths must be in the same directory as the config file.")
            raise ValueError("File paths must be in same directory as the config file")

    if job_data.entrypoint == job_data.runtime_dependencies:
        print("[red]Job entrypoint and dependencies files must be different.")
        raise ValueError("Job entrypoint and dependencies files must be different")

    # Ensure relevant files exist
    if not os.path.isfile(os.path.join(parent_dir, job_data.entrypoint.name)):
        print("[red]Invalid entrypoint to job.")
        raise FileNotFoundError(f"Entrypoint {job_data.entrypoint} does not exist")

    if job_data.runtime_dependencies is not None and not os.path.isfile(
        os.path.join(parent_dir, job_data.runtime_dependencies.name)
    ):
        print("[red]Invalid dependencies file")
        raise FileNotFoundError(
            f"Dependencies file {job_data.runtime_dependencies} does not exist"
        )

    # Ensure the job doesn't already exist
    if os.path.exists(os.path.join(BASE_DIR, job_data.name, job_data.version)):
        print(f"[red]Job {job_data.name} {job_data.version} already exists")
        raise ValueError(f"Job {job_data.name} {job_data.version} already exists")

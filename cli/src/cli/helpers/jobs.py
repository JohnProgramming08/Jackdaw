import logging
import os
from enum import Enum
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel
from rich import print

base_dir = os.path.join(Path.cwd(), ".jackdaw/")
jobs_dir = os.path.join(base_dir, "jobs/")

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
    output: Path | None
    timeout_seconds: int

    max_retries: int
    retry_delay_seconds: int


def parse_job_file(path: Path) -> JobData:
    """
    Parse a given yaml job file and return all of the job metadata.
    """
    # Ensure necessary paths exist
    if not os.path.exists(base_dir):
        print("[red]Jackdaw project not initialized![/red]")
        raise FileNotFoundError
    elif not os.path.exists(jobs_dir):
        print("[red]Jackdaw jobs directory does not exist![/red]")
        logger.error("Failed job file parsing, no jackdaw jobs directory")
        raise FileNotFoundError
    elif not os.path.exists(path):
        print("[red]The given path to the job definition file does not exist![/red]")
        logger.error("Failed job file parsing, job definition path invalid")
        raise FileNotFoundError
    elif path.name.split(".")[-1] not in ["yml", "yaml"]:
        print("[red]The given job definition file is not in yaml format![/red]")
        logger.error("Failed job file parsing, file is not in yaml format")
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
            runtime_version=data["version"],
            runtime_dependencies=data["runtime"].get("dependencies"),
            entrypoint=data["entrypoint"],
            args=data.get("args"),
            output=data.get("output"),
            timeout_seconds=data["timeout_seconds"],
            max_retries=data["retry"]["max_retries"],
            retry_delay_seconds=data["retry"]["delay_seconds"],
        )

    except KeyError as e:
        print("[red]The jackdaw.yaml file provided is not correct.[/red]")
        logger.error(f"Failed to parse the job definition file given, {e}")
        raise KeyError

    except OSError:
        print("[red]There was an error reading the job definition file.[/red]")
        logger.error("Failed to read the job definition file")
        raise OSError


def get_job_path(name: str, version: str | None = None) -> str:
    """
    Get the path to a given jobs directory, with a version that can be specified.
    If no version is specified then the latest version is chosen.
    """
    # Ensure the jackdaw prjoect is correctly initialized
    if not os.path.exists(base_dir):
        print("[red]Jackdaw project not initialized![/red]")
        raise FileNotFoundError
    if not os.path.exists(jobs_dir):
        print("[red]Jackdaw jobs directory does not exist![/red]")
        raise FileNotFoundError

    jobs = os.listdir(jobs_dir)
    try:
        job_dir = os.path.join(jobs_dir, jobs[jobs.index(name)])
    except ValueError:
        print(f"[red]Job {name} does not exist")
        raise FileNotFoundError

    if version is not None:
        version_dir = os.path.join(job_dir, version)
        if not os.path.exists(version_dir):
            print(f"[red]Job {name} {version} does not exist.")
            logger.error(f"Failed to fetch job: {name} {version}")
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
        text2_lines[i] = f"[bold]{line_number}[/bold]  [yellow]{line}[/yellow]"
        i += 1

    return "\n".join(text1_lines), "\n".join(text2_lines)

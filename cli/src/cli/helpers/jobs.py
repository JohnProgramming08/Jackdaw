from typing import Any
from pydantic import BaseModel
import yaml
import logging
from sys import base_exec_prefix
import os
from pathlib import Path
from rich import print
from enum import Enum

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

    except KeyError:
        print("[red]The jackdaw.yaml file provided is not correct.[/red]")
        logger.error("Failed to parse the job definition file given, it was invalid")
        raise KeyError

    except OSError:
        print("[red]There was an error reading the job definition file.[/red]")
        logger.error("Failed to read the job definition file")
        raise OSError

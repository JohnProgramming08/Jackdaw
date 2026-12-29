import logging
import os
import shutil
from enum import Enum
from pathlib import Path

import typer
from rich import print

from .helpers.config import get_config_data, write_config_data

config_app = typer.Typer()
base_dir = os.path.join(Path.cwd(), ".jackdaw/")
logger = logging.getLogger("cli")


@config_app.command()
def init():
    """
    Create the jackdaw project directory and all subdirectories.
    """
    try:
        os.makedirs(os.path.join(base_dir))
        os.makedirs(os.path.join(base_dir, "jobs/"))
        os.makedirs(os.path.join(base_dir, "logs/"))
        with open(os.path.join(base_dir, "config.json"), "w"):
            pass

    except OSError:
        print("[red]Jackdaw project already initialized![/red]")
        logger.error("Failed jackdaw project initialization")
        return

    print("[green]Jackdaw project initialized![/green]")


@config_app.command("del")
def delete():
    """
    Delete the jackdaw project directory and all subdirectories.
    """
    try:
        shutil.rmtree(base_dir)
        print("[green]Jackdaw project deleted![/green]")
    except FileNotFoundError:
        print("[red]Jackdaw project not initialized![/red]")


class LoggingLevel(Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


@config_app.command()
def set_logging_level(logging_level: LoggingLevel):
    """
    Set the logging level of the jackdaw logger from 5 available options:
    DEBUG, INFO, WARNING, ERROR, CRITICAL. Defaults to INFO.
    """
    try:
        config_data = get_config_data()
        config_data.logging_level = logging_level.value
        write_config_data(config_data)
    except (AssertionError, OSError, FileNotFoundError):
        pass


@config_app.command()
def set_log_duration(days: int):
    """
    Set the duration of the logs stored by the jackdaw CLI logger.
    A value of 0 results in logs being kept forever.
    """
    try:
        config_data = get_config_data()
        config_data.log_duration = days
        write_config_data(config_data)
    except (AssertionError, OSError, FileNotFoundError):
        pass

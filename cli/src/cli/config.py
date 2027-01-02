import logging
import os
import shutil
from enum import Enum

import typer
from rich import print

from cli.constants import BASE_DIR, ERRORS

from .helpers.config import get_config_data, write_config_data

config_app = typer.Typer()
logger = logging.getLogger("cli")


@config_app.command()
def init():
    """
    Create the jackdaw project directory and all subdirectories.
    """
    try:
        os.makedirs(BASE_DIR)
        os.makedirs(os.path.join(BASE_DIR, "jobs/"))
        os.makedirs(os.path.join(BASE_DIR, "logs/"))
        with open(os.path.join(BASE_DIR, "config.json"), "w"):
            pass

    except OSError:
        print("[red]Jackdaw project already initialised!")
        logger.error("Failed jackdaw project initialisation: Already initialised")
        raise typer.Exit(code=1)

    print("[green]Jackdaw project initialised!")


@config_app.command("delete")
def delete():
    """
    Delete the jackdaw project directory and all subdirectories.
    """
    try:
        shutil.rmtree(BASE_DIR)
        print("[green]Jackdaw project deleted!")
    except FileNotFoundError:
        print(ERRORS.JACKDAW_UNINITIALISED)
        raise typer.Exit(code=1)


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
        raise typer.Exit(code=1)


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
        raise typer.Exit(code=1)

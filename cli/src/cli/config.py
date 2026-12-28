import logging
import os
import shutil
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
        with open(os.path.join(base_dir, "cli.logs"), "w"):
            pass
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


@config_app.command()
def set_username(username: str):
    """
    Set the username in jackdaw config.
    """
    try:
        config_data = get_config_data()
        config_data.username = username
        write_config_data(config_data)
    except (AssertionError, OSError, FileNotFoundError):
        pass

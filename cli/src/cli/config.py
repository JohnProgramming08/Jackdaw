import json
import os
import shutil
from asyncio.log import logger
from pathlib import Path

import typer
from rich import print

config_app = typer.Typer()
base_dir = os.path.join(Path.cwd(), ".jackdaw/")


@config_app.command()
def init():
    """
    Create the jackdaw project directory and all subdirectories.
    """
    try:
        os.makedirs(os.path.join(base_dir))
        os.makedirs(os.path.join(base_dir, "jobs/"))
        os.makedirs(os.path.join(base_dir, "config/"))
        os.makedirs(os.path.join(base_dir, "logs/"))
        with open(os.path.join(base_dir, "cli.logs"), "w"):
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
    config_path = os.path.join(base_dir, "config/user.json")
    if not os.path.exists(base_dir):
        print("[red]Jackdaw project not initialized![/red]")
        return

    try:
        with open(config_path, "w+") as file:
            config_data = json.loads(file.read() or "{}")
            config_data["username"] = username
            data_to_write = json.dumps(config_data)
            written_chars = file.write(data_to_write)
            assert written_chars == len(data_to_write)
            print("[green]Username set in jackdaw config.[green]")
    except (AssertionError, OSError):
        print("[red]Failed to save config data to disk[/red]")
        logger.error("Failed saving username config data")

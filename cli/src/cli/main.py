import logging
import os
from pathlib import Path

import typer
from rich import print

base_dir = os.path.join(Path.cwd(), ".jackdaw/")
logging.basicConfig(
    filename=os.path.join(base_dir + "cli.logs"),
    encoding="utf-8",
    filemode="a",
    format="{asctime} - {levelname} - {message}",
    style="{",
    datefmt="%Y-%m-%d %H:%M",
)
logger = logging.getLogger(__name__)

app = typer.Typer()


@app.command()
def init():
    """Create the jackdaw project directory and all subdirectories."""
    try:
        os.makedirs(os.path.join(base_dir))
        os.makedirs(os.path.join(base_dir, "jobs/"))
        os.makedirs(os.path.join(base_dir, "config/"))
        os.makedirs(os.path.join(base_dir, "logs/"))
        with open(os.path.join(base_dir, "cli.logs"), "w"):
            pass

    except OSError:
        print("[bold red]Jackdaw project already initialized![/bold red]")
        return

    print("[bold green]Jackdaw project initialized![/bold green]")

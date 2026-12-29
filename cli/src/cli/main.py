from cli.logs import logs_app
import logging
import os
from pathlib import Path

import typer

from cli.helpers.config import get_config_data

from .config import config_app

base_dir = os.path.join(Path.cwd(), ".jackdaw/")
if os.path.exists(base_dir):  # Avoid a double error message to stdout
    level = get_config_data().logging_level
    logging.basicConfig(
        filename=os.path.join(base_dir + "cli.logs"),
        encoding="utf-8",
        filemode="a",
        format="{asctime} - {levelname} - {message}",
        style="{",
        datefmt="%Y-%m-%d %H:%M",
        level=level,
    )


app = typer.Typer()
app.add_typer(config_app, name="config")
app.add_typer(logs_app, name="logs")

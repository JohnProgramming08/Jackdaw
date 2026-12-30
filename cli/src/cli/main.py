import logging
import os
from pathlib import Path

import typer

from cli.helpers.config import get_config_data
from cli.helpers.logs import setup_log_file
from cli.jobs import jobs_app
from cli.logs import logs_app

from .config import config_app

base_dir = os.path.join(Path.cwd(), ".jackdaw/")
logs_dir = os.path.join(base_dir, "logs/")


# Avoid a double error message to stdout
if os.path.exists(base_dir) and os.path.exists(logs_dir):
    config_data = get_config_data()

    logging.basicConfig(
        filename=setup_log_file(config_data.log_duration),
        encoding="utf-8",
        filemode="a",
        format="{asctime} - {levelname} - {message}",
        style="{",
        datefmt="%Y-%m-%d %H:%M",
        level=config_data.logging_level,
    )


app = typer.Typer()
app.add_typer(config_app, name="config")
app.add_typer(logs_app, name="logs")
app.add_typer(jobs_app, name="jobs")

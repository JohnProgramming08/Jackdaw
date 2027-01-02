import logging
import os

import typer

from cli.constants import BASE_DIR, LOGS_DIR
from cli.helpers.config import get_config_data
from cli.helpers.logs import setup_log_file
from cli.jobs import jobs_app
from cli.logs import logs_app

from .config import config_app

# Avoid a double error message to stdout
if os.path.exists(BASE_DIR) and os.path.exists(LOGS_DIR):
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

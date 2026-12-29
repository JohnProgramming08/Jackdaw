import logging
import os
from datetime import datetime, timedelta
from pathlib import Path

import typer

from cli.helpers.config import get_config_data
from cli.logs import logs_app

from .config import config_app

base_dir = os.path.join(Path.cwd(), ".jackdaw/")
logs_dir = os.path.join(base_dir, "logs/")


def setup_log_file(log_duration: int = 0) -> str:
    todays_logs = datetime.now().strftime("%Y-%m-%d")
    todays_path = os.path.join(logs_dir, todays_logs + ".logs")
    with open(todays_path, "a+"):
        pass

    if log_duration != 0:  # Log duration of 0 implies logs are permanent
        filename = (datetime.now() - timedelta(days=log_duration)).strftime("%Y-%m-%d")
        delete_path = os.path.join(logs_dir, filename + ".logs")
        if os.path.exists(delete_path):
            os.remove(delete_path)

    return todays_path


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

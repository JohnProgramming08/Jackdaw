import logging
import os
from datetime import datetime, timedelta
from pathlib import Path

import typer

from cli.helpers.config import get_config_data
from cli.logs import logs_app

from .config import config_app

base_dir = os.path.join(Path.cwd(), ".jackdaw/")


def setup_log_file(days: int = 10) -> str:
    todays_logs = datetime.now().strftime("%Y-%m-%d")
    logs_dir = os.path.join(base_dir, "logs/")
    todays_path = os.path.join(logs_dir, todays_logs + ".logs")
    with open(todays_path, "a+"):
        pass

    logs_to_delete = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    delete_path = os.path.join(logs_dir, logs_to_delete + ".logs")
    if os.path.exists(delete_path):
        os.remove(delete_path)

    return todays_path


if os.path.exists(base_dir):  # Avoid a double error message to stdout
    level = get_config_data().logging_level

    logging.basicConfig(
        filename=setup_log_file(),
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

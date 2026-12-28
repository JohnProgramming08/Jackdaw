import logging
import os
from pathlib import Path

import typer

from .config import config_app

# Attempt to configure the logger
try:
    base_dir = os.path.join(Path.cwd(), ".jackdaw/")
    logging.basicConfig(
        filename=os.path.join(base_dir + "cli.logs"),
        encoding="utf-8",
        filemode="a",
        format="{asctime} - {levelname} - {message}",
        style="{",
        datefmt="%Y-%m-%d %H:%M",
    )

except FileNotFoundError:
    pass

app = typer.Typer()
app.add_typer(config_app, name="config")

if __name__ == "__main__":
    app()

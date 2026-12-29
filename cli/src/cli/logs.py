from pathlib import Path
import os
import typer
from rich import print

base_dir = os.path.join(Path.cwd(), ".jackdaw/")
logs_app = typer.Typer()


def format_log(raw_log: str) -> str:
    """
    Format a given log to use rich colours based on log level.
    """
    level_colours = {
        "DEBUG": "yellow",
        "INFO": "blue",
        "ERROR": "red",
        "WARNING": "orange",
        "CRITICAL": "bold red",
    }
    split_log = raw_log.split(" - ")
    if len(split_log) < 3:
        raise ValueError("Log is improperly formatted")

    colour = level_colours.get(split_log[1])
    if colour is None:
        raise ValueError("Log is improperly formatted")

    return f"{split_log[0]} - [{colour}]{split_log[1]}[/{colour}] - {split_log[2]}"


@logs_app.command()
def get_logs(lines: int = 10):
    """
    Fetch the most recent logs.
    The number of logs can be specified with the lines argument.
    """
    with open(os.path.join(base_dir, "cli.logs"), "r") as file:
        raw_logs = file.readlines()[-lines:]

    for log in reversed(raw_logs):
        print(format_log(log))

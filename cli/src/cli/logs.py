import os
from pathlib import Path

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
    split_log = raw_log.strip().split(" - ")
    if len(split_log) < 3:
        raise ValueError("Log is improperly formatted")

    colour = level_colours.get(split_log[1])
    if colour is None:
        raise ValueError("Log is improperly formatted")

    return f"{split_log[0]} - [{colour}]{split_log[1]}[/{colour}] - {split_log[2]}"


@logs_app.command()
def get_logs(days: int = 1, max: int = 0):
    """
    Fetch the most recent logs.
    The number of days of logs can be specified with the days argument, defaults to 1.
    Max logs can be specified with the max arguments, defaults to 0.
    """
    if not os.path.exists(base_dir):
        print("[red]Jackdaw project not initialized![/red]")
        return

    log_path = os.path.join(base_dir, "logs/")
    if not os.path.exists(log_path):
        print("[red]Jackdaw log directory does not exist![/red]")
        return

    log_files = [f for f in os.listdir(log_path)]
    log_files.sort(reverse=True)
    if days != 0:
        log_files = log_files[-days:]

    logged = 0
    for file in log_files:
        file_path = os.path.join(log_path, file)
        try:
            with open(file_path, "r") as log_file:
                raw_logs = log_file.readlines()
        except OSError:
            print("[red]Jackdaw log directory was changed during execution![/red]")
            return

        for log in reversed(raw_logs):
            print(format_log(log))
            logged += 1
            if logged == max:
                return

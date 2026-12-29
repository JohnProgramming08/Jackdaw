import os
from pathlib import Path

from rich import print

base_dir = os.path.join(Path.cwd(), ".jackdaw/")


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


def get_log_files() -> list[str]:
    """
    Get all log files from the jackdaw logs directory.
    Log files are ordered from youngest -> oldest.
    """
    if not os.path.exists(base_dir):
        print("[red]Jackdaw project not initialized![/red]")
        raise FileNotFoundError

    log_path = os.path.join(base_dir, "logs/")
    if not os.path.exists(log_path):
        print("[red]Jackdaw log directory does not exist![/red]")
        raise FileNotFoundError

    log_files = [f for f in os.listdir(log_path)]
    log_files.sort(reverse=True)

    return log_files

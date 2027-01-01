import os
from datetime import datetime, timedelta
from pathlib import Path

from cli.constants import ERRORS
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
        print(ERRORS.JACKDAW_UNINITIALISED)
        raise FileNotFoundError

    log_path = os.path.join(base_dir, "logs/")
    if not os.path.exists(log_path):
        print("[red]Jackdaw log directory does not exist!")
        raise FileNotFoundError

    log_files = [f for f in os.listdir(log_path)]
    log_files.sort(reverse=True)

    return log_files


def clean_log_files(days: int):
    """
    Delete all logs on and before x days ago.
    """
    wipe_date = (datetime.now() - timedelta(days=days)).date().strftime("%Y-%m-%d")
    logs_dir = os.path.join(base_dir, "logs/")
    log_files = get_log_files()

    for file in log_files:
        date_list = [file.split(".")[0], wipe_date]
        date_list.sort(reverse=True)
        if date_list[0] == wipe_date:
            filepath = os.path.join(logs_dir, file)
            os.remove(filepath)


def setup_log_file(log_duration: int = 0) -> str:
    logs_dir = os.path.join(base_dir, "logs/")

    todays_logs = datetime.now().strftime("%Y-%m-%d")
    todays_path = os.path.join(logs_dir, todays_logs + ".logs")
    with open(todays_path, "a+"):
        pass

    try:
        clean_log_files(log_duration)
    except FileNotFoundError:
        return todays_path

    return todays_path

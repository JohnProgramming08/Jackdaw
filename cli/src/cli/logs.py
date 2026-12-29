import datetime
import os
from pathlib import Path

import typer
from rich import print

from cli.helpers.logs import format_log, get_log_files

base_dir = os.path.join(Path.cwd(), ".jackdaw/")
logs_app = typer.Typer()


@logs_app.command()
def get_logs(days: int = 1, max: int = 0):
    """
    Fetch the most recent logs.
    The number of days of logs can be specified with the days argument, defaults to 1.
    Max logs can be specified with the max arguments, defaults to 0.
    """
    try:
        log_files = get_log_files()
    except FileNotFoundError:
        return
    if days != 0:
        log_files = log_files[-days:]

    logged = 0
    log_path = os.path.join(base_dir, "logs/")
    for file in log_files:
        filepath = os.path.join(log_path, file)
        try:
            with open(filepath, "r") as log_file:
                raw_logs = log_file.readlines()
        except OSError:
            print("[red]Jackdaw log directory was changed during execution![/red]")
            return

        for log in reversed(raw_logs):
            print(format_log(log))
            logged += 1
            if logged == max:
                return


@logs_app.command()
def wipe_logs(days: int = 0):
    """
    Delete all of the logs before x days ago.
    Defaults to deleting all logs.
    """
    try:
        log_files = get_log_files()
    except FileNotFoundError:
        return

    wipe_date = (
        (datetime.datetime.now() - datetime.timedelta(days=days))
        .date()
        .strftime("%Y-%m-%d")
    )

    log_dir = os.path.join(base_dir, "logs/")
    for file in log_files:
        date_list = [file.split(".")[0], wipe_date]
        date_list.sort(reverse=True)
        if date_list[0] == wipe_date:
            print(f"[green]Removed logs from {file}.[/green]")
            filepath = os.path.join(log_dir, file)
            os.remove(filepath)

    print(f"[green]Removed all logs from before {days} days ago.[/green]")

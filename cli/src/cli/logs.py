import os

import typer
from rich import print

from cli.constants import BASE_DIR
from cli.helpers.logs import clean_log_files, format_log, get_log_files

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
        raise typer.Exit(code=1)
    if days > 0:
        log_files = log_files[-days:]

    logged = 0
    log_path = os.path.join(BASE_DIR, "logs/")
    for file in log_files:
        filepath = os.path.join(log_path, file)
        try:
            with open(filepath, "r") as log_file:
                raw_logs = log_file.readlines()
        except OSError:
            print("[red]Jackdaw log directory was changed during execution!")
            raise typer.Exit(code=1)

        for log in reversed(raw_logs):
            print(format_log(log))
            logged += 1
            if logged == max:
                raise typer.Exit(code=1)


@logs_app.command()
def wipe_logs(days: int = 0):
    """
    Delete all of the logs before x days ago.
    Defaults to deleting all logs.
    """
    try:
        clean_log_files(days)
    except FileNotFoundError:
        raise typer.Exit(code=1)

    print(f"[green]Removed all logs from before {days} days ago.")

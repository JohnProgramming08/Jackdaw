import os
from pathlib import Path
from enum import Enum

BASE_DIR = os.path.join(Path.cwd(), ".jackdaw/")
LOGS_DIR = os.path.join(BASE_DIR, "logs/")
JOBS_DIR = os.path.join(BASE_DIR, "jobs/")


class ERRORS(Enum):
    JACKDAW_UNINITIALISED = "[red]The jackdaw project is not initialised!"
    NO_JOBS_DIRECTORY = "[red]The jackdaw jobs directory does not exist!"

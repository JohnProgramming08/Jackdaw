import json
import logging
import os
from pathlib import Path

from cli.constants import ERRORS
from pydantic import BaseModel
from rich import print

base_dir = os.path.join(Path.cwd(), ".jackdaw/")
logger = logging.getLogger("cli")


class ConfigData(BaseModel):
    logging_level: str
    log_duration: int


def get_config_data() -> ConfigData:
    """
    Return the project config data.
    """
    config_path = os.path.join(base_dir, "config.json")
    if not os.path.exists(base_dir):
        print(ERRORS.JACKDAW_UNINITIALISED)
        raise FileNotFoundError

    try:
        with open(config_path, "r") as file:
            config_dict = json.loads(file.read() or "{}")
            return ConfigData(
                logging_level=config_dict.get("logging_level", "INFO"),
                log_duration=config_dict.get("log_duration", 10),
            )

    except OSError as e:
        print("[red]Failed to fetch config data from disk.")
        logger.error(f"Failed fetching jackdaw config data: {e}")
        raise OSError(e)


def write_config_data(data: ConfigData):
    """
    Write the project config data.
    """
    config_path = os.path.join(base_dir, "config.json")
    if not os.path.exists(base_dir):
        print(ERRORS.JACKDAW_UNINITIALISED)
        raise FileNotFoundError

    try:
        with open(config_path, "w") as file:
            data_to_write = json.dumps(dict(data), indent=4)
            written_chars = file.write(data_to_write)
            assert written_chars == len(data_to_write)
            print("[green]Jackdaw config written to disk.")

    except (AssertionError, OSError) as e:
        print("[red]Failed to write config data to disk.")
        logger.error(f"Failed saving jackdaw config data: {e}")
        if isinstance(e, AssertionError):
            raise AssertionError(e)  # noqa: TRY004
        raise OSError(e)

from cmath import log
import pytest
import json
from cli.constants import BASE_DIR, ERRORS
import os
from cli.config import config_app
from typer.testing import CliRunner

runner = CliRunner()


# jd config init
def test_init_valid():
    result = runner.invoke(config_app, ["init"])
    assert result.exit_code == 0
    assert "Jackdaw project initialised!" in result.output
    assert os.path.exists(BASE_DIR)


def test_init_invalid():
    runner.invoke(config_app, ["init"])

    result = runner.invoke(config_app, ["init"])
    assert result.exit_code == 1
    assert "Jackdaw project already initialised!" in result.output


# jd config delete
def test_delete_valid():
    runner.invoke(config_app, ["init"])

    result = runner.invoke(config_app, ["delete"])
    assert result.exit_code == 0
    assert "Jackdaw project deleted!" in result.output
    assert not os.path.exists(BASE_DIR)


def test_delete_invalid():
    result = runner.invoke(config_app, ["delete"])
    assert result.exit_code == 1
    assert ERRORS.JACKDAW_UNINITIALISED.strip("[red]") in result.output


# jd config set-logging-level
@pytest.mark.parametrize(
    "logging_level", ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
)
def test_set_logging_level_valid(logging_level: str):
    runner.invoke(config_app, ["init"])

    result = runner.invoke(config_app, ["set-logging-level", logging_level])
    assert result.exit_code == 0
    assert "Jackdaw config written to disk." in result.output
    with open(os.path.join(BASE_DIR, "config.json")) as file:
        config_data = json.loads(file.read())
        assert config_data["logging_level"] == logging_level


def test_set_logging_level_invalid():
    # Nonexistent .jackdaw directory
    result = runner.invoke(config_app, ["set-logging-level", "DEBUG"])
    assert result.exit_code == 1
    assert ERRORS.JACKDAW_UNINITIALISED.strip("[red]") in result.output

    # Invalid logging level
    runner.invoke(config_app, ["init"])

    result = runner.invoke(config_app, ["set-logging-level", "invalid"])
    assert result.exit_code == 2
    assert "Invalid value for 'logging_level'" in result.output


# jd config set-log-duration
@pytest.mark.parametrize("log_duration", [0, 6, 10, 999999999])
def test_set_log_duration_valid(log_duration):
    runner.invoke(config_app, ["init"])

    result = runner.invoke(config_app, ["set-log-duration", str(log_duration)])
    assert result.exit_code == 0
    assert "Jackdaw config written to disk." in result.output
    with open(os.path.join(BASE_DIR, "config.json")) as file:
        config_data = json.loads(file.read())
        assert config_data["log_duration"] == log_duration


def test_set_log_duration_invalid():
    # Nonexistent .jackdaw file
    result = runner.invoke(config_app, ["set-log-duration", "10"])
    assert result.exit_code == 1
    assert ERRORS.JACKDAW_UNINITIALISED.strip("[red]") in result.output

    # Invalid logging duration
    runner.invoke(config_app, ["init"])

    result = runner.invoke(config_app, ["set-log-duration", "-1"])
    assert result.exit_code == 2
    assert "No such option: -1" in result.output

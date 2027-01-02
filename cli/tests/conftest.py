import pytest
import os
import shutil
from collections.abc import Callable

from cli.constants import BASE_DIR


@pytest.fixture(autouse=True)
def cleanup_test():
    """
    Delete the .jackdaw directory after a test.
    """
    yield
    if os.path.exists(BASE_DIR):
        shutil.rmtree(BASE_DIR)

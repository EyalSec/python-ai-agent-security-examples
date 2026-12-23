import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import local_server  # noqa: E402


@pytest.fixture(scope="session")
def base_url():
    """The app under test, served locally: APP=vulnerable_app (default) or APP=fixed_app."""
    return local_server.start()

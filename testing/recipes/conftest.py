import importlib
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture(scope="session")
def app():
    """The app under test: APP=vulnerable_app (default) or APP=fixed_app."""
    return importlib.import_module(os.environ.get("APP", "vulnerable_app")).app

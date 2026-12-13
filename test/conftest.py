from pathlib import Path

import pytest


def pytest_configure():
    pytest.test_root = Path(__file__).resolve().parent

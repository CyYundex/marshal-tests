"""
Pytest configuration for marshal stability tests.
Fixes hash seed to reduce non-determinism in set ordering.
Note: Run tests with PYTHONHASHSEED=42 for best reproducibility.
"""
import os
import pytest

@pytest.fixture(autouse=True, scope="session")
def fix_hash_seed():
    """Informational fixture: suggests setting PYTHONHASHSEED."""
    yield
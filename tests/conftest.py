"""Shared pytest fixtures."""

import pytest


@pytest.fixture
def expected_lingering_timers() -> bool:
    """The blueprint's time_pattern trigger leaves a scheduled timer behind."""
    return True

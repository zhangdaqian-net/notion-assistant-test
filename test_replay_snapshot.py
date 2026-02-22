"""Tests for replay_snapshot E2E verification."""

from replay_snapshot import replay_snapshot


def test_replay_snapshot_step_count():
    """Verify the replay returns the correct number of steps."""
    results = replay_snapshot()
    assert len(results) == 4


def test_replay_snapshot_steps():
    """Verify each step message is correct."""
    results = replay_snapshot()
    assert results[0] == "deploy check: passed"
    assert results[1] == "snapshot capture: completed"
    assert results[2] == "replay execution: successful"
    assert results[3] == "verification: all assertions passed"

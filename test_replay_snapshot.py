from replay_snapshot import replay_snapshot


def test_replay_snapshot_returns_lines():
    result = replay_snapshot()
    assert len(result) == 3
    assert result[0] == "replay snapshot: start"
    assert result[1] == "replay snapshot: recording state"
    assert result[2] == "replay snapshot: verification complete"

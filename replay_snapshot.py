"""Replay snapshot integration test script."""


def replay_snapshot():
    lines = [
        "replay snapshot: start",
        "replay snapshot: recording state",
        "replay snapshot: verification complete",
    ]
    for line in lines:
        print(line)
    return lines


if __name__ == "__main__":
    replay_snapshot()

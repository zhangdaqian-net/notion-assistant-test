"""
test_ws_console.py - Comprehensive pytest tests for ws_console.py

Covers ConsoleMessage, AgentConsole, build_embed_url, and the
run_localhost_e2e integration path.
"""

from __future__ import annotations

import time
from typing import Any

import pytest

from ws_console import (
    AgentConsole,
    ConnectionState,
    ConsoleMessage,
    build_embed_url,
    create_console_message,
    run_localhost_e2e,
)


# ---------------------------------------------------------------------------
# Shared fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def console() -> AgentConsole:
    """Return a fresh AgentConsole with default localhost settings."""
    return AgentConsole()


@pytest.fixture()
def connected_console(console: AgentConsole) -> AgentConsole:
    """Return an AgentConsole that has already been connected."""
    console.connect()
    return console


@pytest.fixture()
def simple_payload() -> dict[str, Any]:
    """Return a minimal valid payload dict."""
    return {"event": "test"}


# ---------------------------------------------------------------------------
# TestConsoleMessage
# ---------------------------------------------------------------------------


class TestConsoleMessage:
    """Tests for the ConsoleMessage dataclass."""

    def test_creation_basic(self, simple_payload: dict[str, Any]) -> None:
        """ConsoleMessage can be created with channel and payload."""
        msg = ConsoleMessage(channel="system", payload=simple_payload)
        assert msg.channel == "system"
        assert msg.payload == simple_payload

    def test_message_id_auto_generated(self, simple_payload: dict[str, Any]) -> None:
        """message_id is automatically generated as a 12-char hex string."""
        msg = ConsoleMessage(channel="system", payload=simple_payload)
        assert isinstance(msg.message_id, str)
        assert len(msg.message_id) == 12
        # Must be valid lowercase hex
        int(msg.message_id, 16)

    def test_message_id_unique_per_instance(
        self, simple_payload: dict[str, Any]
    ) -> None:
        """Each ConsoleMessage gets a distinct message_id."""
        ids = {
            ConsoleMessage(channel="ch", payload=simple_payload).message_id
            for _ in range(50)
        }
        # At minimum expect high uniqueness (50 unique out of 50)
        assert len(ids) == 50

    def test_timestamp_auto_generated(self, simple_payload: dict[str, Any]) -> None:
        """timestamp is set to current unix epoch at creation time."""
        before = time.time()
        msg = ConsoleMessage(channel="system", payload=simple_payload)
        after = time.time()
        assert before <= msg.timestamp <= after

    def test_immutability(self, simple_payload: dict[str, Any]) -> None:
        """ConsoleMessage is frozen; attribute assignment raises FrozenInstanceError."""
        msg = ConsoleMessage(channel="system", payload=simple_payload)
        with pytest.raises(Exception):  # dataclasses.FrozenInstanceError
            msg.channel = "other"  # type: ignore[misc]

    def test_empty_channel_raises(self, simple_payload: dict[str, Any]) -> None:
        """Empty channel raises ValueError."""
        with pytest.raises(ValueError, match="channel"):
            ConsoleMessage(channel="", payload=simple_payload)

    def test_empty_payload_raises(self) -> None:
        """Empty payload raises ValueError."""
        with pytest.raises(ValueError, match="payload"):
            ConsoleMessage(channel="system", payload={})

    @pytest.mark.parametrize(
        "channel",
        ["system", "agent", "metrics", "debug", "channel-with-dashes", "ch_123"],
    )
    def test_various_valid_channels(self, channel: str) -> None:
        """A variety of non-empty channel strings are accepted."""
        msg = ConsoleMessage(channel=channel, payload={"k": "v"})
        assert msg.channel == channel

    @pytest.mark.parametrize(
        "payload",
        [
            {"key": "value"},
            {"number": 42},
            {"nested": {"a": 1}},
            {"list": [1, 2, 3]},
            {"a": 1, "b": 2, "c": 3},
        ],
    )
    def test_various_valid_payloads(self, payload: dict[str, Any]) -> None:
        """A variety of non-empty payloads are accepted."""
        msg = ConsoleMessage(channel="ch", payload=payload)
        assert msg.payload == payload


# ---------------------------------------------------------------------------
# TestAgentConsole
# ---------------------------------------------------------------------------


class TestAgentConsole:
    """Tests for the AgentConsole class."""

    def test_default_host(self, console: AgentConsole) -> None:
        """Default host is 'localhost'."""
        assert console.host == "localhost"

    def test_default_port(self, console: AgentConsole) -> None:
        """Default port is 8080."""
        assert console.port == 8080

    def test_custom_host_and_port(self) -> None:
        """Custom host and port are stored correctly."""
        c = AgentConsole(host="192.168.1.10", port=9000)
        assert c.host == "192.168.1.10"
        assert c.port == 9000

    def test_ws_url_default(self, console: AgentConsole) -> None:
        """ws_url returns the correct default WebSocket URL."""
        assert console.ws_url == "ws://localhost:8080/console"

    @pytest.mark.parametrize(
        "host, port, expected",
        [
            ("localhost", 8080, "ws://localhost:8080/console"),
            ("127.0.0.1", 3000, "ws://127.0.0.1:3000/console"),
            ("my-host", 443, "ws://my-host:443/console"),
        ],
    )
    def test_ws_url_various(self, host: str, port: int, expected: str) -> None:
        """ws_url is correctly formatted for various host/port combinations."""
        c = AgentConsole(host=host, port=port)
        assert c.ws_url == expected

    def test_initial_state_disconnected(self, console: AgentConsole) -> None:
        """State is DISCONNECTED immediately after construction."""
        assert console.state == ConnectionState.DISCONNECTED

    def test_connect_transitions_to_connected(self, console: AgentConsole) -> None:
        """connect() leaves state as CONNECTED."""
        console.connect()
        assert console.state == ConnectionState.CONNECTED

    def test_disconnect_transitions_to_disconnected(
        self, connected_console: AgentConsole
    ) -> None:
        """disconnect() returns state to DISCONNECTED."""
        connected_console.disconnect()
        assert connected_console.state == ConnectionState.DISCONNECTED

    def test_reconnect_after_disconnect(self, console: AgentConsole) -> None:
        """Console can be connected again after disconnecting."""
        console.connect()
        console.disconnect()
        console.connect()
        assert console.state == ConnectionState.CONNECTED

    def test_double_connect_raises(self, connected_console: AgentConsole) -> None:
        """Calling connect() when already CONNECTED raises RuntimeError."""
        with pytest.raises(RuntimeError):
            connected_console.connect()

    def test_double_disconnect_raises(self, console: AgentConsole) -> None:
        """Calling disconnect() when already DISCONNECTED raises RuntimeError."""
        with pytest.raises(RuntimeError):
            console.disconnect()

    def test_send_when_disconnected_raises(self, console: AgentConsole) -> None:
        """send() raises RuntimeError when not connected."""
        with pytest.raises(RuntimeError):
            console.send("system", {"event": "test"})

    def test_send_returns_console_message(
        self, connected_console: AgentConsole
    ) -> None:
        """send() returns a ConsoleMessage instance."""
        msg = connected_console.send("agent", {"action": "go"})
        assert isinstance(msg, ConsoleMessage)

    def test_send_appends_to_message_log(
        self, connected_console: AgentConsole
    ) -> None:
        """Each send() call appends exactly one message to message_log."""
        assert len(connected_console.message_log) == 0
        connected_console.send("ch1", {"x": 1})
        assert len(connected_console.message_log) == 1
        connected_console.send("ch2", {"y": 2})
        assert len(connected_console.message_log) == 2

    def test_message_log_preserves_order(
        self, connected_console: AgentConsole
    ) -> None:
        """Messages appear in the log in the order they were sent."""
        channels = ["alpha", "beta", "gamma"]
        for ch in channels:
            connected_console.send(ch, {"seq": ch})
        logged_channels = [m.channel for m in connected_console.message_log]
        assert logged_channels == channels

    def test_message_log_empty_initially(self, console: AgentConsole) -> None:
        """message_log is empty before any messages are sent."""
        assert console.message_log == []

    def test_send_with_empty_channel_raises(
        self, connected_console: AgentConsole
    ) -> None:
        """send() with an empty channel propagates ValueError."""
        with pytest.raises(ValueError, match="channel"):
            connected_console.send("", {"k": "v"})

    def test_send_with_empty_payload_raises(
        self, connected_console: AgentConsole
    ) -> None:
        """send() with an empty payload propagates ValueError."""
        with pytest.raises(ValueError, match="payload"):
            connected_console.send("ch", {})

    @pytest.mark.parametrize("num_messages", [1, 5, 20])
    def test_message_log_count(
        self, connected_console: AgentConsole, num_messages: int
    ) -> None:
        """message_log length matches the number of send() calls."""
        for i in range(num_messages):
            connected_console.send("ch", {"i": i})
        assert len(connected_console.message_log) == num_messages


# ---------------------------------------------------------------------------
# TestBuildEmbedUrl
# ---------------------------------------------------------------------------


class TestBuildEmbedUrl:
    """Tests for the build_embed_url helper function."""

    def test_default_path(self) -> None:
        """Default path is /embed/console."""
        url = build_embed_url("localhost", 8080)
        assert url == "http://localhost:8080/embed/console"

    def test_custom_path(self) -> None:
        """Custom path is reflected in the returned URL."""
        url = build_embed_url("localhost", 8080, path="/custom/path")
        assert url == "http://localhost:8080/custom/path"

    @pytest.mark.parametrize(
        "host, port, path, expected",
        [
            ("localhost", 8080, "/embed/console", "http://localhost:8080/embed/console"),
            ("127.0.0.1", 3000, "/embed/console", "http://127.0.0.1:3000/embed/console"),
            ("agent.local", 9090, "/ui/embed", "http://agent.local:9090/ui/embed"),
            ("10.0.0.5", 80, "/", "http://10.0.0.5:80/"),
        ],
    )
    def test_various_combinations(
        self, host: str, port: int, path: str, expected: str
    ) -> None:
        """Various host/port/path combinations produce the correct URL."""
        assert build_embed_url(host, port, path) == expected

    @pytest.mark.parametrize("forbidden", ["token", "api_key", "apikey", "auth", "key="])
    def test_no_auth_credentials_in_url(self, forbidden: str) -> None:
        """The generated URL must not contain any auth keyword."""
        url = build_embed_url("localhost", 8080)
        assert forbidden not in url.lower()

    def test_scheme_is_http(self) -> None:
        """Embed URLs use plain http (not https or ws)."""
        url = build_embed_url("localhost", 8080)
        assert url.startswith("http://")
        assert not url.startswith("https://")

    def test_port_is_included(self) -> None:
        """Port number appears explicitly in the URL."""
        url = build_embed_url("localhost", 9999)
        assert ":9999" in url


# ---------------------------------------------------------------------------
# TestCreateConsoleMessage
# ---------------------------------------------------------------------------


class TestCreateConsoleMessage:
    """Tests for the create_console_message factory function."""

    def test_returns_console_message(self) -> None:
        """Factory returns a ConsoleMessage instance."""
        msg = create_console_message("system", {"k": "v"})
        assert isinstance(msg, ConsoleMessage)

    def test_channel_and_payload_preserved(self) -> None:
        """channel and payload are set correctly on the returned message."""
        payload = {"action": "boot", "version": 2}
        msg = create_console_message("agent", payload)
        assert msg.channel == "agent"
        assert msg.payload == payload

    def test_empty_channel_raises(self) -> None:
        """Empty channel raises ValueError."""
        with pytest.raises(ValueError, match="channel"):
            create_console_message("", {"k": "v"})

    def test_empty_payload_raises(self) -> None:
        """Empty payload raises ValueError."""
        with pytest.raises(ValueError, match="payload"):
            create_console_message("ch", {})


# ---------------------------------------------------------------------------
# TestLocalhostE2E
# ---------------------------------------------------------------------------


class TestLocalhostE2E:
    """Tests for the run_localhost_e2e integration function."""

    @pytest.fixture(scope="class")
    def e2e_result(self) -> dict[str, Any]:
        """Run the E2E test once and share the result across all tests in this class."""
        return run_localhost_e2e()

    def test_returns_dict(self, e2e_result: dict[str, Any]) -> None:
        """run_localhost_e2e returns a dict."""
        assert isinstance(e2e_result, dict)

    def test_passed_is_true(self, e2e_result: dict[str, Any]) -> None:
        """E2E test reports passed=True."""
        assert e2e_result["passed"] is True

    def test_no_errors(self, e2e_result: dict[str, Any]) -> None:
        """E2E test reports no errors."""
        assert e2e_result["errors"] == []

    def test_message_count_positive(self, e2e_result: dict[str, Any]) -> None:
        """At least one message was sent during the E2E run."""
        assert e2e_result["message_count"] > 0

    def test_embed_url_present(self, e2e_result: dict[str, Any]) -> None:
        """Result contains a non-empty embed_url."""
        assert isinstance(e2e_result["embed_url"], str)
        assert e2e_result["embed_url"]

    def test_embed_url_format(self, e2e_result: dict[str, Any]) -> None:
        """Embed URL starts with http:// and contains the expected path segment."""
        url: str = e2e_result["embed_url"]
        assert url.startswith("http://")
        assert "/embed/console" in url

    def test_embed_url_no_token(self, e2e_result: dict[str, Any]) -> None:
        """embed_url_has_token flag is False (no auth token in URL)."""
        assert e2e_result["embed_url_has_token"] is False

    def test_embed_url_literal_no_token_substring(
        self, e2e_result: dict[str, Any]
    ) -> None:
        """The embed URL string itself contains no 'token' substring."""
        assert "token" not in e2e_result["embed_url"].lower()

    def test_final_state_disconnected(self, e2e_result: dict[str, Any]) -> None:
        """Console ends in DISCONNECTED state after the E2E run."""
        assert e2e_result["final_state"] == "DISCONNECTED"

    def test_result_keys_present(self, e2e_result: dict[str, Any]) -> None:
        """All expected keys are present in the result dict."""
        expected_keys = {
            "passed",
            "message_count",
            "embed_url",
            "embed_url_has_token",
            "final_state",
            "errors",
        }
        assert expected_keys.issubset(e2e_result.keys())

    def test_multiple_runs_are_independent(self) -> None:
        """Running run_localhost_e2e multiple times always passes."""
        for _ in range(3):
            result = run_localhost_e2e()
            assert result["passed"] is True

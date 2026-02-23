"""
ws_console.py - Localhost WebSocket Console Module

Implements a lightweight agent console over WebSocket for local E2E testing.
No API key or token is embedded in any generated URL.
"""

from __future__ import annotations

import secrets
import time
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ConsoleMessage:
    """An immutable record of a single message sent through the agent console.

    Attributes:
        channel: Logical channel the message was sent on (e.g. "system", "agent").
        payload: Arbitrary key/value data carried by the message. Must be non-empty.
        message_id: Auto-generated 12-character lowercase hex identifier.
        timestamp: Unix epoch float recorded at instantiation time.

    Example::

        msg = ConsoleMessage(channel="system", payload={"event": "start"})
        assert len(msg.message_id) == 12
        assert msg.timestamp > 0
    """

    channel: str
    payload: dict[str, Any]
    message_id: str = field(default_factory=lambda: secrets.token_hex(6))
    timestamp: float = field(default_factory=time.time)

    def __post_init__(self) -> None:
        if not self.channel:
            raise ValueError("channel must be a non-empty string")
        if not self.payload:
            raise ValueError("payload must be a non-empty dict")


class ConnectionState(Enum):
    """Lifecycle states of an :class:`AgentConsole` connection."""

    DISCONNECTED = auto()
    CONNECTING = auto()
    CONNECTED = auto()


# ---------------------------------------------------------------------------
# Agent console
# ---------------------------------------------------------------------------


class AgentConsole:
    """Simulated WebSocket console client for local agent E2E testing.

    The console models the three-phase connection lifecycle
    (DISCONNECTED -> CONNECTING -> CONNECTED) without requiring a real
    network socket, making it suitable for unit and integration tests.

    Args:
        host: Hostname or IP address of the WebSocket server.
        port: TCP port the server listens on.

    Example::

        console = AgentConsole()
        console.connect()
        console.send("system", {"event": "ping"})
        console.disconnect()
    """

    def __init__(self, host: str = "localhost", port: int = 8080) -> None:
        self._host = host
        self._port = port
        self._state: ConnectionState = ConnectionState.DISCONNECTED
        self._message_log: list[ConsoleMessage] = []

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def host(self) -> str:
        """Return the configured host."""
        return self._host

    @property
    def port(self) -> int:
        """Return the configured port."""
        return self._port

    @property
    def state(self) -> ConnectionState:
        """Return the current :class:`ConnectionState`."""
        return self._state

    @property
    def ws_url(self) -> str:
        """Return the WebSocket endpoint URL.

        Returns:
            A string of the form ``ws://{host}:{port}/console``.
        """
        return f"ws://{self._host}:{self._port}/console"

    @property
    def message_log(self) -> list[ConsoleMessage]:
        """Return a reference to the internal list of sent messages."""
        return self._message_log

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def connect(self) -> None:
        """Transition from DISCONNECTED through CONNECTING to CONNECTED.

        Raises:
            RuntimeError: If the console is not in DISCONNECTED state.
        """
        if self._state != ConnectionState.DISCONNECTED:
            raise RuntimeError(
                f"Cannot connect: current state is {self._state.name}. "
                "Call disconnect() first."
            )
        self._state = ConnectionState.CONNECTING
        # In a real implementation this is where the async handshake occurs.
        self._state = ConnectionState.CONNECTED

    def disconnect(self) -> None:
        """Transition to DISCONNECTED from any connected state.

        Raises:
            RuntimeError: If the console is already DISCONNECTED.
        """
        if self._state == ConnectionState.DISCONNECTED:
            raise RuntimeError("Cannot disconnect: already disconnected.")
        self._state = ConnectionState.DISCONNECTED

    # ------------------------------------------------------------------
    # Messaging
    # ------------------------------------------------------------------

    def send(self, channel: str, payload: dict[str, Any]) -> ConsoleMessage:
        """Create a :class:`ConsoleMessage` and append it to :attr:`message_log`.

        Args:
            channel: Logical channel for the message.
            payload: Data to send. Must be non-empty.

        Returns:
            The newly created :class:`ConsoleMessage`.

        Raises:
            RuntimeError: If the console is not in CONNECTED state.
            ValueError: If *channel* is empty or *payload* is empty.
        """
        if self._state != ConnectionState.CONNECTED:
            raise RuntimeError(
                f"Cannot send: not connected (state={self._state.name})."
            )
        msg = create_console_message(channel, payload)
        self._message_log.append(msg)
        return msg


# ---------------------------------------------------------------------------
# Factory / helper functions
# ---------------------------------------------------------------------------


def create_console_message(
    channel: str, payload: dict[str, Any]
) -> ConsoleMessage:
    """Validate inputs and construct a :class:`ConsoleMessage`.

    Args:
        channel: Non-empty channel name.
        payload: Non-empty mapping of message data.

    Returns:
        A new, frozen :class:`ConsoleMessage` instance.

    Raises:
        ValueError: If *channel* is empty or *payload* is empty.

    Example::

        msg = create_console_message("agent", {"action": "start"})
        assert msg.channel == "agent"
    """
    if not channel:
        raise ValueError("channel must be a non-empty string")
    if not payload:
        raise ValueError("payload must be a non-empty dict")
    return ConsoleMessage(channel=channel, payload=payload)


def build_embed_url(
    host: str,
    port: int,
    path: str = "/embed/console",
) -> str:
    """Build a plain HTTP embed URL for the agent console.

    The URL intentionally contains **no** API key, token, or any
    authentication credential.

    Args:
        host: Hostname or IP address.
        port: TCP port.
        path: URL path component (must start with ``/``).

    Returns:
        A URL string of the form ``http://{host}:{port}{path}``.

    Example::

        url = build_embed_url("localhost", 8080)
        assert url == "http://localhost:8080/embed/console"
        assert "token" not in url
        assert "api_key" not in url
    """
    return f"http://{host}:{port}{path}"


# ---------------------------------------------------------------------------
# E2E runner
# ---------------------------------------------------------------------------


def run_localhost_e2e() -> dict[str, Any]:
    """Execute a full end-to-end test against a simulated localhost console.

    Steps performed:
    1. Instantiate :class:`AgentConsole` with default localhost settings.
    2. Verify initial state is DISCONNECTED.
    3. Call :meth:`AgentConsole.connect` and verify state becomes CONNECTED.
    4. Send messages on multiple channels and verify they are logged.
    5. Build an embed URL and verify it contains no token or API key.
    6. Call :meth:`AgentConsole.disconnect` and verify state returns to DISCONNECTED.

    Returns:
        A dict with keys:

        - ``"passed"`` (bool): ``True`` when all assertions succeeded.
        - ``"message_count"`` (int): Number of messages sent.
        - ``"embed_url"`` (str): The generated embed URL.
        - ``"embed_url_has_token"`` (bool): Always ``False`` for a correct implementation.
        - ``"final_state"`` (str): Name of the final :class:`ConnectionState`.
        - ``"errors"`` (list[str]): Any assertion failure messages.

    Example::

        result = run_localhost_e2e()
        assert result["passed"] is True
    """
    errors: list[str] = []
    console = AgentConsole(host="localhost", port=8080)

    # --- Step 1: initial state ---
    if console.state != ConnectionState.DISCONNECTED:
        errors.append(
            f"Expected DISCONNECTED on init, got {console.state.name}"
        )

    # --- Step 2: connect ---
    console.connect()
    if console.state != ConnectionState.CONNECTED:
        errors.append(
            f"Expected CONNECTED after connect(), got {console.state.name}"
        )

    # --- Step 3: send messages on different channels ---
    messages_to_send = [
        ("system", {"event": "start", "version": "1.0"}),
        ("agent", {"action": "initialise", "agent_id": "local-001"}),
        ("metrics", {"cpu": 12.4, "mem_mb": 256}),
    ]
    sent: list[ConsoleMessage] = []
    for channel, payload in messages_to_send:
        msg = console.send(channel, payload)
        sent.append(msg)

    if len(console.message_log) != len(messages_to_send):
        errors.append(
            f"Expected {len(messages_to_send)} messages in log, "
            f"got {len(console.message_log)}"
        )

    for msg in sent:
        if len(msg.message_id) != 12:
            errors.append(
                f"message_id '{msg.message_id}' is not 12 characters"
            )
        if msg.timestamp <= 0:
            errors.append(f"Invalid timestamp {msg.timestamp} on {msg.message_id}")

    # --- Step 4: embed URL has no token ---
    embed_url = build_embed_url(console.host, console.port)
    embed_url_has_token = any(
        kw in embed_url.lower()
        for kw in ("token", "api_key", "apikey", "key=", "auth")
    )
    if embed_url_has_token:
        errors.append(f"embed URL unexpectedly contains auth info: {embed_url}")

    # --- Step 5: disconnect ---
    console.disconnect()
    if console.state != ConnectionState.DISCONNECTED:
        errors.append(
            f"Expected DISCONNECTED after disconnect(), got {console.state.name}"
        )

    return {
        "passed": len(errors) == 0,
        "message_count": len(sent),
        "embed_url": embed_url,
        "embed_url_has_token": embed_url_has_token,
        "final_state": console.state.name,
        "errors": errors,
    }

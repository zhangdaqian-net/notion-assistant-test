"""WebSocket architecture simulation module.

Models the refactored WebSocket architecture with DaemonWsClient persistent
connection, Lambda forwarding, and connected UI clients. This is an E2E smoke
test target for issue #1074.

Architecture flow:
    DaemonWsClient -> Lambda Forwarder -> UI Clients
"""

from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class MessageType(str, Enum):
    """Supported WebSocket message types."""

    RUNTIME_OUTPUT = "runtime_output"
    RUNTIME_STATE = "runtime_state"


class ConnectionState(str, Enum):
    """Connection lifecycle states."""

    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"


@dataclass(frozen=True)
class WsMessage:
    """An immutable WebSocket message flowing through the architecture.

    Attributes:
        message_type: The category of the message.
        payload: Arbitrary data carried by the message.
        message_id: Unique identifier, auto-generated if not supplied.
        timestamp: Unix epoch seconds, auto-generated if not supplied.
    """

    message_type: MessageType
    payload: Dict[str, Any]
    message_id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    timestamp: float = field(default_factory=time.time)


def create_message(
    message_type: MessageType,
    payload: Dict[str, Any],
) -> WsMessage:
    """Create a validated WsMessage.

    Args:
        message_type: Must be a valid ``MessageType``.
        payload: Non-empty dictionary of message data.

    Returns:
        A new ``WsMessage`` instance.

    Raises:
        ValueError: If *message_type* is not a ``MessageType`` or *payload* is
            empty / not a dict.
    """
    if not isinstance(message_type, MessageType):
        raise ValueError(
            f"message_type must be a MessageType, got {type(message_type).__name__}"
        )
    if not isinstance(payload, dict) or len(payload) == 0:
        raise ValueError("payload must be a non-empty dict")
    return WsMessage(message_type=message_type, payload=payload)


class UIClient:
    """Simulates a connected UI client that receives forwarded messages.

    Attributes:
        client_id: Unique client identifier.
        received_messages: Messages delivered to this client.
        connected: Whether the client is currently connected.
    """

    def __init__(self, client_id: Optional[str] = None) -> None:
        self.client_id: str = client_id or uuid.uuid4().hex[:8]
        self.received_messages: List[WsMessage] = []
        self.connected: bool = True

    def receive(self, message: WsMessage) -> bool:
        """Receive a forwarded message.

        Returns:
            ``True`` if the message was accepted, ``False`` if the client is
            disconnected.
        """
        if not self.connected:
            return False
        self.received_messages.append(message)
        return True

    def disconnect(self) -> None:
        """Mark the client as disconnected."""
        self.connected = False

    def reconnect(self) -> None:
        """Mark the client as connected again."""
        self.connected = True


class LambdaForwarder:
    """Simulates the Lambda layer that forwards messages to UI clients.

    Attributes:
        ui_clients: Registered UI client instances.
        forwarded_count: Total number of individual deliveries made.
    """

    def __init__(self) -> None:
        self.ui_clients: List[UIClient] = []
        self.forwarded_count: int = 0

    def register_client(self, client: UIClient) -> None:
        """Register a UI client to receive forwarded messages.

        Raises:
            ValueError: If *client* is ``None``.
        """
        if client is None:
            raise ValueError("client must not be None")
        self.ui_clients.append(client)

    def unregister_client(self, client: UIClient) -> None:
        """Remove a UI client from the forwarding list."""
        self.ui_clients = [c for c in self.ui_clients if c.client_id != client.client_id]

    def forward(self, message: WsMessage) -> int:
        """Forward a message to all connected UI clients.

        Args:
            message: The ``WsMessage`` to forward.

        Returns:
            The number of clients that successfully received the message.
        """
        delivered = 0
        for client in self.ui_clients:
            if client.receive(message):
                delivered += 1
                self.forwarded_count += 1
        return delivered


class DaemonWsClient:
    """Simulates the DaemonWsClient with persistent WebSocket connection.

    The client connects to the daemon, sends messages, and pipes them through
    the ``LambdaForwarder`` to any connected UI clients.

    Attributes:
        state: Current connection state.
        lambda_forwarder: The Lambda layer used for forwarding.
        sent_messages: All messages sent through this client.
    """

    def __init__(self, lambda_forwarder: LambdaForwarder) -> None:
        if lambda_forwarder is None:
            raise ValueError("lambda_forwarder must not be None")
        self.state: ConnectionState = ConnectionState.DISCONNECTED
        self.lambda_forwarder: LambdaForwarder = lambda_forwarder
        self.sent_messages: List[WsMessage] = []

    def connect(self) -> None:
        """Establish a persistent WebSocket connection.

        Raises:
            RuntimeError: If already connected.
        """
        if self.state == ConnectionState.CONNECTED:
            raise RuntimeError("Already connected")
        self.state = ConnectionState.CONNECTING
        # Simulate handshake
        self.state = ConnectionState.CONNECTED

    def disconnect(self) -> None:
        """Tear down the WebSocket connection.

        Raises:
            RuntimeError: If not currently connected.
        """
        if self.state != ConnectionState.CONNECTED:
            raise RuntimeError("Not connected")
        self.state = ConnectionState.DISCONNECTED

    @property
    def is_connected(self) -> bool:
        """Return ``True`` if the connection is active."""
        return self.state == ConnectionState.CONNECTED

    def send(self, message: WsMessage) -> int:
        """Send a message through the persistent connection.

        The message is forwarded via Lambda to all connected UI clients.

        Args:
            message: The ``WsMessage`` to send.

        Returns:
            Number of UI clients that received the message.

        Raises:
            RuntimeError: If the client is not connected.
        """
        if not self.is_connected:
            raise RuntimeError("Cannot send: client is not connected")
        self.sent_messages.append(message)
        return self.lambda_forwarder.forward(message)


def run_smoke_test() -> Dict[str, Any]:
    """Execute the full E2E smoke test flow.

    Steps:
        1. Create a ``LambdaForwarder`` and register two UI clients.
        2. Create a ``DaemonWsClient`` and connect it.
        3. Send a ``runtime_output`` message and a ``runtime_state`` message.
        4. Verify all UI clients received both messages.
        5. Disconnect and return a summary.

    Returns:
        A dict summarising the test run with keys ``passed``, ``messages_sent``,
        ``total_deliveries``, and ``ui_clients``.
    """
    # -- setup --
    forwarder = LambdaForwarder()
    ui_a = UIClient(client_id="ui-a")
    ui_b = UIClient(client_id="ui-b")
    forwarder.register_client(ui_a)
    forwarder.register_client(ui_b)

    daemon = DaemonWsClient(lambda_forwarder=forwarder)
    daemon.connect()

    # -- send messages --
    msg_output = create_message(
        MessageType.RUNTIME_OUTPUT,
        {"line": "hello from daemon", "stream": "stdout"},
    )
    msg_state = create_message(
        MessageType.RUNTIME_STATE,
        {"status": "running", "progress": 42},
    )

    delivered_output = daemon.send(msg_output)
    delivered_state = daemon.send(msg_state)

    # -- verify --
    all_delivered = delivered_output == 2 and delivered_state == 2
    ui_a_ok = len(ui_a.received_messages) == 2
    ui_b_ok = len(ui_b.received_messages) == 2

    daemon.disconnect()

    passed = all_delivered and ui_a_ok and ui_b_ok and not daemon.is_connected

    return {
        "passed": passed,
        "messages_sent": len(daemon.sent_messages),
        "total_deliveries": forwarder.forwarded_count,
        "ui_clients": {
            "ui-a": len(ui_a.received_messages),
            "ui-b": len(ui_b.received_messages),
        },
    }

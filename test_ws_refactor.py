"""E2E smoke tests for the WebSocket refactor architecture (issue #1074).

Verifies DaemonWsClient persistent connection, message creation, Lambda
forwarding, and UI client delivery for runtime_output and runtime_state
message types.
"""

from __future__ import annotations

import pytest

from ws_refactor import (
    ConnectionState,
    DaemonWsClient,
    LambdaForwarder,
    MessageType,
    UIClient,
    WsMessage,
    create_message,
    run_smoke_test,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def forwarder() -> LambdaForwarder:
    """Return a fresh LambdaForwarder."""
    return LambdaForwarder()


@pytest.fixture
def ui_client() -> UIClient:
    """Return a fresh UIClient."""
    return UIClient(client_id="test-ui")


@pytest.fixture
def daemon(forwarder: LambdaForwarder) -> DaemonWsClient:
    """Return a DaemonWsClient wired to the test forwarder."""
    return DaemonWsClient(lambda_forwarder=forwarder)


@pytest.fixture
def connected_daemon(daemon: DaemonWsClient) -> DaemonWsClient:
    """Return a DaemonWsClient that is already connected."""
    daemon.connect()
    return daemon


@pytest.fixture
def runtime_output_msg() -> WsMessage:
    """Return a sample runtime_output message."""
    return create_message(
        MessageType.RUNTIME_OUTPUT,
        {"line": "hello", "stream": "stdout"},
    )


@pytest.fixture
def runtime_state_msg() -> WsMessage:
    """Return a sample runtime_state message."""
    return create_message(
        MessageType.RUNTIME_STATE,
        {"status": "running", "progress": 50},
    )


# ---------------------------------------------------------------------------
# Tests: WsMessage creation
# ---------------------------------------------------------------------------


class TestMessageCreation:
    """Tests for WsMessage and create_message()."""

    @pytest.mark.parametrize(
        "msg_type",
        [MessageType.RUNTIME_OUTPUT, MessageType.RUNTIME_STATE],
    )
    def test_create_message_valid_types(self, msg_type: MessageType) -> None:
        msg = create_message(msg_type, {"key": "value"})
        assert msg.message_type == msg_type
        assert msg.payload == {"key": "value"}
        assert isinstance(msg.message_id, str) and len(msg.message_id) > 0
        assert msg.timestamp > 0

    def test_create_message_invalid_type_raises(self) -> None:
        with pytest.raises(ValueError, match="MessageType"):
            create_message("bad_type", {"k": "v"})  # type: ignore[arg-type]

    def test_create_message_empty_payload_raises(self) -> None:
        with pytest.raises(ValueError, match="non-empty dict"):
            create_message(MessageType.RUNTIME_OUTPUT, {})

    def test_create_message_non_dict_payload_raises(self) -> None:
        with pytest.raises(ValueError, match="non-empty dict"):
            create_message(MessageType.RUNTIME_OUTPUT, "not a dict")  # type: ignore[arg-type]

    def test_message_immutability(self, runtime_output_msg: WsMessage) -> None:
        with pytest.raises(AttributeError):
            runtime_output_msg.payload = {"new": "data"}  # type: ignore[misc]

    def test_unique_message_ids(self) -> None:
        msgs = [
            create_message(MessageType.RUNTIME_OUTPUT, {"i": i})
            for i in range(1, 20)
        ]
        ids = {m.message_id for m in msgs}
        assert len(ids) == len(msgs), "Message IDs must be unique"


# ---------------------------------------------------------------------------
# Tests: DaemonWsClient connection lifecycle
# ---------------------------------------------------------------------------


class TestDaemonWsClientConnection:
    """Tests for DaemonWsClient connect / disconnect behaviour."""

    def test_initial_state_is_disconnected(self, daemon: DaemonWsClient) -> None:
        assert daemon.state == ConnectionState.DISCONNECTED
        assert not daemon.is_connected

    def test_connect_transitions_to_connected(self, daemon: DaemonWsClient) -> None:
        daemon.connect()
        assert daemon.state == ConnectionState.CONNECTED
        assert daemon.is_connected

    def test_disconnect_transitions_to_disconnected(
        self, connected_daemon: DaemonWsClient
    ) -> None:
        connected_daemon.disconnect()
        assert connected_daemon.state == ConnectionState.DISCONNECTED
        assert not connected_daemon.is_connected

    def test_connect_when_already_connected_raises(
        self, connected_daemon: DaemonWsClient
    ) -> None:
        with pytest.raises(RuntimeError, match="Already connected"):
            connected_daemon.connect()

    def test_disconnect_when_not_connected_raises(
        self, daemon: DaemonWsClient
    ) -> None:
        with pytest.raises(RuntimeError, match="Not connected"):
            daemon.disconnect()

    def test_reconnect_after_disconnect(self, daemon: DaemonWsClient) -> None:
        daemon.connect()
        daemon.disconnect()
        daemon.connect()
        assert daemon.is_connected

    def test_constructor_rejects_none_forwarder(self) -> None:
        with pytest.raises(ValueError, match="must not be None"):
            DaemonWsClient(lambda_forwarder=None)  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# Tests: DaemonWsClient message sending
# ---------------------------------------------------------------------------


class TestDaemonWsClientSend:
    """Tests for sending messages through DaemonWsClient."""

    def test_send_requires_connection(
        self, daemon: DaemonWsClient, runtime_output_msg: WsMessage
    ) -> None:
        with pytest.raises(RuntimeError, match="not connected"):
            daemon.send(runtime_output_msg)

    def test_send_records_message(
        self, connected_daemon: DaemonWsClient, runtime_output_msg: WsMessage
    ) -> None:
        connected_daemon.send(runtime_output_msg)
        assert len(connected_daemon.sent_messages) == 1
        assert connected_daemon.sent_messages[0] is runtime_output_msg

    @pytest.mark.parametrize(
        "msg_type,payload",
        [
            (MessageType.RUNTIME_OUTPUT, {"line": "out", "stream": "stderr"}),
            (MessageType.RUNTIME_STATE, {"status": "idle", "progress": 0}),
        ],
    )
    def test_send_forwards_to_lambda(
        self,
        connected_daemon: DaemonWsClient,
        forwarder: LambdaForwarder,
        ui_client: UIClient,
        msg_type: MessageType,
        payload: dict,
    ) -> None:
        forwarder.register_client(ui_client)
        msg = create_message(msg_type, payload)
        delivered = connected_daemon.send(msg)
        assert delivered == 1
        assert ui_client.received_messages[-1].message_type == msg_type


# ---------------------------------------------------------------------------
# Tests: LambdaForwarder
# ---------------------------------------------------------------------------


class TestLambdaForwarder:
    """Tests for LambdaForwarder registration and forwarding."""

    def test_register_and_forward(
        self, forwarder: LambdaForwarder, ui_client: UIClient, runtime_output_msg: WsMessage
    ) -> None:
        forwarder.register_client(ui_client)
        delivered = forwarder.forward(runtime_output_msg)
        assert delivered == 1
        assert forwarder.forwarded_count == 1

    def test_register_none_raises(self, forwarder: LambdaForwarder) -> None:
        with pytest.raises(ValueError, match="must not be None"):
            forwarder.register_client(None)  # type: ignore[arg-type]

    def test_unregister_client(
        self, forwarder: LambdaForwarder, ui_client: UIClient, runtime_output_msg: WsMessage
    ) -> None:
        forwarder.register_client(ui_client)
        forwarder.unregister_client(ui_client)
        delivered = forwarder.forward(runtime_output_msg)
        assert delivered == 0

    def test_forward_skips_disconnected_clients(
        self, forwarder: LambdaForwarder, runtime_output_msg: WsMessage
    ) -> None:
        client = UIClient(client_id="dc-client")
        client.disconnect()
        forwarder.register_client(client)
        delivered = forwarder.forward(runtime_output_msg)
        assert delivered == 0
        assert len(client.received_messages) == 0

    def test_forward_no_clients(
        self, forwarder: LambdaForwarder, runtime_output_msg: WsMessage
    ) -> None:
        delivered = forwarder.forward(runtime_output_msg)
        assert delivered == 0
        assert forwarder.forwarded_count == 0

    def test_forward_multiple_clients(
        self, forwarder: LambdaForwarder, runtime_output_msg: WsMessage
    ) -> None:
        clients = [UIClient(client_id=f"ui-{i}") for i in range(5)]
        for c in clients:
            forwarder.register_client(c)
        delivered = forwarder.forward(runtime_output_msg)
        assert delivered == 5
        for c in clients:
            assert len(c.received_messages) == 1

    def test_forward_mixed_connected_disconnected(
        self, forwarder: LambdaForwarder, runtime_state_msg: WsMessage
    ) -> None:
        connected = UIClient(client_id="conn")
        disconnected = UIClient(client_id="disc")
        disconnected.disconnect()
        forwarder.register_client(connected)
        forwarder.register_client(disconnected)
        delivered = forwarder.forward(runtime_state_msg)
        assert delivered == 1
        assert len(connected.received_messages) == 1
        assert len(disconnected.received_messages) == 0


# ---------------------------------------------------------------------------
# Tests: UIClient
# ---------------------------------------------------------------------------


class TestUIClient:
    """Tests for UIClient receive, disconnect, reconnect."""

    def test_receive_when_connected(
        self, ui_client: UIClient, runtime_output_msg: WsMessage
    ) -> None:
        assert ui_client.receive(runtime_output_msg) is True
        assert ui_client.received_messages == [runtime_output_msg]

    def test_receive_when_disconnected(
        self, ui_client: UIClient, runtime_output_msg: WsMessage
    ) -> None:
        ui_client.disconnect()
        assert ui_client.receive(runtime_output_msg) is False
        assert ui_client.received_messages == []

    def test_reconnect(self, ui_client: UIClient, runtime_output_msg: WsMessage) -> None:
        ui_client.disconnect()
        ui_client.reconnect()
        assert ui_client.receive(runtime_output_msg) is True

    def test_auto_generated_client_id(self) -> None:
        client = UIClient()
        assert isinstance(client.client_id, str)
        assert len(client.client_id) > 0


# ---------------------------------------------------------------------------
# Tests: Full E2E smoke test
# ---------------------------------------------------------------------------


class TestE2ESmokeTest:
    """End-to-end integration tests exercising the complete flow."""

    def test_run_smoke_test_passes(self) -> None:
        result = run_smoke_test()
        assert result["passed"] is True
        assert result["messages_sent"] == 2
        assert result["total_deliveries"] == 4
        assert result["ui_clients"]["ui-a"] == 2
        assert result["ui_clients"]["ui-b"] == 2

    def test_full_flow_runtime_output(self) -> None:
        """Connect -> send runtime_output -> forward -> verify at UI."""
        forwarder = LambdaForwarder()
        ui = UIClient(client_id="e2e-ui")
        forwarder.register_client(ui)

        daemon = DaemonWsClient(lambda_forwarder=forwarder)
        daemon.connect()

        msg = create_message(
            MessageType.RUNTIME_OUTPUT,
            {"line": "build succeeded", "stream": "stdout"},
        )
        delivered = daemon.send(msg)

        assert delivered == 1
        assert len(ui.received_messages) == 1
        assert ui.received_messages[0].message_type == MessageType.RUNTIME_OUTPUT
        assert ui.received_messages[0].payload["line"] == "build succeeded"

        daemon.disconnect()
        assert not daemon.is_connected

    def test_full_flow_runtime_state(self) -> None:
        """Connect -> send runtime_state -> forward -> verify at UI."""
        forwarder = LambdaForwarder()
        ui = UIClient(client_id="e2e-ui")
        forwarder.register_client(ui)

        daemon = DaemonWsClient(lambda_forwarder=forwarder)
        daemon.connect()

        msg = create_message(
            MessageType.RUNTIME_STATE,
            {"status": "completed", "progress": 100},
        )
        delivered = daemon.send(msg)

        assert delivered == 1
        assert ui.received_messages[0].message_type == MessageType.RUNTIME_STATE
        assert ui.received_messages[0].payload["status"] == "completed"

        daemon.disconnect()

    def test_full_flow_multiple_ui_clients(self) -> None:
        """Messages reach all connected UI clients."""
        forwarder = LambdaForwarder()
        clients = [UIClient(client_id=f"multi-{i}") for i in range(3)]
        for c in clients:
            forwarder.register_client(c)

        daemon = DaemonWsClient(lambda_forwarder=forwarder)
        daemon.connect()

        msg = create_message(MessageType.RUNTIME_OUTPUT, {"data": "broadcast"})
        delivered = daemon.send(msg)

        assert delivered == 3
        for c in clients:
            assert len(c.received_messages) == 1
            assert c.received_messages[0].payload["data"] == "broadcast"

        daemon.disconnect()

    def test_full_flow_disconnected_ui_skipped(self) -> None:
        """Disconnected UI clients do not receive messages."""
        forwarder = LambdaForwarder()
        active = UIClient(client_id="active")
        inactive = UIClient(client_id="inactive")
        inactive.disconnect()
        forwarder.register_client(active)
        forwarder.register_client(inactive)

        daemon = DaemonWsClient(lambda_forwarder=forwarder)
        daemon.connect()

        msg = create_message(MessageType.RUNTIME_STATE, {"status": "running", "progress": 10})
        delivered = daemon.send(msg)

        assert delivered == 1
        assert len(active.received_messages) == 1
        assert len(inactive.received_messages) == 0

        daemon.disconnect()

    def test_full_flow_send_after_disconnect_raises(self) -> None:
        """Sending after disconnecting the daemon raises RuntimeError."""
        forwarder = LambdaForwarder()
        daemon = DaemonWsClient(lambda_forwarder=forwarder)
        daemon.connect()
        daemon.disconnect()

        msg = create_message(MessageType.RUNTIME_OUTPUT, {"line": "late"})
        with pytest.raises(RuntimeError, match="not connected"):
            daemon.send(msg)

    def test_full_flow_multiple_messages_sequential(self) -> None:
        """Multiple messages sent sequentially all arrive in order."""
        forwarder = LambdaForwarder()
        ui = UIClient(client_id="seq-ui")
        forwarder.register_client(ui)

        daemon = DaemonWsClient(lambda_forwarder=forwarder)
        daemon.connect()

        payloads = [{"step": i} for i in range(5)]
        for p in payloads:
            daemon.send(create_message(MessageType.RUNTIME_OUTPUT, p))

        assert len(ui.received_messages) == 5
        for i, received in enumerate(ui.received_messages):
            assert received.payload["step"] == i

        daemon.disconnect()

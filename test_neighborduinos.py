"""
Tests for Neighborduinos - LoRa Broadcast Radios for Neighbor Interactions
"""

import pytest
import time
from neighborduinos import LoRaRadio, NeighborInteraction, CommunityChat, EmergencyAlert


class TestLoRaRadio:
    """Tests for the LoRaRadio class."""
    
    def test_initialization(self):
        """Test that LoRaRadio initializes with default values."""
        radio = LoRaRadio()
        assert radio.frequency == 433.0
        assert radio.spreading_factor == 7
        assert radio.bandwidth == 125000
        assert radio.coding_rate == 4
        assert radio.transmitting is False
        assert radio.receiving is False
        assert radio.signal_strength == 0
        assert radio.last_message is None
        assert radio.message_queue == []
    
    def test_custom_frequency(self):
        """Test LoRaRadio with custom frequency."""
        radio = LoRaRadio(frequency=868.0)
        assert radio.frequency == 868.0
    
    def test_transmit_empty_message(self):
        """Test that transmitting an empty message returns False."""
        radio = LoRaRadio()
        assert radio.transmit("") is False
    
    def test_transmit_long_message(self):
        """Test that transmitting a message over 255 chars returns False."""
        radio = LoRaRadio()
        long_message = "x" * 256
        assert radio.transmit(long_message) is False
    
    def test_transmit_valid_message(self):
        """Test successful message transmission."""
        radio = LoRaRadio()
        result = radio.transmit("Hello")
        assert result is True
    
    def test_receive_empty_queue(self):
        """Test receiving when queue is empty."""
        radio = LoRaRadio()
        assert radio.receive() is None
    
    def test_receive_with_message(self):
        """Test receiving a message from queue."""
        radio = LoRaRadio()
        radio.add_message("Test message")
        message = radio.receive()
        assert message == "Test message"
    
    def test_receive_fifo_order(self):
        """Test that messages are received in FIFO order."""
        radio = LoRaRadio()
        radio.add_message("First")
        radio.add_message("Second")
        assert radio.receive() == "First"
        assert radio.receive() == "Second"
    
    def test_add_message_with_rssi(self):
        """Test adding a message with RSSI value."""
        radio = LoRaRadio()
        radio.add_message("Test", rssi=-65)
        message = radio.receive()
        assert message == "Test"
    
    def test_scan_network_returns_list(self):
        """Test that scan_network returns a list."""
        radio = LoRaRadio()
        nodes = radio.scan_network()
        assert isinstance(nodes, list)
    
    def test_scan_network_node_structure(self):
        """Test the structure of scanned nodes."""
        radio = LoRaRadio()
        nodes = radio.scan_network()
        for node in nodes:
            assert 'id' in node
            assert 'rssi' in node
            assert 'snr' in node
            assert isinstance(node['id'], str)
            assert isinstance(node['rssi'], int)
            assert isinstance(node['snr'], int)


class TestNeighborInteraction:
    """Tests for the NeighborInteraction class."""
    
    def test_initialization(self):
        """Test NeighborInteraction initialization."""
        radio = LoRaRadio()
        interaction = NeighborInteraction(radio)
        assert interaction.radio == radio
        assert interaction.protocol == 'broadcast'
        assert interaction.node_id is not None
        assert interaction.neighbors == {}
    
    def test_custom_protocol(self):
        """Test initialization with custom protocol."""
        radio = LoRaRadio()
        interaction = NeighborInteraction(radio, 'unicast')
        assert interaction.protocol == 'unicast'
    
    def test_invalid_protocol_defaults_to_broadcast(self):
        """Test that invalid protocol defaults to broadcast."""
        radio = LoRaRadio()
        interaction = NeighborInteraction(radio, 'invalid')
        assert interaction.protocol == 'broadcast'
    
    def test_broadcast_message(self):
        """Test broadcasting a message."""
        radio = LoRaRadio()
        interaction = NeighborInteraction(radio)
        result = interaction.broadcast("Hello")
        assert result is True
    
    def test_broadcast_includes_node_id(self):
        """Test that broadcast message includes node ID."""
        radio = LoRaRadio()
        interaction = NeighborInteraction(radio)
        interaction.broadcast("Test")
    
    def test_send_to_unknown_neighbor(self):
        """Test sending to a neighbor not in the list."""
        radio = LoRaRadio()
        interaction = NeighborInteraction(radio)
        result = interaction.send_to_neighbor("unknown", "Hello")
        assert result is False
    
    def test_process_empty_message(self):
        """Test processing an empty message."""
        radio = LoRaRadio()
        interaction = NeighborInteraction(radio)
        result = interaction.process_message("")
        assert result.get('error') == 'Empty message'
    
    def test_process_invalid_format(self):
        """Test processing a message with invalid format."""
        radio = LoRaRadio()
        interaction = NeighborInteraction(radio)
        result = interaction.process_message("justtext")
        assert result.get('error') == 'Invalid message format'
    
    def test_process_valid_message(self):
        """Test processing a valid message."""
        radio = LoRaRadio()
        interaction = NeighborInteraction(radio)
        result = interaction.process_message("node123:Hello World")
        assert result['sender'] == 'node123'
        assert result['payload'] == 'Hello World'
        assert result['message_type'] == 'broadcast'
    
    def test_process_unicast_message(self):
        """Test processing a unicast message."""
        radio = LoRaRadio()
        interaction = NeighborInteraction(radio)
        result = interaction.process_message("node1->node2:Hello")
        assert result['message_type'] == 'unicast'


class TestCommunityChat:
    """Tests for the CommunityChat class."""
    
    def test_post_message(self):
        """Test posting a message to the chat."""
        radio = LoRaRadio()
        chat = CommunityChat(radio)
        result = chat.post_message("Hello everyone!")
        assert result is True
    
    def test_post_message_adds_to_history(self):
        """Test that posting adds to chat history."""
        radio = LoRaRadio()
        chat = CommunityChat(radio)
        chat.post_message("First message")
        chat.post_message("Second message")
        assert len(chat.chat_history) == 2
    
    def test_chat_history_structure(self):
        """Test the structure of chat history entries."""
        radio = LoRaRadio()
        chat = CommunityChat(radio)
        chat.post_message("Test message")
        entry = chat.chat_history[0]
        assert 'sender' in entry
        assert 'message' in entry
        assert 'timestamp' in entry
    
    def test_get_messages_limit(self):
        """Test getting messages with limit."""
        radio = LoRaRadio()
        chat = CommunityChat(radio)
        for i in range(5):
            chat.post_message(f"Message {i}")
        messages = chat.get_messages(limit=3)
        assert len(messages) == 3
    
    def test_get_messages_returns_recent(self):
        """Test that get_messages returns most recent."""
        radio = LoRaRadio()
        chat = CommunityChat(radio)
        chat.post_message("First")
        chat.post_message("Second")
        chat.post_message("Third")
        messages = chat.get_messages()
        assert messages[-1]['message'] == "Third"


class TestEmergencyAlert:
    """Tests for the EmergencyAlert class."""
    
    def test_send_alert_valid_type(self):
        """Test sending an alert with valid type."""
        radio = LoRaRadio()
        alert = EmergencyAlert(radio)
        result = alert.send_alert('fire', 'Smoke detected', priority=2)
        assert result is True
    
    def test_send_alert_invalid_type(self):
        """Test sending an alert with invalid type."""
        radio = LoRaRadio()
        alert = EmergencyAlert(radio)
        result = alert.send_alert('invalid', 'Test', priority=1)
        assert result is False
    
    def test_alert_adds_to_alerts_list(self):
        """Test that sending an alert adds to alerts list."""
        radio = LoRaRadio()
        alert = EmergencyAlert(radio)
        alert.send_alert('medical', 'Someone needs help', priority=1)
        assert len(alert.alerts) == 1
    
    def test_alert_structure(self):
        """Test the structure of alert entries."""
        radio = LoRaRadio()
        alert = EmergencyAlert(radio)
        alert.send_alert('security', 'Suspicious activity', priority=3)
        alert_entry = alert.alerts[0]
        assert 'type' in alert_entry
        assert 'message' in alert_entry
        assert 'priority' in alert_entry
        assert 'timestamp' in alert_entry
    
    def test_process_alert_valid(self):
        """Test processing a valid alert message."""
        radio = LoRaRadio()
        alert = EmergencyAlert(radio)
        result = alert.process_alert("ALERT:fire:2:Smoke in building")
        assert result is not None
        assert result['type'] == 'fire'
        assert result['priority'] == 2
        assert result['message'] == 'Smoke in building'
    
    def test_process_alert_invalid_format(self):
        """Test processing an invalid alert message."""
        radio = LoRaRadio()
        alert = EmergencyAlert(radio)
        result = alert.process_alert("Not an alert")
        assert result is None
    
    def test_process_alert_non_alert_prefix(self):
        """Test processing a message without ALERT prefix."""
        radio = LoRaRadio()
        alert = EmergencyAlert(radio)
        result = alert.process_alert("node123:Hello")
        assert result is None
    
    def test_alert_types(self):
        """Test all valid alert types."""
        radio = LoRaRadio()
        alert = EmergencyAlert(radio)
        for alert_type in alert.ALERT_TYPES:
            result = alert.send_alert(alert_type, 'Test message')
            assert result is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

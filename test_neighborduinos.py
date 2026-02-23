"""
Tests for Neighborduinos - LoRa Broadcast Radios for Neighbor Interactions
"""

import pytest
import time
from neighborduinos import LoRaRadio, NeighborNode


class TestLoRaRadio:
    """Tests for the LoRaRadio class."""
    
    def test_initialization(self):
        """Test that LoRaRadio initializes with default values."""
        radio = LoRaRadio()
        assert radio.frequency == 433.0
        assert radio.power == 20
        assert radio.transmitting is False
        assert radio.receiving is False
        assert radio.buffer == []
        assert isinstance(radio.address, int)
        assert 0 <= radio.address <= 65535
    
    def test_initialization_custom_values(self):
        """Test that LoRaRadio initializes with custom values."""
        radio = LoRaRadio(frequency=868.0, power=14)
        assert radio.frequency == 868.0
        assert radio.power == 14
    
    def test_transmit_valid_message(self):
        """Test transmitting a valid message."""
        radio = LoRaRadio()
        result = radio.transmit("Hello, Neighbor!")
        assert result is True
        assert radio.transmitting is False  # Should reset after transmission
    
    def test_transmit_empty_message(self):
        """Test transmitting an empty message."""
        radio = LoRaRadio()
        result = radio.transmit("")
        assert result is True
    
    def test_transmit_non_string_message_raises_error(self):
        """Test that transmitting a non-string message raises ValueError."""
        radio = LoRaRadio()
        with pytest.raises(ValueError):
            radio.transmit(123)
        with pytest.raises(ValueError):
            radio.transmit(["list", "of", "strings"])
    
    def test_transmit_message_too_long_raises_error(self):
        """Test that transmitting a message over 255 characters raises ValueError."""
        radio = LoRaRadio()
        long_message = "x" * 256
        with pytest.raises(ValueError):
            radio.transmit(long_message)
    
    def test_receive_empty_buffer(self):
        """Test receiving from an empty buffer returns None."""
        radio = LoRaRadio()
        result = radio.receive()
        assert result is None
    
    def test_receive_with_buffered_message(self):
        """Test receiving a buffered message."""
        radio = LoRaRadio()
        radio.add_to_buffer("Test message")
        result = radio.receive()
        assert result == "Test message"
    
    def test_receive_fifo_order(self):
        """Test that messages are received in FIFO order."""
        radio = LoRaRadio()
        radio.add_to_buffer("First")
        radio.add_to_buffer("Second")
        radio.add_to_buffer("Third")
        
        assert radio.receive() == "First"
        assert radio.receive() == "Second"
        assert radio.receive() == "Third"
    
    def test_add_to_buffer(self):
        """Test adding messages to buffer."""
        radio = LoRaRadio()
        radio.add_to_buffer("Message 1")
        radio.add_to_buffer("Message 2")
        assert len(radio.buffer) == 2
        assert radio.buffer[0] == "Message 1"
        assert radio.buffer[1] == "Message 2"
    
    def test_clear_buffer(self):
        """Test clearing the buffer."""
        radio = LoRaRadio()
        radio.add_to_buffer("Message 1")
        radio.add_to_buffer("Message 2")
        radio.clear_buffer()
        assert len(radio.buffer) == 0
    
    def test_set_frequency_valid(self):
        """Test setting a valid frequency."""
        radio = LoRaRadio()
        result = radio.set_frequency(868.0)
        assert result is True
        assert radio.frequency == 868.0
    
    def test_set_frequency_invalid_low(self):
        """Test setting a frequency below valid range."""
        radio = LoRaRadio()
        result = radio.set_frequency(100.0)
        assert result is False
        assert radio.frequency == 433.0  # Should remain unchanged
    
    def test_set_frequency_invalid_high(self):
        """Test setting a frequency above valid range."""
        radio = LoRaRadio()
        result = radio.set_frequency(1000.0)
        assert result is False
        assert radio.frequency == 433.0  # Should remain unchanged
    
    def test_get_address(self):
        """Test getting the radio address."""
        radio = LoRaRadio()
        address = radio.get_address()
        assert isinstance(address, int)
        assert 0 <= address <= 65535


class TestNeighborNode:
    """Tests for the NeighborNode class."""
    
    def test_initialization(self):
        """Test that NeighborNode initializes correctly."""
        node = NeighborNode(node_id=1, name="TestNode")
        assert node.node_id == 1
        assert node.name == "TestNode"
        assert isinstance(node.radio, LoRaRadio)
        assert node.message_history == []
    
    def test_send_message(self):
        """Test sending a message."""
        node = NeighborNode(node_id=1, name="Node1")
        result = node.send_message("Hello, neighbors!")
        assert result is True
        assert len(node.message_history) == 1
        assert node.message_history[0]['type'] == 'sent'
        assert node.message_history[0]['message'] == "Hello, neighbors!"
        assert 'timestamp' in node.message_history[0]
    
    def test_process_received_message(self):
        """Test processing a received message."""
        node = NeighborNode(node_id=1, name="Node1")
        result = node.process_received_message("Hello from neighbor")
        assert result == "Hello from neighbor"
        assert len(node.message_history) == 1
        assert node.message_history[0]['type'] == 'received'
        assert node.message_history[0]['message'] == "Hello from neighbor"
    
    def test_get_history(self):
        """Test getting message history."""
        node = NeighborNode(node_id=1, name="Node1")
        node.send_message("Message 1")
        node.process_received_message("Message 2")
        
        history = node.get_history()
        assert len(history) == 2
        assert history[0]['type'] == 'sent'
        assert history[1]['type'] == 'received'
    
    def test_clear_history(self):
        """Test clearing message history."""
        node = NeighborNode(node_id=1, name="Node1")
        node.send_message("Message 1")
        node.process_received_message("Message 2")
        
        node.clear_history()
        assert len(node.get_history()) == 0
    
    def test_multiple_nodes_communication(self):
        """Test simulated communication between multiple nodes."""
        node1 = NeighborNode(node_id=1, name="Node1")
        node2 = NeighborNode(node_id=2, name="Node2")
        
        # Node1 sends a message
        node1.send_message("Hello from Node1")
        
        # Node2 receives it
        node2.process_received_message("Hello from Node1")
        
        # Verify histories
        assert len(node1.message_history) == 1
        assert len(node2.message_history) == 1
        assert node1.message_history[0]['type'] == 'sent'
        assert node2.message_history[0]['type'] == 'received'

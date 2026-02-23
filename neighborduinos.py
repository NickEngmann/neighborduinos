"""
Neighborduinos - LoRa Broadcast Radios for Neighbor Interactions

A simple Python module for LoRa-based neighbor-to-neighbor communication.
"""

import random
import time


class LoRaRadio:
    """Simple LoRa radio simulation for testing purposes."""
    
    def __init__(self, frequency=433.0, power=20):
        self.frequency = frequency  # MHz
        self.power = power  # dBm
        self.transmitting = False
        self.receiving = False
        self.buffer = []
        self.address = random.randint(0, 65535)
    
    def transmit(self, message, address=None):
        """Transmit a message via LoRa."""
        if not isinstance(message, str):
            raise ValueError("Message must be a string")
        if len(message) > 255:
            raise ValueError("Message too long (max 255 characters)")
        
        self.transmitting = True
        # Simulate transmission delay
        time.sleep(0.01)
        self.transmitting = False
        
        return True
    
    def receive(self):
        """Receive a message from the buffer."""
        if self.buffer:
            return self.buffer.pop(0)
        return None
    
    def add_to_buffer(self, message):
        """Simulate receiving a message by adding to buffer."""
        self.buffer.append(message)
    
    def clear_buffer(self):
        """Clear the receive buffer."""
        self.buffer = []
    
    def set_frequency(self, frequency):
        """Set the operating frequency."""
        if 150.0 <= frequency <= 960.0:
            self.frequency = frequency
            return True
        return False
    
    def get_address(self):
        """Get the radio address."""
        return self.address


class NeighborNode:
    """A node in the neighbor network."""
    
    def __init__(self, node_id, name="Unknown"):
        self.node_id = node_id
        self.name = name
        self.radio = LoRaRadio()
        self.message_history = []
    
    def send_message(self, message, target_address=None):
        """Send a message to another node."""
        success = self.radio.transmit(message, target_address)
        if success:
            self.message_history.append({
                'type': 'sent',
                'message': message,
                'timestamp': time.time()
            })
        return success
    
    def process_received_message(self, message):
        """Process a received message."""
        self.message_history.append({
            'type': 'received',
            'message': message,
            'timestamp': time.time()
        })
        return message
    
    def get_history(self):
        """Get message history."""
        return self.message_history
    
    def clear_history(self):
        """Clear message history."""
        self.message_history = []

"""
Neighborduinos - LoRa Broadcast Radios for Neighbor Interactions

This module provides functionality for LoRa-based communication
between neighboring devices for various interactive applications.
"""

import random
import time
from typing import Optional, List, Dict, Any


class LoRaRadio:
    """Base class for LoRa radio communication."""
    
    def __init__(self, frequency: float = 433.0, spreading_factor: int = 7,
                 bandwidth: int = 125000, coding_rate: int = 4):
        self.frequency = frequency  # in MHz
        self.spreading_factor = spreading_factor
        self.bandwidth = bandwidth  # in Hz
        self.coding_rate = coding_rate
        self.transmitting = False
        self.receiving = False
        self.signal_strength = 0
        self.last_message = None
        self.message_queue: List[Dict[str, Any]] = []
    
    def transmit(self, message: str, power: int = 20) -> bool:
        """Transmit a message via LoRa."""
        if not message or len(message) > 255:
            return False
        
        self.transmitting = True
        # Simulate transmission delay
        time.sleep(0.01)
        self.transmitting = False
        return True
    
    def receive(self, timeout: float = 1.0) -> Optional[str]:
        """Receive a message via LoRa."""
        self.receiving = True
        # Simulate receiving
        time.sleep(0.01)
        self.receiving = False
        
        if self.message_queue:
            return self.message_queue.pop(0).get('payload')
        return None
    
    def add_message(self, payload: str, rssi: int = -50):
        """Add a message to the receive queue (simulated incoming message)."""
        self.message_queue.append({
            'payload': payload,
            'rssi': rssi,
            'timestamp': time.time()
        })
    
    def scan_network(self) -> List[Dict[str, Any]]:
        """Scan for available LoRa nodes in the network."""
        # Simulate scanning - in real implementation this would
        # actually scan the frequency band for active nodes
        nodes = []
        for i in range(random.randint(0, 5)):
            nodes.append({
                'id': f"node_{i}",
                'rssi': random.randint(-100, -30),
                'snr': random.randint(5, 25)
            })
        return nodes


class NeighborInteraction:
    """Base class for neighbor interaction protocols."""
    
    PROTOCOLS = ['broadcast', 'multicast', 'unicast']
    
    def __init__(self, radio: LoRaRadio, protocol: str = 'broadcast'):
        self.radio = radio
        self.protocol = protocol if protocol in self.PROTOCOLS else 'broadcast'
        self.node_id = f"node_{random.randint(1000, 9999)}"
        self.neighbors: Dict[str, Dict[str, Any]] = {}
    
    def broadcast(self, message: str) -> bool:
        """Broadcast a message to all neighbors."""
        return self.radio.transmit(f"{self.node_id}:{message}")
    
    def send_to_neighbor(self, neighbor_id: str, message: str) -> bool:
        """Send a unicast message to a specific neighbor."""
        if neighbor_id not in self.neighbors:
            return False
        return self.radio.transmit(f"{self.node_id}->{neighbor_id}:{message}")
    
    def process_message(self, message: str) -> Dict[str, Any]:
        """Process an incoming message and return parsed data."""
        if not message:
            return {'error': 'Empty message'}
        
        parts = message.split(':')
        if len(parts) < 2:
            return {'error': 'Invalid message format'}
        
        sender = parts[0]
        payload = ':'.join(parts[1:])
        
        return {
            'sender': sender,
            'payload': payload,
            'message_type': 'broadcast' if '->' not in sender else 'unicast'
        }


class CommunityChat(NeighborInteraction):
    """Community chat protocol for neighbor interactions."""
    
    def __init__(self, radio: LoRaRadio):
        super().__init__(radio, 'broadcast')
        self.chat_history: List[Dict[str, Any]] = []
    
    def post_message(self, message: str) -> bool:
        """Post a message to the community chat."""
        success = self.broadcast(message)
        if success:
            self.chat_history.append({
                'sender': self.node_id,
                'message': message,
                'timestamp': time.time()
            })
        return success
    
    def get_messages(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent chat messages."""
        return self.chat_history[-limit:]


class EmergencyAlert(NeighborInteraction):
    """Emergency alert system for neighbor notifications."""
    
    ALERT_TYPES = ['fire', 'medical', 'security', 'utility', 'general']
    
    def __init__(self, radio: LoRaRadio):
        super().__init__(radio, 'broadcast')
        self.alerts: List[Dict[str, Any]] = []
    
    def send_alert(self, alert_type: str, message: str, priority: int = 1) -> bool:
        """Send an emergency alert to neighbors."""
        if alert_type not in self.ALERT_TYPES:
            return False
        
        alert_data = f"ALERT:{alert_type}:{priority}:{message}"
        success = self.broadcast(alert_data)
        
        if success:
            self.alerts.append({
                'type': alert_type,
                'message': message,
                'priority': priority,
                'timestamp': time.time()
            })
        return success
    
    def process_alert(self, message: str) -> Optional[Dict[str, Any]]:
        """Process an incoming alert message."""
        if not message:
            return None
        
        # Handle messages with sender prefix (format: sender:ALERT:...)
        if ':' in message:
            parts = message.split(':')
            if len(parts) >= 2:
                # Check if it's a sender:ALERT format
                if parts[1] == 'ALERT' if len(parts) > 1 else False:
                    sender = parts[0]
                    alert_parts = parts[1:]
                elif parts[0] == 'ALERT':
                    # Direct ALERT format without sender
                    sender = None
                    alert_parts = parts
                else:
                    return None
                
                if len(alert_parts) < 3 or alert_parts[0] != 'ALERT':
                    return None
                
                return {
                    'type': alert_parts[1],
                    'priority': int(alert_parts[2]) if alert_parts[2].isdigit() else 1,
                    'message': ':'.join(alert_parts[3:]),
                    'sender': sender
                }
        
        return None


if __name__ == "__main__":
    # Example usage
    radio = LoRaRadio()
    chat = CommunityChat(radio)
    
    print(f"Node ID: {chat.node_id}")
    print(f"Transmitting message...")
    chat.post_message("Hello neighbors!")
    print("Message sent successfully!")

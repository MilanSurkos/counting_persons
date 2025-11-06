"""
VPS Sender module for sending person count data to remote server.
Handles HTTP communication with retry logic and error handling.
"""

import requests
import json
import time
from datetime import datetime
from typing import Dict, Any
from config import Config


class VPSSender:
    """Handles communication with VPS server."""
    
    def __init__(self):
        self.server_url = Config.VPS_SERVER_URL
        self.api_key = Config.VPS_API_KEY
        self.device_id = Config.DEVICE_ID
        self.location = Config.LOCATION
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'X-API-Key': self.api_key
        })
        
    def send_count_data(self, count: int, additional_data: Dict[str, Any] = None) -> bool:
        """
        Send person count data to VPS server.
        
        Args:
            count: Number of people detected
            additional_data: Optional dictionary with extra data
            
        Returns:
            True if successful, False otherwise
        """
        endpoint = f"{self.server_url}/api/count"
        
        payload = {
            'device_id': self.device_id,
            'location': self.location,
            'count': count,
            'timestamp': datetime.now().isoformat(),
        }
        
        # Add any additional data
        if additional_data:
            payload.update(additional_data)
        
        try:
            if Config.DEBUG:
                print(f"Sending data to {endpoint}: {payload}")
            
            response = self.session.post(
                endpoint,
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                if Config.DEBUG:
                    print(f"✓ Data sent successfully: {response.json()}")
                return True
            else:
                print(f"✗ Server returned status {response.status_code}: {response.text}")
                return False
                
        except requests.exceptions.Timeout:
            print("✗ Request timed out")
            return False
        except requests.exceptions.ConnectionError:
            print("✗ Connection error - cannot reach VPS server")
            return False
        except Exception as e:
            print(f"✗ Error sending data: {e}")
            return False
    
    def send_with_retry(self, count: int, additional_data: Dict[str, Any] = None, 
                       max_retries: int = 3, retry_delay: int = 2) -> bool:
        """
        Send data with automatic retry on failure.
        
        Args:
            count: Number of people detected
            additional_data: Optional dictionary with extra data
            max_retries: Maximum number of retry attempts
            retry_delay: Seconds to wait between retries
            
        Returns:
            True if successful, False if all retries failed
        """
        for attempt in range(max_retries):
            if self.send_count_data(count, additional_data):
                return True
            
            if attempt < max_retries - 1:
                if Config.DEBUG:
                    print(f"Retry {attempt + 1}/{max_retries} in {retry_delay}s...")
                time.sleep(retry_delay)
        
        print(f"✗ Failed to send data after {max_retries} attempts")
        return False
    
    def test_connection(self) -> bool:
        """
        Test connection to VPS server.
        
        Returns:
            True if server is reachable, False otherwise
        """
        endpoint = f"{self.server_url}/api/health"
        
        try:
            response = self.session.get(endpoint, timeout=5)
            if response.status_code == 200:
                print(f"✓ VPS server is reachable at {self.server_url}")
                return True
            else:
                print(f"✗ VPS server responded with status {response.status_code}")
                return False
        except requests.exceptions.ConnectionError:
            print(f"✗ Cannot connect to VPS server at {self.server_url}")
            return False
        except Exception as e:
            print(f"✗ Connection test failed: {e}")
            return False


if __name__ == "__main__":
    # Test the sender
    print("Testing VPS Sender...")
    sender = VPSSender()
    
    # Test connection
    sender.test_connection()
    
    # Test sending data
    test_data = {
        'test': True,
        'message': 'This is a test from vps_sender.py'
    }
    sender.send_with_retry(5, test_data)

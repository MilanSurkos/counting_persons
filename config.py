"""
Configuration module for person counting system.
Loads settings from .env file.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class containing all settings."""
    
    # VPS Server Settings
    VPS_SERVER_URL = os.getenv('VPS_SERVER_URL', 'http://localhost:5000')
    VPS_API_KEY = os.getenv('VPS_API_KEY', 'default_key')
    
    # Camera Settings
    CAMERA_SOURCE = os.getenv('CAMERA_SOURCE', '0')
    CAMERA_WIDTH = int(os.getenv('CAMERA_WIDTH', '640'))
    CAMERA_HEIGHT = int(os.getenv('CAMERA_HEIGHT', '480'))
    CAMERA_FPS = int(os.getenv('CAMERA_FPS', '30'))
    
    # Detection Settings
    CONFIDENCE_THRESHOLD = float(os.getenv('CONFIDENCE_THRESHOLD', '0.5'))
    UPDATE_INTERVAL = int(os.getenv('UPDATE_INTERVAL', '5'))
    
    # Device Information
    DEVICE_ID = os.getenv('DEVICE_ID', 'raspberry_pi_default')
    LOCATION = os.getenv('LOCATION', 'unknown')
    
    # Debug Settings
    DEBUG = os.getenv('DEBUG', 'false').lower() == 'true'
    
    @classmethod
    def validate(cls):
        """Validate configuration settings."""
        errors = []
        
        if not cls.VPS_SERVER_URL:
            errors.append("VPS_SERVER_URL is not set")
        
        if cls.CONFIDENCE_THRESHOLD < 0 or cls.CONFIDENCE_THRESHOLD > 1:
            errors.append("CONFIDENCE_THRESHOLD must be between 0 and 1")
        
        if cls.UPDATE_INTERVAL < 1:
            errors.append("UPDATE_INTERVAL must be at least 1 second")
        
        if errors:
            raise ValueError("Configuration errors:\n" + "\n".join(errors))
        
        return True
    
    @classmethod
    def print_config(cls):
        """Print current configuration (hides sensitive data)."""
        print("=" * 50)
        print("Current Configuration:")
        print("=" * 50)
        print(f"VPS Server URL: {cls.VPS_SERVER_URL}")
        print(f"VPS API Key: {'*' * 8}")
        print(f"Camera Source: {cls.CAMERA_SOURCE}")
        print(f"Camera Resolution: {cls.CAMERA_WIDTH}x{cls.CAMERA_HEIGHT}")
        print(f"Camera FPS: {cls.CAMERA_FPS}")
        print(f"Confidence Threshold: {cls.CONFIDENCE_THRESHOLD}")
        print(f"Update Interval: {cls.UPDATE_INTERVAL}s")
        print(f"Device ID: {cls.DEVICE_ID}")
        print(f"Location: {cls.LOCATION}")
        print(f"Debug Mode: {cls.DEBUG}")
        print("=" * 50)


# Validate configuration on import
if __name__ != "__main__":
    try:
        Config.validate()
    except ValueError as e:
        print(f"Warning: {e}")

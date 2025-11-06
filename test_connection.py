"""
Test Connection Script
Tests connectivity between Raspberry Pi and VPS server.
Run this before starting the main person counter.
"""

import sys
from config import Config
from vps_sender import VPSSender


def print_header(text):
    """Print formatted header."""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def test_configuration():
    """Test if configuration is valid."""
    print_header("Testing Configuration")
    
    try:
        Config.validate()
        print("✓ Configuration is valid")
        
        if Config.DEBUG:
            Config.print_config()
        else:
            print(f"\nVPS Server: {Config.VPS_SERVER_URL}")
            print(f"Device ID: {Config.DEVICE_ID}")
            print(f"Location: {Config.LOCATION}")
        
        return True
    except ValueError as e:
        print(f"✗ Configuration error: {e}")
        return False


def test_vps_connection():
    """Test connection to VPS server."""
    print_header("Testing VPS Connection")
    
    print(f"Attempting to connect to: {Config.VPS_SERVER_URL}")
    
    sender = VPSSender()
    
    # Test health endpoint
    if sender.test_connection():
        print("✓ Successfully connected to VPS server")
        return True
    else:
        print("✗ Failed to connect to VPS server")
        print("\nPossible issues:")
        print("  1. VPS server is not running")
        print("  2. VPS_SERVER_URL in .env is incorrect")
        print("  3. Firewall blocking connection")
        print("  4. Network connectivity issues")
        return False


def test_send_data():
    """Test sending data to VPS."""
    print_header("Testing Data Transmission")
    
    sender = VPSSender()
    
    test_count = 42
    test_data = {
        'test': True,
        'message': 'Connection test from test_connection.py'
    }
    
    print(f"Sending test data (count={test_count})...")
    
    if sender.send_with_retry(test_count, test_data):
        print("✓ Successfully sent test data to VPS")
        print("\nCheck your VPS dashboard to verify the data was received")
        return True
    else:
        print("✗ Failed to send test data")
        print("\nPossible issues:")
        print("  1. VPS_API_KEY in .env doesn't match server")
        print("  2. Server /api/count endpoint not working")
        print("  3. Network issues during transmission")
        return False


def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("  Person Counter - Connection Test")
    print("=" * 60)
    
    # Run tests
    results = {
        'Configuration': test_configuration(),
        'VPS Connection': test_vps_connection(),
        'Data Transmission': test_send_data()
    }
    
    # Summary
    print_header("Test Summary")
    
    all_passed = True
    for test_name, passed in results.items():
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"{test_name:20s}: {status}")
        if not passed:
            all_passed = False
    
    print("\n" + "=" * 60)
    
    if all_passed:
        print("✓ All tests passed! You're ready to run person_counter.py")
        print("=" * 60)
        return 0
    else:
        print("✗ Some tests failed. Please fix the issues before running.")
        print("=" * 60)
        print("\nNext steps:")
        print("  1. Make sure VPS server is running:")
        print("     python vps_server_example.py")
        print("  2. Check your .env file configuration")
        print("  3. Verify network connectivity")
        print("  4. Run this test again")
        return 1


if __name__ == "__main__":
    sys.exit(main())

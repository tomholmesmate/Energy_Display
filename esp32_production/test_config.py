"""
Test Configuration for ESP32 Simulator
Override default config with test values to avoid validation errors.
"""

from config import Config

class TestConfig(Config):
    """Test configuration with valid values for testing."""
    
    # WiFi Configuration (test values)
    WIFI_SSID = "TestNetwork"
    WIFI_PASSWORD = "TestPassword123"
    
    # Faster updates for testing
    UPDATE_INTERVAL_MINUTES = 1
    
    # All other settings inherit from base Config class
    pass
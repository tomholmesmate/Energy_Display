"""
ESP32 Configuration Management
Production configuration for energy display deployment.

This file contains all configuration settings for the ESP32 energy display.
Modify these settings for your specific deployment requirements.
"""

class Config:
    """
    Main configuration class for ESP32 Energy Display.
    
    CUSTOMIZE THESE SETTINGS FOR YOUR DEPLOYMENT:
    - WiFi credentials
    - AMP API settings (when available)
    - Update intervals and thresholds
    - Budget targets
    """
    
    # WiFi Configuration
    WIFI_SSID = "YourWiFiNetwork"           # Replace with your WiFi SSID
    WIFI_PASSWORD = "YourWiFiPassword"      # Replace with your WiFi password
    WIFI_TIMEOUT = 20                       # WiFi connection timeout (seconds)
    
    # Update Configuration
    UPDATE_INTERVAL_MINUTES = 5             # How often to update (5 minutes recommended)
    MAX_UPDATE_RETRIES = 3                  # Max retries on failed updates
    
    # Data Source Configuration
    DATA_SOURCE = "mock"                    # "mock" or "amp" 
    
    # AMP Energy API Configuration (for future use)
    AMP_API_KEY = ""                        # Your AMP API key (when available)
    AMP_CUSTOMER_ID = ""                    # Your AMP customer ID
    AMP_BASE_URL = "https://api.amp.com.au/v1"  # AMP API base URL
    AMP_TIMEOUT = 10                        # API request timeout (seconds)
    
    # Usage Classification Thresholds (from your desktop version)
    USAGE_THRESHOLD_LOW = 1.0               # kW - Low usage threshold
    USAGE_THRESHOLD_MEDIUM = 2.5            # kW - Medium usage threshold
    # Above MEDIUM = HIGH usage
    
    # Budget Configuration (your existing budget logic)
    DAILY_BUDGET = 8.00                     # Daily energy budget ($)
    WEEKLY_BUDGET = 50.00                   # Weekly energy budget ($)
    MONTHLY_BUDGET = 200.00                 # Monthly energy budget ($)
    BUDGET_WARNING_THRESHOLD = 80           # Warning at 80% of budget
    BUDGET_CRITICAL_THRESHOLD = 100         # Critical at 100% of budget
    
    # Display Configuration
    DISPLAY_WIDTH = 296                     # E-ink display width (Waveshare 2.9")
    DISPLAY_HEIGHT = 128                    # E-ink display height
    FULL_REFRESH_INTERVAL = 6               # Full refresh every N updates (anti-ghosting)
    MAX_PARTIAL_REFRESHES = 30              # Force full refresh after this many partials
    
    # Power Management
    DEEP_SLEEP_ENABLED = True               # Enable deep sleep between updates
    LOW_BATTERY_THRESHOLD = 3.3             # Low battery warning threshold (V)
    EMERGENCY_SLEEP_MINUTES = 60            # Emergency sleep duration on errors
    
    # Logging Configuration
    LOG_LEVEL = "INFO"                      # DEBUG, INFO, WARNING, ERROR, CRITICAL
    ENABLE_SERIAL_OUTPUT = True             # Enable serial console output
    
    # Hardware Pin Configuration (Waveshare 2.9" default pins)
    # Modify these if using different pin connections
    EINK_SCK_PIN = 18                       # SPI Clock
    EINK_MOSI_PIN = 23                      # SPI Data (MOSI)
    EINK_CS_PIN = 5                         # Chip Select
    EINK_DC_PIN = 17                        # Data/Command
    EINK_RST_PIN = 16                       # Reset
    EINK_BUSY_PIN = 4                       # Busy signal
    
    # Status LED Pin
    STATUS_LED_PIN = 2                      # Built-in LED pin
    
    # Memory Management
    MAX_CACHE_ENTRIES = 10                  # Maximum cached readings
    GC_THRESHOLD = 80                       # Trigger GC at 80% memory usage
    
    # Error Handling
    MAX_CONSECUTIVE_ERRORS = 5              # Reset after this many errors
    ERROR_RESET_DELAY = 30                  # Delay before reset on critical error
    
    # Rate Configuration (matching your desktop version)
    ELECTRICITY_RATES = {
        'peak': 0.36,                       # Peak rate $/kWh (4pm-9pm)
        'off_peak': 0.22,                   # Off-peak rate $/kWh
        'peak_start_hour': 16,              # Peak period start (4pm)
        'peak_end_hour': 21                 # Peak period end (9pm)
    }
    
    # Currency Configuration
    CURRENCY_SYMBOL = "$"                   # Currency symbol for display
    CURRENCY_DECIMAL_PLACES = 2            # Decimal places for currency
    
    # Development/Testing Configuration
    MOCK_DATA_ENABLED = True                # Enable mock data generation
    MOCK_USAGE_VARIATION = 0.3              # Random variation in mock data (0-1)
    TEST_MODE = False                       # Enable test mode (faster updates, more logging)
    
    @classmethod
    def validate(cls):
        """
        Validate configuration settings.
        Returns list of validation errors.
        """
        errors = []
        
        # Check required WiFi settings
        if not cls.WIFI_SSID or cls.WIFI_SSID == "YourWiFiNetwork":
            errors.append("WIFI_SSID must be configured")
        
        if not cls.WIFI_PASSWORD or cls.WIFI_PASSWORD == "YourWiFiPassword":
            errors.append("WIFI_PASSWORD must be configured")
        
        # Check numeric ranges
        if cls.UPDATE_INTERVAL_MINUTES < 1 or cls.UPDATE_INTERVAL_MINUTES > 60:
            errors.append("UPDATE_INTERVAL_MINUTES must be between 1 and 60")
        
        if cls.USAGE_THRESHOLD_LOW <= 0 or cls.USAGE_THRESHOLD_MEDIUM <= 0:
            errors.append("Usage thresholds must be positive")
            
        if cls.USAGE_THRESHOLD_MEDIUM <= cls.USAGE_THRESHOLD_LOW:
            errors.append("USAGE_THRESHOLD_MEDIUM must be greater than USAGE_THRESHOLD_LOW")
        
        if cls.DAILY_BUDGET <= 0:
            errors.append("DAILY_BUDGET must be positive")
        
        # Check AMP configuration if enabled
        if cls.DATA_SOURCE == "amp":
            if not cls.AMP_API_KEY:
                errors.append("AMP_API_KEY required when DATA_SOURCE is 'amp'")
            if not cls.AMP_CUSTOMER_ID:
                errors.append("AMP_CUSTOMER_ID required when DATA_SOURCE is 'amp'")
        
        # Check pin configurations (basic validation)
        pin_numbers = [
            cls.EINK_SCK_PIN, cls.EINK_MOSI_PIN, cls.EINK_CS_PIN,
            cls.EINK_DC_PIN, cls.EINK_RST_PIN, cls.EINK_BUSY_PIN
        ]
        
        if len(set(pin_numbers)) != len(pin_numbers):
            errors.append("E-ink pin numbers must be unique")
        
        return errors
    
    @classmethod
    def get_runtime_info(cls):
        """Get configuration info for runtime diagnostics."""
        return {
            'data_source': cls.DATA_SOURCE,
            'update_interval': cls.UPDATE_INTERVAL_MINUTES,
            'daily_budget': cls.DAILY_BUDGET,
            'usage_thresholds': {
                'low': cls.USAGE_THRESHOLD_LOW,
                'medium': cls.USAGE_THRESHOLD_MEDIUM
            },
            'deep_sleep_enabled': cls.DEEP_SLEEP_ENABLED,
            'mock_data_enabled': cls.MOCK_DATA_ENABLED
        }
    
    @classmethod
    def print_config_summary(cls):
        """Print configuration summary for startup diagnostics."""
        print("=== Configuration Summary ===")
        print(f"Data Source: {cls.DATA_SOURCE}")
        print(f"Update Interval: {cls.UPDATE_INTERVAL_MINUTES} minutes")
        print(f"Daily Budget: ${cls.DAILY_BUDGET}")
        print(f"Usage Thresholds: {cls.USAGE_THRESHOLD_LOW}kW (low), {cls.USAGE_THRESHOLD_MEDIUM}kW (medium)")
        print(f"Deep Sleep: {'Enabled' if cls.DEEP_SLEEP_ENABLED else 'Disabled'}")
        print(f"Display: {cls.DISPLAY_WIDTH}x{cls.DISPLAY_HEIGHT}")
        print(f"Log Level: {cls.LOG_LEVEL}")
        
        if cls.DATA_SOURCE == "amp":
            print(f"AMP API: {cls.AMP_BASE_URL}")
            print(f"AMP Customer: {cls.AMP_CUSTOMER_ID[:8]}..." if cls.AMP_CUSTOMER_ID else "Not configured")
        
        # Validate and show any errors
        errors = cls.validate()
        if errors:
            print(f"Configuration Errors: {len(errors)}")
            for error in errors:
                print(f"  - {error}")
        else:
            print("Configuration: Valid")
        
        print("=" * 30)


# Alternative configurations for different deployment scenarios

class DevelopmentConfig(Config):
    """Configuration for development/testing."""
    UPDATE_INTERVAL_MINUTES = 1            # Faster updates for testing
    LOG_LEVEL = "DEBUG"                     # Verbose logging
    TEST_MODE = True                        # Enable test mode
    DEEP_SLEEP_ENABLED = False              # Disable sleep for easier debugging
    MOCK_DATA_ENABLED = True                # Always use mock data


class ProductionConfig(Config):
    """Configuration for production deployment."""
    LOG_LEVEL = "WARNING"                   # Minimal logging
    DEEP_SLEEP_ENABLED = True               # Enable power saving
    MOCK_DATA_ENABLED = False               # Use real data only
    TEST_MODE = False                       # Disable test mode


class BatteryOptimizedConfig(Config):
    """Configuration optimized for battery operation."""
    UPDATE_INTERVAL_MINUTES = 10           # Longer intervals to save power
    FULL_REFRESH_INTERVAL = 12             # Less frequent full refreshes
    LOG_LEVEL = "ERROR"                     # Minimal logging
    DEEP_SLEEP_ENABLED = True               # Essential for battery life
    EMERGENCY_SLEEP_MINUTES = 120           # Longer emergency sleep


# Select configuration based on deployment needs
# Change this line to select different configuration profiles
CurrentConfig = Config  # Default configuration

# For development: CurrentConfig = DevelopmentConfig
# For production: CurrentConfig = ProductionConfig  
# For battery: CurrentConfig = BatteryOptimizedConfig
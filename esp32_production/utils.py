"""
ESP32 Utility Functions
Common utilities for ESP32 energy display system.

Features:
- Power-efficient logging system
- Time and date formatting
- Deep sleep calculation
- Error handling and recovery
- Memory management utilities
- Configuration helpers

REUSED COMPONENTS:
- Date/time formatting logic
- Error handling patterns
- Configuration validation

NEW COMPONENTS:  
- ESP32-specific memory management
- Deep sleep timing calculations
- Hardware diagnostic utilities
"""

import utime as time
import machine
import gc
import sys
from micropython import const, mem_info

# Log levels
LOG_DEBUG = const(0)
LOG_INFO = const(1)  
LOG_WARNING = const(2)
LOG_ERROR = const(3)
LOG_CRITICAL = const(4)

# Default update interval (5 minutes in seconds)
DEFAULT_UPDATE_INTERVAL = const(300)

class SimpleLogger:
    """
    Memory-efficient logger for ESP32.
    Avoids string formatting overhead when not needed.
    """
    
    def __init__(self, name, level=LOG_INFO):
        self.name = name
        self.level = level
        
        # Log level names
        self.level_names = {
            LOG_DEBUG: "DEBUG",
            LOG_INFO: "INFO", 
            LOG_WARNING: "WARN",
            LOG_ERROR: "ERROR",
            LOG_CRITICAL: "CRIT"
        }
    
    def _log(self, level, message):
        """Internal logging method."""
        if level >= self.level:
            timestamp = time.localtime()
            time_str = f"{timestamp[3]:02d}:{timestamp[4]:02d}:{timestamp[5]:02d}"
            level_str = self.level_names.get(level, "UNKNOWN")
            print(f"{time_str} [{level_str}] {self.name}: {message}")
    
    def debug(self, message):
        self._log(LOG_DEBUG, message)
    
    def info(self, message):
        self._log(LOG_INFO, message)
    
    def warning(self, message):
        self._log(LOG_WARNING, message)
    
    def error(self, message):
        self._log(LOG_ERROR, message)
    
    def critical(self, message):
        self._log(LOG_CRITICAL, message)


def setup_logging(name, level='INFO'):
    """
    Setup logger for module.
    
    Args:
        name: Logger name
        level: Log level string ('DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL')
    
    Returns:
        SimpleLogger instance
    """
    level_map = {
        'DEBUG': LOG_DEBUG,
        'INFO': LOG_INFO,
        'WARNING': LOG_WARNING, 
        'ERROR': LOG_ERROR,
        'CRITICAL': LOG_CRITICAL
    }
    
    log_level = level_map.get(level.upper(), LOG_INFO)
    return SimpleLogger(name, log_level)


def get_next_wake_time(update_interval_minutes=5):
    """
    Calculate optimal wake time for next update cycle.
    
    Args:
        update_interval_minutes: Minutes between updates
    
    Returns:
        int: Sleep duration in seconds
    """
    # Convert to seconds
    interval_seconds = update_interval_minutes * 60
    
    # Get current time
    current_time = time.localtime()
    current_minute = current_time[4]
    
    # Align wake times to clean intervals (e.g., :00, :05, :10, :15)
    # This helps with consistent data collection timing
    if update_interval_minutes == 5:
        # Wake at 5-minute intervals
        next_minute = ((current_minute // 5) + 1) * 5
        if next_minute >= 60:
            next_minute = 0
            
        minutes_to_wait = (next_minute - current_minute) % 60
        if minutes_to_wait == 0:
            minutes_to_wait = 5
            
        return minutes_to_wait * 60
    
    else:
        # Default: just use the interval
        return interval_seconds


def format_time(timestamp=None):
    """
    Format timestamp for display.
    REUSED: Time formatting logic from desktop version.
    
    Args:
        timestamp: Unix timestamp or None for current time
        
    Returns:
        str: Formatted time string (HH:MM)
    """
    if timestamp is None:
        t = time.localtime()
    else:
        t = time.localtime(timestamp)
    
    return f"{t[3]:02d}:{t[4]:02d}"


def format_date(timestamp=None):
    """
    Format date for display.
    REUSED: Date formatting logic from desktop version.
    
    Args:
        timestamp: Unix timestamp or None for current time
        
    Returns:
        str: Formatted date string (DD/MM)
    """
    if timestamp is None:
        t = time.localtime()
    else:
        t = time.localtime(timestamp)
    
    return f"{t[2]:02d}/{t[1]:02d}"


def format_currency(amount, symbol="$"):
    """
    Format currency for display.
    REUSED: Currency formatting from desktop version.
    
    Args:
        amount: Amount to format
        symbol: Currency symbol
        
    Returns:
        str: Formatted currency string
    """
    return f"{symbol}{amount:.2f}"


def format_power(power_kw, units="kW"):
    """
    Format power reading for display.
    REUSED: Power formatting from desktop version.
    
    Args:
        power_kw: Power in kilowatts
        units: Units string
        
    Returns:
        str: Formatted power string
    """
    return f"{power_kw:.1f} {units}"


def handle_error(error_message, logger=None):
    """
    Centralized error handling for ESP32.
    
    Args:
        error_message: Error description
        logger: Optional logger instance
    """
    if logger:
        logger.error(error_message)
    else:
        print(f"ERROR: {error_message}")
    
    # Force garbage collection after error
    gc.collect()
    
    # Print memory info for debugging
    print("Memory after error:")
    mem_info()


def check_memory_health():
    """
    Check ESP32 memory health and trigger cleanup if needed.
    
    Returns:
        dict: Memory status information
    """
    # Get memory stats
    free_mem = gc.mem_free()
    allocated_mem = gc.mem_alloc()
    total_mem = free_mem + allocated_mem
    
    # Calculate usage percentage
    usage_percent = (allocated_mem / total_mem) * 100
    
    # Trigger cleanup if memory usage is high
    if usage_percent > 80:
        print(f"High memory usage ({usage_percent:.1f}%) - triggering cleanup")
        gc.collect()
        
        # Recalculate after cleanup
        free_mem = gc.mem_free()
        allocated_mem = gc.mem_alloc()
        usage_percent = (allocated_mem / (free_mem + allocated_mem)) * 100
    
    return {
        'free': free_mem,
        'allocated': allocated_mem,
        'usage_percent': usage_percent,
        'health': 'good' if usage_percent < 70 else 'warning' if usage_percent < 85 else 'critical'
    }


def get_system_info():
    """
    Get comprehensive system information for diagnostics.
    
    Returns:
        dict: System information
    """
    # Get basic system info
    freq = machine.freq()
    
    # Get reset cause
    reset_causes = {
        machine.PWRON_RESET: "Power On",
        machine.HARD_RESET: "Hard Reset", 
        machine.WDT_RESET: "Watchdog",
        machine.DEEPSLEEP_RESET: "Deep Sleep",
        machine.SOFT_RESET: "Soft Reset"
    }
    
    reset_cause = reset_causes.get(machine.reset_cause(), "Unknown")
    
    # Memory info
    memory = check_memory_health()
    
    # Uptime (approximate)
    uptime_ms = time.ticks_ms()
    uptime_seconds = uptime_ms // 1000
    
    return {
        'cpu_freq': freq,
        'reset_cause': reset_cause,
        'uptime_seconds': uptime_seconds,
        'memory': memory,
        'micropython_version': sys.version,
        'platform': sys.platform
    }


def safe_file_write(filename, data, max_retries=3):
    """
    Safely write data to file with retry logic.
    
    Args:
        filename: File to write
        data: Data to write (string or dict for JSON)
        max_retries: Maximum retry attempts
        
    Returns:
        bool: True if write successful
    """
    import ujson as json
    
    for attempt in range(max_retries):
        try:
            # Create backup if file exists
            backup_name = f"{filename}.bak"
            try:
                with open(filename, 'r') as src:
                    with open(backup_name, 'w') as dst:
                        dst.write(src.read())
            except:
                pass  # Original file doesn't exist
            
            # Write new data
            with open(filename, 'w') as f:
                if isinstance(data, dict) or isinstance(data, list):
                    json.dump(data, f)
                else:
                    f.write(str(data))
            
            return True
            
        except Exception as e:
            print(f"File write attempt {attempt + 1} failed: {e}")
            if attempt < max_retries - 1:
                time.sleep(0.5)
    
    return False


def safe_file_read(filename, default=None):
    """
    Safely read data from file with error handling.
    
    Args:
        filename: File to read
        default: Default value if read fails
        
    Returns:
        File contents or default value
    """
    import ujson as json
    
    try:
        with open(filename, 'r') as f:
            content = f.read()
            
            # Try to parse as JSON first
            try:
                return json.loads(content)
            except:
                # Return as string if not valid JSON
                return content
                
    except Exception as e:
        print(f"File read error for {filename}: {e}")
        return default


def validate_config(config):
    """
    Validate configuration object for required fields.
    REUSED: Configuration validation from desktop version.
    
    Args:
        config: Configuration object to validate
        
    Returns:
        list: List of validation errors
    """
    errors = []
    
    # Required fields
    required_fields = [
        ('WIFI_SSID', str),
        ('WIFI_PASSWORD', str),
        ('UPDATE_INTERVAL_MINUTES', int),
        ('DAILY_BUDGET', (int, float))
    ]
    
    for field_name, field_type in required_fields:
        if not hasattr(config, field_name):
            errors.append(f"Missing required field: {field_name}")
        else:
            value = getattr(config, field_name)
            if not isinstance(value, field_type):
                errors.append(f"Invalid type for {field_name}: expected {field_type}, got {type(value)}")
    
    # Validate ranges
    if hasattr(config, 'UPDATE_INTERVAL_MINUTES'):
        if config.UPDATE_INTERVAL_MINUTES < 1 or config.UPDATE_INTERVAL_MINUTES > 60:
            errors.append("UPDATE_INTERVAL_MINUTES must be between 1 and 60")
    
    if hasattr(config, 'DAILY_BUDGET'):
        if config.DAILY_BUDGET <= 0:
            errors.append("DAILY_BUDGET must be positive")
    
    return errors


def restart_with_delay(delay_seconds=5):
    """
    Restart ESP32 after delay with user notification.
    
    Args:
        delay_seconds: Delay before restart
    """
    print(f"System will restart in {delay_seconds} seconds...")
    
    for i in range(delay_seconds, 0, -1):
        print(f"Restarting in {i}...")
        time.sleep(1)
    
    print("Restarting now...")
    machine.reset()


def emergency_cleanup():
    """
    Emergency cleanup before critical failure.
    Saves essential state and prepares for restart.
    """
    print("Performing emergency cleanup...")
    
    try:
        # Force garbage collection
        gc.collect()
        
        # Try to save current timestamp for recovery
        timestamp = time.time()
        safe_file_write('emergency_state.json', {'timestamp': timestamp, 'reason': 'emergency_cleanup'})
        
        # Brief delay to let file operations complete
        time.sleep(1)
        
    except Exception as e:
        print(f"Emergency cleanup failed: {e}")
    
    print("Emergency cleanup completed")


# Diagnostic and testing utilities
def run_memory_test():
    """Run memory allocation test."""
    print("Running memory test...")
    
    initial = check_memory_health()
    print(f"Initial memory: {initial}")
    
    # Allocate test memory
    test_data = []
    for i in range(100):
        test_data.append(f"Test string {i} " * 10)
    
    during = check_memory_health()
    print(f"During test: {during}")
    
    # Clean up
    del test_data
    gc.collect()
    
    final = check_memory_health()
    print(f"After cleanup: {final}")


def run_file_system_test():
    """Test file system operations."""
    print("Running file system test...")
    
    test_file = "test_file.txt"
    test_data = {"test": "data", "number": 42}
    
    # Test write
    if safe_file_write(test_file, test_data):
        print("File write successful")
        
        # Test read
        read_data = safe_file_read(test_file)
        if read_data == test_data:
            print("File read successful")
        else:
            print(f"File read mismatch: expected {test_data}, got {read_data}")
        
        # Cleanup
        try:
            import uos
            uos.remove(test_file)
            uos.remove(test_file + ".bak")  # Remove backup too
            print("Test files cleaned up")
        except:
            pass
    else:
        print("File write failed")


if __name__ == "__main__":
    # Run diagnostics if executed directly
    print("=== ESP32 Utilities Diagnostics ===")
    
    # System info
    info = get_system_info()
    for key, value in info.items():
        print(f"{key}: {value}")
    
    # Memory test
    run_memory_test()
    
    # File system test
    run_file_system_test()
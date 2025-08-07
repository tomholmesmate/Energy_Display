"""
ESP32 Energy IHD - Main Application Entry Point
Production-ready e-ink energy display system

This is the boot logic that handles:
- Deep sleep cycle management
- WiFi connection
- Data fetching and display updates
- Error recovery and watchdog reset

Reuses existing logic from desktop version for consistency.
"""

import gc
import machine
import time
import uos
from machine import Pin, RTC, deepsleep, reset_cause, DEEPSLEEP_RESET

# Local imports - reusing desktop logic where possible
from wifi import WiFiManager
from fetcher import EnergyDataManager  # Migrated from data_fetcher.py
from render import EInkRenderer        # New e-ink specific renderer
from utils import setup_logging, get_next_wake_time, handle_error
from config import Config

# Global configuration
config = Config()
logger = setup_logging('MAIN', config.LOG_LEVEL)

# Hardware setup
rtc = RTC()
led = Pin(2, Pin.OUT)  # Built-in LED for status

class EnergyIHDApp:
    """
    Main application controller for ESP32 deployment.
    Handles wake/sleep cycles and coordinates all subsystems.
    """
    
    def __init__(self):
        self.wifi = WiFiManager(config.WIFI_SSID, config.WIFI_PASSWORD)
        self.data_manager = EnergyDataManager(config)  # Uses your existing logic
        self.renderer = EInkRenderer(config)
        
        # Track update cycles to prevent excessive refreshes
        self.update_count = 0
        self.last_full_refresh = 0
        
        logger.info("Energy IHD initialized")
    
    def startup_sequence(self):
        """Handle startup tasks based on wake reason."""
        wake_reason = reset_cause()
        
        if wake_reason == DEEPSLEEP_RESET:
            logger.info("Woke from deep sleep")
            # Status blink - 2 quick flashes
            for _ in range(2):
                led.on()
                time.sleep(0.1)
                led.off()
                time.sleep(0.1)
        else:
            logger.info("Cold boot or reset")
            # Status blink - 3 long flashes  
            for _ in range(3):
                led.on()
                time.sleep(0.3)
                led.off()
                time.sleep(0.2)
            
            # Initialize display on first boot
            self.renderer.initialize_display()
            self.renderer.show_startup_screen()
    
    def connect_wifi(self):
        """Establish WiFi connection with retry logic."""
        max_attempts = 3
        
        for attempt in range(max_attempts):
            try:
                if self.wifi.connect(timeout=15):
                    logger.info(f"WiFi connected: {self.wifi.get_ip()}")
                    led.on()  # Solid LED = connected
                    return True
                    
            except Exception as e:
                logger.error(f"WiFi attempt {attempt + 1} failed: {e}")
                
            time.sleep(2)
        
        logger.error("WiFi connection failed - using cached data")
        return False
    
    def update_display(self, wifi_connected=False):
        """
        Fetch data and update e-ink display.
        Reuses your existing data processing logic.
        """
        try:
            # Fetch energy data (your existing logic in fetcher.py)
            if wifi_connected:
                reading = self.data_manager.get_current_usage()
                budget_status = self.data_manager.get_budget_status()
            else:
                # Use cached/mock data when offline
                reading = self.data_manager.get_cached_reading()
                budget_status = self.data_manager.get_cached_budget()
            
            if reading is None:
                logger.error("No data available for display")
                self.renderer.show_error_screen("No Data Available")
                return False
            
            # Determine refresh type based on proven e-ink practices
            self.update_count += 1
            current_time = time.time()
            
            # Full refresh every 6 updates or every 30 minutes (anti-ghosting)
            needs_full_refresh = (
                self.update_count % 6 == 0 or 
                current_time - self.last_full_refresh > 1800 or
                self.last_full_refresh == 0
            )
            
            if needs_full_refresh:
                logger.info("Performing full display refresh")
                self.renderer.render_main_screen(reading, budget_status, full_refresh=True)
                self.last_full_refresh = current_time
            else:
                logger.info("Performing partial display update")
                self.renderer.render_main_screen(reading, budget_status, full_refresh=False)
            
            return True
            
        except Exception as e:
            handle_error(f"Display update failed: {e}")
            self.renderer.show_error_screen(f"Update Error: {str(e)[:20]}")
            return False
    
    def cleanup_and_sleep(self):
        """Clean up resources and enter deep sleep."""
        try:
            # Save any critical data to RTC memory
            # (Your budget/cost tracking can persist here)
            
            # Disconnect WiFi to save power
            self.wifi.disconnect()
            
            # Power down display (important for e-ink longevity)
            self.renderer.power_down()
            
            # LED off
            led.off()
            
            # Force garbage collection before sleep
            gc.collect()
            
            # Calculate next wake time (your existing logic in utils.py)
            sleep_duration = get_next_wake_time(config.UPDATE_INTERVAL_MINUTES)
            
            logger.info(f"Entering deep sleep for {sleep_duration} seconds")
            
            # Enter deep sleep - lowest power consumption
            deepsleep(sleep_duration * 1000)  # milliseconds
            
        except Exception as e:
            logger.error(f"Sleep preparation failed: {e}")
            # Fallback: reset after 30 seconds
            time.sleep(30)
            machine.reset()
    
    def run(self):
        """Main application run loop."""
        try:
            # Startup sequence
            self.startup_sequence()
            
            # Connect to WiFi
            wifi_connected = self.connect_wifi()
            
            # Update display with latest data
            success = self.update_display(wifi_connected)
            
            if success:
                logger.info("Display update completed successfully")
            else:
                logger.warning("Display update had issues")
            
            # Wait a moment to let everything settle
            time.sleep(2)
            
            # Enter sleep mode
            self.cleanup_and_sleep()
            
        except Exception as e:
            handle_error(f"Critical application error: {e}")
            
            # Emergency fallback: show error and reset
            try:
                self.renderer.show_error_screen("System Error")
                time.sleep(5)
            except:
                pass
                
            machine.reset()


def main():
    """
    Main entry point - handles uncaught exceptions and system recovery.
    """
    try:
        logger.info("=== ESP32 Energy IHD Starting ===")
        
        # Create and run application
        app = EnergyIHDApp()
        app.run()
        
    except MemoryError:
        logger.error("Out of memory - forcing garbage collection and reset")
        gc.collect()
        time.sleep(1)
        machine.reset()
        
    except Exception as e:
        handle_error(f"Unhandled exception in main: {e}")
        time.sleep(5)
        machine.reset()


# Entry point when uploaded to ESP32
if __name__ == "__main__":
    main()
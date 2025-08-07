#!/usr/bin/env python3
"""
Energy Usage Monitor - Main Application
Simulates a UK-style in-home energy display for personal smart meter data.

This simulator helps finalize logic and layout before deploying to ESP32 + e-ink hardware.
"""

import time
import signal
import sys
from datetime import datetime, timedelta

from data_fetcher import MockPowerFetcher
from rates import ElectricityRates  
from display_sim import EnergyDisplaySimulator


class EnergyMonitor:
    """Main application class for the energy monitoring system."""
    
    def __init__(self, update_interval: float = 2.0):
        """
        Initialize the energy monitor.
        
        Args:
            update_interval: Time between updates in seconds (2s for testing, 300s for real use)
        """
        self.update_interval = update_interval
        self.power_fetcher = MockPowerFetcher()
        self.rates = ElectricityRates()
        self.display = EnergyDisplaySimulator()
        self.running = False
        
        # Track costs for incremental updates
        self.last_update_time = None
        
    def calculate_cost_increment(self, power_kw: float, elapsed_seconds: float) -> float:
        """Calculate cost increment for the elapsed time period."""
        if elapsed_seconds <= 0:
            return 0.0
            
        # Convert seconds to hours for cost calculation
        elapsed_hours = elapsed_seconds / 3600.0
        current_rate = self.rates.get_current_rate()
        
        # Cost = Power (kW) × Time (hours) × Rate ($/kWh)
        return power_kw * elapsed_hours * current_rate
        
    def setup_signal_handlers(self):
        """Set up graceful shutdown on Ctrl+C."""
        def signal_handler(signum, frame):
            print("\n\n🛑 Shutting down Energy Monitor...")
            print(f"📊 Final daily cost: ${self.rates.get_daily_cost():.2f}")
            print("👋 Goodbye!")
            self.running = False
            sys.exit(0)
            
        signal.signal(signal.SIGINT, signal_handler)
        
    def run(self):
        """Main application loop."""
        self.setup_signal_handlers()
        self.display.display_startup_message()
        time.sleep(3)
        
        self.running = True
        self.last_update_time = datetime.now()
        
        print("🚀 Energy Monitor started! Press Ctrl+C to stop.\n")
        
        try:
            while self.running:
                current_time = datetime.now()
                
                # Get current power reading
                current_power = self.power_fetcher.get_current_power_draw()
                
                # Calculate cost increment since last update
                if self.last_update_time:
                    elapsed_seconds = (current_time - self.last_update_time).total_seconds()
                    cost_increment = self.calculate_cost_increment(current_power, elapsed_seconds)
                    self.rates.add_to_daily_cost(cost_increment)
                
                # Get current rate information
                rate_info = self.rates.get_rate_info()
                
                # Update display
                self.display.display_dashboard(current_power, rate_info)
                
                # Update timing
                self.last_update_time = current_time
                
                # Wait for next update
                time.sleep(self.update_interval)
                
        except KeyboardInterrupt:
            # This should be handled by signal handler, but just in case
            print("\n\n🛑 Monitor stopped by user")
        except Exception as e:
            self.display.display_error(f"Unexpected error: {e}")
            sys.exit(1)


def main():
    """Entry point for the application."""
    print("⚡ UK-Style Energy Display Simulator")
    print("🏠 Preparing your personal energy monitoring system...\n")
    
    # For testing, update every 2 seconds
    # For production with real meter, use 300 seconds (5 minutes)
    update_interval = 2.0
    
    monitor = EnergyMonitor(update_interval=update_interval)
    monitor.run()


if __name__ == "__main__":
    main()
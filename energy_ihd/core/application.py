"""
Main application controller for the Energy IHD system.
Coordinates all subsystems and manages the application lifecycle.
"""

import time
import logging
from typing import Optional
from datetime import datetime

from ..data.data_fetcher import DataFetcher
from ..data.budget_manager import BudgetManager
from ..ui.display import DisplayController
from ..navigation.menu_controller import MenuController
from ..settings.config_manager import ConfigManager
from ..utils.logger import setup_logger


class EnergyIHDApp:
    """
    Main application class for the Energy In-Home Display.
    
    Coordinates all subsystems:
    - Data fetching from smart meters
    - Budget tracking and management
    - UI display and navigation
    - Settings and configuration
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize the Energy IHD application.
        
        Args:
            config_path: Path to configuration file (optional)
        """
        # Setup logging
        self.logger = setup_logger(__name__)
        self.logger.info("Initializing Energy IHD Application")
        
        # Initialize core components
        self.config_manager = ConfigManager(config_path)
        self.data_fetcher = DataFetcher(self.config_manager)
        self.budget_manager = BudgetManager(self.config_manager)
        self.display_controller = DisplayController(self.config_manager)
        self.menu_controller = MenuController(self.config_manager)
        
        # Application state
        self.running = False
        self.current_view = "main"
        self.last_update_time = None
        self.update_interval = self.config_manager.get_setting("update_interval", 30)
        
        # Connect menu callbacks
        self._setup_menu_callbacks()
        
    def _setup_menu_callbacks(self):
        """Setup callbacks for menu system interactions."""
        callbacks = {
            'refresh_data': self._refresh_data,
            'change_view': self._change_view,
            'toggle_mode': self._toggle_display_mode,
            'open_settings': self._open_settings,
            'set_budget': self._set_budget,
            'exit_app': self._exit_application
        }
        
        for action, callback in callbacks.items():
            self.menu_controller.register_callback(action, callback)
    
    def start(self):
        """Start the Energy IHD application."""
        self.logger.info("Starting Energy IHD Application")
        self.running = True
        
        try:
            # Display startup screen
            self.display_controller.show_startup_screen()
            time.sleep(2)
            
            # Initial data fetch
            self._refresh_data()
            
            # Main application loop
            self._main_loop()
            
        except KeyboardInterrupt:
            self.logger.info("Application interrupted by user")
        except Exception as e:
            self.logger.error(f"Application error: {e}")
            raise
        finally:
            self.shutdown()
    
    def _main_loop(self):
        """Main application event loop."""
        while self.running:
            try:
                current_time = datetime.now()
                
                # Check if data update is needed
                if (self.last_update_time is None or 
                    (current_time - self.last_update_time).seconds >= self.update_interval):
                    self._refresh_data()
                    self.last_update_time = current_time
                
                # Handle user input (touch/buttons)
                self._handle_input()
                
                # Update display if needed
                self._update_display()
                
                # Brief sleep to prevent CPU spinning
                time.sleep(0.1)
                
            except Exception as e:
                self.logger.error(f"Error in main loop: {e}")
                # Continue running unless critical error
                time.sleep(1)
    
    def _handle_input(self):
        """
        Handle user input from touch screen or physical buttons.
        
        NOTE: This is a placeholder for actual input handling.
        In ESP32 implementation, this would interface with:
        - Touch screen driver
        - Physical button GPIO pins
        - Gesture recognition
        """
        # TODO: Implement actual input handling
        # For now, simulate with keyboard input in development
        pass
    
    def _refresh_data(self):
        """Refresh energy usage data from smart meter."""
        try:
            self.logger.debug("Refreshing energy data")
            
            # Fetch latest usage data
            usage_data = self.data_fetcher.get_current_usage()
            
            # Update budget tracking
            if usage_data:
                self.budget_manager.update_usage(usage_data)
            
            self.logger.debug("Data refresh completed")
            
        except Exception as e:
            self.logger.error(f"Failed to refresh data: {e}")
            # Continue with cached/mock data
    
    def _update_display(self):
        """Update the display with current data."""
        try:
            # Get current usage data
            usage_data = self.data_fetcher.get_cached_usage()
            budget_info = self.budget_manager.get_current_status()
            
            # Update display based on current view
            if self.current_view == "main":
                self.display_controller.show_main_screen(usage_data, budget_info)
            elif self.current_view == "history":
                historical_data = self.data_fetcher.get_historical_data()
                self.display_controller.show_history_screen(historical_data)
            elif self.current_view == "budget":
                self.display_controller.show_budget_screen(budget_info)
            elif self.current_view == "settings":
                self.display_controller.show_settings_screen()
                
        except Exception as e:
            self.logger.error(f"Display update error: {e}")
    
    # Menu callback methods
    def _change_view(self, new_view: str):
        """Change current display view."""
        self.current_view = new_view
        self.logger.info(f"Changed view to: {new_view}")
    
    def _refresh_data(self):
        """Manual data refresh callback."""
        self._refresh_data()
        self.display_controller.show_message("Data refreshed", duration=2)
    
    def _toggle_display_mode(self):
        """Toggle between day/night display modes."""
        self.display_controller.toggle_night_mode()
    
    def _open_settings(self):
        """Open settings menu."""
        self._change_view("settings")
    
    def _set_budget(self, period: str, amount: float):
        """Set budget for specified period."""
        self.budget_manager.set_budget(period, amount)
        self.display_controller.show_message(f"Budget set: ${amount:.2f}/{period}", duration=3)
    
    def _exit_application(self):
        """Exit application gracefully."""
        self.logger.info("Exit requested by user")
        self.running = False
    
    def shutdown(self):
        """Shutdown the application cleanly."""
        self.logger.info("Shutting down Energy IHD Application")
        self.running = False
        
        # Save any pending data
        try:
            self.config_manager.save_config()
            self.budget_manager.save_data()
        except Exception as e:
            self.logger.error(f"Error during shutdown: {e}")
        
        # Clear display
        self.display_controller.show_shutdown_screen()
        self.logger.info("Shutdown complete")


# Entry point for direct execution
if __name__ == "__main__":
    app = EnergyIHDApp()
    app.start()
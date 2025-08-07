"""
Display controller for Energy IHD user interface.
Supports both console output (development) and e-ink display (production).
"""

import os
import time
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from abc import ABC, abstractmethod

from ..data.data_fetcher import EnergyReading
from ..data.budget_manager import BudgetStatus
from ..utils.logger import setup_logger


class DisplayDriver(ABC):
    """Abstract base class for display drivers."""
    
    @abstractmethod
    def clear_display(self):
        """Clear the display."""
        pass
    
    @abstractmethod
    def draw_text(self, x: int, y: int, text: str, font_size: int = 12, bold: bool = False):
        """Draw text at specified coordinates."""
        pass
    
    @abstractmethod
    def draw_rectangle(self, x: int, y: int, width: int, height: int, filled: bool = False):
        """Draw rectangle at specified coordinates."""
        pass
    
    @abstractmethod
    def draw_progress_bar(self, x: int, y: int, width: int, height: int, percentage: float):
        """Draw progress bar showing percentage complete."""
        pass
    
    @abstractmethod
    def update_display(self):
        """Update the physical display with drawn content."""
        pass
    
    @abstractmethod
    def get_dimensions(self) -> Tuple[int, int]:
        """Get display dimensions as (width, height)."""
        pass


class ConsoleDisplayDriver(DisplayDriver):
    """
    Console-based display driver for development and testing.
    Creates text-based representations of the UI.
    """
    
    def __init__(self, width: int = 80, height: int = 24):
        self.width = width
        self.height = height
        self.buffer = [[' ' for _ in range(width)] for _ in range(height)]
        self.logger = setup_logger(f"{__name__}.ConsoleDisplayDriver")
    
    def clear_display(self):
        """Clear the console display buffer."""
        self.buffer = [[' ' for _ in range(self.width)] for _ in range(self.height)]
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def draw_text(self, x: int, y: int, text: str, font_size: int = 12, bold: bool = False):
        """Draw text in the console buffer."""
        if 0 <= y < self.height and x >= 0:
            for i, char in enumerate(text):
                if x + i < self.width:
                    self.buffer[y][x + i] = char
    
    def draw_rectangle(self, x: int, y: int, width: int, height: int, filled: bool = False):
        """Draw rectangle using ASCII characters."""
        if filled:
            char = '█'
        else:
            char = '░'
        
        for row in range(height):
            if 0 <= y + row < self.height:
                for col in range(width):
                    if 0 <= x + col < self.width:
                        if filled or row == 0 or row == height-1 or col == 0 or col == width-1:
                            self.buffer[y + row][x + col] = char
    
    def draw_progress_bar(self, x: int, y: int, width: int, height: int, percentage: float):
        """Draw progress bar using ASCII characters."""
        filled_width = int((percentage / 100.0) * width)
        
        for row in range(height):
            if 0 <= y + row < self.height:
                for col in range(width):
                    if 0 <= x + col < self.width:
                        if col < filled_width:
                            self.buffer[y + row][x + col] = '█'
                        else:
                            self.buffer[y + row][x + col] = '░'
    
    def update_display(self):
        """Print the console buffer to terminal."""
        for row in self.buffer:
            print(''.join(row))
    
    def get_dimensions(self) -> Tuple[int, int]:
        """Get console dimensions."""
        return (self.width, self.height)


class EInkDisplayDriver(DisplayDriver):
    """
    E-ink display driver for ESP32 deployment.
    
    NOTE: This is a placeholder for actual e-ink integration.
    Replace with real e-ink library calls when deploying to hardware.
    """
    
    def __init__(self, width: int = 400, height: int = 300):
        self.width = width
        self.height = height
        self.logger = setup_logger(f"{__name__}.EInkDisplayDriver")
        self.logger.warning("E-ink driver not implemented - using console fallback")
        
        # Fallback to console for development
        self.console_driver = ConsoleDisplayDriver()
    
    def clear_display(self):
        """Clear the e-ink display."""
        # TODO: Implement actual e-ink clear
        # e.g., epd.Clear() or similar
        self.console_driver.clear_display()
    
    def draw_text(self, x: int, y: int, text: str, font_size: int = 12, bold: bool = False):
        """Draw text on e-ink display."""
        # TODO: Implement actual e-ink text drawing
        # e.g., epd.text(text, x, y, font_size, bold)
        self.console_driver.draw_text(x, y, text, font_size, bold)
    
    def draw_rectangle(self, x: int, y: int, width: int, height: int, filled: bool = False):
        """Draw rectangle on e-ink display."""
        # TODO: Implement actual e-ink rectangle drawing
        self.console_driver.draw_rectangle(x, y, width, height, filled)
    
    def draw_progress_bar(self, x: int, y: int, width: int, height: int, percentage: float):
        """Draw progress bar on e-ink display."""
        # TODO: Implement actual e-ink progress bar
        self.console_driver.draw_progress_bar(x, y, width, height, percentage)
    
    def update_display(self):
        """Update the e-ink display."""
        # TODO: Implement actual e-ink update
        # e.g., epd.display() or epd.update()
        self.console_driver.update_display()
    
    def get_dimensions(self) -> Tuple[int, int]:
        """Get e-ink display dimensions."""
        return (self.width, self.height)


class DisplayController:
    """
    Main display controller managing UI rendering and display updates.
    Coordinates with display drivers to show energy monitoring interface.
    """
    
    def __init__(self, config_manager):
        self.logger = setup_logger(f"{__name__}.DisplayController")
        self.config_manager = config_manager
        
        # Initialize display driver based on configuration
        display_type = config_manager.get_setting("display_type", "console")
        
        if display_type == "console":
            self.driver = ConsoleDisplayDriver()
        elif display_type == "eink":
            self.driver = EInkDisplayDriver()
        else:
            self.logger.error(f"Unknown display type: {display_type}")
            self.driver = ConsoleDisplayDriver()
        
        # Display settings
        self.night_mode = config_manager.get_setting("night_mode", False)
        self.brightness = config_manager.get_setting("brightness", 100)
        
        # Usage status thresholds
        self.usage_thresholds = {
            'low': config_manager.get_setting("usage_threshold_low", 1.0),
            'medium': config_manager.get_setting("usage_threshold_medium", 2.5),
            'high': float('inf')
        }
        
        self.logger.info(f"DisplayController initialized with {display_type} driver")
    
    def show_startup_screen(self):
        """Display startup/loading screen."""
        self.driver.clear_display()
        
        width, height = self.driver.get_dimensions()
        
        # Title
        title = "ENERGY MONITOR"
        self.driver.draw_text(width//2 - len(title)//2, 2, title, bold=True)
        
        # Subtitle
        subtitle = "UK-Style IHD System"
        self.driver.draw_text(width//2 - len(subtitle)//2, 4, subtitle)
        
        # Loading message
        loading = "Starting up..."
        self.driver.draw_text(width//2 - len(loading)//2, height//2, loading)
        
        # Border
        self.driver.draw_rectangle(2, 1, width-4, height-2)
        
        self.driver.update_display()
    
    def show_main_screen(self, usage_data: Optional[EnergyReading], budget_info: Optional[BudgetStatus]):
        """Display main energy monitoring screen."""
        self.driver.clear_display()
        
        width, height = self.driver.get_dimensions()
        
        # Header with time and date
        now = datetime.now()
        time_str = now.strftime("%H:%M:%S")
        date_str = now.strftime("%A, %B %d")
        
        self.driver.draw_text(2, 1, time_str)
        self.driver.draw_text(width - len(date_str) - 2, 1, date_str)
        
        if usage_data:
            # Current usage display
            power_text = f"Current: {usage_data.electricity_kw:.2f} kW"
            cost_text = f"Rate: ${usage_data.electricity_cost_per_hour:.2f}/hour"
            
            self.driver.draw_text(width//2 - len(power_text)//2, 5, power_text, bold=True)
            self.driver.draw_text(width//2 - len(cost_text)//2, 6, cost_text)
            
            # Usage status indicator
            status = self._get_usage_status(usage_data.electricity_kw)
            status_text = f"Status: {status['level']} {status['emoji']}"
            self.driver.draw_text(width//2 - len(status_text)//2, 8, status_text)
            
            # Daily totals
            daily_cost = f"Today: ${usage_data.electricity_cumulative_cost_today:.2f}"
            daily_kwh = f"Usage: {usage_data.electricity_cumulative_kwh_today:.1f} kWh"
            
            self.driver.draw_text(2, height//2, daily_cost)
            self.driver.draw_text(2, height//2 + 1, daily_kwh)
        
        if budget_info:
            # Budget progress
            budget_text = f"Budget: ${budget_info.current_spending:.2f} / ${budget_info.budget_amount:.2f}"
            self.driver.draw_text(2, height//2 + 3, budget_text)
            
            # Progress bar
            progress_y = height//2 + 4
            self.driver.draw_progress_bar(2, progress_y, width - 4, 2, budget_info.percentage_used)
            
            # Budget status
            if budget_info.status == "over_budget":
                status_color = "RED"
            elif budget_info.status == "warning":
                status_color = "YELLOW"
            else:
                status_color = "GREEN"
            
            status_text = f"{budget_info.percentage_used:.0f}% ({status_color})"
            self.driver.draw_text(2, progress_y + 3, status_text)
        
        # Menu hints
        menu_text = "[MENU] [REFRESH] [MODE]"
        self.driver.draw_text(width//2 - len(menu_text)//2, height - 3, menu_text)
        
        # Border
        self.driver.draw_rectangle(0, 0, width, height)
        
        self.driver.update_display()
    
    def show_history_screen(self, historical_data: List[EnergyReading]):
        """Display historical usage data."""
        self.driver.clear_display()
        
        width, height = self.driver.get_dimensions()
        
        # Header
        self.driver.draw_text(width//2 - 7, 2, "USAGE HISTORY", bold=True)
        
        if historical_data:
            # Calculate summary statistics
            total_kwh = sum(r.electricity_kw * 0.5 for r in historical_data)
            total_cost = sum(r.electricity_cost_per_hour * 0.5 for r in historical_data)
            avg_power = sum(r.electricity_kw for r in historical_data) / len(historical_data)
            peak_power = max(r.electricity_kw for r in historical_data)
            
            # Display summary
            lines = [
                f"Total Usage: {total_kwh:.1f} kWh",
                f"Total Cost: ${total_cost:.2f}",
                f"Average Power: {avg_power:.2f} kW",
                f"Peak Power: {peak_power:.2f} kW",
                f"Data Points: {len(historical_data)}"
            ]
            
            for i, line in enumerate(lines):
                self.driver.draw_text(2, 5 + i, line)
        else:
            self.driver.draw_text(2, height//2, "No historical data available")
        
        # Navigation hint
        nav_text = "[BACK] [PERIOD] [EXPORT]"
        self.driver.draw_text(width//2 - len(nav_text)//2, height - 3, nav_text)
        
        self.driver.draw_rectangle(0, 0, width, height)
        self.driver.update_display()
    
    def show_budget_screen(self, budget_info: Dict):
        """Display budget management screen."""
        self.driver.clear_display()
        
        width, height = self.driver.get_dimensions()
        
        # Header
        self.driver.draw_text(width//2 - 6, 2, "BUDGET STATUS", bold=True)
        
        y_pos = 5
        for period, status in budget_info.items():
            if isinstance(status, BudgetStatus):
                budget_line = f"{period.upper()}: ${status.current_spending:.2f}/${status.budget_amount:.2f}"
                self.driver.draw_text(2, y_pos, budget_line)
                
                # Progress bar for this budget
                self.driver.draw_progress_bar(2, y_pos + 1, width - 4, 1, status.percentage_used)
                
                y_pos += 3
        
        # Navigation hint
        nav_text = "[BACK] [SET BUDGET] [ALERTS]"
        self.driver.draw_text(width//2 - len(nav_text)//2, height - 3, nav_text)
        
        self.driver.draw_rectangle(0, 0, width, height)
        self.driver.update_display()
    
    def show_settings_screen(self):
        """Display settings configuration screen."""
        self.driver.clear_display()
        
        width, height = self.driver.get_dimensions()
        
        # Header
        self.driver.draw_text(width//2 - 4, 2, "SETTINGS", bold=True)
        
        # Settings menu
        settings = [
            f"Night Mode: {'ON' if self.night_mode else 'OFF'}",
            f"Brightness: {self.brightness}%",
            "Display Type: Console",  # Dynamic in real implementation
            "Network: Connected",     # Would show actual network status
            "Data Source: Mock",      # Would show actual data source
        ]
        
        for i, setting in enumerate(settings):
            self.driver.draw_text(2, 5 + i, setting)
        
        # Navigation hint
        nav_text = "[BACK] [MODIFY] [SAVE]"
        self.driver.draw_text(width//2 - len(nav_text)//2, height - 3, nav_text)
        
        self.driver.draw_rectangle(0, 0, width, height)
        self.driver.update_display()
    
    def show_message(self, message: str, duration: int = 3):
        """Show temporary message overlay."""
        # Store current display state (in real implementation)
        
        self.driver.clear_display()
        width, height = self.driver.get_dimensions()
        
        # Center the message
        lines = message.split('\n')
        start_y = height//2 - len(lines)//2
        
        for i, line in enumerate(lines):
            x = width//2 - len(line)//2
            self.driver.draw_text(x, start_y + i, line)
        
        # Border around message
        max_line_len = max(len(line) for line in lines)
        msg_width = max_line_len + 4
        msg_height = len(lines) + 2
        msg_x = width//2 - msg_width//2
        msg_y = start_y - 1
        
        self.driver.draw_rectangle(msg_x, msg_y, msg_width, msg_height)
        
        self.driver.update_display()
        
        # Auto-dismiss after duration
        time.sleep(duration)
        
        # Restore previous display (in real implementation, would redraw last screen)
    
    def show_shutdown_screen(self):
        """Display shutdown screen."""
        self.driver.clear_display()
        
        width, height = self.driver.get_dimensions()
        
        message = "Shutting down..."
        self.driver.draw_text(width//2 - len(message)//2, height//2, message)
        
        self.driver.update_display()
    
    def toggle_night_mode(self):
        """Toggle between day and night display modes."""
        self.night_mode = not self.night_mode
        self.config_manager.set_setting("night_mode", self.night_mode)
        
        # In real e-ink implementation, this would adjust:
        # - Contrast/brightness
        # - Color inversion
        # - Backlight (if applicable)
        
        self.logger.info(f"Night mode: {'ON' if self.night_mode else 'OFF'}")
    
    def set_brightness(self, level: int):
        """Set display brightness (0-100)."""
        self.brightness = max(0, min(100, level))
        self.config_manager.set_setting("brightness", self.brightness)
        
        # In real implementation, this would control:
        # - E-ink refresh rate
        # - Backlight intensity
        # - Contrast levels
        
        self.logger.info(f"Brightness set to {self.brightness}%")
    
    def _get_usage_status(self, power_kw: float) -> Dict:
        """Get usage status indicator based on power level."""
        if power_kw < self.usage_thresholds['low']:
            return {'level': 'LOW', 'emoji': '🟢', 'color': 'green'}
        elif power_kw < self.usage_thresholds['medium']:
            return {'level': 'MEDIUM', 'emoji': '🟡', 'color': 'yellow'}
        else:
            return {'level': 'HIGH', 'emoji': '🔴', 'color': 'red'}
"""
Time-based electricity pricing calculator for UK-style tariffs.
Handles peak/off-peak rate calculations and daily cost accumulation.
"""

import datetime
from typing import Dict, Tuple


class ElectricityRates:
    """Manages time-based electricity pricing and cost calculations."""
    
    def __init__(self):
        # AUD rates as specified
        self.peak_rate = 0.36      # $/kWh during peak hours (4-9pm)
        self.off_peak_rate = 0.22  # $/kWh during off-peak hours
        self.peak_start_hour = 16  # 4pm in 24-hour format
        self.peak_end_hour = 21    # 9pm in 24-hour format
        
        # Track daily costs (reset at midnight)
        self.daily_cost = 0.0
        self.last_reset_date = datetime.date.today()
        
    def get_current_rate(self) -> float:
        """Returns current electricity rate in $/kWh based on time of day."""
        current_hour = datetime.datetime.now().hour
        
        if self.peak_start_hour <= current_hour < self.peak_end_hour:
            return self.peak_rate
        else:
            return self.off_peak_rate
            
    def is_peak_time(self) -> bool:
        """Returns True if currently in peak pricing period."""
        current_hour = datetime.datetime.now().hour
        return self.peak_start_hour <= current_hour < self.peak_end_hour
        
    def calculate_hourly_cost(self, power_kw: float) -> float:
        """Calculate estimated cost per hour at current power draw."""
        current_rate = self.get_current_rate()
        return power_kw * current_rate
        
    def add_to_daily_cost(self, cost_increment: float) -> None:
        """Add cost increment to daily total, resetting at midnight."""
        today = datetime.date.today()
        
        # Reset daily cost if it's a new day
        if today != self.last_reset_date:
            self.daily_cost = 0.0
            self.last_reset_date = today
            
        self.daily_cost += cost_increment
        
    def get_daily_cost(self) -> float:
        """Returns total cost accumulated for the current day."""
        # Check if we need to reset for new day
        today = datetime.date.today()
        if today != self.last_reset_date:
            self.daily_cost = 0.0
            self.last_reset_date = today
            
        return self.daily_cost
        
    def get_rate_info(self) -> Dict[str, any]:
        """Returns comprehensive rate information for display."""
        return {
            'current_rate': self.get_current_rate(),
            'is_peak': self.is_peak_time(),
            'peak_rate': self.peak_rate,
            'off_peak_rate': self.off_peak_rate,
            'peak_hours': f"{self.peak_start_hour}:00-{self.peak_end_hour}:00",
            'daily_cost': self.get_daily_cost()
        }
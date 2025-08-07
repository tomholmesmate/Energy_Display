"""
Mock data fetcher for simulating smart meter power readings.
Generates realistic home energy consumption patterns.
"""

import random
import datetime


class MockPowerFetcher:
    """Simulates fetching power data from a smart meter."""
    
    def __init__(self):
        self.baseline_power = 0.5  # Base load in kW (always-on devices)
        self.peak_multiplier = 2.5  # Peak usage multiplier
        
    def get_current_power_draw(self) -> float:
        """
        Returns simulated current power draw in kW.
        Varies based on time of day to simulate realistic usage patterns.
        """
        current_hour = datetime.datetime.now().hour
        
        # Simulate realistic daily usage patterns
        if 6 <= current_hour <= 8:  # Morning peak
            usage_factor = random.uniform(1.5, 2.2)
        elif 17 <= current_hour <= 21:  # Evening peak
            usage_factor = random.uniform(2.0, 3.0)
        elif 22 <= current_hour <= 23:  # Late evening
            usage_factor = random.uniform(1.2, 1.8)
        else:  # Overnight/low usage
            usage_factor = random.uniform(0.8, 1.3)
            
        # Add some random variation
        noise = random.uniform(0.9, 1.1)
        power_draw = self.baseline_power * usage_factor * noise
        
        # Ensure minimum realistic power draw
        return max(0.1, round(power_draw, 2))
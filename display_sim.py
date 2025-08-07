"""
Terminal-based display simulator for energy usage dashboard.
Creates a clean, readable layout similar to UK in-home displays.
"""

import os
import datetime
from typing import Dict


class EnergyDisplaySimulator:
    """Simulates the visual display of an energy monitor in the terminal."""
    
    def __init__(self):
        self.usage_thresholds = {
            'low': 1.0,      # < 1.0 kW
            'moderate': 2.5, # 1.0 - 2.5 kW
            'high': float('inf')  # > 2.5 kW
        }
        
    def clear_screen(self):
        """Clear the terminal screen for clean display updates."""
        os.system('cls' if os.name == 'nt' else 'clear')
        
    def get_usage_status(self, power_kw: float) -> Dict[str, str]:
        """Determine usage status and corresponding emoji/color."""
        if power_kw < self.usage_thresholds['low']:
            return {'level': 'LOW', 'emoji': '🟢', 'color': 'green'}
        elif power_kw < self.usage_thresholds['moderate']:
            return {'level': 'MODERATE', 'emoji': '🟡', 'color': 'yellow'}
        else:
            return {'level': 'HIGH', 'emoji': '🔴', 'color': 'red'}
            
    def format_currency(self, amount: float) -> str:
        """Format currency for display."""
        return f"${amount:.2f}"
        
    def format_power(self, power_kw: float) -> str:
        """Format power reading for display."""
        return f"{power_kw:.2f} kW"
        
    def create_dashboard_layout(self, power_kw: float, rate_info: Dict) -> str:
        """Create formatted dashboard layout string."""
        current_time = datetime.datetime.now()
        usage_status = self.get_usage_status(power_kw)
        hourly_cost = power_kw * rate_info['current_rate']
        
        # Build the dashboard
        dashboard = f"""
╔══════════════════════════════════════════════════════════════╗
║                    ENERGY USAGE MONITOR                      ║
║                  {current_time.strftime("%A, %B %d, %Y")}                   ║
║                     {current_time.strftime("%H:%M:%S")}                        ║
╠══════════════════════════════════════════════════════════════╣
║                                                              ║
║  ⚡ CURRENT POWER DRAW                                       ║
║     {self.format_power(power_kw):<20} {usage_status['emoji']} {usage_status['level']:<10}   ║
║                                                              ║
║  💵 ELECTRICITY RATE                                         ║
║     {self.format_currency(rate_info['current_rate'])}/kWh{' (PEAK)' if rate_info['is_peak'] else ' (OFF-PEAK)':<15}           ║
║                                                              ║
║  📊 ESTIMATED HOURLY COST                                    ║
║     {self.format_currency(hourly_cost)}/hour{'':<20}                    ║
║                                                              ║
║  📅 COST TODAY                                               ║
║     {self.format_currency(rate_info['daily_cost']):<30}                          ║
║                                                              ║
║  ⏰ PEAK HOURS: {rate_info['peak_hours']:<15}                  ║
║     Peak Rate: {self.format_currency(rate_info['peak_rate'])}/kWh                              ║
║     Off-Peak: {self.format_currency(rate_info['off_peak_rate'])}/kWh                               ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝

Usage Thresholds:
🟢 LOW: < {self.usage_thresholds['low']} kW
🟡 MODERATE: {self.usage_thresholds['low']} - {self.usage_thresholds['moderate']} kW  
🔴 HIGH: > {self.usage_thresholds['moderate']} kW

Press Ctrl+C to exit
"""
        return dashboard
        
    def display_dashboard(self, power_kw: float, rate_info: Dict):
        """Display the complete dashboard in terminal."""
        self.clear_screen()
        dashboard = self.create_dashboard_layout(power_kw, rate_info)
        print(dashboard)
        
    def display_startup_message(self):
        """Display startup message."""
        self.clear_screen()
        print("""
╔══════════════════════════════════════════════════════════════╗
║                    ENERGY USAGE MONITOR                      ║
║                      SIMULATOR STARTING                      ║
╠══════════════════════════════════════════════════════════════╣
║                                                              ║
║  🏠 Simulating UK-style In-Home Energy Display               ║
║  📊 Mock data updates every 2 seconds                       ║
║  💡 Ready to deploy to ESP32 + E-ink display               ║
║                                                              ║
║  Starting in 3 seconds...                                   ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
        """)
        
    def display_error(self, error_msg: str):
        """Display error message."""
        print(f"\n❌ Error: {error_msg}")
        print("Please check your configuration and try again.")
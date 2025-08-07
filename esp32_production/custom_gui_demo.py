"""
ESP32 Energy Display - Custom GUI with History Charts
Shows electricity usage history with tabs for different time periods.
"""

import sys
import time
import threading
from unittest.mock import Mock
from datetime import datetime, timedelta
import random

# Mock ESP32 modules first
sys.modules['machine'] = Mock()
sys.modules['network'] = Mock()
sys.modules['utime'] = Mock()
sys.modules['ujson'] = __import__('json')
sys.modules['gc'] = Mock()
sys.modules['urequests'] = Mock()
sys.modules['framebuf'] = Mock()
sys.modules['micropython'] = Mock()
sys.modules['urandom'] = Mock()
sys.modules['uos'] = Mock()
sys.modules['ubinascii'] = Mock()

# Add required mocked functions
sys.modules['urandom'].uniform = lambda a, b: __import__('random').uniform(a, b)
sys.modules['utime'].time = time.time
sys.modules['utime'].localtime = time.localtime
sys.modules['gc'].collect = lambda: None
sys.modules['gc'].mem_free = lambda: 45000
sys.modules['gc'].mem_alloc = lambda: 19000
sys.modules['micropython'].const = lambda x: x
sys.modules['ubinascii'].hexlify = lambda x: b'0123456789abcdef'

try:
    import tkinter as tk
    from tkinter import ttk, font
    HAS_TKINTER = True
except ImportError:
    print("Error: tkinter not available. Please install tkinter.")
    sys.exit(1)

# Import ESP32 modules after mocking
from test_config import TestConfig
from fetcher import EnergyDataManager

class HistoryDataGenerator:
    """Generates realistic historical energy data for demonstration."""
    
    def __init__(self):
        self.base_rate = 0.25  # $0.25 per kWh (no peak/off-peak)
        
    def generate_day_data(self, date=None):
        """Generate 24 hours of hourly data."""
        if not date:
            date = datetime.now().date()
            
        data = []
        for hour in range(24):
            # Realistic usage patterns
            if 6 <= hour <= 8:  # Morning
                kw = 1.8 + random.uniform(-0.3, 0.4)
            elif 17 <= hour <= 21:  # Evening
                kw = 2.2 + random.uniform(-0.4, 0.6)
            elif 22 <= hour <= 23:  # Late evening
                kw = 1.5 + random.uniform(-0.2, 0.3)
            else:  # Overnight/low
                kw = 0.9 + random.uniform(-0.2, 0.3)
                
            kw = max(0.1, kw)  # Minimum usage
            cost = kw * self.base_rate
            
            data.append({
                'hour': hour,
                'kw': round(kw, 2),
                'cost': round(cost, 3),
                'time_label': f"{hour:02d}:00"
            })
        return data
    
    def generate_week_data(self):
        """Generate 7 days of daily totals."""
        data = []
        for day in range(7):
            date = datetime.now().date() - timedelta(days=6-day)
            day_data = self.generate_day_data(date)
            total_kw = sum(d['kw'] for d in day_data)
            total_cost = sum(d['cost'] for d in day_data)
            
            data.append({
                'day': day,
                'kw': round(total_kw, 1),
                'cost': round(total_cost, 2),
                'time_label': date.strftime('%a\n%m/%d')
            })
        return data
    
    def generate_month_data(self):
        """Generate 30 days of daily totals."""
        data = []
        for day in range(30):
            date = datetime.now().date() - timedelta(days=29-day)
            day_data = self.generate_day_data(date)
            total_kw = sum(d['kw'] for d in day_data)
            total_cost = sum(d['cost'] for d in day_data)
            
            data.append({
                'day': day,
                'kw': round(total_kw, 1),
                'cost': round(total_cost, 2),
                'time_label': f"{date.day}"
            })
        return data
    
    def generate_year_data(self):
        """Generate 12 months of monthly totals."""
        data = []
        for month in range(12):
            # Approximate monthly totals
            base_monthly = 600 + random.uniform(-50, 100)  # kW
            monthly_kw = base_monthly + (month * 10)  # Seasonal variation
            monthly_cost = monthly_kw * self.base_rate
            
            data.append({
                'month': month,
                'kw': round(monthly_kw, 0),
                'cost': round(monthly_cost, 2),
                'time_label': datetime(2024, month+1, 1).strftime('%b')
            })
        return data

class CustomEInkDisplayGUI:
    """Custom GUI with history charts and tabs."""
    
    def __init__(self):
        # Display dimensions (Waveshare 2.9" e-ink: 296x128 pixels)
        self.width = 296
        self.height = 128
        self.scale = 3  # Scale factor for visibility
        
        # Initialize components
        self.config = TestConfig()
        self.data_manager = EnergyDataManager(self.config)
        self.history_generator = HistoryDataGenerator()
        
        # Current tab
        self.current_tab = 'Day'
        
        # WiFi status (simulated)
        self.wifi_connected = True
        
        # Create GUI
        self.setup_gui()
        
        # Start updating
        self.running = True
        self.update_display()
    
    def setup_gui(self):
        """Create the GUI window and canvas."""
        self.root = tk.Tk()
        self.root.title("ESP32 Energy Display - Custom History View")
        self.root.geometry(f"{self.width * self.scale + 100}x{self.height * self.scale + 250}")
        self.root.configure(bg='#f0f0f0')
        
        # Title
        title_label = tk.Label(self.root, text="ESP32 Energy Display - History Charts", 
                              font=('Arial', 16, 'bold'), bg='#f0f0f0')
        title_label.pack(pady=10)
        
        # Subtitle
        subtitle_label = tk.Label(self.root, text="Custom Layout: WiFi | History | Time + Tabs with Charts", 
                                 font=('Arial', 10), bg='#f0f0f0', fg='#666')
        subtitle_label.pack()
        
        # Canvas for e-ink display
        self.canvas = tk.Canvas(self.root, 
                               width=self.width * self.scale, 
                               height=self.height * self.scale,
                               bg='white', 
                               relief='solid', 
                               borderwidth=2)
        self.canvas.pack(pady=10)
        
        # Tab control frame
        tab_frame = tk.Frame(self.root, bg='#f0f0f0')
        tab_frame.pack(pady=5)
        
        # Tab buttons
        tabs = ['Day', 'Week', 'Month', 'Year']
        self.tab_buttons = {}
        for tab in tabs:
            btn = tk.Button(tab_frame, text=tab, 
                           command=lambda t=tab: self.switch_tab(t),
                           width=8, height=1)
            btn.pack(side=tk.LEFT, padx=2)
            self.tab_buttons[tab] = btn
        
        # Control frame
        control_frame = tk.Frame(self.root, bg='#f0f0f0')
        control_frame.pack(pady=10)
        
        # Buttons
        update_btn = tk.Button(control_frame, text="Update Now", command=self.manual_update)
        update_btn.pack(side=tk.LEFT, padx=5)
        
        wifi_btn = tk.Button(control_frame, text="Toggle WiFi", command=self.toggle_wifi)
        wifi_btn.pack(side=tk.LEFT, padx=5)
        
        auto_btn = tk.Button(control_frame, text="Auto Update: ON", command=self.toggle_auto_update)
        auto_btn.pack(side=tk.LEFT, padx=5)
        self.auto_btn = auto_btn
        
        close_btn = tk.Button(control_frame, text="Close", command=self.close_app)
        close_btn.pack(side=tk.LEFT, padx=5)
        
        # Status label
        self.status_label = tk.Label(self.root, text="Starting up...", 
                                    font=('Arial', 9), bg='#f0f0f0', fg='#333')
        self.status_label.pack(pady=5)
        
        # Data info label
        self.data_label = tk.Label(self.root, text="", 
                                  font=('Courier', 8), bg='#f0f0f0', fg='#666')
        self.data_label.pack(pady=5)
        
        # Auto update flag
        self.auto_update = True
        
        # Update tab button states
        self.update_tab_buttons()
        
        # Schedule first update
        self.root.after(1000, self.update_loop)
    
    def switch_tab(self, tab):
        """Switch to different time period tab."""
        self.current_tab = tab
        self.update_tab_buttons()
        self.update_display()
    
    def update_tab_buttons(self):
        """Update tab button appearance."""
        for tab, btn in self.tab_buttons.items():
            if tab == self.current_tab:
                btn.config(bg='#007bff', fg='white', font=('Arial', 9, 'bold'))
            else:
                btn.config(bg='#e9ecef', fg='black', font=('Arial', 9, 'normal'))
    
    def toggle_wifi(self):
        """Toggle WiFi connection status."""
        self.wifi_connected = not self.wifi_connected
        self.update_display()
    
    def draw_display_content(self):
        """Draw the custom e-ink display content on canvas."""
        # Clear canvas
        self.canvas.delete("all")
        
        # Scale factor for coordinates
        s = self.scale
        
        # Colors
        bg_color = '#f8f8f8'
        text_color = 'black'
        
        # Background
        self.canvas.create_rectangle(0, 0, self.width*s, self.height*s, 
                                   fill=bg_color, outline='black', width=2)
        
        # === HEADER ROW ===
        header_y = 8*s
        
        # WiFi Status (Top Left)
        wifi_text = "WiFi: ON" if self.wifi_connected else "WiFi: OFF"
        wifi_color = 'green' if self.wifi_connected else 'red'
        self.canvas.create_text(10*s, header_y, text=wifi_text, anchor='nw', 
                               font=('Arial', 8, 'bold'), fill=wifi_color)
        
        # Electricity History (Center)
        self.canvas.create_text((self.width//2)*s, header_y, text="Electricity History", 
                               anchor='n', font=('Arial', 9, 'bold'), fill=text_color)
        
        # Time (Top Right) - 24hr format
        current_time = time.localtime()
        time_str = f"{current_time[3]:02d}:{current_time[4]:02d}"
        self.canvas.create_text((self.width-10)*s, header_y, text=time_str, anchor='ne', 
                               font=('Arial', 8, 'bold'), fill=text_color)
        
        # === TABS ROW ===
        tab_y = 22*s
        tab_width = self.width // 4
        
        tabs = ['Day', 'Week', 'Month', 'Year']
        for i, tab in enumerate(tabs):
            tab_x = i * tab_width
            
            # Tab background
            if tab == self.current_tab:
                self.canvas.create_rectangle(tab_x*s, (tab_y-3)*s, 
                                           (tab_x + tab_width)*s, (tab_y+8)*s,
                                           fill='black', outline='black')
                tab_color = 'white'
            else:
                self.canvas.create_rectangle(tab_x*s, (tab_y-3)*s, 
                                           (tab_x + tab_width)*s, (tab_y+8)*s,
                                           fill='white', outline='black')
                tab_color = 'black'
            
            # Tab text
            self.canvas.create_text((tab_x + tab_width//2)*s, tab_y, text=tab, 
                                   anchor='n', font=('Arial', 7, 'bold'), fill=tab_color)
        
        # === CHART AREA ===
        chart_start_y = 35*s
        chart_height = 60*s
        chart_left = 10*s
        chart_width = 180*s  # Leave room for totals on right
        
        # Get data for current tab
        if self.current_tab == 'Day':
            data = self.history_generator.generate_day_data()
            total_label = "Today Total:"
        elif self.current_tab == 'Week':
            data = self.history_generator.generate_week_data()
            total_label = "Week Total:"
        elif self.current_tab == 'Month':
            data = self.history_generator.generate_month_data()
            total_label = "Month Total:"
        else:  # Year
            data = self.history_generator.generate_year_data()
            total_label = "Year Total:"
        
        # Draw chart
        self.draw_bar_chart(chart_left, chart_start_y, chart_width, chart_height, data)
        
        # === TOTALS SECTION (Right side) ===
        totals_x = 200*s
        totals_y = 40*s
        
        total_cost = sum(d['cost'] for d in data)
        total_kw = sum(d['kw'] for d in data)
        
        # Color based on cost level
        if total_cost < 5:
            cost_color = 'green'
        elif total_cost < 15:
            cost_color = 'orange'
        else:
            cost_color = 'red'
        
        self.canvas.create_text(totals_x, totals_y, text=total_label, anchor='nw', 
                               font=('Arial', 8, 'bold'), fill=text_color)
        self.canvas.create_text(totals_x, (totals_y+12*s), text=f"${total_cost:.2f}", 
                               anchor='nw', font=('Arial', 14, 'bold'), fill=cost_color)
        self.canvas.create_text(totals_x, (totals_y+28*s), text=f"{total_kw:.1f} kWh", 
                               anchor='nw', font=('Arial', 8, 'normal'), fill=text_color)
        
        # Current usage (smaller, bottom right)
        current_reading = self.data_manager.get_current_usage()
        if current_reading:
            # Color current usage based on level
            if current_reading.electricity_kw < 1.0:
                current_color = 'green'
            elif current_reading.electricity_kw < 2.5:
                current_color = 'orange'  
            else:
                current_color = 'red'
                
            self.canvas.create_text(totals_x, (totals_y+45*s), text="Current:", 
                                   anchor='nw', font=('Arial', 7, 'normal'), fill=text_color)
            self.canvas.create_text(totals_x, (totals_y+55*s), text=f"{current_reading.electricity_kw:.1f}kW", 
                                   anchor='nw', font=('Arial', 10, 'bold'), fill=current_color)
    
    def draw_bar_chart(self, x, y, width, height, data):
        """Draw a bar chart showing time vs cost."""
        if not data:
            return
        
        # Chart parameters
        num_bars = len(data)
        bar_width = width // num_bars
        max_cost = max(d['cost'] for d in data)
        
        if max_cost == 0:
            max_cost = 1  # Avoid division by zero
        
        # Draw axes
        # X-axis (bottom)
        self.canvas.create_line(x, y + height, x + width, y + height, 
                               fill='black', width=1)
        # Y-axis (left)
        self.canvas.create_line(x, y, x, y + height, 
                               fill='black', width=1)
        
        # Draw bars
        for i, item in enumerate(data):
            bar_x = x + (i * bar_width)
            bar_height = int((item['cost'] / max_cost) * height * 0.8)  # 80% of available height
            bar_y = y + height - bar_height
            
            # Color based on usage level (cost as proxy for usage)
            cost_percentage = item['cost'] / max_cost if max_cost > 0 else 0
            if cost_percentage < 0.3:
                bar_color = '#90EE90'  # Light green
            elif cost_percentage < 0.6:
                bar_color = '#32CD32'  # Medium green  
            else:
                bar_color = '#228B22'  # Dark green
            
            # Bar
            self.canvas.create_rectangle(bar_x + 2, bar_y, 
                                       bar_x + bar_width - 2, y + height,
                                       fill=bar_color, outline='black')
            
            # Time label (every other one to avoid crowding)
            if i % 2 == 0 or num_bars <= 12:
                label_parts = item['time_label'].split('\n')
                self.canvas.create_text(bar_x + bar_width//2, y + height + 8, 
                                       text=label_parts[0], anchor='n', 
                                       font=('Arial', 6, 'normal'), fill='black')
                if len(label_parts) > 1:
                    self.canvas.create_text(bar_x + bar_width//2, y + height + 16, 
                                           text=label_parts[1], anchor='n', 
                                           font=('Arial', 6, 'normal'), fill='black')
        
        # Y-axis labels (cost)
        for i in range(3):  # 0, 50%, 100%
            cost_value = (max_cost * i) / 2
            label_y = y + height - (i * height // 2)
            if i < 3:  # Don't draw label at very top
                self.canvas.create_text(x - 5, label_y, text=f"${cost_value:.1f}", 
                                       anchor='e', font=('Arial', 6, 'normal'), fill='black')
    
    def update_display(self):
        """Update the display with fresh data."""
        try:
            # Draw the custom display
            self.draw_display_content()
            
            # Update status
            current_time = time.strftime("%H:%M:%S")
            wifi_status = "Connected" if self.wifi_connected else "Disconnected"
            self.status_label.config(text=f"Last Update: {current_time} | WiFi: {wifi_status} | Tab: {self.current_tab}")
            
            # Update data info
            current_reading = self.data_manager.get_current_usage()
            if current_reading:
                data_info = (f"Current: {current_reading.electricity_kw:.2f}kW | "
                           f"Cost: ${current_reading.electricity_cost_per_hour:.2f}/hr | "
                           f"Rate: ${self.history_generator.base_rate}/kWh")
                self.data_label.config(text=data_info)
            
        except Exception as e:
            self.status_label.config(text=f"Error: {e}")
    
    def manual_update(self):
        """Manual update button pressed."""
        self.update_display()
    
    def toggle_auto_update(self):
        """Toggle automatic updates."""
        self.auto_update = not self.auto_update
        self.auto_btn.config(text=f"Auto Update: {'ON' if self.auto_update else 'OFF'}")
    
    def update_loop(self):
        """Automatic update loop."""
        if self.running:
            if self.auto_update:
                self.update_display()
            
            # Schedule next update (every 10 seconds for demo)
            self.root.after(10000, self.update_loop)
    
    def close_app(self):
        """Close the application."""
        self.running = False
        self.root.quit()
        self.root.destroy()
    
    def run(self):
        """Run the GUI application."""
        print("Opening Custom ESP32 E-ink Display Preview...")
        print("Features:")
        print("- WiFi status indicator (top left)")
        print("- Electricity History title (center)")
        print("- 24-hour time (top right)")
        print("- Switchable tabs: Day/Week/Month/Year")
        print("- Bar charts showing cost over time")
        print("- Period totals on the right")
        print("- No budget tracking or peak hours")
        print()
        print("Use the tabs to switch between time periods")
        print("Toggle WiFi to see status changes")
        print()
        
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            self.close_app()

def main():
    """Main entry point."""
    print("=" * 60)
    print("    ESP32 ENERGY DISPLAY - CUSTOM HISTORY GUI")
    print("=" * 60)
    print()
    
    try:
        app = CustomEInkDisplayGUI()
        app.run()
        
        print("\nCustom GUI Demo completed!")
        print("This layout shows your requested features:")
        print("- Header with WiFi | History | Time")
        print("- Tabs for Day/Week/Month/Year periods")
        print("- Bar charts with time vs cost")
        print("- Period totals on the right")
        print("- No budget or peak hour features")
        
    except Exception as e:
        print(f"Error starting GUI: {e}")

if __name__ == "__main__":
    main()
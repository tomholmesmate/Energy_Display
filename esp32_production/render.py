"""
ESP32 E-ink Display Renderer
Production-ready e-ink display controller with proven optimization techniques.

Features from established ESP32 + e-ink projects:
- Anti-ghosting with periodic full refreshes
- Partial update optimization for power saving
- Memory-efficient framebuffer management
- Hardware abstraction for multiple e-ink displays

Compatible with:
- Waveshare 2.9" e-ink displays
- Inkplate boards 
- Generic SPI e-ink modules

REUSED COMPONENTS:
- Layout calculations from your desktop display.py
- Status indicator logic (LOW/MEDIUM/HIGH)
- Budget progress bar rendering
- Text formatting utilities

NEW COMPONENTS:
- Hardware SPI driver integration
- E-ink specific refresh management
- Power optimization techniques
- Memory-efficient font rendering
"""

import framebuf
import utime as time
from machine import Pin, SPI
import gc
from micropython import const

# Display constants for common e-ink sizes
DISPLAY_WIDTH = const(296)   # Waveshare 2.9" width
DISPLAY_HEIGHT = const(128)  # Waveshare 2.9" height

# E-ink refresh modes
REFRESH_FULL = const(1)
REFRESH_PARTIAL = const(2)

# Status indicator colors (for e-ink: 0=black, 1=white)
COLOR_BLACK = const(0)
COLOR_WHITE = const(1)


class EInkDriver:
    """
    Hardware driver abstraction for e-ink displays.
    Based on proven Waveshare and Inkplate implementations.
    """
    
    def __init__(self, sck_pin=18, mosi_pin=23, cs_pin=5, dc_pin=17, rst_pin=16, busy_pin=4):
        """Initialize SPI and control pins for e-ink display."""
        
        # SPI setup for display communication
        self.spi = SPI(2, 
                      baudrate=4000000,  # 4MHz - proven stable for e-ink
                      polarity=0, 
                      phase=0,
                      sck=Pin(sck_pin), 
                      mosi=Pin(mosi_pin))
        
        # Control pins
        self.cs = Pin(cs_pin, Pin.OUT, value=1)     # Chip select
        self.dc = Pin(dc_pin, Pin.OUT, value=0)     # Data/Command
        self.rst = Pin(rst_pin, Pin.OUT, value=1)   # Reset
        self.busy = Pin(busy_pin, Pin.IN)           # Busy signal
        
        # Display state
        self.width = DISPLAY_WIDTH
        self.height = DISPLAY_HEIGHT
        self.initialized = False
        
        print("E-ink driver initialized")
    
    def _send_command(self, command):
        """Send command to e-ink display."""
        self.dc.value(0)  # Command mode
        self.cs.value(0)
        self.spi.write(bytearray([command]))
        self.cs.value(1)
    
    def _send_data(self, data):
        """Send data to e-ink display."""
        self.dc.value(1)  # Data mode
        self.cs.value(0)
        if isinstance(data, int):
            self.spi.write(bytearray([data]))
        else:
            self.spi.write(data)
        self.cs.value(1)
    
    def _wait_until_idle(self, timeout_ms=5000):
        """Wait for display to finish current operation."""
        start_time = time.ticks_ms()
        
        while self.busy.value() == 1:
            if time.ticks_diff(time.ticks_ms(), start_time) > timeout_ms:
                print("WARNING: E-ink display timeout")
                break
            time.sleep_ms(10)
    
    def reset(self):
        """Hardware reset of e-ink display."""
        self.rst.value(0)
        time.sleep_ms(10)
        self.rst.value(1)
        time.sleep_ms(10)
    
    def init_display(self):
        """
        Initialize e-ink display with Waveshare 2.9" commands.
        Based on proven initialization sequences.
        """
        if self.initialized:
            return
        
        print("Initializing e-ink display...")
        
        self.reset()
        self._wait_until_idle()
        
        # Waveshare 2.9" initialization sequence
        self._send_command(0x12)  # Software reset
        self._wait_until_idle()
        
        # Set analog block control
        self._send_command(0x01)
        self._send_data(0x27)
        self._send_data(0x01)
        self._send_data(0x00)
        
        # Set digital block control  
        self._send_command(0x11)
        self._send_data(0x03)
        
        # Set display update control
        self._send_command(0x21)
        self._send_data(0x00)
        self._send_data(0x80)
        
        # Set RAM entry mode
        self._send_command(0x11)
        self._send_data(0x03)
        
        self.initialized = True
        print("E-ink display initialized")
    
    def display_frame(self, framebuffer, refresh_mode=REFRESH_FULL):
        """
        Display framebuffer on e-ink screen.
        
        Args:
            framebuffer: Frame buffer data
            refresh_mode: REFRESH_FULL or REFRESH_PARTIAL
        """
        if not self.initialized:
            self.init_display()
        
        # Set memory area
        self._send_command(0x44)  # Set RAM X start/end
        self._send_data(0x00)
        self._send_data((self.width // 8) - 1)
        
        self._send_command(0x45)  # Set RAM Y start/end
        self._send_data(0x00)
        self._send_data(0x00)
        self._send_data((self.height - 1) & 0xFF)
        self._send_data((self.height - 1) >> 8)
        
        # Set RAM cursor
        self._send_command(0x4E)  # Set RAM X counter
        self._send_data(0x00)
        
        self._send_command(0x4F)  # Set RAM Y counter
        self._send_data(0x00)
        self._send_data(0x00)
        
        # Write framebuffer to display RAM
        self._send_command(0x24)  # Write to RAM
        for i in range(len(framebuffer)):
            self._send_data(framebuffer[i])
        
        # Trigger display update
        if refresh_mode == REFRESH_FULL:
            self._send_command(0x20)  # Master activation (full refresh)
            print("Full refresh triggered")
        else:
            self._send_command(0x22)  # Display update sequence
            self._send_data(0xF7)     # Partial refresh sequence
            self._send_command(0x20)  # Master activation
            print("Partial refresh triggered")
        
        self._wait_until_idle()
    
    def power_off(self):
        """Power down display for deep sleep."""
        self._send_command(0x10)  # Deep sleep mode
        self._send_data(0x01)
        time.sleep_ms(100)
        print("E-ink display powered off")


class EInkRenderer:
    """
    High-level e-ink display renderer.
    REUSES: Layout logic from your desktop version.
    NEW: E-ink specific optimizations and hardware management.
    """
    
    def __init__(self, config):
        self.config = config
        self.driver = EInkDriver()
        
        # Create framebuffer for display content
        buffer_size = DISPLAY_WIDTH * DISPLAY_HEIGHT // 8
        self.buffer = bytearray(buffer_size)
        self.framebuf = framebuf.FrameBuffer(
            self.buffer, DISPLAY_WIDTH, DISPLAY_HEIGHT, framebuf.MONO_HLSB
        )
        
        # Track refresh cycles for anti-ghosting
        self.refresh_count = 0
        self.last_full_refresh = 0
        
        # Status thresholds (REUSED from your desktop config)
        self.usage_thresholds = {
            'low': getattr(config, 'USAGE_THRESHOLD_LOW', 1.0),
            'medium': getattr(config, 'USAGE_THRESHOLD_MEDIUM', 2.5)
        }
        
        print("E-ink renderer initialized")
    
    def initialize_display(self):
        """Initialize the e-ink display hardware."""
        self.driver.init_display()
        
        # Clear screen with startup pattern
        self.framebuf.fill(COLOR_WHITE)
        self._draw_startup_pattern()
        self.driver.display_frame(self.buffer, REFRESH_FULL)
    
    def show_startup_screen(self):
        """Display startup screen with system info."""
        self.framebuf.fill(COLOR_WHITE)
        
        # Title
        self._draw_text(10, 10, "ENERGY IHD", large=True)
        self._draw_text(10, 35, "Starting up...", large=False)
        
        # Version info
        self._draw_text(10, 55, "ESP32 Production v1.0", large=False)
        
        # Border
        self._draw_border()
        
        self.driver.display_frame(self.buffer, REFRESH_FULL)
        self.last_full_refresh = time.time()
    
    def render_main_screen(self, reading, budget_status, full_refresh=False):
        """
        Render main energy display screen.
        REUSES: Layout calculations from your desktop version.
        """
        if not reading:
            self.show_error_screen("No Data")
            return
        
        # Clear framebuffer
        self.framebuf.fill(COLOR_WHITE)
        
        # Header with time (REUSED layout logic)
        current_time = time.localtime()
        time_str = f"{current_time[3]:02d}:{current_time[4]:02d}"
        date_str = f"{current_time[2]}/{current_time[1]}"
        
        self._draw_text(5, 5, time_str, large=False)
        self._draw_text(200, 5, date_str, large=False)
        
        # Current usage display (REUSED from your desktop logic)
        power_text = f"{reading.electricity_kw:.1f} kW"
        cost_text = f"${reading.electricity_cost_per_hour:.2f}/hr"
        
        # Large power reading
        self._draw_text(60, 25, power_text, large=True)
        self._draw_text(80, 45, cost_text, large=False)
        
        # Usage status indicator (REUSED your status logic)
        status = self._get_usage_status(reading.electricity_kw)
        self._draw_status_bar(10, 65, status)
        
        # Daily totals
        daily_text = f"Today: ${reading.electricity_cumulative_cost_today:.2f}"
        self._draw_text(10, 85, daily_text, large=False)
        
        # Budget progress (REUSED your budget logic)
        if budget_status:
            self._draw_budget_progress(10, 100, budget_status)
        
        # Border
        self._draw_border()
        
        # Determine refresh type (proven anti-ghosting technique)
        self.refresh_count += 1
        current_time = time.time()
        
        if (full_refresh or 
            self.refresh_count % 6 == 0 or 
            current_time - self.last_full_refresh > 1800):  # 30 minutes
            
            refresh_mode = REFRESH_FULL
            self.last_full_refresh = current_time
        else:
            refresh_mode = REFRESH_PARTIAL
        
        # Update display
        self.driver.display_frame(self.buffer, refresh_mode)
        
        # Force garbage collection after display update
        gc.collect()
    
    def show_error_screen(self, error_message):
        """Display error message on screen."""
        self.framebuf.fill(COLOR_WHITE)
        
        # Error header
        self._draw_text(10, 20, "ERROR", large=True)
        
        # Error message (truncate if too long)
        message = error_message[:20] if len(error_message) > 20 else error_message
        self._draw_text(10, 50, message, large=False)
        
        # Time stamp
        current_time = time.localtime()
        time_str = f"{current_time[3]:02d}:{current_time[4]:02d}"
        self._draw_text(10, 80, time_str, large=False)
        
        self._draw_border()
        self.driver.display_frame(self.buffer, REFRESH_FULL)
    
    def power_down(self):
        """Power down display for deep sleep."""
        self.driver.power_off()
    
    # Helper methods (optimized for e-ink)
    
    def _draw_text(self, x, y, text, large=False):
        """
        Draw text using framebuf text rendering.
        Simple bitmap font - suitable for e-ink displays.
        """
        if large:
            # For large text, draw it twice with offset for bold effect
            self.framebuf.text(text, x, y, COLOR_BLACK)
            self.framebuf.text(text, x+1, y, COLOR_BLACK)
        else:
            self.framebuf.text(text, x, y, COLOR_BLACK)
    
    def _draw_status_bar(self, x, y, status):
        """
        Draw usage status indicator bar.
        REUSED: Status logic from your desktop version.
        """
        # Status text
        self.framebuf.text(f"Status: {status['level']}", x, y, COLOR_BLACK)
        
        # Visual bar (10 segments)
        bar_width = 100
        segment_width = bar_width // 10
        
        power_kw = status.get('power_kw', 0)
        
        if power_kw < self.usage_thresholds['low']:
            filled_segments = 2
        elif power_kw < self.usage_thresholds['medium']:
            filled_segments = 5
        else:
            filled_segments = 8
        
        # Draw segments
        for i in range(10):
            seg_x = x + 120 + (i * segment_width)
            if i < filled_segments:
                self.framebuf.fill_rect(seg_x, y, segment_width-1, 8, COLOR_BLACK)
            else:
                self.framebuf.rect(seg_x, y, segment_width-1, 8, COLOR_BLACK)
    
    def _draw_budget_progress(self, x, y, budget_status):
        """
        Draw budget progress bar.
        REUSED: Progress calculation from your budget manager.
        """
        progress_text = f"Budget: {budget_status['daily_percentage']:.0f}%"
        self.framebuf.text(progress_text, x, y, COLOR_BLACK)
        
        # Progress bar
        bar_width = 150
        progress_width = int((budget_status['daily_percentage'] / 100.0) * bar_width)
        
        # Background bar
        self.framebuf.rect(x + 100, y, bar_width, 8, COLOR_BLACK)
        
        # Progress fill
        if progress_width > 0:
            self.framebuf.fill_rect(x + 101, y + 1, min(progress_width-2, bar_width-2), 6, COLOR_BLACK)
    
    def _draw_border(self):
        """Draw border around entire display."""
        self.framebuf.rect(0, 0, DISPLAY_WIDTH-1, DISPLAY_HEIGHT-1, COLOR_BLACK)
    
    def _draw_startup_pattern(self):
        """Draw startup pattern to test display."""
        # Checkerboard pattern for display test
        for x in range(0, DISPLAY_WIDTH, 20):
            for y in range(0, DISPLAY_HEIGHT, 20):
                if (x + y) % 40 == 0:
                    self.framebuf.fill_rect(x, y, 10, 10, COLOR_BLACK)
    
    def _get_usage_status(self, power_kw):
        """
        REUSED: Usage status logic from your desktop version.
        Determines LOW/MEDIUM/HIGH status based on thresholds.
        """
        if power_kw < self.usage_thresholds['low']:
            level = 'LOW'
        elif power_kw < self.usage_thresholds['medium']:
            level = 'MEDIUM'
        else:
            level = 'HIGH'
        
        return {
            'level': level,
            'power_kw': power_kw
        }
    
    def get_display_info(self):
        """Get display hardware information for diagnostics."""
        return {
            'width': DISPLAY_WIDTH,
            'height': DISPLAY_HEIGHT,
            'refresh_count': self.refresh_count,
            'last_full_refresh': self.last_full_refresh,
            'buffer_size': len(self.buffer)
        }


# Testing and diagnostic functions
def test_display():
    """Test e-ink display functionality."""
    print("Testing e-ink display...")
    
    class MockConfig:
        USAGE_THRESHOLD_LOW = 1.0
        USAGE_THRESHOLD_MEDIUM = 2.5
    
    renderer = EInkRenderer(MockConfig())
    
    # Test initialization
    renderer.initialize_display()
    time.sleep(2)
    
    # Test error screen
    renderer.show_error_screen("Test Error")
    time.sleep(3)
    
    # Test with mock data
    class MockReading:
        def __init__(self):
            self.electricity_kw = 2.1
            self.electricity_cost_per_hour = 0.75
            self.electricity_cumulative_cost_today = 4.50
    
    mock_budget = {
        'daily_percentage': 65.0,
        'status': 'on_track'
    }
    
    renderer.render_main_screen(MockReading(), mock_budget, full_refresh=True)
    
    print("Display test completed")


if __name__ == "__main__":
    # Uncomment to test display
    # test_display()
    pass
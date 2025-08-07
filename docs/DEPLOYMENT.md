# Energy IHD Deployment Guide

This guide covers deployment scenarios from development to production hardware.

## Development Environment

### Prerequisites
- Python 3.7 or higher
- Terminal/command prompt access
- Web browser (for UI mockups)

### Setup
```bash
# Clone/download project
cd Energy_Display

# Run development simulator
python main_ihd.py

# View interactive mockup
open mockups/console_mockup.html  # macOS
start mockups/console_mockup.html  # Windows
```

## Production Deployment Options

### 1. ESP32 + E-ink Display

#### Hardware Requirements
- ESP32 development board (ESP32-WROOM-32 recommended)
- 4.2" e-ink display module (400x300px)
- Optional: Touch overlay
- 3-5 physical navigation buttons
- Breadboard/PCB for connections
- Power supply (USB or battery pack)

#### Pin Configuration
```python
# Example ESP32 pin mapping
EINK_PINS = {
    'sck': 13,   # SPI Clock
    'mosi': 14,  # SPI Data
    'cs': 15,    # Chip Select
    'dc': 27,    # Data/Command
    'rst': 26,   # Reset
    'busy': 25   # Busy signal
}

BUTTON_PINS = {
    'up': 32,
    'down': 33,
    'select': 25,
    'back': 26,
    'menu': 27
}
```

#### MicroPython Installation
```bash
# Install esptool
pip install esptool

# Erase flash
esptool.py --chip esp32 erase_flash

# Install MicroPython firmware
esptool.py --chip esp32 write_flash -z 0x1000 esp32-*.bin

# Upload project files using ampy or Thonny IDE
```

#### Code Adaptations for ESP32
```python
# Replace in ui/display.py
class EInkDisplayDriver(DisplayDriver):
    def __init__(self):
        from machine import Pin, SPI
        # Initialize SPI and e-ink display
        self.spi = SPI(1, baudrate=2000000, 
                      sck=Pin(13), mosi=Pin(14))
        # Initialize e-ink display driver
        
    def update_display(self):
        # Implement e-ink specific update
        self.epd.display_frame()
```

### 2. Raspberry Pi Deployment

#### Setup
```bash
# Install Python dependencies
sudo apt update
sudo apt install python3-pip python3-venv

# Create virtual environment
python3 -m venv ihd_env
source ihd_env/bin/activate

# Install project
pip install -r requirements.txt

# Run as service
sudo systemctl enable energy-ihd.service
```

#### Service Configuration
```ini
# /etc/systemd/system/energy-ihd.service
[Unit]
Description=Energy IHD Monitor
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/energy_ihd
ExecStart=/home/pi/energy_ihd/ihd_env/bin/python main_ihd.py
Restart=always

[Install]
WantedBy=multi-user.target
```

### 3. Desktop Application

#### GUI Version (Future Enhancement)
```python
# Example tkinter integration
import tkinter as tk
from energy_ihd.ui.display import DisplayController

class DesktopIHD:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Energy IHD Monitor")
        self.root.geometry("800x600")
        
        # Initialize IHD components
        self.app = EnergyIHDApp()
        
    def run(self):
        self.root.mainloop()
```

## Configuration Management

### Environment-Specific Configs

#### Development
```json
{
  "display": {"display_type": "console"},
  "usage": {"data_source": "mock"},
  "network": {"update_interval": 2}
}
```

#### Production
```json
{
  "display": {"display_type": "eink"},
  "usage": {"data_source": "amp"},
  "network": {
    "api_key": "your_amp_api_key",
    "update_interval": 300
  }
}
```

### API Integration

#### AMP Energy Setup
1. Register for AMP developer account
2. Obtain API credentials
3. Configure endpoints:
```python
AMP_CONFIG = {
    "base_url": "https://api.amp.com.au/v1",
    "endpoints": {
        "current_usage": "/usage/current",
        "historical": "/usage/history"
    }
}
```

#### Authentication
```python
import requests

def authenticate_amp():
    response = requests.post(
        "https://api.amp.com.au/auth/token",
        data={
            "client_id": "your_client_id",
            "client_secret": "your_client_secret",
            "grant_type": "client_credentials"
        }
    )
    return response.json()["access_token"]
```

## Performance Optimization

### ESP32 Memory Management
```python
# Optimize imports for ESP32
import gc
import micropython

# Enable emergency exception buffer
micropython.alloc_emergency_exception_buf(100)

# Regular garbage collection
def cleanup_memory():
    gc.collect()
    micropython.mem_info()
```

### E-ink Display Optimization
```python
class OptimizedEInkDriver:
    def __init__(self):
        self.partial_update = True
        self.last_full_update = 0
        self.full_update_interval = 300  # 5 minutes
        
    def update_display(self, force_full=False):
        current_time = time.time()
        
        if (force_full or 
            current_time - self.last_full_update > self.full_update_interval):
            self.epd.display_frame()  # Full refresh
            self.last_full_update = current_time
        else:
            self.epd.display_frame_partial()  # Fast partial update
```

## Network Configuration

### WiFi Setup for ESP32
```python
import network

def connect_wifi(ssid, password):
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    
    if not wlan.isconnected():
        print(f'Connecting to {ssid}...')
        wlan.connect(ssid, password)
        
        while not wlan.isconnected():
            time.sleep(1)
    
    print(f'Connected: {wlan.ifconfig()}')
    return wlan.isconnected()
```

### Error Handling
```python
def robust_api_call(url, retries=3, timeout=10):
    for attempt in range(retries):
        try:
            response = requests.get(url, timeout=timeout)
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            logger.warning(f"API call failed (attempt {attempt+1}): {e}")
            time.sleep(2 ** attempt)  # Exponential backoff
    
    return None  # Fallback to cached data
```

## Testing and Validation

### Hardware Testing
```bash
# Test e-ink display
python -c "from energy_ihd.ui.display import EInkDisplayDriver; EInkDisplayDriver().clear_display()"

# Test API connectivity
python -c "from energy_ihd.data.data_fetcher import AMPDataSource; print(AMPDataSource().fetch_current_reading())"

# Test button input
python -c "from energy_ihd.navigation.menu_controller import MenuController; MenuController().simulate_input('button_select')"
```

### Performance Monitoring
```python
import time
import psutil  # For desktop deployments

class PerformanceMonitor:
    def __init__(self):
        self.start_time = time.time()
        
    def log_stats(self):
        uptime = time.time() - self.start_time
        memory_usage = psutil.virtual_memory().percent
        
        logger.info(f"Uptime: {uptime:.0f}s, Memory: {memory_usage:.1f}%")
```

## Troubleshooting

### Common Issues

#### ESP32 Memory Errors
- Reduce cache sizes in data_fetcher.py
- Use gc.collect() more frequently
- Remove unused imports

#### E-ink Display Issues
- Check SPI connections
- Verify power supply stability
- Ensure proper timing in display updates

#### Network Connectivity
- Implement connection retry logic
- Add offline mode functionality
- Monitor API rate limits

### Debug Mode
```python
# Enable debug logging
config.set_setting("system.log_level", "DEBUG")

# Enable verbose e-ink driver
config.set_setting("display.debug_mode", True)

# Mock mode for offline testing
config.set_setting("usage.data_source", "mock")
```

## Maintenance

### Regular Updates
```bash
# Check for system updates
git pull origin main

# Update configuration
python -c "from energy_ihd.settings.config_manager import ConfigManager; ConfigManager().import_config('config/updated_config.json')"

# Restart service
sudo systemctl restart energy-ihd
```

### Log Rotation
```bash
# Setup logrotate for ESP32/Pi deployment
/etc/logrotate.d/energy-ihd:
/home/pi/energy_ihd/logs/*.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    create 644 pi pi
}
```

### Backup Strategy
```python
# Automated backup script
def backup_system():
    backup_files = [
        'config/energy_ihd_config.json',
        'data/budgets.json',
        'data/spending_history.json'
    ]
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_dir = f'backup_{timestamp}'
    
    for file in backup_files:
        shutil.copy2(file, f'{backup_dir}/{file}')
```

## Security Hardening

### API Security
```python
# Secure credential storage
import keyring

def store_api_key(service, key):
    keyring.set_password("energy_ihd", service, key)

def get_api_key(service):
    return keyring.get_password("energy_ihd", service)
```

### Network Security
```python
# Certificate validation
import ssl
import certifi

def secure_api_request(url):
    context = ssl.create_default_context(cafile=certifi.where())
    # Ensure certificate validation
```

This deployment guide should cover most common scenarios for getting the Energy IHD system running in various environments.
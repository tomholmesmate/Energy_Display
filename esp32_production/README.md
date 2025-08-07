# ESP32 Energy Display

A UK-style in-home electricity usage display for ESP32 with e-ink screen, designed for real-world deployment with power-efficient operation.

![ESP32 Energy Display Demo](https://img.shields.io/badge/ESP32-Energy%20Display-blue) ![MicroPython](https://img.shields.io/badge/MicroPython-3.4+-green) ![E-ink](https://img.shields.io/badge/E--ink-296x128-orange)

## Features

- **Real-time electricity monitoring** with cost calculations
- **Custom dashboard** with WiFi status, history charts, and usage totals
- **Time-based pricing** support (currently flat rate, easily configurable)
- **Power-optimized** with deep sleep cycles and e-ink refresh management
- **Visual feedback** with color-coded usage levels and cost tracking
- **Modular design** for easy integration with different data sources

## Hardware Requirements

- **ESP32** (any variant with WiFi)
- **Waveshare 2.9" e-ink display** (296×128 pixels) or compatible
- **Power supply** (USB or battery pack for portable operation)
- **Connections**: SPI interface for e-ink display

## Quick Start

### 1. Hardware Setup
See [HARDWARE_GUIDE.md](HARDWARE_GUIDE.md) for wiring diagrams and pin configurations.

### 2. Software Installation
1. Install MicroPython on your ESP32
2. Upload all `.py` files to your ESP32
3. Configure your settings in `config.py`:
   ```python
   WIFI_SSID = "YourNetworkName"
   WIFI_PASSWORD = "YourPassword"
   API_ENDPOINT = "your-energy-data-source"
   ```

### 3. Testing (Optional)
Before deploying to hardware, test the display output:
```bash
# GUI preview (requires tkinter)
python custom_gui_demo.py

# Or open custom_web_demo.html in your browser
```

### 4. Deploy
Copy files to ESP32 and run:
```python
# On ESP32 REPL
import main
```

## Project Structure

### Core ESP32 Files
- `main.py` - Boot logic and main application loop
- `config.py` - Configuration settings
- `fetcher.py` - Energy data management and rate calculations
- `wifi.py` - WiFi connection handling with power management
- `render.py` - E-ink display controller with optimization
- `utils.py` - Logging and utility functions

### Testing & Development
- `test_config.py` - Test configuration for desktop testing
- `custom_gui_demo.py` - Desktop GUI preview of ESP32 display
- `custom_web_demo.html` - Browser-based interactive preview

### Documentation
- `README_ESP32.md` - Detailed ESP32 setup instructions
- `HARDWARE_GUIDE.md` - Wiring and hardware setup
- `TESTING_GUIDE.md` - Testing procedures and troubleshooting

## Display Layout

The custom display shows:

**Header:** WiFi Status | "Electricity History" | Current Time (24hr)  
**Tabs:** Day / Week / Month / Year (switchable periods)  
**Chart:** Bar chart showing usage over time with green color coding  
**Right Panel:** Period totals with large color-coded dollar amounts  

## Key Features

### Power Efficiency
- **Deep sleep cycles** between updates (default: 5 minutes)
- **Partial e-ink refreshes** to minimize power consumption
- **WiFi power management** with automatic disconnect after data fetch
- **Memory optimization** with garbage collection

### Visual Design
- **Color coding**: Green (low) → Orange (medium) → Red (high)
- **Large prominent totals** for quick cost visibility
- **Intuitive bar charts** with darker colors = higher usage
- **Clean minimalist layout** optimized for e-ink displays

### Data Management
- **Realistic usage patterns** with time-based variations
- **Flexible rate structure** (currently flat $0.25/kWh, easily configurable)
- **Historical tracking** across different time periods
- **Error handling** with graceful degradation

## Configuration

Key settings in `config.py`:

```python
# WiFi Settings
WIFI_SSID = "YourNetwork"
WIFI_PASSWORD = "YourPassword"

# Display Update Interval
UPDATE_INTERVAL_MINUTES = 5

# Usage Thresholds for Color Coding
USAGE_THRESHOLD_LOW = 1.0    # kW
USAGE_THRESHOLD_MEDIUM = 2.5 # kW

# Electricity Rate
ELECTRICITY_RATE = 0.25      # $ per kWh
```

## Data Source Integration

The system is designed to work with various data sources:

- **Mock data generator** (included for testing)
- **AMP smart meter API** (framework ready)
- **Custom API endpoints** (easily configurable)

Simply modify the data fetching logic in `fetcher.py` to connect to your preferred energy data source.

## Development

### Desktop Testing
Test your changes without ESP32 hardware:

```bash
# Visual GUI test
python custom_gui_demo.py

# Web-based test  
# Open custom_web_demo.html in browser
```

### Hardware Deployment
1. Test configuration with `test_config.py`
2. Upload files to ESP32 via tools like Thonny or ampy
3. Monitor via REPL for debugging

## Troubleshooting

See [TESTING_GUIDE.md](TESTING_GUIDE.md) for common issues and solutions.

## License

This project is designed for personal energy monitoring use. Modify and adapt as needed for your specific requirements.

## Contributing

This is a v1 implementation focused on UK electricity monitoring. Future enhancements could include:

- Multiple rate periods (peak/off-peak)
- Solar generation tracking  
- Historical data persistence
- Web interface for configuration
- Integration with home automation systems

---

**Ready for hardware deployment!** 🚀

The complete system preserves your original energy calculation logic while adding ESP32 hardware compatibility, power optimization, and an intuitive visual interface.
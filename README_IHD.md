# UK-Style In-Home Energy Display (IHD) System

A comprehensive, modular energy monitoring system modeled after the Chameleon IHD (IHD3/IHD6) as described by OVO Energy. Designed for deployment on ESP32 with e-ink displays, with full development simulation capabilities.

## 🏠 Project Overview

This system provides real-time energy monitoring with advanced features including:
- Real-time power usage display (kW and currency)
- Time-based rate calculations (peak/off-peak)
- Multi-period budget tracking and alerts
- Touch and button navigation interfaces
- Comprehensive settings management
- Hardware abstraction for easy deployment

## 📁 Project Structure

```
energy_ihd/
├── energy_ihd/                 # Main application package
│   ├── core/                   # Core application logic
│   │   ├── application.py      # Main application controller
│   │   └── __init__.py
│   ├── data/                   # Data management
│   │   ├── data_fetcher.py     # Smart meter data fetching
│   │   ├── budget_manager.py   # Budget tracking and alerts
│   │   └── __init__.py
│   ├── ui/                     # User interface
│   │   ├── display.py          # Display controller (console/e-ink)
│   │   └── __init__.py
│   ├── navigation/             # Menu and navigation
│   │   ├── menu_controller.py  # Menu system and input handling
│   │   └── __init__.py
│   ├── settings/               # Configuration management
│   │   ├── config_manager.py   # Settings persistence and validation
│   │   └── __init__.py
│   ├── utils/                  # Utilities
│   │   ├── logger.py           # Centralized logging
│   │   └── __init__.py
│   ├── hardware/               # Hardware abstraction (future)
│   │   └── __init__.py
│   └── __init__.py
├── tests/                      # Test suites (future)
├── docs/                       # Documentation
├── config/                     # Configuration files
├── mockups/                    # UI mockups and templates
│   └── console_mockup.html     # Interactive web-based UI mockup
├── main_ihd.py                 # Main application entry point
├── SPECIFICATION.md            # Detailed system specification
└── README_IHD.md              # This file
```

## 🚀 Quick Start

### Development Mode (Console Simulation)

1. **Install Dependencies**:
   ```bash
   # No external dependencies required - uses Python standard library
   python --version  # Requires Python 3.7+
   ```

2. **Run the Application**:
   ```bash
   python main_ihd.py
   ```

3. **View UI Mockup**:
   Open `mockups/console_mockup.html` in a web browser to see the interactive UI design.

### Configuration

The system uses a hierarchical configuration system:

```python
# Example configuration access
from energy_ihd.settings.config_manager import ConfigManager

config = ConfigManager()
config.set_setting("display.brightness", 80)
config.set_setting("network.update_interval", 30)
config.set_setting("usage.data_source", "amp")
config.save_config()
```

## 📊 Features Overview

### Real-time Monitoring
- **Current Usage**: Live power draw in kW
- **Cost Calculation**: Real-time $/hour based on time-of-use rates
- **Status Indicators**: Visual LOW/MEDIUM/HIGH usage levels
- **Historical Data**: Today/Week/Month/Year views

### Budget Management
- **Multi-period Budgets**: Daily, weekly, monthly, yearly targets
- **Progress Tracking**: Visual progress bars and percentage indicators
- **Smart Alerts**: Configurable warning and critical thresholds
- **Budget History**: Track budget performance over time

### User Interface
- **Adaptive Display**: Console simulation → E-ink display ready
- **Touch Navigation**: Full touch screen support with button fallback
- **Menu System**: Hierarchical navigation with breadcrumbs
- **Night Mode**: Automatic or manual display mode switching

### Data Integration
- **Mock Data Source**: Realistic usage patterns for development
- **AMP API Ready**: Placeholder for real smart meter integration
- **Flexible Architecture**: Easy to add new data sources

## 🔧 API Integration Points

### Smart Meter Integration

Replace the mock data source with real API integration:

```python
# In data_fetcher.py - AMPDataSource class
def fetch_current_reading(self) -> Optional[EnergyReading]:
    """
    TODO: Replace with actual AMP API integration:
    
    1. Make authenticated HTTP request to AMP endpoint
    2. Parse response JSON
    3. Convert to EnergyReading format
    4. Handle API errors gracefully
    """
    
    # Example implementation structure:
    headers = {"Authorization": f"Bearer {self.api_key}"}
    response = requests.get(f"{self.base_url}/usage/current", headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        return EnergyReading(
            timestamp=datetime.fromisoformat(data["timestamp"]),
            electricity_kw=data["power_kw"],
            electricity_cost_per_hour=data["cost_per_hour"],
            # ... map other fields
        )
```

### Configuration for Real Deployment

```json
{
  "network": {
    "api_endpoint": "https://api.amp.com.au/v1",
    "api_key": "your_amp_api_key",
    "update_interval": 300
  },
  "usage": {
    "data_source": "amp"
  },
  "display": {
    "display_type": "eink"
  }
}
```

## 🖥️ Hardware Deployment

### ESP32 + E-ink Display Setup

1. **Hardware Requirements**:
   - ESP32 development board
   - 4.2" e-ink display (400x300px recommended)
   - Touch overlay (optional)
   - Physical buttons (3-5 buttons for navigation)
   - WiFi connectivity

2. **MicroPython Adaptation**:
   ```python
   # Replace display driver in ui/display.py
   class EInkDisplayDriver(DisplayDriver):
       def __init__(self):
           # Initialize actual e-ink driver
           from machine import Pin, SPI
           import epaper4in2
           
           self.spi = SPI(1, baudrate=2000000, polarity=0, phase=0,
                         sck=Pin(13), mosi=Pin(14), miso=Pin(12))
           self.epd = epaper4in2.EPD(spi, cs=Pin(15), dc=Pin(27), 
                                   rst=Pin(26), busy=Pin(25))
           self.epd.init()
   ```

3. **Memory Optimization**:
   - Remove unused modules for ESP32 deployment
   - Optimize display buffer management
   - Implement selective imports

## 🎨 UI Design Philosophy

The interface is designed following UK energy display conventions:

### Main Screen Layout
```
┌─────────────────────────────────────┐
│ 14:30:22              Tue, Jan 7    │
├─────────────────────────────────────┤
│                                     │
│           2.34 kW                   │
│          $1.23/hour                 │
│                                     │
│    ●●●●○○○○○○  MEDIUM              │
│                                     │
├─────────────────────────────────────┤
│ TODAY: $4.56    BUDGET: $8.00       │
│ ████████░░░░ 57% (ON TRACK)         │
├─────────────────────────────────────┤
│ [NOW] [TODAY] [WEEK] [MONTH] [YEAR] │
│                                     │
│ [⚙️MENU]  [🔄REFRESH]  [💡MODE]     │
└─────────────────────────────────────┘
```

### Color Coding
- **Green**: Low usage, on-track budget
- **Yellow/Amber**: Medium usage, budget warning
- **Red**: High usage, over budget

## 🔧 Development Workflow

### Adding New Features

1. **Data Layer**: Extend `data_fetcher.py` for new data sources
2. **Business Logic**: Add processing in `core/application.py`
3. **UI Layer**: Update display methods in `ui/display.py`
4. **Navigation**: Add menu items in `navigation/menu_controller.py`
5. **Configuration**: Add settings in `settings/config_manager.py`

### Testing

```bash
# Run the console simulation
python main_ihd.py

# Test individual components
python -c "from energy_ihd.data.data_fetcher import MockDataSource; print(MockDataSource().fetch_current_reading())"

# View interactive mockup
open mockups/console_mockup.html
```

## 📱 Deployment Scenarios

### 1. Development (Current)
- Console-based display
- Mock data generation
- Full feature simulation

### 2. Desktop Application
- GUI framework integration (tkinter/PyQt)
- Real API connections
- Desktop notifications

### 3. ESP32 Production
- E-ink display driver
- Touch/button input
- WiFi connectivity
- Power optimization

### 4. Raspberry Pi
- Full Linux environment
- Web interface option
- Multiple display types
- Network services

## 🔒 Security Considerations

- **API Credentials**: Encrypted storage of sensitive data
- **Network Security**: HTTPS/TLS for all API communications
- **Local Data**: Secure settings and usage data storage
- **Access Control**: Optional PIN/password protection

## 📈 Future Enhancements

- **Solar Integration**: Monitor solar generation and net usage
- **Smart Home Integration**: Control smart devices based on usage
- **Machine Learning**: Predict usage patterns and optimize budgets
- **Mobile App**: Companion smartphone application
- **Cloud Sync**: Backup and multi-device synchronization

## 🤝 Contributing

This is a personal project framework designed for easy customization:

1. Fork for your specific smart meter/energy provider
2. Implement your data source in `data/data_fetcher.py`
3. Customize UI elements in `ui/display.py`
4. Add provider-specific features as needed

## 📄 License

Personal project for home energy monitoring. Adapt as needed for your own use.

---

**Next Steps:**
1. Replace mock data with your smart meter API
2. Deploy to ESP32 with e-ink display
3. Customize UI for your preferences
4. Add any provider-specific features needed

For detailed technical specifications, see `SPECIFICATION.md`.
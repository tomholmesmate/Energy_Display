# UK-Style In-Home Energy Display (IHD) Software Specification

## Overview
Software specification for a UK-style in-home energy display modeled after the Chameleon IHD (IHD3/IHD6) as described by OVO Energy. This system provides real-time energy monitoring with budgeting, navigation, and settings capabilities.

## Target Hardware
- **Primary**: ESP32 with e-ink display (future deployment)
- **Development**: Desktop Python simulation
- **Display**: 4.2" e-ink screen (400x300px) or similar
- **Input**: Touch screen + physical buttons
- **Connectivity**: WiFi for data fetching

## Core Requirements

### 1. Real-time Energy Monitoring
- Display current power usage in:
  - Currency format ($/hour, £/hour)
  - Power format (kW, W)
- Update frequency: Every 10-30 seconds (configurable)
- Support for both electricity and gas (electricity primary)

### 2. Time Period Views
- **Now**: Current real-time usage
- **Today**: Daily accumulated usage/cost
- **Week**: Weekly totals and averages
- **Month**: Monthly totals and trends
- **Year**: Annual summaries

### 3. Visual Status Indicators
- **LOW**: Green indicator (< threshold)
- **MEDIUM**: Amber indicator (moderate usage)
- **HIGH**: Red indicator (> high threshold)
- Configurable thresholds per fuel type

### 4. Budget Management
- Set budgets for different time periods (daily, weekly, monthly, yearly)
- Visual progress indicators showing budget consumption
- Budget alerts and warnings
- Historical budget vs actual tracking

### 5. Navigation System
- Touch-friendly interface with button fallback
- Intuitive menu hierarchy
- Quick access to key functions
- Breadcrumb navigation for deep menus

### 6. Settings Management
- **Display**: Brightness control, night mode toggle
- **Audio**: Sound on/off, volume control
- **Language**: Multi-language support framework
- **Network**: WiFi configuration
- **Calibration**: Touch screen calibration

## Technical Architecture

### Modular Design Principles
1. **Separation of Concerns**: Each module has single responsibility
2. **Hardware Abstraction**: Easy transition between development and production
3. **Data Abstraction**: Pluggable data sources (mock → real API)
4. **UI Abstraction**: Console → E-ink display transition
5. **Configuration Driven**: Settings-based behavior modification

### Module Hierarchy
```
energy_ihd/
├── core/                   # Core application logic
├── data/                   # Data management and fetching
├── ui/                     # User interface and display
├── navigation/             # Navigation and menu systems
├── settings/              # Configuration management
├── utils/                 # Utilities and helpers
├── hardware/              # Hardware abstraction layer
└── tests/                 # Test suites
```

## Data Flow Architecture

### Input Sources
1. **Smart Meter API** (AMP, OVO, etc.)
2. **Mock Data Generator** (development)
3. **Cached Historical Data** (local storage)

### Processing Pipeline
1. **Data Fetcher** → Raw meter readings
2. **Data Processor** → Normalized usage data
3. **Budget Manager** → Budget calculations
4. **Display Controller** → Formatted display data
5. **UI Renderer** → Visual output

### Storage Requirements
- **Settings**: Persistent configuration
- **Budget Data**: Target budgets and historical tracking
- **Usage History**: Local caching for offline operation
- **Calibration Data**: Touch screen and sensor calibration

## User Interface Specification

### Main Screen Layout
```
┌─────────────────────────────────────┐
│ [TIME] [DATE]            [BATTERY] │
├─────────────────────────────────────┤
│                                     │
│        CURRENT USAGE                │
│         2.34 kW                     │
│        $1.23/hour                   │
│                                     │
│    ●●●○○○○○○○ [MEDIUM]              │
│                                     │
├─────────────────────────────────────┤
│ TODAY: $4.56  BUDGET: $8.00         │
│ ████████░░░░ 57%                    │
├─────────────────────────────────────┤
│ [NOW] [TODAY] [WEEK] [MONTH] [YEAR] │
│                                     │
│ [⚙️MENU]  [🔄REFRESH]  [💡MODE]     │
└─────────────────────────────────────┤
```

### Navigation Menu Structure
```
Main Menu
├── Usage History
│   ├── Today Detail
│   ├── Week View
│   ├── Month View
│   └── Year Summary
├── Budget Management
│   ├── Set Budgets
│   ├── Budget Alerts
│   └── Budget History
├── Settings
│   ├── Display Settings
│   ├── Sound Settings
│   ├── Network Setup
│   └── System Info
└── About/Help
```

## Development Phases

### Phase 1: Core Simulation (Current)
- Desktop Python implementation
- Console-based UI mockup
- Mock data generation
- Basic navigation structure

### Phase 2: Enhanced Features
- Budget management system
- Settings persistence
- Historical data tracking
- Multi-period views

### Phase 3: Hardware Abstraction
- E-ink display driver integration
- Touch screen input handling
- ESP32 WiFi connectivity
- Power management

### Phase 4: Production Deployment
- Real smart meter API integration
- Performance optimization
- Error handling and recovery
- Field testing and validation

## API Integration Points

### Smart Meter Data Sources
- **AMP Energy API**: Primary data source
- **OVO Energy API**: Alternative/comparison
- **Generic MQTT**: IoT sensor integration
- **Local CSV/JSON**: Manual data import

### Data Format Specifications
```json
{
  "timestamp": "2025-01-07T14:30:00Z",
  "electricity": {
    "power_kw": 2.34,
    "cost_per_hour": 1.23,
    "rate_type": "peak|off_peak",
    "cumulative_kwh_today": 12.5,
    "cumulative_cost_today": 4.56
  },
  "gas": {
    "flow_rate": 0.0,
    "cost_per_hour": 0.0,
    "cumulative_units_today": 0.0,
    "cumulative_cost_today": 0.0
  }
}
```

## Performance Requirements

### Response Times
- UI updates: < 100ms
- Data refresh: < 5 seconds
- Menu navigation: < 50ms
- Settings changes: < 200ms

### Resource Constraints
- **RAM**: < 4MB (ESP32 constraint)
- **Storage**: < 16MB for application + data
- **Network**: < 1KB/minute data usage
- **Battery**: > 24 hours on battery backup

## Security Considerations

### Data Protection
- API credentials encrypted storage
- Local data encryption (sensitive settings)
- Secure WiFi credential management
- No logging of personal usage patterns

### Network Security
- HTTPS/TLS for all API communication
- Certificate validation
- Network timeout handling
- Graceful degradation on connectivity loss

## Testing Strategy

### Unit Testing
- Individual module functionality
- Data processing accuracy
- Budget calculation verification
- Settings persistence validation

### Integration Testing
- Module interaction testing
- API integration validation
- UI navigation flow testing
- Hardware abstraction layer testing

### User Acceptance Testing
- Real-world usage scenarios
- Accessibility compliance
- Performance under load
- Battery life validation

## Future Enhancements

### Planned Features
- Solar panel integration monitoring
- Historical trend analysis and predictions
- Smart home device integration
- Mobile app companion
- Cloud backup and synchronization

### Extensibility Points
- Plugin architecture for new data sources
- Custom UI themes and layouts
- Additional fuel types (oil, wood, etc.)
- Advanced analytics and reporting
- Integration with home automation systems
# ESP32 + E-ink Hardware Setup Guide

Complete hardware setup guide for ESP32 energy display deployment with multiple e-ink display options.

## 🛠️ **Hardware Options**

### **Option 1: ESP32 + Waveshare 2.9" E-ink (Recommended)**

**Components Needed:**
- ESP32 DevKit V1 or similar (30-pin version recommended)
- Waveshare 2.9" e-ink display module
- Dupont jumper wires (female-to-female)
- Breadboard or prototyping PCB
- Power supply: USB cable or Li-Po battery pack

**Advantages:**
- Low cost (~$25 total)
- Excellent documentation
- Great power efficiency
- Sharp, readable display

### **Option 2: Inkplate 6 (All-in-One)**

**Components Needed:**
- Inkplate 6 board (includes ESP32 + 6" e-ink + battery management)
- Li-Po battery (optional)
- USB-C cable

**Advantages:**
- Integrated solution (no wiring)
- Large 6" display
- Built-in battery management
- Open-source hardware

**Configuration Changes:**
```python
# In config.py for Inkplate
DISPLAY_WIDTH = 800
DISPLAY_HEIGHT = 600
# Pin assignments handled by Inkplate library
```

### **Option 3: ESP32 + Larger Waveshare Displays**

**Available Sizes:**
- 4.2" (400x300) - Good readability
- 7.5" (640x384) - Excellent for detailed layouts
- 9.7" (1200x825) - Maximum information display

**Trade-offs:**
- Larger displays = higher cost and power consumption
- Longer refresh times
- May require display layout modifications

## 📋 **Detailed Wiring Guide**

### **ESP32 to Waveshare 2.9" Connections**

```
Function     | ESP32 Pin | E-ink Module | Wire Color (Suggested)
-------------|-----------|--------------|----------------------
Power 3.3V   | 3V3       | VCC          | Red
Ground       | GND       | GND          | Black
SPI Clock    | 18        | CLK          | Yellow
SPI Data     | 23        | DIN          | Blue
Chip Select  | 5         | CS           | Green
Data/Command | 17        | DC           | Orange
Reset        | 16        | RST          | Purple
Busy Signal  | 4         | BUSY         | Brown
```

**Wiring Diagram:**
```
ESP32 DevKit                    Waveshare 2.9"
    ┌─────────────┐                ┌─────────────┐
    │ 3V3      18 │<──────────────>│ VCC     CLK │
    │ GND      23 │<──────────────>│ GND     DIN │
    │  2        5 │<──────────────>│         CS  │
    │ 17       16 │<──────────────>│ DC      RST │
    │  4          │<──────────────>│ BUSY        │
    └─────────────┘                └─────────────┘
```

### **Power Supply Options**

**USB Power (Development):**
- Connect ESP32 via USB cable
- Stable 5V supply
- Easy for programming and debugging

**Battery Power (Production):**
- 18650 Li-Ion battery (3000-5000mAh)
- Li-Po battery pack (3.7V, 2000-5000mAh)
- Battery management board (protection circuit)
- Estimated runtime: 3-6 months depending on capacity

**Solar Power (Continuous Operation):**
- 6V 1W solar panel
- Charge controller circuit
- Battery backup for nighttime/cloudy days
- Weatherproof enclosure

## 🔧 **Assembly Instructions**

### **Step 1: Prepare Components**
1. Unpack ESP32 and e-ink display
2. Check for any physical damage
3. Gather jumper wires and tools
4. Have multimeter ready for testing

### **Step 2: Initial Testing**
1. Connect ESP32 to computer via USB
2. Flash MicroPython firmware
3. Test basic functionality with LED blink
4. Verify power supply is stable (3.3V)

### **Step 3: Wiring**
1. **Power Off**: Ensure ESP32 is unplugged
2. **Connect Power**: Wire VCC (3.3V) and GND first
3. **SPI Bus**: Connect CLK, DIN (MOSI)
4. **Control Pins**: Connect CS, DC, RST, BUSY
5. **Double-Check**: Verify all connections with multimeter

### **Step 4: Software Upload**
1. Upload all Python files to ESP32
2. Configure WiFi settings in `config.py`
3. Test with serial console connection
4. Verify display initializes correctly

### **Step 5: Enclosure Installation**
1. Choose weather-resistant enclosure
2. Drill holes for USB cable (if needed)
3. Mount ESP32 with standoffs
4. Secure e-ink display with appropriate mounting
5. Route cables neatly inside enclosure

## 📏 **PCB Design (Advanced)**

### **Custom PCB Layout**
For permanent installations, consider designing a custom PCB:

**Recommended Features:**
- ESP32 module socket or direct integration
- E-ink display connector
- Battery management circuit
- Level shifters if needed
- Status LEDs
- Programming header

**PCB Tools:**
- KiCad (free, open-source)
- EasyEDA (web-based)
- Altium Designer (professional)

**Manufacturing:**
- JLCPCB, PCBWay, or OSH Park
- Standard 1.6mm PCB thickness
- HASL finish for durability

### **Component Placement Guidelines**
```
Layout Recommendation:
┌─────────────────────┐
│  Battery Connector  │
├─────────────────────┤
│      ESP32          │
│     Module          │
├─────────────────────┤
│  Voltage Regulator  │
│  Level Shifters     │
├─────────────────────┤
│ E-ink Connector     │
└─────────────────────┘
```

## 🔋 **Power Optimization Hardware**

### **Low Power Techniques**
1. **Remove Power LEDs**: Desolder power indicator LEDs from ESP32 board
2. **Voltage Regulator**: Use efficient LDO regulator (AMS1117-3.3)
3. **Pull-up Resistors**: Ensure proper pull-ups on unused pins
4. **Crystal Selection**: Use 32.768kHz RTC crystal for accurate timekeeping

### **Battery Management**
```
Battery Management Circuit:
Li-Po Battery → TP4056 (Charging) → Protection Circuit → ESP32
                      ↓
               USB-C Charging Port
```

**Recommended ICs:**
- **TP4056**: Li-Po charging controller
- **DW01**: Battery protection IC
- **AMS1117-3.3**: Low-dropout voltage regulator

### **Power Measurement Setup**
```
Power Measurement Points:
┌─────────┐    ┌─────────┐    ┌─────────┐
│ Battery │→→→│ Monitor │→→→│  ESP32  │
└─────────┘    └─────────┘    └─────────┘
               (INA219 or 
                multimeter)
```

## 📱 **Enclosure Selection**

### **Indoor Installation**
**Requirements:**
- Basic dust protection
- Access to power/USB
- Display visibility
- Easy access for updates

**Recommended Enclosures:**
- Hammond 1591XXBK series
- Takachi plastic cases
- 3D printed custom enclosure

### **Outdoor Installation**
**Requirements:**
- IP65 or higher rating
- UV resistant materials
- Cable glands for wiring
- Ventilation considerations

**Recommended Enclosures:**
- Bopla EUROMAS series
- Phoenix Contact EMC series
- Weatherproof NEMA 4X boxes

### **3D Printed Enclosure**
**Design Considerations:**
- Material: PETG or ABS for durability
- Wall thickness: 2-3mm minimum
- Heat dissipation: Ventilation slots
- Display window: Clear acrylic or glass
- Mounting points: Standard screw holes

**STL Files Available:**
- Basic ESP32 + 2.9" e-ink case
- Battery compartment version
- Wall mount bracket
- Desk stand version

## 🔌 **Pin Configuration Reference**

### **Default Configuration (Waveshare 2.9")**
```python
# In config.py
EINK_SCK_PIN = 18       # SPI Clock
EINK_MOSI_PIN = 23      # SPI Data (Master Out, Slave In)
EINK_CS_PIN = 5         # Chip Select (active low)
EINK_DC_PIN = 17        # Data/Command select
EINK_RST_PIN = 16       # Reset (active low)
EINK_BUSY_PIN = 4       # Busy signal (input)
STATUS_LED_PIN = 2      # Built-in LED
```

### **Alternative Pin Configurations**

**Option A: Minimal Pin Usage**
```python
EINK_SCK_PIN = 18
EINK_MOSI_PIN = 23
EINK_CS_PIN = 5
EINK_DC_PIN = 2
EINK_RST_PIN = 4
EINK_BUSY_PIN = 15
```

**Option B: Conflicts Avoided**
```python
# Avoids pins with special functions
EINK_SCK_PIN = 14
EINK_MOSI_PIN = 13
EINK_CS_PIN = 15
EINK_DC_PIN = 2
EINK_RST_PIN = 4
EINK_BUSY_PIN = 16
```

### **Pin Usage Notes**
- **GPIO 0**: Boot mode selection (avoid)
- **GPIO 2**: Built-in LED (OK to use for other functions)
- **GPIO 6-11**: Connected to flash (do not use)
- **GPIO 12**: Boot voltage selection (be careful)
- **GPIO 15**: Boot mode selection (OK after boot)

## 🧪 **Testing & Validation**

### **Hardware Testing Checklist**
- [ ] Power supply voltage: 3.3V ±0.1V
- [ ] Current consumption: <200mA active, <50µA sleep
- [ ] SPI communication: Clock signal present
- [ ] Display initialization: No error messages
- [ ] WiFi range: Adequate signal strength
- [ ] Battery life: Meets expected runtime

### **Signal Testing with Oscilloscope**
**SPI Bus Verification:**
```
CLK Signal:
┌─┐ ┌─┐ ┌─┐ ┌─┐
│ │ │ │ │ │ │ │    Expected: 4MHz square wave
┘ └─┘ └─┘ └─┘ └

DIN Signal:  
┌───┐   ┌─────┐
│   │   │     │    Expected: Data synchronized with CLK
┘   └───┘     └
```

### **Power Consumption Testing**
```bash
# Test deep sleep current
import machine
machine.deepsleep(60000)  # Sleep for 1 minute

# Measure with multimeter in µA range
# Expected: 10-50µA depending on ESP32 variant
```

### **Display Quality Test**
```python
# Run display test pattern
from render import test_display
test_display()

# Check for:
# - Uniform background
# - Sharp text rendering  
# - No ghosting artifacts
# - Proper partial updates
```

## 🚨 **Troubleshooting Hardware Issues**

### **Display Not Working**
1. **Check Power**: Verify 3.3V at display VCC pin
2. **Verify Connections**: Use multimeter for continuity
3. **SPI Communication**: Check CLK and DIN with scope
4. **Reset Sequence**: Ensure RST pin toggles properly
5. **Busy Signal**: BUSY pin should go high during updates

### **High Power Consumption**
1. **Remove LEDs**: Desolder power indicator LEDs
2. **Check Regulator**: Ensure efficient voltage regulation
3. **Pin States**: Verify unused pins are properly configured
4. **WiFi Settings**: Check power management settings
5. **Sleep Mode**: Ensure deep sleep is actually entered

### **WiFi Issues**
1. **Antenna**: Check PCB antenna isn't blocked by metal
2. **Power Supply**: Ensure stable power during transmission
3. **Signal Strength**: Test at installation location
4. **Channel Conflicts**: Try different WiFi channels
5. **Power Management**: Disable aggressive power saving

### **Random Resets**
1. **Power Supply**: Check for voltage drops under load
2. **Watchdog**: Disable watchdog during debugging
3. **Memory**: Monitor for memory leaks
4. **Brown-out**: Check brown-out detector settings
5. **EMI**: Add decoupling capacitors near ESP32

## 📋 **Bill of Materials (BOM)**

### **Basic Setup (ESP32 + Waveshare 2.9")**
| Component | Description | Quantity | Est. Cost |
|-----------|-------------|----------|-----------|
| ESP32 DevKit | Development board | 1 | $8-12 |
| Waveshare 2.9" | E-ink display | 1 | $15-20 |
| Jumper Wires | Dupont F-F wires | 10 | $2-3 |
| Enclosure | Plastic case | 1 | $5-10 |
| **Total** | | | **$30-45** |

### **Battery-Powered Setup**
| Component | Description | Quantity | Est. Cost |
|-----------|-------------|----------|-----------|
| Above components | Basic setup | 1 set | $30-45 |
| 18650 Battery | 3000mAh Li-Ion | 1 | $5-8 |
| Battery Holder | With protection | 1 | $3-5 |
| TP4056 Module | Charging circuit | 1 | $2-3 |
| **Total** | | | **$40-61** |

### **Professional Setup (PCB)**
| Component | Description | Quantity | Est. Cost |
|-----------|-------------|----------|-----------|
| Custom PCB | Manufactured board | 1 | $10-20 |
| ESP32 Module | Surface mount | 1 | $3-5 |
| E-ink Display | Connector version | 1 | $15-20 |
| Components | Resistors, caps, etc | 1 set | $5-10 |
| Enclosure | Professional case | 1 | $15-25 |
| **Total** | | | **$48-80** |

This hardware guide provides everything needed for successful ESP32 + e-ink deployment of your energy monitoring system.
"""
ESP32 WiFi Connection Manager
Production-ready WiFi handling with connection retry, power management, and status monitoring.

Features:
- Automatic connection with retry logic
- Signal strength monitoring  
- Power-efficient connection management
- Graceful disconnect for deep sleep
- Connection persistence across wake cycles
"""

import network
import utime as time
import ubinascii
from micropython import const

# WiFi connection states
WIFI_IDLE = const(0)
WIFI_CONNECTING = const(1) 
WIFI_WRONG_PASSWORD = const(2)
WIFI_NO_AP_FOUND = const(3)
WIFI_CONNECT_FAIL = const(4)
WIFI_GOT_IP = const(5)

class WiFiManager:
    """
    Manages WiFi connection lifecycle for ESP32 energy display.
    Optimized for power efficiency and reliability in production deployment.
    """
    
    def __init__(self, ssid, password):
        self.ssid = ssid
        self.password = password
        self.wlan = network.WLAN(network.STA_IF)
        self.connected = False
        self.ip_address = None
        self.signal_strength = None
        
        # Configure for station mode
        self.wlan.active(True)
        
        # Set power management (balance between power saving and stability)
        # PM_PERFORMANCE = fastest response, highest power
        # PM_POWERSAVE = slower response, lowest power  
        # PM_MIN_MODEM = balanced (recommended for periodic updates)
        try:
            self.wlan.config(pm=network.WLAN.PM_MIN_MODEM)
        except:
            pass  # Some ESP32 firmware versions don't support this
        
        print(f"WiFiManager initialized for SSID: {ssid}")
    
    def connect(self, timeout=20):
        """
        Connect to WiFi with retry logic and timeout.
        
        Args:
            timeout: Maximum time to wait for connection (seconds)
            
        Returns:
            bool: True if connected successfully
        """
        if self.is_connected():
            print(f"Already connected to {self.ssid}")
            return True
        
        print(f"Connecting to WiFi: {self.ssid}")
        
        # Start connection attempt
        self.wlan.connect(self.ssid, self.password)
        
        # Wait for connection with status monitoring
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            status = self.wlan.status()
            
            if status == WIFI_GOT_IP:
                self.connected = True
                self.ip_address = self.wlan.ifconfig()[0]
                self.signal_strength = self.wlan.status('rssi')
                
                print(f"WiFi connected!")
                print(f"  IP: {self.ip_address}")
                print(f"  Signal: {self.signal_strength} dBm")
                return True
            
            elif status == WIFI_WRONG_PASSWORD:
                print("ERROR: Wrong WiFi password")
                return False
                
            elif status == WIFI_NO_AP_FOUND:
                print("ERROR: WiFi network not found")
                return False
                
            elif status == WIFI_CONNECT_FAIL:
                print("ERROR: WiFi connection failed")
                return False
            
            # Brief delay during connection attempt
            time.sleep(0.5)
        
        print(f"WiFi connection timeout after {timeout} seconds")
        return False
    
    def disconnect(self):
        """Gracefully disconnect WiFi to save power."""
        if self.wlan.isconnected():
            print("Disconnecting WiFi")
            self.wlan.disconnect()
        
        # Disable WiFi radio for maximum power saving
        self.wlan.active(False)
        self.connected = False
        self.ip_address = None
    
    def is_connected(self):
        """Check if WiFi is currently connected."""
        connected = self.wlan.isconnected()
        self.connected = connected
        
        if connected and not self.ip_address:
            self.ip_address = self.wlan.ifconfig()[0]
            self.signal_strength = self.wlan.status('rssi')
        
        return connected
    
    def get_ip(self):
        """Get current IP address."""
        if self.is_connected():
            return self.ip_address
        return None
    
    def get_signal_strength(self):
        """Get WiFi signal strength in dBm."""
        if self.is_connected():
            self.signal_strength = self.wlan.status('rssi')
            return self.signal_strength
        return None
    
    def get_status_text(self):
        """Get human-readable connection status."""
        if not self.wlan.active():
            return "WiFi Off"
        
        if self.is_connected():
            signal = self.get_signal_strength()
            if signal and signal > -50:
                signal_desc = "Excellent"
            elif signal and signal > -60:
                signal_desc = "Good"  
            elif signal and signal > -70:
                signal_desc = "Fair"
            else:
                signal_desc = "Weak"
            
            return f"Connected ({signal_desc})"
        
        status = self.wlan.status()
        status_map = {
            WIFI_IDLE: "Idle",
            WIFI_CONNECTING: "Connecting...",
            WIFI_WRONG_PASSWORD: "Wrong Password",
            WIFI_NO_AP_FOUND: "Network Not Found",
            WIFI_CONNECT_FAIL: "Connection Failed"
        }
        
        return status_map.get(status, f"Unknown ({status})")
    
    def scan_networks(self):
        """
        Scan for available WiFi networks.
        Useful for diagnostics and setup.
        """
        if not self.wlan.active():
            self.wlan.active(True)
            time.sleep(1)
        
        print("Scanning for WiFi networks...")
        
        try:
            networks = self.wlan.scan()
            
            print(f"Found {len(networks)} networks:")
            for net in networks:
                ssid = net[0].decode('utf-8')
                bssid = ubinascii.hexlify(net[1]).decode('utf-8')
                channel = net[2] 
                rssi = net[3]
                authmode = net[4]
                hidden = net[5]
                
                security = ["Open", "WEP", "WPA-PSK", "WPA2-PSK", "WPA/WPA2-PSK"][authmode] if authmode < 5 else "Unknown"
                
                print(f"  {ssid:20} | {rssi:4} dBm | Ch {channel:2} | {security}")
            
            return networks
            
        except Exception as e:
            print(f"Network scan failed: {e}")
            return []
    
    def get_mac_address(self):
        """Get MAC address of WiFi interface."""
        mac = self.wlan.config('mac')
        return ubinascii.hexlify(mac).decode('utf-8')
    
    def reconnect_if_needed(self):
        """
        Check connection and reconnect if needed.
        Useful for long-running applications.
        """
        if not self.is_connected():
            print("WiFi connection lost, attempting reconnect...")
            return self.connect(timeout=15)
        return True
    
    def get_connection_info(self):
        """Get detailed connection information for diagnostics."""
        if not self.is_connected():
            return {"connected": False}
        
        config = self.wlan.ifconfig()
        
        return {
            "connected": True,
            "ssid": self.ssid,
            "ip_address": config[0],
            "subnet_mask": config[1], 
            "gateway": config[2],
            "dns": config[3],
            "signal_strength": self.get_signal_strength(),
            "mac_address": self.get_mac_address()
        }
    
    def test_internet_connectivity(self, host="8.8.8.8", timeout=5):
        """
        Test internet connectivity by pinging a reliable host.
        
        Args:
            host: Host to ping (default: Google DNS)
            timeout: Timeout in seconds
            
        Returns:
            bool: True if internet is reachable
        """
        if not self.is_connected():
            return False
        
        try:
            import socket
            
            addr = socket.getaddrinfo(host, 80)[0][-1]
            s = socket.socket()
            s.settimeout(timeout)
            s.connect(addr)
            s.close()
            
            print("Internet connectivity confirmed")
            return True
            
        except Exception as e:
            print(f"Internet connectivity test failed: {e}")
            return False


# Example usage and testing functions
def test_wifi_manager(ssid, password):
    """Test WiFi manager functionality."""
    wifi = WiFiManager(ssid, password)
    
    print("=== WiFi Manager Test ===")
    print(f"MAC Address: {wifi.get_mac_address()}")
    
    # Scan networks
    wifi.scan_networks()
    
    # Test connection
    if wifi.connect():
        print("Connection successful!")
        
        # Get detailed info
        info = wifi.get_connection_info()
        for key, value in info.items():
            print(f"{key}: {value}")
        
        # Test internet
        wifi.test_internet_connectivity()
        
        # Test disconnect
        wifi.disconnect()
        print("Disconnected successfully")
    else:
        print("Connection failed")


if __name__ == "__main__":
    # Test with your WiFi credentials
    # test_wifi_manager("YourWiFiSSID", "YourWiFiPassword")
    pass
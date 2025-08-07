"""
ESP32 Energy Data Manager
Migrated from desktop data_fetcher.py - reuses your existing logic

This module handles:
- Smart meter data fetching (mock → real AMP API)  
- Usage rate calculations (your existing time-based logic)
- Budget tracking (your existing budget management)
- Data persistence in ESP32 limited storage

REUSED COMPONENTS:
- EnergyReading dataclass structure
- Time-based rate calculation logic
- Realistic usage pattern generation
- Budget calculation algorithms

NEW COMPONENTS:
- ESP32-optimized HTTP client
- Flash storage for persistence
- Memory-efficient caching
"""

import ujson as json
import urequests as requests
import utime as time
import machine
import gc
from micropython import const

# Constants for memory optimization
MAX_CACHE_SIZE = const(10)
CACHE_FILE = 'energy_cache.json'
BUDGET_FILE = 'budget_data.json'

class EnergyReading:
    """
    Simplified EnergyReading for ESP32 - same structure as desktop version.
    Uses __slots__ for memory efficiency.
    """
    __slots__ = ('timestamp', 'electricity_kw', 'electricity_cost_per_hour', 
                 'electricity_rate_type', 'electricity_cumulative_kwh_today', 
                 'electricity_cumulative_cost_today')
    
    def __init__(self, timestamp, electricity_kw, electricity_cost_per_hour,
                 electricity_rate_type, electricity_cumulative_kwh_today=0.0, 
                 electricity_cumulative_cost_today=0.0):
        self.timestamp = timestamp
        self.electricity_kw = electricity_kw
        self.electricity_cost_per_hour = electricity_cost_per_hour
        self.electricity_rate_type = electricity_rate_type
        self.electricity_cumulative_kwh_today = electricity_cumulative_kwh_today
        self.electricity_cumulative_cost_today = electricity_cumulative_cost_today
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization."""
        return {
            'timestamp': self.timestamp,
            'electricity_kw': self.electricity_kw,
            'electricity_cost_per_hour': self.electricity_cost_per_hour,
            'electricity_rate_type': self.electricity_rate_type,
            'electricity_cumulative_kwh_today': self.electricity_cumulative_kwh_today,
            'electricity_cumulative_cost_today': self.electricity_cumulative_cost_today
        }
    
    @classmethod
    def from_dict(cls, data):
        """Create from dictionary."""
        return cls(**data)


class MockDataSource:
    """
    REUSED: Your existing mock data generation logic, optimized for ESP32.
    Generates the same realistic usage patterns as desktop version.
    """
    
    def __init__(self):
        self.baseline_power = 0.8
        self.peak_rate = 0.36      # Same rates as desktop version
        self.off_peak_rate = 0.22
        self.daily_cost = 0.0
        self.daily_kwh = 0.0
        self.last_reset_date = None
        
        # Load persisted daily totals
        self._load_daily_totals()
    
    def fetch_current_reading(self):
        """REUSED: Same realistic usage generation as desktop version."""
        try:
            current_time = time.time()
            
            # Reset daily totals at midnight (reused logic)
            self._check_daily_reset()
            
            # Generate realistic usage (REUSED from desktop)
            power_kw = self._generate_realistic_usage()
            
            # Rate calculation (REUSED logic)
            is_peak = self._is_peak_time()
            rate_type = "peak" if is_peak else "off_peak"  
            rate = self.peak_rate if is_peak else self.off_peak_rate
            cost_per_hour = power_kw * rate
            
            # Update daily totals (REUSED logic)
            time_increment = 5.0 / 60.0  # 5 minutes in hours
            self.daily_kwh += power_kw * time_increment
            self.daily_cost += cost_per_hour * time_increment
            
            # Save updated totals
            self._save_daily_totals()
            
            reading = EnergyReading(
                timestamp=current_time,
                electricity_kw=power_kw,
                electricity_cost_per_hour=cost_per_hour,
                electricity_rate_type=rate_type,
                electricity_cumulative_kwh_today=self.daily_kwh,
                electricity_cumulative_cost_today=self.daily_cost
            )
            
            return reading
            
        except Exception as e:
            print(f"Mock data error: {e}")
            return None
    
    def _generate_realistic_usage(self):
        """REUSED: Same time-based usage patterns as desktop."""
        import urandom
        
        # Get current hour (simplified for ESP32)
        current_time = time.localtime()
        hour = current_time[3]
        
        # Same usage patterns as desktop version
        if 6 <= hour <= 8:  # Morning peak
            usage_factor = 1.8 + urandom.uniform(0, 0.7)
        elif 17 <= hour <= 21:  # Evening peak  
            usage_factor = 2.2 + urandom.uniform(0, 1.0)
        elif 22 <= hour <= 23:  # Late evening
            usage_factor = 1.5 + urandom.uniform(0, 0.5)
        else:  # Overnight/low usage
            usage_factor = 0.9 + urandom.uniform(0, 0.5)
        
        # Add noise
        noise = 0.85 + urandom.uniform(0, 0.3)
        power_draw = self.baseline_power * usage_factor * noise
        
        return max(0.2, round(power_draw, 2))
    
    def _is_peak_time(self):
        """REUSED: Same peak time logic as desktop (4pm-9pm)."""
        current_time = time.localtime()
        hour = current_time[3]
        return 16 <= hour < 21
    
    def _check_daily_reset(self):
        """Check if we need to reset daily totals at midnight."""
        current_date = time.localtime()[:3]  # (year, month, day)
        
        if self.last_reset_date != current_date:
            self.daily_cost = 0.0
            self.daily_kwh = 0.0
            self.last_reset_date = current_date
            print("Daily totals reset")
    
    def _load_daily_totals(self):
        """Load daily totals from flash storage."""
        try:
            with open('daily_totals.json', 'r') as f:
                data = json.load(f)
                self.daily_cost = data.get('cost', 0.0)
                self.daily_kwh = data.get('kwh', 0.0)
                self.last_reset_date = tuple(data.get('date', []))
        except:
            # File doesn't exist or is corrupt
            self.daily_cost = 0.0
            self.daily_kwh = 0.0
            self.last_reset_date = None
    
    def _save_daily_totals(self):
        """Save daily totals to flash storage."""
        try:
            data = {
                'cost': self.daily_cost,
                'kwh': self.daily_kwh,
                'date': list(time.localtime()[:3])
            }
            with open('daily_totals.json', 'w') as f:
                json.dump(data, f)
        except Exception as e:
            print(f"Failed to save daily totals: {e}")


class AMPDataSource:
    """
    ESP32-optimized AMP API client.
    Ready for real API integration - just add your AMP credentials.
    """
    
    def __init__(self, api_key, customer_id, base_url="https://api.amp.com.au/v1"):
        self.api_key = api_key
        self.customer_id = customer_id  
        self.base_url = base_url
        self.timeout = 10
        
        # Fallback to mock when API unavailable
        self.mock_source = MockDataSource()
        
        print("AMP Data Source initialized (API integration ready)")
    
    def fetch_current_reading(self):
        """
        Fetch from AMP API with fallback to mock data.
        TODO: Replace URL and parsing with actual AMP API format.
        """
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            # TODO: Replace with actual AMP endpoint
            url = f"{self.base_url}/usage/current/{self.customer_id}"
            
            response = requests.get(url, headers=headers, timeout=self.timeout)
            
            if response.status_code == 200:
                data = response.json()
                
                # TODO: Parse actual AMP response format
                reading = EnergyReading(
                    timestamp=time.time(),
                    electricity_kw=data.get('power_kw', 0),
                    electricity_cost_per_hour=data.get('cost_per_hour', 0),
                    electricity_rate_type=data.get('rate_type', 'off_peak'),
                    electricity_cumulative_kwh_today=data.get('daily_kwh', 0),
                    electricity_cumulative_cost_today=data.get('daily_cost', 0)
                )
                
                response.close()  # Important for ESP32 memory management
                return reading
            
            else:
                print(f"AMP API error: {response.status_code}")
                response.close()
                return self.mock_source.fetch_current_reading()
                
        except Exception as e:
            print(f"AMP API failed: {e}")
            # Fallback to mock data
            return self.mock_source.fetch_current_reading()


class SimpleBudgetManager:
    """
    ESP32-optimized version of your desktop budget manager.
    REUSED: Same budget calculation logic, simplified storage.
    """
    
    def __init__(self, config):
        self.daily_budget = config.DAILY_BUDGET
        self.weekly_budget = config.WEEKLY_BUDGET
        self.monthly_budget = config.MONTHLY_BUDGET
        
        # Load budget status from flash
        self.budget_data = self._load_budget_data()
    
    def get_budget_status(self, reading):
        """
        REUSED: Same budget calculation logic as desktop version.
        Returns simplified status for e-ink display.
        """
        if not reading:
            return None
        
        # Calculate daily progress
        daily_spent = reading.electricity_cumulative_cost_today
        daily_percentage = (daily_spent / self.daily_budget * 100) if self.daily_budget > 0 else 0
        
        # Determine status (same logic as desktop)
        if daily_percentage >= 100:
            status = "over_budget"
        elif daily_percentage >= 80:
            status = "warning"
        else:
            status = "on_track"
        
        return {
            'daily_spent': daily_spent,
            'daily_budget': self.daily_budget,
            'daily_percentage': min(daily_percentage, 100),
            'status': status
        }
    
    def _load_budget_data(self):
        """Load budget configuration from flash."""
        try:
            with open(BUDGET_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    
    def _save_budget_data(self):
        """Save budget data to flash."""
        try:
            with open(BUDGET_FILE, 'w') as f:
                json.dump(self.budget_data, f)
        except Exception as e:
            print(f"Failed to save budget data: {e}")


class EnergyDataManager:
    """
    Main data coordinator for ESP32.
    REUSES: All your existing data processing logic.
    NEW: ESP32-optimized caching and error handling.
    """
    
    def __init__(self, config):
        self.config = config
        
        # Initialize data source based on config
        if config.DATA_SOURCE == 'amp' and config.AMP_API_KEY:
            self.data_source = AMPDataSource(config.AMP_API_KEY, config.AMP_CUSTOMER_ID)
        else:
            print("Using mock data source")
            self.data_source = MockDataSource()
        
        # Budget manager (reuses your logic)
        self.budget_manager = SimpleBudgetManager(config)
        
        # Memory-efficient cache
        self.cache = []
        self.last_reading = None
        
        print("EnergyDataManager initialized")
    
    def get_current_usage(self):
        """Get current energy reading with caching."""
        try:
            reading = self.data_source.fetch_current_reading()
            
            if reading:
                # Cache management
                self.cache.append(reading.to_dict())
                if len(self.cache) > MAX_CACHE_SIZE:
                    self.cache.pop(0)
                
                self.last_reading = reading
                self._save_cache()
                
                return reading
            else:
                return self.last_reading
                
        except Exception as e:
            print(f"Data fetch error: {e}")
            return self.last_reading
    
    def get_cached_reading(self):
        """Return last cached reading for offline operation."""
        if self.last_reading is None:
            self._load_cache()
        return self.last_reading
    
    def get_budget_status(self):
        """Get budget status using your existing logic."""
        reading = self.last_reading or self.get_cached_reading()
        return self.budget_manager.get_budget_status(reading)
    
    def get_cached_budget(self):
        """Fallback budget status for offline mode."""
        return {
            'daily_spent': 0.0,
            'daily_budget': self.config.DAILY_BUDGET,
            'daily_percentage': 0,
            'status': 'unknown'
        }
    
    def _save_cache(self):
        """Save cache to flash storage."""
        try:
            cache_data = {
                'last_reading': self.last_reading.to_dict() if self.last_reading else None,
                'cache': self.cache[-3:]  # Keep only 3 most recent
            }
            with open(CACHE_FILE, 'w') as f:
                json.dump(cache_data, f)
        except Exception as e:
            print(f"Cache save error: {e}")
    
    def _load_cache(self):
        """Load cache from flash storage."""
        try:
            with open(CACHE_FILE, 'r') as f:
                cache_data = json.load(f)
                
                if cache_data.get('last_reading'):
                    self.last_reading = EnergyReading.from_dict(cache_data['last_reading'])
                
                self.cache = cache_data.get('cache', [])
                
        except Exception as e:
            print(f"Cache load error: {e}")
            # Initialize with mock data
            if hasattr(self.data_source, 'fetch_current_reading'):
                self.last_reading = self.data_source.fetch_current_reading()
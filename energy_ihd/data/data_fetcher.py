"""
Data fetching module for smart meter and energy usage data.
Supports both mock data (development) and real API integration (production).
"""

import json
import time
import random
import logging
from typing import Dict, List, Optional, Union
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from abc import ABC, abstractmethod

from ..utils.logger import setup_logger


@dataclass
class EnergyReading:
    """Structured energy reading data."""
    timestamp: datetime
    electricity_kw: float
    electricity_cost_per_hour: float
    electricity_rate_type: str  # "peak" or "off_peak"
    electricity_cumulative_kwh_today: float
    electricity_cumulative_cost_today: float
    gas_flow_rate: float = 0.0
    gas_cost_per_hour: float = 0.0
    gas_cumulative_units_today: float = 0.0
    gas_cumulative_cost_today: float = 0.0
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization."""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'EnergyReading':
        """Create from dictionary."""
        data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        return cls(**data)


class DataSource(ABC):
    """Abstract base class for data sources."""
    
    @abstractmethod
    def fetch_current_reading(self) -> Optional[EnergyReading]:
        """Fetch current energy reading."""
        pass
    
    @abstractmethod
    def fetch_historical_data(self, start_date: datetime, end_date: datetime) -> List[EnergyReading]:
        """Fetch historical energy readings."""
        pass


class MockDataSource(DataSource):
    """
    Mock data source for development and testing.
    Generates realistic energy usage patterns.
    """
    
    def __init__(self):
        self.logger = setup_logger(f"{__name__}.MockDataSource")
        self.baseline_power = 0.8  # Base load in kW
        self.peak_rate = 0.36      # $/kWh during peak
        self.off_peak_rate = 0.22  # $/kWh during off-peak
        self.daily_cost = 0.0
        self.daily_kwh = 0.0
        self.last_reset_date = datetime.now().date()
    
    def fetch_current_reading(self) -> Optional[EnergyReading]:
        """Generate mock current energy reading."""
        try:
            current_time = datetime.now()
            
            # Reset daily totals at midnight
            if current_time.date() != self.last_reset_date:
                self.daily_cost = 0.0
                self.daily_kwh = 0.0
                self.last_reset_date = current_time.date()
            
            # Generate realistic usage based on time of day
            power_kw = self._generate_realistic_usage(current_time)
            
            # Determine rate type and cost
            is_peak = self._is_peak_time(current_time)
            rate_type = "peak" if is_peak else "off_peak"
            rate = self.peak_rate if is_peak else self.off_peak_rate
            cost_per_hour = power_kw * rate
            
            # Update daily totals (simulate incremental usage)
            time_increment = 0.5 / 3600  # 30 seconds in hours
            self.daily_kwh += power_kw * time_increment
            self.daily_cost += cost_per_hour * time_increment
            
            reading = EnergyReading(
                timestamp=current_time,
                electricity_kw=power_kw,
                electricity_cost_per_hour=cost_per_hour,
                electricity_rate_type=rate_type,
                electricity_cumulative_kwh_today=self.daily_kwh,
                electricity_cumulative_cost_today=self.daily_cost
            )
            
            self.logger.debug(f"Generated mock reading: {power_kw:.2f}kW, ${cost_per_hour:.2f}/hr")
            return reading
            
        except Exception as e:
            self.logger.error(f"Error generating mock data: {e}")
            return None
    
    def fetch_historical_data(self, start_date: datetime, end_date: datetime) -> List[EnergyReading]:
        """Generate mock historical data."""
        readings = []
        current = start_date
        
        while current <= end_date:
            power_kw = self._generate_realistic_usage(current)
            is_peak = self._is_peak_time(current)
            rate = self.peak_rate if is_peak else self.off_peak_rate
            
            reading = EnergyReading(
                timestamp=current,
                electricity_kw=power_kw,
                electricity_cost_per_hour=power_kw * rate,
                electricity_rate_type="peak" if is_peak else "off_peak",
                electricity_cumulative_kwh_today=0,  # Would need day calculation
                electricity_cumulative_cost_today=0
            )
            readings.append(reading)
            
            # Increment by 30 minutes
            current += timedelta(minutes=30)
        
        return readings
    
    def _generate_realistic_usage(self, timestamp: datetime) -> float:
        """Generate realistic power usage based on time patterns."""
        hour = timestamp.hour
        
        # Daily usage patterns
        if 6 <= hour <= 8:  # Morning peak
            usage_factor = random.uniform(1.8, 2.5)
        elif 17 <= hour <= 21:  # Evening peak
            usage_factor = random.uniform(2.2, 3.2)
        elif 22 <= hour <= 23:  # Late evening
            usage_factor = random.uniform(1.5, 2.0)
        else:  # Overnight/low usage
            usage_factor = random.uniform(0.9, 1.4)
        
        # Add random variation
        noise = random.uniform(0.85, 1.15)
        power_draw = self.baseline_power * usage_factor * noise
        
        return max(0.2, round(power_draw, 2))
    
    def _is_peak_time(self, timestamp: datetime) -> bool:
        """Check if timestamp is in peak rate period (4pm-9pm)."""
        return 16 <= timestamp.hour < 21


class AMPDataSource(DataSource):
    """
    AMP Energy smart meter data source.
    
    NOTE: This is a placeholder for actual AMP API integration.
    Replace with real API calls when credentials are available.
    """
    
    def __init__(self, api_key: str, customer_id: str):
        self.logger = setup_logger(f"{__name__}.AMPDataSource")
        self.api_key = api_key
        self.customer_id = customer_id
        self.base_url = "https://api.amp.com.au"  # Placeholder URL
        
        # TODO: Initialize HTTP client, authentication, etc.
        self.logger.warning("AMP Data Source not implemented - using mock data")
    
    def fetch_current_reading(self) -> Optional[EnergyReading]:
        """
        Fetch current reading from AMP API.
        
        TODO: Implement actual AMP API integration:
        1. Make authenticated HTTP request to AMP endpoint
        2. Parse response JSON
        3. Convert to EnergyReading format
        4. Handle API errors gracefully
        """
        self.logger.warning("AMP API not implemented, falling back to mock data")
        # Fallback to mock data for now
        mock_source = MockDataSource()
        return mock_source.fetch_current_reading()
    
    def fetch_historical_data(self, start_date: datetime, end_date: datetime) -> List[EnergyReading]:
        """
        Fetch historical data from AMP API.
        
        TODO: Implement actual AMP API integration
        """
        self.logger.warning("AMP API historical data not implemented")
        return []


class DataFetcher:
    """
    Main data fetching coordinator.
    Manages data sources and provides caching/fallback capabilities.
    """
    
    def __init__(self, config_manager):
        self.logger = setup_logger(f"{__name__}.DataFetcher")
        self.config_manager = config_manager
        
        # Initialize data source based on configuration
        data_source_type = config_manager.get_setting("data_source", "mock")
        
        if data_source_type == "mock":
            self.data_source = MockDataSource()
        elif data_source_type == "amp":
            api_key = config_manager.get_setting("amp_api_key", "")
            customer_id = config_manager.get_setting("amp_customer_id", "")
            self.data_source = AMPDataSource(api_key, customer_id)
        else:
            self.logger.error(f"Unknown data source: {data_source_type}")
            self.data_source = MockDataSource()
        
        # Local cache for recent readings
        self.cache = []
        self.cache_max_size = 100
        self.last_reading = None
        
        self.logger.info(f"DataFetcher initialized with {data_source_type} source")
    
    def get_current_usage(self) -> Optional[EnergyReading]:
        """Get current energy usage reading."""
        try:
            reading = self.data_source.fetch_current_reading()
            
            if reading:
                # Add to cache
                self.cache.append(reading)
                if len(self.cache) > self.cache_max_size:
                    self.cache.pop(0)
                
                self.last_reading = reading
                self.logger.debug("Current usage data fetched successfully")
                return reading
            else:
                self.logger.warning("Failed to fetch current usage")
                return self.last_reading  # Return cached reading
                
        except Exception as e:
            self.logger.error(f"Error fetching current usage: {e}")
            return self.last_reading
    
    def get_cached_usage(self) -> Optional[EnergyReading]:
        """Get most recent cached usage reading."""
        return self.last_reading
    
    def get_historical_data(self, period: str = "today") -> List[EnergyReading]:
        """
        Get historical usage data for specified period.
        
        Args:
            period: "today", "week", "month", or "year"
        """
        try:
            now = datetime.now()
            
            if period == "today":
                start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
                end_date = now
            elif period == "week":
                start_date = now - timedelta(days=7)
                end_date = now
            elif period == "month":
                start_date = now - timedelta(days=30)
                end_date = now
            elif period == "year":
                start_date = now - timedelta(days=365)
                end_date = now
            else:
                self.logger.error(f"Unknown period: {period}")
                return []
            
            return self.data_source.fetch_historical_data(start_date, end_date)
            
        except Exception as e:
            self.logger.error(f"Error fetching historical data: {e}")
            return []
    
    def get_usage_summary(self, period: str = "today") -> Dict:
        """Get usage summary statistics for period."""
        try:
            historical_data = self.get_historical_data(period)
            
            if not historical_data:
                return {"error": "No data available"}
            
            total_kwh = sum(r.electricity_kw * 0.5 for r in historical_data)  # Approximate
            total_cost = sum(r.electricity_cost_per_hour * 0.5 for r in historical_data)
            avg_power = sum(r.electricity_kw for r in historical_data) / len(historical_data)
            peak_power = max(r.electricity_kw for r in historical_data)
            
            return {
                "period": period,
                "total_kwh": round(total_kwh, 2),
                "total_cost": round(total_cost, 2),
                "average_power_kw": round(avg_power, 2),
                "peak_power_kw": round(peak_power, 2),
                "readings_count": len(historical_data)
            }
            
        except Exception as e:
            self.logger.error(f"Error calculating usage summary: {e}")
            return {"error": str(e)}
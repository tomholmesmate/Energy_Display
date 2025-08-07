"""
Configuration management system for Energy IHD.
Handles persistent settings, user preferences, and system configuration.
"""

import json
import logging
from typing import Dict, Any, Optional
from pathlib import Path
from dataclasses import dataclass, asdict
from datetime import datetime

from ..utils.logger import setup_logger


@dataclass
class DisplaySettings:
    """Display-related configuration settings."""
    brightness: int = 100  # 0-100
    night_mode: bool = False
    screen_timeout: int = 300  # seconds
    display_type: str = "console"  # "console" or "eink"
    units_power: str = "kW"  # "kW" or "W"
    units_currency: str = "$"  # Currency symbol


@dataclass
class NetworkSettings:
    """Network configuration settings."""
    wifi_ssid: str = ""
    wifi_password: str = ""  # Encrypted in storage
    api_endpoint: str = ""
    api_key: str = ""  # Encrypted in storage
    update_interval: int = 30  # seconds
    timeout: int = 10  # seconds


@dataclass
class UsageSettings:
    """Usage monitoring configuration."""
    usage_threshold_low: float = 1.0  # kW
    usage_threshold_medium: float = 2.5  # kW
    data_source: str = "mock"  # "mock", "amp", "ovo", etc.
    fuel_types: list = None  # ["electricity", "gas"]
    
    def __post_init__(self):
        if self.fuel_types is None:
            self.fuel_types = ["electricity"]


@dataclass
class BudgetSettings:
    """Budget management configuration."""
    budget_warning_threshold: int = 80  # percentage
    budget_critical_threshold: int = 100  # percentage
    default_currency: str = "AUD"
    budget_alerts_enabled: bool = True
    daily_budget_default: float = 8.0
    weekly_budget_default: float = 50.0
    monthly_budget_default: float = 200.0


@dataclass
class SystemSettings:
    """System-level configuration."""
    language: str = "en"
    sound_enabled: bool = True
    sound_volume: int = 50  # 0-100
    data_directory: str = "data"
    log_level: str = "INFO"
    auto_update: bool = True


class ConfigManager:
    """
    Centralized configuration management for the Energy IHD system.
    Handles loading, saving, and validation of all configuration settings.
    """
    
    def __init__(self, config_path: Optional[str] = None):
        self.logger = setup_logger(f"{__name__}.ConfigManager")
        
        # Configuration file path
        if config_path:
            self.config_file = Path(config_path)
        else:
            self.config_file = Path("config") / "energy_ihd_config.json"
        
        # Ensure config directory exists
        self.config_file.parent.mkdir(exist_ok=True)
        
        # Initialize settings with defaults
        self.display = DisplaySettings()
        self.network = NetworkSettings()
        self.usage = UsageSettings()
        self.budget = BudgetSettings()
        self.system = SystemSettings()
        
        # Load existing configuration
        self._load_config()
        
        # Track if config has been modified
        self._modified = False
        
        self.logger.info(f"ConfigManager initialized with config: {self.config_file}")
    
    def _load_config(self):
        """Load configuration from file."""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    data = json.load(f)
                
                # Load each settings section
                if 'display' in data:
                    self._update_dataclass(self.display, data['display'])
                if 'network' in data:
                    self._update_dataclass(self.network, data['network'])
                if 'usage' in data:
                    self._update_dataclass(self.usage, data['usage'])
                if 'budget' in data:
                    self._update_dataclass(self.budget, data['budget'])
                if 'system' in data:
                    self._update_dataclass(self.system, data['system'])
                
                self.logger.info("Configuration loaded successfully")
            else:
                self.logger.info("No existing config file, using defaults")
                self._save_config()  # Save defaults
                
        except Exception as e:
            self.logger.error(f"Error loading configuration: {e}")
            self.logger.info("Using default configuration")
    
    def _update_dataclass(self, instance, data: Dict):
        """Update dataclass instance with dictionary data."""
        for key, value in data.items():
            if hasattr(instance, key):
                setattr(instance, key, value)
    
    def _save_config(self):
        """Save current configuration to file."""
        try:
            config_data = {
                'display': asdict(self.display),
                'network': self._sanitize_network_data(asdict(self.network)),
                'usage': asdict(self.usage),
                'budget': asdict(self.budget),
                'system': asdict(self.system),
                'metadata': {
                    'version': '1.0.0',
                    'last_updated': datetime.now().isoformat(),
                    'created_by': 'Energy IHD System'
                }
            }
            
            with open(self.config_file, 'w') as f:
                json.dump(config_data, f, indent=2)
            
            self._modified = False
            self.logger.debug("Configuration saved successfully")
            
        except Exception as e:
            self.logger.error(f"Error saving configuration: {e}")
    
    def _sanitize_network_data(self, network_data: Dict) -> Dict:
        """
        Sanitize network data before saving (encrypt sensitive fields).
        
        NOTE: In production, this should use proper encryption for passwords and API keys.
        For now, we'll use basic obfuscation (not secure, just for demonstration).
        """
        sanitized = network_data.copy()
        
        # In production, use proper encryption here
        if sanitized.get('wifi_password'):
            sanitized['wifi_password'] = self._simple_obfuscate(sanitized['wifi_password'])
        if sanitized.get('api_key'):
            sanitized['api_key'] = self._simple_obfuscate(sanitized['api_key'])
        
        return sanitized
    
    def _simple_obfuscate(self, value: str) -> str:
        """Simple obfuscation (NOT secure - use proper encryption in production)."""
        if not value:
            return value
        # This is just for demonstration - use proper encryption in production
        return "ENCRYPTED:" + "".join(chr(ord(c) + 1) for c in value)
    
    def _simple_deobfuscate(self, value: str) -> str:
        """Simple deobfuscation (NOT secure - use proper decryption in production)."""
        if not value or not value.startswith("ENCRYPTED:"):
            return value
        encrypted_part = value[10:]  # Remove "ENCRYPTED:" prefix
        return "".join(chr(ord(c) - 1) for c in encrypted_part)
    
    def get_setting(self, setting_path: str, default: Any = None) -> Any:
        """
        Get configuration setting using dot notation.
        
        Args:
            setting_path: Path to setting (e.g., "display.brightness", "network.wifi_ssid")
            default: Default value if setting not found
        
        Returns:
            Setting value or default
        """
        try:
            parts = setting_path.split('.')
            if len(parts) != 2:
                self.logger.error(f"Invalid setting path format: {setting_path}")
                return default
            
            section, key = parts
            section_obj = getattr(self, section, None)
            
            if section_obj is None:
                self.logger.warning(f"Unknown settings section: {section}")
                return default
            
            value = getattr(section_obj, key, default)
            
            # Handle encrypted fields
            if section == 'network' and key in ['wifi_password', 'api_key']:
                value = self._simple_deobfuscate(value)
            
            return value
            
        except Exception as e:
            self.logger.error(f"Error getting setting {setting_path}: {e}")
            return default
    
    def set_setting(self, setting_path: str, value: Any) -> bool:
        """
        Set configuration setting using dot notation.
        
        Args:
            setting_path: Path to setting (e.g., "display.brightness")
            value: New value to set
        
        Returns:
            bool: True if setting was updated successfully
        """
        try:
            parts = setting_path.split('.')
            if len(parts) != 2:
                self.logger.error(f"Invalid setting path format: {setting_path}")
                return False
            
            section, key = parts
            section_obj = getattr(self, section, None)
            
            if section_obj is None:
                self.logger.warning(f"Unknown settings section: {section}")
                return False
            
            if not hasattr(section_obj, key):
                self.logger.warning(f"Unknown setting key: {key} in section {section}")
                return False
            
            # Validate value based on setting type
            if not self._validate_setting(section, key, value):
                return False
            
            setattr(section_obj, key, value)
            self._modified = True
            
            self.logger.debug(f"Setting updated: {setting_path} = {value}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error setting {setting_path}: {e}")
            return False
    
    def _validate_setting(self, section: str, key: str, value: Any) -> bool:
        """Validate setting value before applying."""
        try:
            if section == "display":
                if key == "brightness" and not (0 <= value <= 100):
                    self.logger.error("Brightness must be between 0 and 100")
                    return False
                elif key == "screen_timeout" and value < 0:
                    self.logger.error("Screen timeout must be non-negative")
                    return False
                elif key == "display_type" and value not in ["console", "eink"]:
                    self.logger.error("Display type must be 'console' or 'eink'")
                    return False
            
            elif section == "network":
                if key == "update_interval" and value <= 0:
                    self.logger.error("Update interval must be positive")
                    return False
                elif key == "timeout" and value <= 0:
                    self.logger.error("Network timeout must be positive")
                    return False
            
            elif section == "usage":
                if key in ["usage_threshold_low", "usage_threshold_medium"] and value <= 0:
                    self.logger.error("Usage thresholds must be positive")
                    return False
            
            elif section == "budget":
                if key in ["budget_warning_threshold", "budget_critical_threshold"]:
                    if not (0 <= value <= 100):
                        self.logger.error("Budget thresholds must be between 0 and 100")
                        return False
            
            elif section == "system":
                if key == "sound_volume" and not (0 <= value <= 100):
                    self.logger.error("Sound volume must be between 0 and 100")
                    return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error validating setting: {e}")
            return False
    
    def save_config(self):
        """Force save current configuration to file."""
        self._save_config()
    
    def reset_to_defaults(self, section: Optional[str] = None):
        """
        Reset configuration to defaults.
        
        Args:
            section: Specific section to reset, or None for all sections
        """
        if section is None:
            # Reset all sections
            self.display = DisplaySettings()
            self.network = NetworkSettings()
            self.usage = UsageSettings()
            self.budget = BudgetSettings()
            self.system = SystemSettings()
            self.logger.info("All settings reset to defaults")
        else:
            # Reset specific section
            if section == "display":
                self.display = DisplaySettings()
            elif section == "network":
                self.network = NetworkSettings()
            elif section == "usage":
                self.usage = UsageSettings()
            elif section == "budget":
                self.budget = BudgetSettings()
            elif section == "system":
                self.system = SystemSettings()
            else:
                self.logger.error(f"Unknown settings section: {section}")
                return
            
            self.logger.info(f"Section '{section}' reset to defaults")
        
        self._modified = True
        self._save_config()
    
    def export_config(self, export_path: str) -> bool:
        """
        Export current configuration to specified file.
        
        Args:
            export_path: Path to export file
            
        Returns:
            bool: True if export successful
        """
        try:
            export_file = Path(export_path)
            export_file.parent.mkdir(exist_ok=True)
            
            config_data = {
                'display': asdict(self.display),
                'network': self._sanitize_network_data(asdict(self.network)),
                'usage': asdict(self.usage),
                'budget': asdict(self.budget),
                'system': asdict(self.system),
                'metadata': {
                    'version': '1.0.0',
                    'exported': datetime.now().isoformat(),
                    'source': str(self.config_file)
                }
            }
            
            with open(export_file, 'w') as f:
                json.dump(config_data, f, indent=2)
            
            self.logger.info(f"Configuration exported to: {export_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error exporting configuration: {e}")
            return False
    
    def import_config(self, import_path: str) -> bool:
        """
        Import configuration from specified file.
        
        Args:
            import_path: Path to import file
            
        Returns:
            bool: True if import successful
        """
        try:
            import_file = Path(import_path)
            if not import_file.exists():
                self.logger.error(f"Import file not found: {import_path}")
                return False
            
            with open(import_file, 'r') as f:
                data = json.load(f)
            
            # Backup current config
            backup_path = self.config_file.with_suffix('.backup.json')
            self.export_config(str(backup_path))
            
            # Import new configuration
            if 'display' in data:
                self._update_dataclass(self.display, data['display'])
            if 'network' in data:
                self._update_dataclass(self.network, data['network'])
            if 'usage' in data:
                self._update_dataclass(self.usage, data['usage'])
            if 'budget' in data:
                self._update_dataclass(self.budget, data['budget'])
            if 'system' in data:
                self._update_dataclass(self.system, data['system'])
            
            self._modified = True
            self._save_config()
            
            self.logger.info(f"Configuration imported from: {import_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error importing configuration: {e}")
            return False
    
    def get_all_settings(self) -> Dict[str, Dict]:
        """Get all current settings as a nested dictionary."""
        return {
            'display': asdict(self.display),
            'network': asdict(self.network),  # Note: passwords will be obfuscated
            'usage': asdict(self.usage),
            'budget': asdict(self.budget),
            'system': asdict(self.system)
        }
    
    def is_modified(self) -> bool:
        """Check if configuration has been modified since last save."""
        return self._modified
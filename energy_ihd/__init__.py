"""
UK-Style In-Home Energy Display (IHD) Package
Modeled after Chameleon IHD3/IHD6 as described by OVO Energy.

This package provides a modular energy monitoring system suitable for
deployment on ESP32 with e-ink displays or desktop simulation.
"""

__version__ = "1.0.0"
__author__ = "Energy Display Project"
__description__ = "UK-Style In-Home Energy Display System"

# Package-level imports for convenience
from .core.application import EnergyIHDApp
from .data.data_fetcher import DataFetcher
from .ui.display import DisplayController
from .navigation.menu_controller import MenuController
from .settings.config_manager import ConfigManager
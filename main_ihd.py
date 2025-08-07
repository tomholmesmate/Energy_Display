#!/usr/bin/env python3
"""
Main entry point for the UK-Style Energy IHD system.
Demonstrates the full system integration with all components.
"""

import sys
import signal
import time
from pathlib import Path

# Add the package to the path
sys.path.insert(0, str(Path(__file__).parent))

from energy_ihd import EnergyIHDApp
from energy_ihd.utils.logger import setup_logger


def main():
    """Main entry point for the Energy IHD application."""
    
    # Setup logging
    logger = setup_logger(__name__, level="INFO")
    logger.info("=== UK-Style Energy IHD System Starting ===")
    
    try:
        # Initialize and start the application
        app = EnergyIHDApp()
        
        # Setup graceful shutdown
        def signal_handler(signum, frame):
            logger.info("Shutdown signal received")
            app.shutdown()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        # Start the application
        logger.info("Starting Energy IHD application...")
        app.start()
        
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
    except Exception as e:
        logger.error(f"Application error: {e}")
        sys.exit(1)
    finally:
        logger.info("=== Energy IHD System Shutdown Complete ===")


if __name__ == "__main__":
    main()
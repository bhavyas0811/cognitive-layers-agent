"""
Logging configuration for the Cognitive Layers Agent
Provides structured logging with different levels for better debugging and monitoring
"""

import logging
import sys
from datetime import datetime
from typing import Optional

class ColoredFormatter(logging.Formatter):
    """Custom formatter with color coding for different log levels"""
    
    # Color codes
    COLORS = {
        'DEBUG': '\033[36m',    # Cyan
        'INFO': '\033[92m',     # Green  
        'WARNING': '\033[93m',  # Yellow
        'ERROR': '\033[91m',    # Red
        'CRITICAL': '\033[95m', # Magenta
        'RESET': '\033[0m'      # Reset
    }
    
    def format(self, record):
        # Add color to the level name
        level_color = self.COLORS.get(record.levelname, self.COLORS['RESET'])
        record.levelname = f"{level_color}{record.levelname}{self.COLORS['RESET']}"
        
        # Format the message
        return super().format(record)

def setup_logging():
    """Legacy function for backward compatibility"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler("cognitive_agent.log"),
            logging.StreamHandler(sys.stdout)
        ]
    )
    # Suppress overly verbose logs from libraries
    logging.getLogger("google.auth.transport.requests").setLevel(logging.WARNING)
    logging.getLogger("urllib3.connectionpool").setLevel(logging.WARNING)

def setup_logger(name: str, level: str = "INFO") -> logging.Logger:
    """
    Set up a logger with consistent formatting and color coding
    
    Args:
        name: Logger name (typically the module name)
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    
    # Avoid adding multiple handlers if logger already exists
    if logger.handlers:
        return logger
    
    # Set logging level
    log_level = getattr(logging, level.upper(), logging.INFO)
    logger.setLevel(log_level)
    
    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    
    # Create formatter
    formatter = ColoredFormatter(
        fmt='[%(levelname)s] %(name)s: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(formatter)
    
    # Add handler to logger
    logger.addHandler(console_handler)
    
    # Prevent propagation to avoid duplicate logs
    logger.propagate = False
    
    return logger

def get_cognitive_logger(layer_name: str) -> logging.Logger:
    """
    Get a logger specifically for cognitive layers
    
    Args:
        layer_name: Name of the cognitive layer (PERCEPTION, MEMORY, DECISION, ACTION)
    
    Returns:
        Configured logger for the cognitive layer
    """
    return setup_logger(f"COGNITIVE.{layer_name}", level="INFO")

# Pre-configured loggers for each cognitive layer
PERCEPTION_LOGGER = get_cognitive_logger("PERCEPTION")
MEMORY_LOGGER = get_cognitive_logger("MEMORY") 
DECISION_LOGGER = get_cognitive_logger("DECISION")
ACTION_LOGGER = get_cognitive_logger("ACTION")
MAIN_LOGGER = setup_logger("MAIN", level="INFO")

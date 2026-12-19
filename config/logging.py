"""
Logging configuration for the Fake News Detection application.
Sets up structured logging with appropriate handlers for development and production.
"""

import logging
import logging.handlers
import os
from datetime import datetime


def setup_logging(log_level='INFO', log_file='app.log'):
    """
    Configure logging for the application.

    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Path to log file
    """
    # Create logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))

    # Repeated initialization must not duplicate console or file output.
    for handler in list(logger.handlers):
        if handler.get_name() in ("verifyai.console", "verifyai.file"):
            logger.removeHandler(handler)
            handler.close()

    # Create formatter
    formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)s in %(module)s: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # Console handler (always active)
    console_handler = logging.StreamHandler()
    console_handler.set_name("verifyai.console")
    console_handler.setLevel(getattr(logging, log_level.upper(), logging.INFO))
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File handler (for persistence)
    try:
        file_handler = logging.FileHandler(log_file)
        file_handler.set_name("verifyai.file")
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except IOError:
        logger.warning(f"Could not create log file {log_file}")

    return logger


# Create logger instance for use in other modules
logger = logging.getLogger()


def get_logger(name):
    """Get a logger instance for a specific module."""
    return logging.getLogger(name)

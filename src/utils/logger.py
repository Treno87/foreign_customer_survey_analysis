"""
Logging configuration
"""
import sys
from pathlib import Path

from loguru import logger

from config import settings


def setup_logger():
    """Configure logger with file and console output"""

    # Remove default logger
    logger.remove()

    # Console output with colors
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=settings.log_level,
        colorize=True,
    )

    # File output with rotation
    log_file = settings.log_path / "app_{time:YYYY-MM-DD}.log"
    logger.add(
        log_file,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level=settings.log_level,
        rotation="00:00",  # Rotate at midnight
        retention="3 months",  # Keep logs for 3 months
        compression="zip",  # Compress old logs
    )

    # Error log file
    error_log_file = settings.log_path / "error_{time:YYYY-MM-DD}.log"
    logger.add(
        error_log_file,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level="ERROR",
        rotation="00:00",
        retention="6 months",
        compression="zip",
    )

    logger.info("Logger configured successfully")


# Initialize logger
setup_logger()

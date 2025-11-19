import logging
import sys
from datetime import datetime
from typing import Optional


class NewsDetectorLogger:
    """Custom logger for NewsDetector application"""

    def __init__(self, name: str = "newsdetector"):
        self.logger = logging.getLogger(name)
        self.setup_logger()

    def setup_logger(self):
        """Setup logger configuration"""
        # Remove existing handlers
        self.logger.handlers.clear()

        # Set logging level
        self.logger.setLevel(logging.INFO)

        # Create console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)

        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)

    def info(self, message: str, extra: Optional[dict] = None):
        """Log info message"""
        self.logger.info(message, extra=extra)

    def error(self, message: str, error: Optional[Exception] = None, extra: Optional[dict] = None):
        """Log error message"""
        if error:
            message = f"{message}: {str(error)}"
        self.logger.error(message, extra=extra)

    def warning(self, message: str, extra: Optional[dict] = None):
        """Log warning message"""
        self.logger.warning(message, extra=extra)

    def debug(self, message: str, extra: Optional[dict] = None):
        """Log debug message"""
        self.logger.debug(message, extra=extra)


# Global logger instance
logger = NewsDetectorLogger()
import logging
import sys
from pathlib import Path

def setup_logger(name: str = "MultiCam", log_dir: str = "logs", level: int = logging.INFO) -> logging.Logger:
    """Sets up a structured logger for the application."""
    logger = logging.getLogger(name)
    logger.setLevel(level)

    if logger.handlers:
        return logger

    # Create logs directory
    Path(log_dir).mkdir(parents=True, exist_ok=True)

    formatter = logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(module)-15s | %(message)s'
    )

    # Console handler
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(level)
    ch.setFormatter(formatter)
    logger.addHandler(ch)

    # File handler
    fh = logging.FileHandler(Path(log_dir) / "system.log", mode='a')
    fh.setLevel(level)
    fh.setFormatter(formatter)
    logger.addHandler(fh)

    return logger

# Global instance
logger = setup_logger()

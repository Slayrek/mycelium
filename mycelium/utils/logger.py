import logging
import logging.handlers
import sys
from pathlib import Path

# Add custom TRACE level (lower than DEBUG which is 10)
TRACE_LEVEL_NUM = 5
logging.addLevelName(TRACE_LEVEL_NUM, "TRACE")

def trace(self, message, *args, **kws):
    if self.isEnabledFor(TRACE_LEVEL_NUM):
        self._log(TRACE_LEVEL_NUM, message, args, **kws)

logging.Logger.trace = trace

def setup_logger(name: str, log_dir: str = "logs", console_level: int = logging.INFO, file_level: int = TRACE_LEVEL_NUM) -> logging.Logger:
    """
    Sets up a logger with a console handler and a rotating file handler.
    Logs are rotated automatically when they reach 10MB.
    """
    logger = logging.getLogger(name)
    logger.setLevel(TRACE_LEVEL_NUM) # Capture everything, filter at handlers
    
    # Avoid adding handlers multiple times if logger is requested again
    if logger.hasHandlers():
        return logger

    # Ensure log directory exists
    Path(log_dir).mkdir(parents=True, exist_ok=True)
    
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    # Console Handler
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(console_level)
    ch.setFormatter(formatter)
    logger.addHandler(ch)

    # File Handler with Rotation (10 MB per file, max 5 backups)
    log_file = Path(log_dir) / f"{name}.log"
    fh = logging.handlers.RotatingFileHandler(
        log_file, maxBytes=10*1024*1024, backupCount=5, encoding="utf-8"
    )
    fh.setLevel(file_level)
    fh.setFormatter(formatter)
    logger.addHandler(fh)

    return logger

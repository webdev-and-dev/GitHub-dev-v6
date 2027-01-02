import logging
from pathlib import Path

def make_logger(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("gpa")
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        handler = logging.FileHandler(path, encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        logger.addHandler(handler)
    return logger

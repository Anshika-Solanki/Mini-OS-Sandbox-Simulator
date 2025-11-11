"""Utility helpers: logging formatting, timestamping and file IO helpers."""
from datetime import datetime
from typing import List


def timestamp() -> str:
    """Return current timestamp string suitable for logs."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def format_log(msg: str) -> str:
    """Prefix a message with a timestamp for logging.

    Example: "2025-11-11 12:00:00 - Process started"
    """
    return f"{timestamp()} - {msg}"


def save_log_file(path: str, lines: List[str]) -> None:
    """Save a list of log lines to a UTF-8 text file.

    Args:
        path: destination file path
        lines: list of strings (will be joined with newlines)
    """
    with open(path, "w", encoding="utf-8") as f:
        for line in lines:
            f.write(line.rstrip("\n") + "\n")


__all__ = ["timestamp", "format_log", "save_log_file"]

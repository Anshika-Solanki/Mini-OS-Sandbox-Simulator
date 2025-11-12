"""Utility helpers: logging formatting, timestamping and file IO helpers."""
from datetime import datetime
from typing import List


def timestamp() -> str:
    #Return current timestamp string suitable for logs.
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def format_log(msg: str) -> str:
    #Prefix a message with a timestamp for logging.
    #this is the format jo hum log mai use krenge
    
    return f"{timestamp()} - {msg}"


def save_log_file(path: str, lines: List[str]) -> None:
    #UTF-8 text file mai log lines save karne ke liye
    with open(path, "w", encoding="utf-8") as f:
        for line in lines:
            #trailing newline hata ke fir add kar rahe hain
            f.write(line.rstrip("\n") + "\n")


__all__ = ["timestamp", "format_log", "save_log_file"]

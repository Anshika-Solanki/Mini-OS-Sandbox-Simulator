"""Entropy analysis utilities.

Provides Shannon entropy calculation and classification.
"""
from collections import Counter
import math


def shannon_entropy_from_bytes(data: bytes) -> float:
    """Calculate Shannon entropy for a bytes object.

    Args:
        data: raw bytes to analyze

    Returns:
        Shannon entropy in bits per byte (float)
    """
    if not data:
        return 0.0
    counts = Counter(data)
    length = len(data)
    entropy = 0.0
    for count in counts.values():
        p = count / length
        entropy -= p * math.log2(p)
    return entropy


def shannon_entropy(path: str, read_block: int = 65536) -> float:
    """Read a file in binary and compute its Shannon entropy.

    Reads in blocks to handle large files.
    """
    total_counts = Counter()
    total_len = 0
    with open(path, "rb") as f:
        while True:
            block = f.read(read_block)
            if not block:
                break
            total_counts.update(block)
            total_len += len(block)
    if total_len == 0:
        return 0.0
    entropy = 0.0
    for count in total_counts.values():
        p = count / total_len
        entropy -= p * math.log2(p)
    return entropy


def classify_entropy(entropy: float) -> str:
    """Classify entropy into Safe/Suspicious/Malicious.

    Thresholds:
      Safe -> entropy < 6.5
      Suspicious -> 6.5 <= entropy <= 7.5
      Malicious -> entropy > 7.5
    """
    if entropy < 6.5:
        return "Safe"
    if 6.5 <= entropy <= 7.5:
        return "Suspicious"
    return "Malicious"


__all__ = ["shannon_entropy", "shannon_entropy_from_bytes", "classify_entropy"]

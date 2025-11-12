"""Entropy analysis utilities.

Provides Shannon entropy calculation and classification.
"""
from collections import Counter
import math

#high entropy-> lots of uncertainty-> potentially malicious
#low entropy-> less uncertainty-> likely safe

#this func is for when or if we have raw data ]

def shannon_entropy_from_bytes(data: bytes) -> float:
    #calculate shannon entropy-> parameter data hai which is a byte object
    #returns a float value
    if not data:
        return 0.0
    counts = Counter(data) #kitni baar each byte value appear hori ha data mai
    length = len(data) #data ki length (total bytes)
    entropy = 0.0
    for count in counts.values():
        p = count / length #for each unique byte value calc the prob.
        entropy -= p * math.log2(p) #entropy calc 
    return entropy

#this is for files and all
def shannon_entropy(path: str, read_block: int = 65536) -> float:
    #function that takes a file path and reads it in binary mode to calculate entropy.
    #read_block=65536 ->64kb ke chunks read ho rhe ha
    total_counts = Counter() #empty counter 
    total_len = 0 #total length of bytes read
    with open(path, "rb") as f:
        #binary read mode mai file open ki ha 
        while True:
            block = f.read(read_block)
            if not block:
                break
            #total counts update kar rahe hain har block ke bytes ke liye
            total_counts.update(block)
            total_len += len(block)
    #empty file check
    if total_len == 0:
        return 0.0
    
    entropy = 0.0
    for count in total_counts.values():
        p = count / total_len
        entropy -= p * math.log2(p)
    return entropy

#classification based on the entropy we calculated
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

#iss file ko import karenge toh kya kya import hoga this is the line for that
__all__ = ["shannon_entropy", "shannon_entropy_from_bytes", "classify_entropy"]

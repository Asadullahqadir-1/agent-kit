"""Limits keep an agent small, cheap and safe."""
import threading
import time


def shorten(text, most=4000):
    """Keep the start and the end, say how much is missing."""
    if len(text) <= most:
        return text
    a, b = most * 2 // 3, most // 3
    return f"{text[:a]}\n... {len(text) - a - b} letters left out ...\n{text[-b:]}"

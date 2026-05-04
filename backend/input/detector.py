# input/detector.py

from typing import Optional

def detect_input(text: Optional[str], file: Optional[dict]) -> str:
    """
    Decide input type.
    Returns: 'text' or 'csv'
    """

    if file is not None:
        return "csv"

    if text and text.strip():
        return "text"

    raise ValueError("No valid input provided")
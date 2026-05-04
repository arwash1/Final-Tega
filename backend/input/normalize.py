
# backend/input/normalize.py

from input.csv_handler import csv_to_text

def normalize_input(
    input_type: str,
    text: str | None = None,
    file_content: str | None = None
) -> str:
    """
    Converts any input type into normalized text.
    """

    if input_type == "text":
        return text.strip()

    if input_type == "csv":
        return csv_to_text(file_content)

    raise ValueError("Unsupported input type")
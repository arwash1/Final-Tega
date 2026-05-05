import csv
from io import StringIO
from processing.pipeline import process_text

def csv_to_text(csv_content: str) -> str:
    if isinstance(csv_content, bytes):
        csv_content = csv_content.decode('utf-8-sig')

    csv_content = csv_content.lstrip('\ufeff').strip()

    reader = csv.reader(StringIO(csv_content))
    rows = [row for row in reader if any(cell.strip() for cell in row)]

    if not rows:
        return "The CSV file is empty."

    first_row = rows[0]

    if len(rows) == 1 or (len(first_row) == 1 and len(rows) <= 2):
        all_text = ' '.join(
            cell.strip()
            for row in rows
            for cell in row
            if cell.strip()
        )
        return all_text

    headers = first_row
    lines = ["The following data was extracted from a CSV file."]

    for i, row in enumerate(rows[1:], start=1):
        row_parts = []
        for header, value in zip(headers, row):
            if header.strip() and value.strip():
                row_parts.append(f"{header.strip()} is {value.strip()}")
        if row_parts:
            lines.append(f"Row {i}: " + ", ".join(row_parts) + ".")

    return "\n".join(lines)

def process_csv_and_return(csv_content: bytes) -> bytes:
    if isinstance(csv_content, bytes):
        text = csv_content.decode('utf-8-sig')
    else:
        text = csv_content

    text = text.lstrip('\ufeff').strip()

    reader = csv.reader(StringIO(text))
    rows = [row for row in reader if any(cell.strip() for cell in row)]

    if not rows:
        return csv_content

    output = StringIO()
    writer = csv.writer(output)

    for row in rows:
        new_row = []
        for cell in row:
            cell = cell.strip()
            if cell and any('\u0600' <= c <= '\u06FF' for c in cell):
                try:
                    result = process_text(cell)
                    new_row.append(result.get('translation', cell))
                except Exception:
                    new_row.append(cell)
            else:
                new_row.append(cell)
        writer.writerow(new_row)

    return output.getvalue().encode('utf-8-sig')
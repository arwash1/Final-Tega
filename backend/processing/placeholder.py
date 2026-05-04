# processing/placeholder.py
import re
from typing import Dict, List, Tuple

LABEL_ORDER = ['PERSON', 'LOCATION', 'ORGANIZATION', 'PRODUCT', 'DATE', 'EVENT']


def inject_placeholders(
    text: str,
    entities: Dict[str, List[str]]
) -> Tuple[str, Dict[str, str]]:

    placeholder_map: Dict[str, str] = {}
    counters: Dict[str, int] = {}
    result = text

    all_entities = []
    for label in LABEL_ORDER:
        for value in entities.get(label, []):
            all_entities.append((label, value))

    # Also include any labels not in LABEL_ORDER
    for label, values in entities.items():
        if label not in LABEL_ORDER:
            for value in values:
                all_entities.append((label, value))

    all_entities.sort(key=lambda x: -len(x[1]))

    for label, value in all_entities:
        if value not in result:
            continue
        idx = counters.get(label, 0)
        placeholder = f'[{label}_{idx}]'
        placeholder_map[placeholder] = value
        result = result.replace(value, placeholder)
        counters[label] = idx + 1

    return result, placeholder_map


def restore_placeholders(
    translated: str,
    placeholder_map: Dict[str, str],
    transliterations: Dict[str, str]
) -> str:
    """Replace placeholders back with transliterated entity names."""
    result = translated

    for placeholder, original_arabic in placeholder_map.items():
        replacement = transliterations.get(original_arabic)

        if not replacement or not str(replacement).strip():
            replacement = original_arabic

        result = result.replace(placeholder, str(replacement))

    result = re.sub(r'\[(?:PERSON|LOCATION|ORGANIZATION|PRODUCT|DATE|EVENT)_\d+\]', '', result)
    result = re.sub(r'\s+', ' ', result).strip()

    return result
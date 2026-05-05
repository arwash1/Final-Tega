# processing/arabic_ner.py
from transformers import pipeline
from typing import Dict, List

ner_pipeline = pipeline(
    task="ner",
    model="CAMeL-Lab/bert-base-arabic-camelbert-mix-ner",
    tokenizer="CAMeL-Lab/bert-base-arabic-camelbert-mix-ner",
    aggregation_strategy="first",
)

LABEL_MAP = {
    "PERSON":       "PERSON",
    "ORGANIZATION": "ORGANIZATION",
    "LOCATION":     "LOCATION",
    "DATE":         "DATE",
    "EVENT":        "EVENT",
    "PRODUCT":      "PRODUCT",
    "COMPETITION":  "COMPETITION",
    "DISEASE":      "DISEASE",
    "PER":          "PERSON",
    "LOC":          "LOCATION",
    "ORG":          "ORGANIZATION",
    "MISC":         "PRODUCT",
}

ARABIC_PREFIXES = [
    'بال', 'وال', 'فال', 'كال',
    'ب', 'ل', 'ك', 'و', 'ف'
]

ARABIC_NOUN_PREFIXES = ['جهاز', 'متجر', 'معرض', 'شركة', 'مركز', 'فندق', 'مطار', 'مستشفى']

CONFIDENCE_THRESHOLD = 0.50

CITY_WHITELIST = [
    'جده', 'جدة', 'الرياض', 'مكة', 'مكه',
    'المدينة', 'المدينه', 'الدمام', 'تبوك',
    'دبي', 'أبوظبي', 'الدوحة', 'مسقط',
    'الكويت', 'بغداد', 'دمشق', 'بيروت',
    'القاهرة', 'عمان', 'أبها', 'حائل','الرمال','الصحافة'
]
PERSON_WHITELIST = [
    'متعب', 'محمد', 'أحمد', 'خالد', 'عمر', 'علي',
    'فيصل', 'عبدالله', 'سالم', 'تركي', 'طلال', 'ثامر',
    'نورة', 'نوره', 'فاطمة', 'مريم', 'سارة', 'ريم',
    'راشد', 'رامي', 'ناصر', 'نايف', 'نواف', 'سلطان',
    'بدر', 'وليد', 'حمد', 'زياد', 'ماجد', 'هاني',
    'يوسف', 'حسن', 'إبراهيم', 'عبدالرحمن', 'منصور',
    'تغريد', 'الجوهره', 'الجوهرة'
]

def strip_arabic_prefix(entity: str) -> str:
    for prefix in ARABIC_PREFIXES:
        if entity.startswith(prefix) and len(entity) > len(prefix) + 1:
            stripped = entity[len(prefix):]
            if len(stripped) >= 2:
                return stripped
    return entity


def strip_noun_prefix(entity: str) -> str:
    for prefix in ARABIC_NOUN_PREFIXES:
        if entity.startswith(prefix + ' ') or entity.startswith(prefix + '\u00a0'):
            return entity[len(prefix):].strip()
    return entity


def clean_entity(entity: str) -> str:
    entity = entity.strip()
    entity = strip_arabic_prefix(entity)
    entity = strip_noun_prefix(entity)
    return entity.strip()


def extract_arabic_entities(text: str) -> Dict[str, List[str]]:
    if not text or not text.strip():
        return {}

    results = ner_pipeline(text)
    entities: Dict[str, List[str]] = {}

    for ent in results:
        score = ent.get("score", 0)
        if score < CONFIDENCE_THRESHOLD:
            continue

        word = ent.get("word", "").strip()

        if word.startswith("##") or not word:
            continue

        if len(word) <= 1:
            continue

        raw_label = ent.get("entity_group", "")
        raw_label = raw_label.replace("B-", "").replace("I-", "")
        label = LABEL_MAP.get(raw_label)
        if not label:
            continue

        cleaned = clean_entity(word)
        if not cleaned or len(cleaned) < 2:
            continue

        entities.setdefault(label, [])
        if cleaned not in entities[label]:
            entities[label].append(cleaned)

    for city in CITY_WHITELIST:
        if city in text and city not in entities.get('LOCATION', []):
            entities.setdefault('LOCATION', []).append(city)

    for person in PERSON_WHITELIST:
        if person in text and person not in entities.get('PERSON', []):
            entities.setdefault('PERSON', []).append(person)

    return entities
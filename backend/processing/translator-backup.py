# processing/translator.py
import re
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

MODEL_PATH = "facebook/nllb-200-distilled-600M"

LABEL_SHORT = {
    'PERSON': 'SP', 'LOCATION': 'SL',
    'ORGANIZATION': 'SO', 'PRODUCT': 'SR',
    'DATE': 'SD', 'EVENT': 'SE',
}


LOCATION_FIXES = {
    "Sharʿ Al-ʿLya": "Olaya Street",
    "Al-ʿLya": "Olaya",
    "Sharʿ": "Street",
}

# post processing
GENERIC_FIXES = [
    (r'(\[[\w_]+\])\s+(student|teacher|engineer|doctor|professor|director|manager|employee|officer|researcher|analyst|nurse|lawyer|worker)\s+(at|in|of)',
     r'\1 is a \2 \3'),
    (r'^(He|She|They|It|We)\s+', ''),
    (r'(works|worked)\s+at\s+the\s+(\[[\w_]+\])\s+(\w+(?:\s+\w+)?)\s+company',
     r'\1 at the \3 company in \2'),
    (r'\bspecializing in\b', 'majoring in'),
    (r'\b(computer science|information technology|medicine|engineering|law|business)\b',
     lambda m: m.group(1).title()),
     (r'(announced|signed|declared|launched)\s+(in\s+\[[\w_]+\])\s+(a\s+\w+)',
     r'\1 \3 \2'),
      (r'\b(company|firm|organization|office|center|branch)\s+(\[[\w_]+\])',
     r'\1 in \2'),
    (r'\b(director|manager|head|chief|officer)\s+of\s+(Ministry|Organisation|University|Company)',
     r'\1 at the \2'),
     (r'(\[[\w_]+\])\s+is developed by\s+(\[[\w_]+\])',
     r'\1 works as a developer at \2'),

    (r'(\[[\w_]+\])\s+I\s+(bought|purchased|got)',
     r'\1 \2'),
]

_tokenizer = None
_model = None



def fix_locations(text: str) -> str:
    for wrong, correct in LOCATION_FIXES.items():
        text = text.replace(wrong, correct)
    return text


def fix_time_format(text: str) -> str:
    text = re.sub(r'(\d{1,2}):00\s*a\.m\.', r'\1 AM', text, flags=re.IGNORECASE)
    text = re.sub(r'(\d{1,2}):00\s*p\.m\.', r'\1 PM', text, flags=re.IGNORECASE)
    return text


def fix_phrasing(text: str) -> str:
    text = text.replace("is located in", "is located on")
    text = text.replace("operates from", "operates from") 
    return text


def _load_model():
    global _tokenizer, _model
    if _model is not None and _tokenizer is not None:
        return _tokenizer, _model

    print("Loading NLLB model...")
    _tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH, use_fast=False)
    _model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_PATH)
    _model.eval()
    print("NLLB loaded.")
    return _tokenizer, _model


def _post_process(text: str) -> str:
    for pattern, replacement in GENERIC_FIXES:
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
    return text.strip()


def translate_arabic_to_english(text: str) -> str:
    if not text or not text.strip():
        return ""

    tokenizer, model = _load_model()

    # Step 1 — protect placeholders
    placeholder_map = {}

    def replace_placeholder(match):
        label, num = match.group(1), match.group(2)
        safe = f"{LABEL_SHORT.get(label, 'SX')}{num}"
        placeholder_map[safe] = match.group(0)
        return safe

    protected = re.sub(
        r'\[(PERSON|LOCATION|ORGANIZATION|PRODUCT|DATE|EVENT)_(\d+)\]',
        replace_placeholder,
        text
    )

    inputs = tokenizer(
        protected,
        return_tensors="pt",
        src_lang="arb_Arab",
        padding=True,
        truncation=True,
        max_length=512,
    )

    with torch.no_grad():
        output_tokens = model.generate(
            **inputs,
            forced_bos_token_id=tokenizer.convert_tokens_to_ids("eng_Latn"),  
            max_new_tokens=200,
            num_beams=4,
            repetition_penalty=1.2,   
            early_stopping=True,
        )

    result = tokenizer.decode(output_tokens[0], skip_special_tokens=True)

    result = fix_locations(result)
    result = fix_time_format(result)
    result = fix_phrasing(result)

    for safe, original in sorted(placeholder_map.items(), key=lambda x: -len(x[0])):
        result = result.replace(safe, original)

    if '[PERSON_0]' in result and not result.startswith('[PERSON_0]'):
        result = result.replace('[PERSON_0]', '').strip()
        result = re.sub(r'\s+', ' ', result)
        result = f'[PERSON_0] {result}'

    result = _post_process(result)

    return re.sub(r'\s+', ' ', result).strip()
# processing/gpt_ner.py

import os
import json
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def gpt_extract_entities(text: str, already_found: dict) -> dict:
    """
    GPT يشوف النص ويكتشف الأسماء والأحياء اللي NER فاتها.
    already_found = الأسماء اللي NER اكتشفها بالفعل (ما نكررها)
    """

    if not text or not text.strip():
        return {}

    # نجمع كل الأسماء اللي NER اكتشفها عشان نقول لـ GPT يتجاهلها
    found_values = []
    for values in already_found.values():
        found_values.extend(values)

    already_found_str = "، ".join(found_values) if found_values else "لا شيء"

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "أنت نظام متخصص في استخراج الكيانات المسماة من النصوص العربية.\n"
                        "مهمتك: استخرج الأسماء الصريحة فقط من النص — لا تترجم ولا تضيف أي شيء.\n\n"
                        "الفئات المطلوبة:\n"
                        "- PERSON: أسماء الأشخاص (مثل: الجوهرة، لجين، خالد)\n"
                        "- LOCATION: أسماء الأحياء والمدن والأماكن (مثل: المرسلات، النزهة، الرياض)\n"
                        "- ORGANIZATION: أسماء الشركات والمؤسسات (مثل: أرامكو، STC)\n\n"
                        "قواعد صارمة:\n"
                        "1. أرجع JSON فقط بدون أي نص إضافي.\n"
                        "2. لا تضع كلمة 'حي' أو 'شارع' — فقط الاسم نفسه.\n"
                        "3. لو ما فيه كيانات من فئة معينة، لا تضعها في الـ JSON.\n"
                        "4. الكلمات العادية (أفعال، صفات) لا تُضاف أبداً.\n\n"
                        "مثال على الإخراج:\n"
                        "{\"PERSON\": [\"الجوهرة\"], \"LOCATION\": [\"المرسلات\"], \"ORGANIZATION\": [\"STC\"]}"
                    )
                },
                {
                    "role": "user",
                    "content": (
                        f"النص: {text}\n\n"
                        f"الأسماء التي اكتُشفت مسبقاً (لا تعيدها): {already_found_str}\n\n"
                        "استخرج فقط الكيانات الجديدة غير الموجودة في القائمة أعلاه."
                    )
                }
            ],
            temperature=0.0,
            max_tokens=300,
        )

        raw = response.choices[0].message.content.strip()

        # نظف الـ response لو GPT أضاف backticks
        raw = raw.replace("```json", "").replace("```", "").strip()

        result = json.loads(raw)

        # نتأكد إن القيم lists
        cleaned = {}
        for label, values in result.items():
            if isinstance(values, list):
                cleaned[label] = [v for v in values if isinstance(v, str) and v.strip()]

        return cleaned

    except Exception as e:
        print(f"GPT NER error: {e}")
        return {}


def merge_entities(ner_entities: dict, gpt_entities: dict) -> dict:
    """
    يدمج نتائج NER مع نتائج GPT بدون تكرار.
    """
    merged = {}

    # أول نحط كل اللي NER اكتشفه
    for label, values in ner_entities.items():
        merged[label] = list(values)

    # بعدين نضيف اللي GPT اكتشفه إذا مو موجود
    for label, values in gpt_entities.items():
        if label not in merged:
            merged[label] = []
        for value in values:
            if value not in merged[label]:
                merged[label].append(value)

    return merged
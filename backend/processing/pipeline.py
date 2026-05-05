# processing/pipeline.py

from processing.arabic_normalizer import normalize_arabic_text
from processing.arabic_detector import contains_arabic
from processing.arabic_ner import extract_arabic_entities
from processing.gpt_ner import gpt_extract_entities, merge_entities
from processing.placeholder import inject_placeholders, restore_placeholders
from processing.translator import translate_arabic_to_english
from processing.transilator import transliterate_entities

# ─────────────────────────────────────────
# Conversation history for interactive edits
# ─────────────────────────────────────────
conversation_histories: dict = {}

SYSTEM_PROMPT = """
You are an Arabic-English translation assistant.

Your capabilities:
1. Translate Arabic text to fluent natural English
2. Remember previous translations in the conversation
3. Accept corrections like "change X to Y" or "replace X with Y"
4. Answer questions about previous translations only
5. Have natural conversations about translated content only

Translation Rules:
- STC is always written as "STC" (all caps)
- الضحى = "Duha time"
- الفجر = "Fajr time"
- الظهر = "Dhuhr time"
- العصر = "Asr time"
- المغرب = "Maghrib time"
- العشاء = "Isha time"
- حي = "district" or "neighborhood"
- Transliterate Arabic person names, never translate their meaning

STRICT OUTPUT RULES:
- When user sends Arabic text → return ONLY the English translation, nothing else
- When user asks for correction → return ONLY the corrected translation
- When user asks about a previous translation → answer briefly and directly
- NO phrases like "The translation is:", "Here is:", "If you need help", "Let me know"
- NO explanations, NO offers to help, NO sign-offs unless the user asks a question
"""


def _looks_like_interactive_request(text: str) -> bool:
    """
    Interactive means correction/editing a previous translation,
    not a standalone English sentence.

    Supports small typos in correction commands:
    - crrecte it
    - correcte it
    - chnage this
    - replce X with Y
    """
    import re
    from difflib import SequenceMatcher

    cleaned = " ".join(text.strip().split())
    lowered = cleaned.lower()

    if not cleaned:
        return False

    has_arabic = contains_arabic(cleaned)

    english_command_words = (
        "change",
        "replace",
        "correct",
        "fix",
        "edit",
        "modify",
        "update",
        "revise",
        "rewrite",
        "remove",
        "add",
        "keep",
        "switch",
        "swap",
        "use",
        "prefer",
    )

    english_correction_markers = (
        "change ",
        "replace ",
        "correct ",
        "fix ",
        "edit ",
        "modify ",
        "update ",
        "revise ",
        "rewrite ",
        "make it ",
        "make this ",
        "instead of",
        "should be",
        "wrong",
        "typo",
        "keep ",
        "remove ",
        "add ",
        "switch ",
        "swap ",
        "use the word",
        "use this",
        "prefer ",
    )

    english_translation_question_markers = (
        "why did you translate",
        "why was it translated",
        "what does this mean",
        "what does it mean",
        "meaning of",
        "explain the translation",
        "is this translation",
        "translation",
        "translated",
    )

    arabic_correction_starts = (
        "غير ",
        "غيّر ",
        "بدل ",
        "بدّل ",
        "عدل ",
        "عدّل ",
        "اكتبها ",
        "اجعل ",
    )

    arabic_correction_markers = (
        "استبدل",
        "صحح",
        "صحّح",
        "عدّل",
        "عدل",
        "خله",
        "خلها",
        "خليها",
        "بدلاً من",
        "بدلًا من",
        "المفروض",
    )

    # Arabic correction / editing command
    if has_arabic:
        return cleaned.startswith(arabic_correction_starts) or any(
            marker in cleaned for marker in arabic_correction_markers
        )

    # Exact English correction markers
    if any(marker in lowered for marker in english_correction_markers):
        return True

    # English questions about previous translation
    if any(marker in lowered for marker in english_translation_question_markers):
        return True

    # Fuzzy support for typo in first command word:
    # crrecte it, correcte it, chnage this, replce it...
    words = re.findall(r"[a-zA-Z]+", lowered)

    if words:
        first_word = words[0]

        for command in english_command_words:
            similarity = SequenceMatcher(None, first_word, command).ratio()

            if similarity >= 0.72:
                return True

    return False


def _run_interactive_chat(text: str, conversation_id: int | str | None = None) -> dict:
    if conversation_id not in conversation_histories:
        conversation_histories[conversation_id] = []

    history = conversation_histories[conversation_id]
    history.append({"role": "user", "content": text})

    import os
    from openai import OpenAI

    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                *history[-20:],
            ],
            temperature=0.3,
        )

        reply = response.choices[0].message.content.strip()

    except Exception as e:
        raise Exception(f"OpenAI error: {e}")

    history.append({"role": "assistant", "content": reply})

    if len(history) > 40:
        conversation_histories[conversation_id] = history[-40:]

    return {
        "translation": reply,
        "original": text,
    }


def process_text(text: str, conversation_id: int | str | None = None) -> dict:
    text = text.strip()

    if not text:
        raise ValueError("Text is empty")

    # ─────────────────────────────────────────
    # 1. Interactive correction / question
    # مثل:
    # correct it
    # crrecte it
    # change Sara to Sarah
    # غير Sara إلى Sarah
    # ─────────────────────────────────────────
    if _looks_like_interactive_request(text):
        return _run_interactive_chat(text, conversation_id)

    # ─────────────────────────────────────────
    # 2. English-only standalone text is rejected
    # مثال:
    # Hello my name is Sara
    # هذا المفروض يعطي Processing error
    # ─────────────────────────────────────────
    if not contains_arabic(text):
        raise Exception(
            "English-only input is not supported. Please enter Arabic text to translate."
        )

    # ─────────────────────────────────────────
    # 3. Arabic-only or Arabic + English goes to translation
    # العربي يترجم، والإنجليزي يبقى مثل ما هو
    # ─────────────────────────────────────────
    original_text = text

    # Step 1 — Normalize Arabic
    normalized_text = normalize_arabic_text(original_text)

    # Step 2 — Arabic NER on original text
    ner_entities = extract_arabic_entities(original_text)

    # Step 3 — GPT NER for missed names/entities
    gpt_entities = gpt_extract_entities(original_text, ner_entities)

    # Step 4 — Merge entities
    entities = merge_entities(ner_entities, gpt_entities)

    # Step 5 — Inject placeholders
    placeholder_text, placeholder_map = inject_placeholders(original_text, entities)

    # Step 6 — Translate Arabic to English
    translated = translate_arabic_to_english(placeholder_text)

    # Step 7 — Transliterate entities
    transliterations = transliterate_entities(entities)

    # Step 8 — Restore placeholders
    final_translation = restore_placeholders(
        translated,
        placeholder_map,
        transliterations,
    )

    # ─────────────────────────────────────────
    # Save conversation history
    # ─────────────────────────────────────────
    if conversation_id not in conversation_histories:
        conversation_histories[conversation_id] = []

    history = conversation_histories[conversation_id]
    history.append({"role": "user", "content": original_text})
    history.append({"role": "assistant", "content": final_translation})

    if len(history) > 40:
        conversation_histories[conversation_id] = history[-40:]

    return {
        "translation": final_translation,
        "original": original_text,
    }
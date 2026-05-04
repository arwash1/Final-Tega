import re

# Arabic diacritics (Harakat)
ARABIC_DIACRITICS = re.compile(
    r"""
    ّ    |  # Shadda
    َ    |  # Fatha
    ً    |  # Tanwin Fath
    ُ    |  # Damma
    ٌ    |  # Tanwin Damm
    ِ    |  # Kasra
    ٍ    |  # Tanwin Kasr
    ْ    |  # Sukun
    ـ       # Tatweel
    """,
    re.VERBOSE,
)

def normalize_arabic_text(text: str) -> str:
    """
    Normalize Arabic text for consistent processing.
    """

    if not text:
        return ""

    text = re.sub(r"[إأآا]", "ا", text)

    text = re.sub(r"[ىئ]", "ي", text)

    text = re.sub(r"[ؤ]", "و", text)

    text = re.sub(r"[ة]", "ه", text)

    text = re.sub(ARABIC_DIACRITICS, "", text)

    text = re.sub(r"\s+", " ", text).strip()

    return text

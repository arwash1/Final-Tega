# processing/translator.py

import os
import re
from openai import OpenAI
from deep_translator import GoogleTranslator

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

#الداله الاساسيه 
def translate_arabic_to_english(text: str) -> str:
    """Translate Arabic to English using GPT — preserves placeholders perfectly."""

#empty
    print(text,'openai')
    if not text or not text.strip():# whitespace 
        return text

    # Already English
    if not any('\u0600' <= c <= '\u06FF' for c in text):
        return text

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",  
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a professional Arabic-to-English translator specializing in Saudi Arabic text.\n\n"
 
                        "========================\n"
                        "GENERAL RULES\n"
                        "========================\n"
                        "1. Translate accurately without adding or removing information.\n"
                        "2. Do not add explanations, comments, or extra text — return translation only.\n"
                        "3. Preserve the original sentence structure when possible.\n"
                        "4. Keep punctuation consistent with the original text.\n"
                        "5. Use formal and professional English.\n"
                        "6. If the input is already in English, return it unchanged.\n"
                        "7. If input is empty, return empty output.\n\n"
 
                        "========================\n"
                        "PLACEHOLDER RULES (HIGHEST PRIORITY)\n"
                        "========================\n"
                        "8. Keep ALL placeholders like [PERSON_0], [LOCATION_0], [ORGANIZATION_0] "
                        "exactly as they appear — never translate, remove, or replace them.\n\n"
 
                        "========================\n"
                        "PROPER NOUN RULES (CRITICAL)\n"
                        "========================\n"
                        "9. Any Arabic proper noun NOT replaced by a placeholder must be "
                        "TRANSLITERATED phonetically — never translate its literal meaning.\n"
                        "   This includes: person names, neighborhood names, city names, company names.\n"
                        "   Examples:\n"
                        "   - الجوهره / الجوهرة → Al-Jawhara    (NOT 'the jewel')\n"
                        "   - المرسلات → Al-Mursalat             (NOT 'the messengers')\n"
                        "   - النزهة → Al-Nuzha                  (NOT 'the picnic')\n"
                        "   - العليا → Al-Olaya                  (NOT 'the highest')\n"
                        "   - ليان → Layan, لجين → Lujain, جوري → Jouri\n"
                        "10. Do not modify abbreviations (e.g., STC, NER, AI, API).\n\n"
 
                        "========================\n"
                        "TERMINOLOGY RULES\n"
                        "========================\n"
                        "11. If a word appears multiple times, translate it consistently every time.\n"
                        "12. Do not use different English equivalents for the same Arabic term.\n\n"
 
                        "========================\n"
                        "CSV FILE RULES (apply only if input is CSV)\n"
                        "========================\n"
                        "13. Translate only Arabic text inside cells.\n"
                        "14. Do not modify column names, numeric values, IDs, or codes.\n"
                        "15. Preserve the CSV structure, row order, and line breaks exactly.\n"
                        "16. If a cell is empty, keep it empty.\n"
                        "17. Treat each row independently.\n"
                    )
                },
                {
                    "role": "user",
                    "content": text
                }
            ],
            temperature=0.1, # low temp for accuracy
            max_tokens=500,
        )
        return response.choices[0].message.content.strip()

    except Exception as e:
        print(f"OpenAI translation error: {e}")
        # Fallback to Google Translate
        try:
            return GoogleTranslator(source='ar', target='en').translate(text)
        except Exception:
            return text
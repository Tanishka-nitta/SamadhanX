from langdetect import detect, DetectorFactory
from deep_translator import GoogleTranslator


DetectorFactory.seed = 0


LANGUAGE_NAMES = {
    "en": "English",
    "te": "Telugu",
    "hi": "Hindi",
    "ta": "Tamil",
    "kn": "Kannada",
    "ml": "Malayalam",
    "mr": "Marathi",
    "bn": "Bengali",
    "gu": "Gujarati",
    "pa": "Punjabi",
    "ur": "Urdu",
    "or": "Odia",
    "ne": "Nepali"
}


def detect_language(text: str) -> str:

    if not text or not text.strip():
        return "unknown"

    try:
        return detect(text)

    except Exception:
        return "unknown"


def get_language_name(language_code: str) -> str:

    return LANGUAGE_NAMES.get(
        language_code,
        language_code
    )


def translate_to_english(
    text: str,
    language_code: str
) -> dict:

    if not text.strip():
        return {
            "text": "",
            "success": False
        }

    if language_code == "en":
        return {
            "text": text,
            "success": True
        }

    try:

        translated_text = GoogleTranslator(
            source="auto",
            target="en"
        ).translate(text)

        return {
            "text": translated_text or text,
            "success": bool(translated_text)
        }

    except Exception:

        return {
            "text": text,
            "success": False
        }


def process_language(text: str) -> dict:

    language_code = detect_language(text)

    translation = translate_to_english(
        text,
        language_code
    )

    return {
        "original_text": text,
        "language_code": language_code,
        "language_name": get_language_name(
            language_code
        ),
        "translated_text": translation["text"],
        "translation_success": translation["success"]
    }
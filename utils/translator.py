from deep_translator import GoogleTranslator

def translate_text(text, target_lang, source_lang='auto'):
    try:
        # Use explicit source language if provided, otherwise auto-detect
        translated = GoogleTranslator(source=source_lang, target=target_lang).translate(text)
        return translated
    except Exception as e:
        print(f"Translation error: {e}")
        return text

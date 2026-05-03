from gtts import gTTS
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def text_to_speech(text, lang, output_path):
    try:
        logger.info(f"Generating TTS for text: {text[:20]}... in lang: {lang}")
        tts = gTTS(text=text, lang=lang)
        tts.save(output_path)
        if os.path.exists(output_path):
            logger.info(f"TTS saved successfully to {output_path}")
            return output_path
        else:
            logger.error(f"TTS failed to save file to {output_path}")
            return None
    except Exception as e:
        logger.error(f"TTS error: {e}")
        return None

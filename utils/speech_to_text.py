import whisper
import os

def speech_to_text(audio_path):
    try:
        model = whisper.load_model("base")
        result = model.transcribe(audio_path)
        return result["text"]
    except Exception as e:
        print(f"STT error: {e}")
        return ""

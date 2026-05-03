import easyocr
import os

# Initialize reader once to avoid loading models multiple times
reader = None

def extract_text_from_image(image_path, languages=['en']):
    global reader
    try:
        if reader is None:
            # We disable verbose to avoid the progress bar encoding error on Windows
            reader = easyocr.Reader(['en', 'hi', 'te', 'ta', 'kn', 'mr', 'bn', 'ml', 'gu', 'pa'], verbose=False)
        
        results = reader.readtext(image_path, detail=0)
        return " ".join(results).strip()
    except Exception as e:
        print(f"OCR error: {e}")
        return ""

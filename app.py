from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
from datetime import datetime

from utils.translator import translate_text
from utils.ocr import extract_text_from_image
from utils.speech_to_text import speech_to_text
from utils.text_to_speech import text_to_speech
from utils.pdf_handler import extract_text_from_pdf, create_pdf
from database.db_connection import db, History

app = Flask(__name__)
CORS(app)

# Use absolute path for uploads to avoid CWD issues
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
app.config['UPLOAD_FOLDER'] = os.path.join(BASE_DIR, 'uploads')
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'history.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db.init_app(app)

with app.app_context():
    db.create_all()

@app.route('/translate', methods=['POST'])
def translate():
    data = request.get_json()
    text = data.get('text')
    target_lang = data.get('target_lang')
    source_lang = data.get('source_lang', 'auto')

    if not text:
        return jsonify({'error': 'No text provided'}), 400

    translated = translate_text(text, target_lang, source_lang)

    record = History(input_text=text, output_text=translated, timestamp=datetime.now())
    db.session.add(record)
    db.session.commit()

    return jsonify({'translated_text': translated})

@app.route('/upload', methods=['POST'])
def upload():
    file = request.files.get('file')
    target_lang = request.form.get('target_lang')
    source_lang = request.form.get('source_lang', 'auto')

    if not file:
        return jsonify({'error': 'No file uploaded'}), 400

    path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(path)

    if file.filename.endswith('.pdf'):
        text = extract_text_from_pdf(path)
    elif file.filename.lower().endswith(('.png', '.jpg', '.jpeg')):
        text = extract_text_from_image(path)
    else:
        return jsonify({'error': 'Unsupported file type'}), 400

    translated = translate_text(text, target_lang, source_lang)

    # Save to history
    record = History(input_text=f"[File: {file.filename}] " + text[:100], output_text=translated, timestamp=datetime.now())
    db.session.add(record)
    db.session.commit()

    return jsonify({
        'extracted_text': text,
        'translated_text': translated
    })

@app.route('/speech-to-text', methods=['POST'])
def speech_to_text_api():
    file = request.files.get('audio')

    if not file:
        return jsonify({'error': 'No audio file'}), 400

    path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(path)

    text = speech_to_text(path)
    return jsonify({'text': text})

@app.route('/tts', methods=['POST'])
def tts_api():
    data = request.get_json()
    text = data.get('text')
    lang = data.get('lang', 'hi')

    if not text:
        return jsonify({'error': 'No text provided'}), 400

    filename = f"tts_{datetime.now().strftime('%Y%m%d%H%M%S')}.mp3"
    path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    
    text_to_speech(text, lang, path)
    
    if os.path.exists(path):
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
    else:
        return jsonify({'error': 'Failed to generate audio'}), 500

@app.route('/download-pdf', methods=['POST'])
def download_pdf_api():
    data = request.get_json()
    text = data.get('text')
    
    if not text:
        return jsonify({'error': 'No text provided'}), 400

    filename = f"translated_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
    path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    
    create_pdf(text, path)
    
    if os.path.exists(path):
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=True)
    else:
        return jsonify({'error': 'Failed to generate PDF'}), 500

@app.route('/history', methods=['GET'])
def get_history():
    records = History.query.order_by(History.timestamp.desc()).limit(50).all()
    history_list = []
    for r in records:
        history_list.append({
            'id': r.id,
            'input': r.input_text,
            'output': r.output_text,
            'time': r.timestamp.strftime('%Y-%m-%d %H:%M')
        })
    return jsonify(history_list)

@app.route('/clear-history', methods=['POST'])
def clear_history():
    History.query.delete()
    db.session.commit()
    return jsonify({'success': True})

# Serve the frontend
@app.route('/')
def index():
    return send_from_directory(os.path.join(BASE_DIR, '..', 'frontend'), 'index.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory(os.path.join(BASE_DIR, '..', 'frontend'), path)

import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
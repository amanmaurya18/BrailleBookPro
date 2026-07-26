import io
import os
import werkzeug.utils
from flask import Flask, render_template, request, jsonify, send_file
from braille import text_to_braille, get_braille_reference_chart
from pdf_reader import extract_text_from_file
from translator import translate_text
from history import get_history, add_history_item, clear_history
from speech import generate_speech_audio

app = Flask(__name__, template_folder='.', static_folder='static')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB max upload
upload_base = '/tmp' if os.environ.get('VERCEL') else os.path.dirname(__file__)
app.config['UPLOAD_FOLDER'] = os.path.join(upload_base, 'uploads')
app.config['DOWNLOAD_FOLDER'] = os.path.join(upload_base, 'downloads')

try:
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['DOWNLOAD_FOLDER'], exist_ok=True)
except Exception:
    pass

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/convert', methods=['POST'])
def convert():
    data = request.get_json() or {}
    text = data.get('text', '')
    lang = data.get('language', 'auto')
    
    if not text.strip():
        return jsonify({'error': 'Please enter or upload text to convert.'}), 400
        
    result = text_to_braille(text, lang)
    
    # Save to history
    add_history_item(
        original_text=text,
        braille_text=result['braille'],
        filename=data.get('filename', 'Typed Text'),
        lang=result['language'],
        stats=result['stats']
    )
    
    return jsonify({
        'success': True,
        'original_text': text,
        'braille': result['braille'],
        'language': result['language'],
        'stats': result['stats']
    })

@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part in the request.'}), 400
        
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected.'}), 400
        
    lang = request.form.get('language', 'auto')
    filename = werkzeug.utils.secure_filename(file.filename)
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(file_path)
    
    try:
        extracted_text = extract_text_from_file(file_path)
        if not extracted_text.strip():
            return jsonify({'error': 'No readable text could be extracted from this file.'}), 400
            
        result = text_to_braille(extracted_text, lang)
        
        # Save to history
        add_history_item(
            original_text=extracted_text,
            braille_text=result['braille'],
            filename=filename,
            lang=result['language'],
            stats=result['stats']
        )
        
        return jsonify({
            'success': True,
            'filename': filename,
            'original_text': extracted_text,
            'braille': result['braille'],
            'language': result['language'],
            'stats': result['stats']
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/translate', methods=['POST'])
def translate():
    data = request.get_json() or {}
    text = data.get('text', '')
    target_lang = data.get('target_lang', 'en')
    
    translated = translate_text(text, target_lang)
    result = text_to_braille(translated, target_lang)
    
    return jsonify({
        'success': True,
        'translated_text': translated,
        'braille': result['braille'],
        'language': target_lang,
        'stats': result['stats']
    })

@app.route('/api/reference', methods=['GET'])
def reference():
    chart = get_braille_reference_chart()
    return jsonify(chart)

@app.route('/api/history', methods=['GET', 'DELETE'])
def handle_history():
    if request.method == 'DELETE':
        clear_history()
        return jsonify({'success': True, 'message': 'History cleared.'})
    
    history_items = get_history()
    return jsonify({'success': True, 'history': history_items})

@app.route('/api/download', methods=['POST'])
def download_braille():
    data = request.get_json() or {}
    braille_text = data.get('braille', '')
    title = data.get('title', 'braille_output')
    
    safe_title = werkzeug.utils.secure_filename(title) or 'braille_output'
    filename = f"{safe_title}.txt"
    
    mem = io.BytesIO()
    return send_file(
        mem,
        as_attachment=True,
        download_name=filename,
        mimetype='text/plain; charset=utf-8'
    )

from speech import generate_speech_audio

@app.route('/api/download-audio', methods=['POST'])
def download_audio():
    data = request.get_json() or {}
    text = data.get('text', '')
    lang = data.get('language', 'auto')
    
    if not text.strip():
        return jsonify({'error': 'No text provided for audio speech.'}), 400
        
    filename = generate_speech_audio(text, lang)
    if not filename:
        return jsonify({'error': 'Failed to generate audio speech file.'}), 500
        
    audio_path = os.path.join(app.root_path, 'static', 'audio', filename)
    ext = os.path.splitext(filename)[1]
    mimetype = 'audio/mpeg' if ext == '.mp3' else 'audio/wav'
    
    return send_file(
        audio_path,
        as_attachment=True,
        download_name=f"braillebook_speech{ext}",
        mimetype=mimetype
    )

if __name__ == '__main__':
    print("Starting BrailleBook Pro Server at http://127.0.0.1:5050")
    app.run(debug=True, host='0.0.0.0', port=5050)

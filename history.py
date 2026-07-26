import os
import json
from datetime import datetime

history_base = '/tmp' if os.environ.get('VERCEL') else os.path.dirname(__file__)
HISTORY_FILE = os.path.join(history_base, 'history', 'history.json')

def ensure_history_dir():
    try:
        os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
        if not os.path.exists(HISTORY_FILE):
            with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
                json.dump([], f)
    except Exception as e:
        print(f"History dir warning: {e}")

def get_history():
    ensure_history_dir()
    try:
        with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return []

def add_history_item(original_text: str, braille_text: str, filename: str = None, lang: str = 'en', stats: dict = None):
    ensure_history_dir()
    history = get_history()
    
    item = {
        'id': len(history) + 1,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'filename': filename or 'Typed Text',
        'original_snippet': original_text[:120] + ('...' if len(original_text) > 120 else ''),
        'original_full': original_text,
        'braille_snippet': braille_text[:120] + ('...' if len(braille_text) > 120 else ''),
        'braille_full': braille_text,
        'language': lang.upper(),
        'char_count': stats.get('chars', len(original_text)) if stats else len(original_text),
        'word_count': stats.get('words', len(original_text.split())) if stats else len(original_text.split())
    }
    
    # Store most recent 50 history items
    history.insert(0, item)
    history = history[:50]
    
    try:
        with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Error writing history: {e}")
        
    return item

def clear_history():
    ensure_history_dir()
    try:
        with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
            json.dump([], f)
        return True
    except Exception:
        return False

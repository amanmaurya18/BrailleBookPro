try:
    from deep_translator import GoogleTranslator
    DEEP_TRANSLATOR_AVAILABLE = True
except ImportError:
    DEEP_TRANSLATOR_AVAILABLE = False

def translate_text(text: str, target_lang: str = 'en') -> str:
    """
    Translate text into target language ('en' or 'hi').
    """
    if not text.strip():
        return ""
        
    if not DEEP_TRANSLATOR_AVAILABLE:
        return text
        
    try:
        translated = GoogleTranslator(source='auto', target=target_lang).translate(text)
        return translated if translated else text
    except Exception as e:
        print(f"Translation error: {e}")
        return text

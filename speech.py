import os
import uuid

try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False

def generate_speech_audio(text: str, lang: str = 'en') -> str:
    """
    Generate downloadable audio file (MP3/WAV) from text.
    Returns filename in static/audio/.
    """
    if not text.strip():
        text = "No text provided for audio speech."

    base_dir = '/tmp' if os.environ.get('VERCEL') else os.path.dirname(__file__)
    audio_dir = os.path.join(base_dir, 'static', 'audio')
    try:
        os.makedirs(audio_dir, exist_ok=True)
    except Exception:
        pass
    filename = f"speech_{uuid.uuid4().hex[:8]}.mp3"
    filepath = os.path.join(audio_dir, filename)

    if GTTS_AVAILABLE:
        try:
            gtts_lang = 'hi' if lang == 'hi' else 'en'
            tts = gTTS(text=text, lang=gtts_lang, slow=False)
            tts.save(filepath)
            return filename
        except Exception as e:
            print(f"gTTS save error: {e}")

    # pyttsx3 Fallback
    try:
        import pyttsx3
        engine = pyttsx3.init()
        wav_filename = f"speech_{uuid.uuid4().hex[:8]}.wav"
        wav_filepath = os.path.join(audio_dir, wav_filename)
        engine.save_to_file(text, wav_filepath)
        engine.runAndWait()
        return wav_filename
    except Exception as e:
        print(f"TTS engine error: {e}")
        return ""

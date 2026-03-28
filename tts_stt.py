import speech_recognition as sr
import pyttsx3
import threading
from deep_translator import GoogleTranslator

# Language codes for Google TTS & recognition
LANG_CODES = {
    "en": "en-IN",
    "hi": "hi-IN",
    "mr": "mr-IN",
    "ta": "ta-IN",
    "te": "te-IN",
    "bn": "bn-IN"
}

recognizer = sr.Recognizer()
tts_engine = pyttsx3.init()

def configure_tts(language: str = "en"):
    """Set TTS voice properties"""
    tts_engine.setProperty('rate', 140)     # Slower = clearer for workers
    tts_engine.setProperty('volume', 1.0)
    voices = tts_engine.getProperty('voices')
    # Try to find a voice matching language
    for voice in voices:
        if language[:2] in voice.id.lower():
            tts_engine.setProperty('voice', voice.id)
            break

def speak(text: str, language: str = "en"):
    """Text-to-speech output"""
    def _speak():
        configure_tts(language)
        # Clean text — remove markdown formatting
        clean = text.replace('**','').replace('*','').replace('#','')
        tts_engine.say(clean)
        tts_engine.runAndWait()
    threading.Thread(target=_speak, daemon=True).start()

def listen(language: str = "en", timeout: int = 10) -> str:
    """Listen and transcribe speech"""
    lang_code = LANG_CODES.get(language, "en-IN")
    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            print(f"[STT] Listening in {language}...")
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=15)
        text = recognizer.recognize_google(audio, language=lang_code)
        print(f"[STT] Heard: {text}")
        return text
    except sr.WaitTimeoutError:
        return ""
    except sr.UnknownValueError:
        return ""
    except Exception as e:
        print(f"[STT] Error: {e}")
        return ""

def translate_to_english(text: str, source_lang: str) -> str:
    """Translate input to English for processing"""
    if source_lang == "en":
        return text
    try:
        return GoogleTranslator(source=source_lang, target='en').translate(text)
    except:
        return text
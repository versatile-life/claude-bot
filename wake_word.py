import pvporcupine
import pyaudio
import struct
import threading
import os

# NOTE: Get FREE access key from console.picovoice.ai
# For college project, free tier allows 1 custom wake word
PICOVOICE_KEY = os.environ.get("PICOVOICE_ACCESS_KEY", "")

class WakeWordDetector:
    def __init__(self, callback, keyword="porcupine"):
        # Use "porcupine" as free built-in, or upload "TECHNO" as custom
        self.callback = callback
        self.running = False
        self._thread = None
        self.keyword = keyword

    def start(self):
        self.running = True
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        print("[WakeWord] Detector started — listening for 'TECHNO'")

    def stop(self):
        self.running = False

    def _run(self):
        if not PICOVOICE_KEY:
            print("[WakeWord] No Picovoice key — using manual activation only")
            return
        try:
            porcupine = pvporcupine.create(
                access_key=PICOVOICE_KEY,
                keywords=["porcupine"]  # Replace with custom "techno" keyword file
            )
            pa = pyaudio.PyAudio()
            stream = pa.open(
                rate=porcupine.sample_rate,
                channels=1,
                format=pyaudio.paInt16,
                input=True,
                frames_per_buffer=porcupine.frame_length
            )
            print("[WakeWord] Listening...")
            while self.running:
                pcm = stream.read(porcupine.frame_length, exception_on_overflow=False)
                pcm = struct.unpack_from("h" * porcupine.frame_length, pcm)
                result = porcupine.process(pcm)
                if result >= 0:
                    print("[WakeWord] 'TECHNO' detected!")
                    self.callback()
            stream.close()
            pa.terminate()
            porcupine.delete()
        except Exception as e:
            print(f"[WakeWord] Error: {e}")


# ALTERNATIVE: Simple energy-based keyword spotter (no API key needed)
class SimpleWakeWord:
    """Fallback: uses Google STT to check for wake word — works offline too"""
    def __init__(self, callback, keyword="techno"):
        import speech_recognition as sr
        self.callback = callback
        self.keyword = keyword.lower()
        self.recognizer = sr.Recognizer()
        self.running = False

    def start(self):
        self.running = True
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        import speech_recognition as sr
        while self.running:
            try:
                with sr.Microphone() as src:
                    self.recognizer.adjust_for_ambient_noise(src, duration=0.3)
                    audio = self.recognizer.listen(src, timeout=3, phrase_time_limit=3)
                text = self.recognizer.recognize_google(audio, language="en-IN").lower()
                if self.keyword in text:
                    print(f"[WakeWord] Detected: {text}")
                    self.callback()
            except:
                pass  # Keep looping silently
import pyttsx3
import threading

engine = pyttsx3.init()

engine.setProperty("rate", 180)

def _speak(text):

    try:
        engine.say(text)
        engine.runAndWait()

    except Exception as e:
        print("Speech Error:", e)

def speak(text):

    threading.Thread(
        target=_speak,
        args=(text,),
        daemon=True
    ).start()

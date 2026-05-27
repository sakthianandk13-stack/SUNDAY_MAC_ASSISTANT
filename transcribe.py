import speech_recognition as sr
from faster_whisper import WhisperModel

model = WhisperModel("base")


def listen():
    recognizer = sr.Recognizer()

    with sr.Microphone() as source:
        print("Listening...")
        audio = recognizer.listen(source)

    with open("temp.wav", "wb") as f:
        f.write(audio.get_wav_data())

    segments, _ = model.transcribe("temp.wav")

    text = ""

    for segment in segments:
        text += segment.text

    return text.strip()

import speech_recognition as sr
from faster_whisper import WhisperModel

model = WhisperModel("base")

recognizer = sr.Recognizer()

try:
    with sr.Microphone() as source:
        print("Adjusting for ambient noise...")
        recognizer.adjust_for_ambient_noise(source, duration=1)

        print("Speak something...")
        audio = recognizer.listen(source)

    print("Saving audio...")

    with open("temp.wav", "wb") as f:
        f.write(audio.get_wav_data())

    print("Transcribing locally with Whisper...")

    segments, info = model.transcribe("temp.wav")

    text = ""

    for segment in segments:
        text += segment.text

    print("You said:", text)

except Exception as e:
    print("Error:", repr(e))

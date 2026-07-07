import customtkinter as ctk
import threading
import queue
import numpy as np
import sounddevice as sd
import speech_recognition as sr
import pyttsx3
import ollama
import webbrowser
import subprocess
import time

from openwakeword.model import Model
from faster_whisper import WhisperModel

from smart_vision import analyze_screen


# =====================================================
# GUI
# =====================================================

ctk.set_appearance_mode("dark")

app = ctk.CTk()

app.geometry("1100x750")

app.title("PROJECT SPYDER")


# =====================================================
# GUI ELEMENTS
# =====================================================

title = ctk.CTkLabel(
    app,
    text="PROJECT SPYDER",
    font=("Arial", 38, "bold")
)

title.pack(pady=20)


status_label = ctk.CTkLabel(
    app,
    text="Starting...",
    font=("Arial", 22)
)

status_label.pack(pady=10)


wake_label = ctk.CTkLabel(
    app,
    text="Wake Score: 0.00",
    font=("Arial", 18)
)

wake_label.pack(pady=5)


output_box = ctk.CTkTextbox(
    app,
    width=900,
    height=450,
    font=("Arial", 16)
)

output_box.pack(pady=20)


# =====================================================
# TEXT TO SPEECH
# =====================================================

engine = pyttsx3.init()

engine.setProperty("rate", 180)


def speak(text):

    output_box.insert(
        "end",
        f"\nSpyder: {text}\n"
    )

    output_box.see("end")

    engine.stop()

    engine.say(text)

    engine.runAndWait()


# =====================================================
# AI
# =====================================================

def ask_ai(prompt):

    try:

        response = ollama.chat(

            model="qwen2.5:3b",

            messages=[

                {
                    "role": "system",

                    "content":
                    """
                    நீ Project Spyder என்ற AI assistant.

                    நீ எப்போதும் Tanglish/Tamil style-ல் பேச வேண்டும்.

                    Examples:

                    "Opening Chrome"
                    -> "Chrome open panren professor"

                    "Searching Google"
                    -> "Google la search panren professor"

                    "I understand"
                    -> "Purinjidhu professor"

                    "Your name is Sakthi"
                    -> "Ungaloda peru Sakthi professor"

                    Short-ah,
                    natural-ah,
                    cool-ah,
                    Jarvis madhiri reply pannanum.

                    Always reply in Tamil/Tanglish style.
                    """
                },

                {
                    "role": "user",
                    "content": prompt
                }

            ]
        )

        return response["message"]["content"]

    except Exception as e:

        return f"AI Error: {e}"


# =====================================================
# MEMORY
# =====================================================

memory = {}


# =====================================================
# COMMANDS
# =====================================================

def handle_command(command):

    command = command.lower()

    # =================================================
    # MEMORY
    # =================================================

    if (
        "remember my name is" in command
        or "en peru" in command
    ):

        if "remember my name is" in command:

            name = command.replace(
                "remember my name is",
                ""
            ).strip()

        else:

            name = command.replace(
                "en peru",
                ""
            ).replace(
                "nu remember pannu",
                ""
            ).strip()

        memory["name"] = name

        return f"Sari professor, unga peru {name} nu remember panniten"

    # =================================================

    if (
        "what is my name" in command
        or "en peru enna" in command
    ):

        if "name" in memory:

            return f"Ungaloda peru {memory['name']} professor"

        return "Ungaloda peru enaku theriyala professor"

    # =================================================
    # SCREEN ANALYSIS
    # =================================================

    if (

        "analyze screen" in command
        or "analyze chart" in command
        or "what is on my screen" in command

        or "screen analyse pannu" in command
        or "chart analyse pannu" in command
        or "screen la enna iruku" in command
        or "chart la enna iruku" in command

    ):

        result = analyze_screen()

        return f"Professor, {result}"

    # =================================================
    # OPEN APPS
    # =================================================

    if (
        "open chrome" in command
        or "chrome open pannu" in command
        or "chrome ah open pannu" in command
    ):

        subprocess.Popen(
            ["open", "-a", "Google Chrome"]
        )

        return "Chrome open panren professor"

    # =================================================

    if (
        "open youtube" in command
        or "youtube open pannu" in command
    ):

        webbrowser.open(
            "https://youtube.com"
        )

        return "YouTube open panren professor"

    # =================================================

    if (
        "open google" in command
        or "google open pannu" in command
    ):

        webbrowser.open(
            "https://google.com"
        )

        return "Google open panren professor"

    # =================================================

    if (
        "open tradingview" in command
        or "tradingview open pannu" in command
    ):

        webbrowser.open(
            "https://tradingview.com"
        )

        return "TradingView open panren professor"

    # =================================================
    # GOOGLE SEARCH
    # =================================================

    if (
        "search" in command
        or "google la search pannu" in command
    ):

        query = command

        query = query.replace(
            "search",
            ""
        )

        query = query.replace(
            "google la search pannu",
            ""
        )

        query = query.strip()

        if query:

            webbrowser.open(
                f"https://www.google.com/search?q={query}"
            )

            return f"{query} ah Google la search panren professor"

    # =================================================
    # EXIT
    # =================================================

    if (

        "shutdown" in command
        or "stop" in command
        or "bye" in command
        or "close" in command

        or "off aagiru" in command
        or "close pannu" in command
        or "shutdown pannu" in command

    ):

        speak("Project Spyder shutdown aaguthu professor")

        app.destroy()

        return "Closing"

    # =================================================
    # DEFAULT AI
    # =================================================

    return ask_ai(command)


# =====================================================
# SPEECH RECOGNITION
# =====================================================

recognizer = sr.Recognizer()

recognizer.energy_threshold = 1500


# =====================================================
# LOAD WHISPER
# =====================================================

status_label.configure(
    text="Loading Whisper..."
)

whisper_model = WhisperModel(
    "small",
    compute_type="int8"
)


# =====================================================
# LOAD WAKEWORD
# =====================================================

status_label.configure(
    text="Loading Wakeword..."
)

owwModel = Model(
    wakeword_models=["hey_jarvis"]
)


# =====================================================
# AUDIO
# =====================================================

audio_queue = queue.Queue()


def audio_callback(

    indata,
    frames,
    time_info,
    status

):

    audio = np.frombuffer(
        indata,
        dtype=np.int16
    )

    audio = audio.flatten()

    audio_queue.put(audio)


# =====================================================
# MAIN ASSISTANT LOOP
# =====================================================

def assistant_loop():

    status_label.configure(
        text="Waiting for wake word..."
    )

    with sd.InputStream(

        channels=1,
        samplerate=16000,
        blocksize=1280,
        dtype=np.int16,
        callback=audio_callback

    ):

        while True:

            audio = audio_queue.get()

            prediction = owwModel.predict(
                audio
            )

            score = prediction["hey_jarvis"]

            wake_label.configure(
                text=f"Wake Score: {score:.2f}"
            )

            if score > 0.50:

                status_label.configure(
                    text="Wake word detected"
                )

                speak("Sollunga Professor")

                try:

                    with sr.Microphone() as source:

                        status_label.configure(
                            text="Listening..."
                        )

                        recognizer.adjust_for_ambient_noise(
                            source,
                            duration=0.5
                        )

                        audio = recognizer.listen(
                            source,
                            timeout=8,
                            phrase_time_limit=10
                        )

                    status_label.configure(
                        text="Transcribing..."
                    )

                    with open(
                        "command.wav",
                        "wb"
                    ) as f:

                        f.write(
                            audio.get_wav_data()
                        )

                    segments, _ = whisper_model.transcribe(

                        "command.wav",

                        language="ta"
                    )

                    command = ""

                    for segment in segments:

                        command += segment.text

                    command = command.strip()

                    output_box.insert(
                        "end",
                        f"\nYou: {command}\n"
                    )

                    output_box.see("end")

                    if not command:

                        continue

                    response = handle_command(
                        command
                    )

                    speak(response)

                    status_label.configure(
                        text="Waiting for wake word..."
                    )

                except Exception as e:

                    output_box.insert(
                        "end",
                        f"\nError: {e}\n"
                    )

            time.sleep(0.05)


# =====================================================
# EXIT BUTTON
# =====================================================

exit_button = ctk.CTkButton(

    app,

    text="EXIT",

    width=200,

    height=60,

    font=("Arial", 22, "bold"),

    fg_color="red",

    command=app.destroy

)

exit_button.pack(pady=20)


# =====================================================
# START THREAD
# =====================================================

threading.Thread(

    target=assistant_loop,

    daemon=True

).start()


# =====================================================
# START GUI
# =====================================================

app.mainloop()
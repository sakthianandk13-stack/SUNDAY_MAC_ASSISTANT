import time
import queue
import numpy as np
import sounddevice as sd
import speech_recognition as sr
import pyttsx3
import pyautogui
import webbrowser
import subprocess
import ollama

from openwakeword.model import Model
from faster_whisper import WhisperModel

from smart_vision import analyze_screen


# =====================================================
# TEXT TO SPEECH
# =====================================================

engine = pyttsx3.init()

engine.setProperty("rate", 185)


def speak(text):

    print(f"\nSpyder: {text}")

    engine.stop()

    engine.say(text)

    engine.runAndWait()


# =====================================================
# SPEECH RECOGNITION
# =====================================================

recognizer = sr.Recognizer()

recognizer.energy_threshold = 1500

recognizer.dynamic_energy_threshold = True


# =====================================================
# WHISPER MODEL
# =====================================================

print("Loading Whisper model...")

whisper_model = WhisperModel(
    "base",
    compute_type="int8"
)


# =====================================================
# WAKEWORD MODEL
# =====================================================

print("Loading wakeword model...")

owwModel = Model(
    wakeword_models=["hey_jarvis"]
)


# =====================================================
# AUDIO QUEUE
# =====================================================

audio_queue = queue.Queue()


# =====================================================
# AUDIO CALLBACK
# =====================================================

def audio_callback(indata, frames, time_info, status):

    audio = np.frombuffer(
        indata,
        dtype=np.int16
    )

    audio = audio.flatten()

    audio_queue.put(audio)


# =====================================================
# MEMORY
# =====================================================

memory = {}


# =====================================================
# OLLAMA AI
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
                    You are Project Spyder,
                    an advanced AI assistant.

                    Keep answers short,
                    natural,
                    intelligent,
                    and voice-friendly.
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

        return f"AI error: {e}"


# =====================================================
# SYSTEM FUNCTIONS
# =====================================================

def open_application(app_name):

    try:

        subprocess.Popen(
            ["open", "-a", app_name]
        )

        return f"Opening {app_name}"

    except:

        return "Failed to open application"


def open_website(url):

    webbrowser.open(url)

    return "Opening website"


def search_google(query):

    webbrowser.open(
        f"https://google.com/search?q={query}"
    )

    return f"Searching Google for {query}"


def search_youtube(query):

    webbrowser.open(
        f"https://youtube.com/results?search_query={query}"
    )

    return f"Searching YouTube for {query}"


# =====================================================
# ACTION HANDLER
# =====================================================

def handle_action(command):

    command = command.lower()

    # -------------------------------------------------
    # MEMORY
    # -------------------------------------------------

    if "remember my name is" in command:

        name = (
            command
            .replace(
                "remember my name is",
                ""
            )
            .strip()
        )

        memory["name"] = name

        return (
            f"I will remember that your name is {name}"
        )

    if (
        "what is my name" in command
        or "who am i" in command
    ):

        if "name" in memory:

            return (
                f"Your name is {memory['name']}"
            )

        return (
            "I do not know your name yet."
        )

    # -------------------------------------------------
    # SCREEN ANALYSIS
    # -------------------------------------------------

    if (
        "analyze screen" in command
        or "analyze chart" in command
        or "what is on my screen" in command
        or "what's on my screen" in command
    ):

        return analyze_screen()

    # -------------------------------------------------
    # OPEN APPS
    # -------------------------------------------------

    if "open chrome" in command:

        return open_application(
            "Google Chrome"
        )

    if "open terminal" in command:

        return open_application(
            "Terminal"
        )

    if "open finder" in command:

        return open_application(
            "Finder"
        )

    # -------------------------------------------------
    # OPEN WEBSITES
    # -------------------------------------------------

    if "open youtube" in command:

        return open_website(
            "https://youtube.com"
        )

    if "open google" in command:

        return open_website(
            "https://google.com"
        )

    if "open tradingview" in command:

        return open_website(
            "https://tradingview.com"
        )

    # -------------------------------------------------
    # SEARCH
    # -------------------------------------------------

    if command.startswith("search google"):

        query = (
            command
            .replace(
                "search google",
                ""
            )
            .strip()
        )

        return search_google(query)

    if command.startswith("search youtube"):

        query = (
            command
            .replace(
                "search youtube",
                ""
            )
            .strip()
        )

        return search_youtube(query)

    # -------------------------------------------------
    # AUTOMATION
    # -------------------------------------------------

    if "scroll down" in command:

        pyautogui.scroll(-800)

        return "Scrolling down"

    if "scroll up" in command:

        pyautogui.scroll(800)

        return "Scrolling up"

    if command == "click":

        pyautogui.click()

        return "Clicked"

    if "double click" in command:

        pyautogui.doubleClick()

        return "Double clicked"

    if "right click" in command:

        pyautogui.rightClick()

        return "Right clicked"

    if "copy" in command:

        pyautogui.hotkey(
            "command",
            "c"
        )

        return "Copied"

    if "paste" in command:

        pyautogui.hotkey(
            "command",
            "v"
        )

        return "Pasted"

    if "select all" in command:

        pyautogui.hotkey(
            "command",
            "a"
        )

        return "Selected all"

    if command.startswith("type"):

        text = (
            command
            .replace(
                "type",
                ""
            )
            .strip()
        )

        pyautogui.write(text)

        return f"Typed {text}"

    return None


# =====================================================
# MAIN PROGRAM
# =====================================================

print("\nPROJECT SPYDER ONLINE")


try:

    with sd.InputStream(

        channels=1,
        samplerate=16000,
        blocksize=1280,
        dtype=np.int16,
        callback=audio_callback

    ):

        print(
            "\nWaiting for wake word..."
        )

        while True:

            audio = audio_queue.get()

            prediction = owwModel.predict(
                audio
            )

            score = prediction[
                "hey_jarvis"
            ]

            print(
                f"Wake score: {score:.2f}",
                end="\r"
            )

            # =============================================
            # WAKE DETECTED
            # =============================================

            if score > 0.50:

                print(
                    "\n\nWake word detected!"
                )

                speak("Yes Professor")

                # =========================================
                # CONVERSATION MODE
                # =========================================

                while True:

                    try:

                        with sr.Microphone() as source:

                            print(
                                "\nListening..."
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

                        print(
                            "Transcribing..."
                        )

                        with open(
                            "command.wav",
                            "wb"
                        ) as f:

                            f.write(
                                audio.get_wav_data()
                            )

                        segments, _ = whisper_model.transcribe(
                            "command.wav"
                        )

                        command = ""

                        for segment in segments:

                            command += segment.text

                        command = (
                            command
                            .strip()
                        )

                        print(
                            f"\nYou: {command}"
                        )

                        # =================================
                        # EMPTY SPEECH
                        # =================================

                        if not command.strip():

                            print(
                                "No speech detected"
                            )

                            continue

                        lower_command = (
                            command.lower()
                        )

                        # =================================
                        # EXIT COMMANDS
                        # =================================

                        exit_words = [

                            "exit",
                            "quit",
                            "shutdown",
                            "shut down",
                            "stop spyder",
                            "stop spider",
                            "close",
                            "terminate",
                            "power off",
                            "goodbye",
                            "bye"

                        ]

                        if any(
                            word in lower_command
                            for word in exit_words
                        ):

                            speak(
                                "Shutting down Project Spyder."
                            )

                            engine.stop()

                            raise SystemExit

                        # =================================
                        # STANDBY MODE
                        # =================================

                        standby_words = [

                            "go to sleep",
                            "sleep mode",
                            "stop listening",
                            "standby"

                        ]

                        if any(
                            word in lower_command
                            for word in standby_words
                        ):

                            speak(
                                "Returning to standby mode."
                            )

                            print(
                                "\nWaiting for wake word..."
                            )

                            break

                        # =================================
                        # ACTIONS
                        # =================================

                        response = handle_action(
                            lower_command
                        )

                        # =================================
                        # AI FALLBACK
                        # =================================

                        if response is None:

                            response = ask_ai(
                                lower_command
                            )

                        speak(response)

                    except sr.WaitTimeoutError:

                        print(
                            "\nListening timeout..."
                        )

                        continue

                    except KeyboardInterrupt:

                        raise SystemExit

                    except Exception as e:

                        print(
                            f"\nError: {e}"
                        )

            time.sleep(0.05)

except KeyboardInterrupt:

    print(
        "\n\nPROJECT SPYDER OFFLINE"
    )

from actions.apps import open_application
from memory_manager import (
    load_memory,
    save_memory
)
from router import route_command
import customtkinter as ctk
import threading
import queue
import numpy as np
import sounddevice as sd
import speech_recognition as sr
import ollama
import webbrowser
import subprocess
import time
import os
import re

from faster_whisper import WhisperModel

# smart_vision is imported lazily to avoid slow torch/easyocr loading at startup


# =========================================================
# GUI
# =========================================================

ctk.set_appearance_mode("dark")

app = ctk.CTk()

app.geometry("1100x750")

app.title("PROJECT SPYDER")


# =========================================================
# TITLE
# =========================================================

title = ctk.CTkLabel(

    app,

    text="PROJECT SPYDER",

    font=("Arial", 38, "bold")

)

title.pack(pady=20)


# =========================================================
# STATUS
# =========================================================

status_label = ctk.CTkLabel(

    app,

    text="Starting...",

    font=("Arial", 22)

)

status_label.pack(pady=10)


# =========================================================
# WAKE SCORE
# =========================================================

wake_label = ctk.CTkLabel(

    app,

    text="Wake Score: 0.00",

    font=("Arial", 18)

)

wake_label.pack(pady=5)


# =========================================================
# OUTPUT BOX
# =========================================================

output_box = ctk.CTkTextbox(

    app,

    width=900,

    height=450,

    font=("Arial", 16)

)

output_box.pack(pady=20)


# =========================================================
# TEXT TO SPEECH
# =========================================================

active_tts_process = None

def stop_speaking():
    global active_tts_process
    if active_tts_process and active_tts_process.poll() is None:
        try:
            active_tts_process.terminate()
            active_tts_process.wait(timeout=1.0)
        except Exception:
            try:
                active_tts_process.kill()
            except Exception:
                pass
        active_tts_process = None
        return True
    return False

def wait_for_speech():
    global active_tts_process
    if active_tts_process and active_tts_process.poll() is None:
        try:
            active_tts_process.wait()
        except Exception:
            pass

def speak(text):
    global active_tts_process
    stop_speaking()

    print(f"\nSPYDER: {text}\n")

    output_box.insert(
        "end",
        f"\nSpyder: {text}\n"
    )

    output_box.see("end")

    try:
        active_tts_process = subprocess.Popen([
            "say",
            text
        ])

    except Exception as e:

        print("TTS Error:", e)
# =========================================================
# AI
# =========================================================

def ask_ai(prompt):

    try:

        response = ollama.chat(

            model="qwen2.5:7b",

            messages=[

                {
                    "role": "system",

                    "content":
"""
You are Project Spyder.

Owner: Sakthi Anand.

You are a Tamil AI assistant.

IMPORTANT RULES:

1. ALWAYS respond in English or Tanglish only.
2. NEVER respond in Hindi.
3. NEVER respond in Chinese.
4. NEVER respond in Japanese.
5. NEVER respond in any language other than English or Tanglish.
6. If user speaks Tanglish, reply in Tanglish.
7. If user speaks English, reply in English.
8. Keep replies short and conversational.
9. Explain technical topics in simple words.

Examples:

User: bitcoin na ena
Assistant: Bitcoin oru digital currency professor.

User: flask routing na ena
Assistant: Flask la URL ah function oda connect panrathu routing professor.

User: chrome open pannu
Assistant: Chrome open panren professor.

User: what is bitcoin
Assistant: Bitcoin is a digital currency professor.

Never use Chinese characters.
Never use Hindi script.
Never translate into other languages.
"""
                },

                {
                    "role": "user",
                    "content": prompt
                }

            ]
        )

        return response["message"]["content"]

    except:

        return "AI response error professor"


# =========================================================
# MEMORY
# ========================================================

memory = load_memory()


# =========================================================
# COMMAND HANDLER
# =========================================================

def handle_command(command):

    command = command.lower().strip()

    # Apply Tanglish normalization so commands like "edu screenshot",
    # "screenshot bin la podu" etc. are translated to English first
    from router import normalize_tanglish
    command = normalize_tanglish(command)

    # =====================================================
    # ROUTER (System Actions)
    # =====================================================
    route_res = route_command(command)
    if route_res is not None:
        return route_res

    # =====================================================
    # MEMORY
    # =====================================================

    if "remember" in command and "name" in command:

        try:

            name = command.split("is")[-1].strip()

            memory["name"] = name

            save_memory(memory)

            return f"Okay professor, unga peru {name} nu remember panniten"

        except:

            return "Name remember panna mudiyala professor"

    # =====================================================

    if (
        "my name" in command
        or "en peru" in command
    ):

        if "name" in memory:

            return f"Ungaloda peru {memory['name']} professor"

        return "Enaku unga peru theriyala professor"

    # =====================================================
    # CHROME
    # =====================================================

    if (
        "chrome" in command
        and (
            "open" in command
            or "start" in command
            or "launch" in command
        )
    ):

        try:

            subprocess.run(
                ["open", "-a", "Google Chrome"]
            )

            return "Chrome open panren professor"

        except:

            return "Chrome open panna mudiyala professor"

    # =====================================================
    # GOOGLE
    # =====================================================

    if (
        "google" in command
        and "open" in command
    ):

        webbrowser.open(
            "https://google.com"
        )

        return "Google open panren professor"

    # =====================================================
    # YOUTUBE
    # =====================================================

    if (
        "youtube" in command
        and "open" in command
    ):

        webbrowser.open(
            "https://youtube.com"
        )

        return "YouTube open panren professor"

    # =====================================================
    # TRADINGVIEW
    # =====================================================

    if (
        "tradingview" in command
        and "open" in command
    ):

        webbrowser.open(
            "https://tradingview.com"
        )

        return "TradingView open panren professor"

    # =====================================================
    # GOOGLE SEARCH
    # =====================================================

    if (
        "search" in command
        or (
            "google" in command
            and "open" not in command
        )
    ):

        query = command

        remove_words = [

            "search",
            "google",
            "la",
            "pannu",
            "open"

        ]

        for word in remove_words:

            query = query.replace(word, "")

        query = query.strip()

        if len(query) > 1:

            webbrowser.open(

                f"https://www.google.com/search?q={query}"

            )

            return f"{query} ah search panren professor"

    # =====================================================
    # CLICK ON SCREEN
    # =====================================================
    if "click" in command:
        target = command.replace("click", "").strip()
        if target:
            try:
                from smart_vision import click_text_on_screen
                return click_text_on_screen(target)
            except Exception as e:
                return "Click panna mudiyala professor"

    # =====================================================
    # FIND ON SCREEN
    # =====================================================
    if "find" in command and "screen" not in command:
        target = command.replace("find", "").strip()
        if target:
            try:
                from smart_vision import find_text_on_screen
                coords = find_text_on_screen(target)
                if coords:
                    return f"Found {target} at coordinates {coords[0]} and {coords[1]} professor."
                return f"Could not find {target} on screen professor."
            except Exception as e:
                return "Find panna mudiyala professor"

    # =====================================================
    # FINANCIAL PRICES
    # =====================================================
    if any(keyword in command for keyword in ["price of", "how much is", "stock price of"]):
        target = command
        for keyword in ["price of", "how much is", "stock price of", "what is the", "tell me"]:
            target = target.replace(keyword, "")
        target = target.strip()
        
        ticker_map = {
            "bitcoin": "BTC-USD",
            "ethereum": "ETH-USD",
            "apple": "AAPL",
            "microsoft": "MSFT",
            "google": "GOOGL",
            "tesla": "TSLA",
            "gold": "GC=F",
            "crude oil": "CL=F",
        }
        ticker = ticker_map.get(target, target.upper())
        try:
            from smart_vision import get_financial_price
            return get_financial_price(ticker)
        except Exception as e:
            return f"Failed to retrieve price for {target} professor."

    # =====================================================
    # SCREEN / CHART ANALYSIS
    # =====================================================

    if (

        "screen" in command
        or "chart" in command
        or "analyze" in command
        or "analyse" in command

    ):

        try:

            from smart_vision import analyze_screen
            result = analyze_screen()

            return f"Professor, {result}"

        except:

            return "Analyze panna mudiyala professor"

    # =====================================================
    # SHUTDOWN
    # =====================================================

    if (

        "shutdown" in command
        or "stop" in command
        or "bye" in command
        or "exit" in command
        or "close" in command

    ):

        speak("Project Spyder shutdown aaguthu professor")

        os._exit(0)
    # =====================================================
    # DYNAMIC APP LAUNCHER
    # =====================================================

    if (
        "open" in command
        or "launch" in command
    ):

        app_name = command

        remove_words = [
            "open",
            "launch",
            "start",
            "pannu",
            "professor"
        ]

        for word in remove_words:
            app_name = app_name.replace(word, "")

        app_name = app_name.strip().title()

        if len(app_name) > 1:
            return open_application(app_name)

    # =====================================================
    # DEFAULT AI
    # =====================================================

    return ask_ai(command)


# =========================================================
# SPEECH RECOGNITION
# =========================================================

# --- Wake word recognizer: fast, short chunks ---
# Low pause_threshold so it doesn't wait long after speech ends
wake_recognizer = sr.Recognizer()
wake_recognizer.dynamic_energy_threshold = True
wake_recognizer.energy_threshold = 400        # More sensitive - picks up quieter speech
wake_recognizer.pause_threshold = 0.6         # Slightly more tolerant pause
wake_recognizer.non_speaking_duration = 0.3

# --- Command recognizer: waits for full sentence ---
# Higher pause_threshold so user can finish speaking before it stops
recognizer = sr.Recognizer()
recognizer.dynamic_energy_threshold = True
recognizer.energy_threshold = 400
recognizer.pause_threshold = 1.5        # Wait 1.5s of silence before stopping
recognizer.non_speaking_duration = 0.8  # More forgiving mid-sentence gaps


# =========================================================
# WAKE WORD CONFIG
# =========================================================

WAKE_WORDS = [
    # Correct forms
    "jarvis", "hey jarvis",
    # Common Whisper mishearings
    "jarves", "javis", "jarbus", "jarvus", "jarvas", "jarvis",
    "travis", "hey travis",
    "service", "hey service",
    "joe vis", "jovis",
    "dallas", "hey dallas",        # observed mishearing
    "doris", "hey doris",          # observed mishearing
    "alice", "hey alice", "heads alice",  # observed mishearing
    "davis", "hey davis",
    "dennis", "hey dennis",
    "paris", "hey paris",
    "boris", "hey boris",
    "harris", "hey harris",
    "darvis", "hey darvis",
    "gervis", "hey gervis",
    "jervis", "hey jervis",
    "nervous", "hey nervous",
    "harvest", "hey harvest",
    "larvis", "hey larvis",
    "charvis", "hey charvis",
    "hey jess", "jess",
    "hey jazz", "jazz",
    "zavis", "hey zavis",
    "zawis", "hey zawis",
    "xarus", "hey xarus",
    "devils", "hey devils",
    "whis", "heads out whis",
    "joe's", "hey joe's",
    "joeis", "hey joeis",
    "driving", "hey driving",
    "job is", "hey job is",
    "java", "hey java",
    "jar", "hey jar",
]
CHUNK_DURATION = 2  # seconds of audio per wake word check
SAMPLE_RATE = 16000

whisper_model = None  # Will be loaded in background thread

# Additional wake word regex patterns (compiled for fast matching)
WAKE_EXTRA_PATTERNS = [
    # Handles "jarvis" appearing anywhere in short utterances
    r'\bjarvis\b', r'\bhey\s+jarvis\b',
]


# =========================================================
# MAIN ASSISTANT LOOP
# =========================================================

def assistant_loop():

    global whisper_model

    # =====================================================
    # Load Whisper model in background (GUI stays responsive)
    # =====================================================

    status_label.configure(
        text="Loading Whisper Model... Please wait."
    )

    print("Loading Whisper model (base — fast)...")

    whisper_model = WhisperModel(
        "base",
        compute_type="int8"
    )

    print("Whisper model loaded!")
    print("Wake word detector ready — Say 'Hey Jarvis' or 'Jarvis' to activate...")

    status_label.configure(
        text="Calibrating microphone..."
    )
    try:
        with sr.Microphone() as source:
            # Calibrate both recognizers for ambient noise
            wake_recognizer.adjust_for_ambient_noise(source, duration=1.0)
            recognizer.energy_threshold = wake_recognizer.energy_threshold
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
    except Exception as e:
        print("Calibrate error:", e)

    is_awake = False

    while True:

        try:
            if is_awake:
                status_label.configure(
                    text="Listening for command..."
                )
                wake_label.configure(
                    text="Always Listening Mode"
                )
            else:
                status_label.configure(
                    text="Say 'Hey Jarvis' to wake up..."
                )
                wake_label.configure(
                    text="Sleeping / Standby Mode"
                )

            # Use a shorter chunk and faster recognizer when listening for wake word
            # Use the full command recognizer (longer pause_threshold) for commands
            if not is_awake:
                with sr.Microphone() as source:
                    audio_data = wake_recognizer.listen(
                        source,
                        timeout=None,
                        phrase_time_limit=4  # "Hey Jarvis" — give 4s to avoid cutting off
                    )
            else:
                with sr.Microphone() as source:
                    audio_data = recognizer.listen(
                        source,
                        timeout=None,
                        phrase_time_limit=15  # Give user up to 15s to finish command
                    )

            status_label.configure(
                text="Transcribing..."
            )

            with open("command.wav", "wb") as f:
                f.write(audio_data.get_wav_data())

            # Use beam_size=1 (greedy) for wake word → instant
            # Use beam_size=3 for commands → accurate but still fast
            current_beam = 1 if not is_awake else 3

            segments, info = whisper_model.transcribe(
                "command.wav",
                language="en",
                beam_size=current_beam,
                vad_filter=True,
                vad_parameters=dict(
                    min_silence_duration_ms=300,
                    speech_pad_ms=500,
                    threshold=0.35,
                ),
                condition_on_previous_text=False
            )

            command = ""
            for segment in segments:
                # Skip segments where Whisper is not confident there's speech
                if segment.no_speech_prob > 0.6:
                    continue
                command += segment.text
            command = command.strip()

            # Skip empty or too-short transcriptions
            if len(command) < 2:
                continue

            # Detect hallucinated repetitive output (e.g. "mute, mute, mute, mute")
            words = command.lower().split()
            if len(words) > 4:
                unique_words = set(w.strip(',.!?') for w in words)
                if len(unique_words) <= 3:
                    print(f"[Hallucination filtered]: '{command}'")
                    continue

            # Apply corrections (Whisper mishearings + Tanglish)
            corrections = {
                # Wake word corrections
                "dallas": "jarvis", "doris": "jarvis", "alice": "jarvis",
                "davis": "jarvis", "dennis": "jarvis", "paris": "jarvis",
                "boris": "jarvis", "harris": "jarvis", "darvis": "jarvis",
                "gervis": "jarvis", "jervis": "jarvis", "nervous": "jarvis",
                "harvest": "jarvis", "larvis": "jarvis", "charvis": "jarvis",
                "jarves": "jarvis", "javis": "jarvis", "jarvus": "jarvis",
                "jarvas": "jarvis", "jarbus": "jarvis",
                "zavis": "jarvis", "zawis": "jarvis", "xarus": "jarvis",
                "devils": "jarvis", "heads out whis": "hey jarvis",
                "heads out, whis": "hey jarvis", "whis": "jarvis",
                "joe's": "jarvis", "joeis": "jarvis", "driving": "jarvis",
                "job is": "jarvis", "java": "jarvis", "jar": "jarvis",
                # Tanglish action words
                "edu screenshot": "take screenshot",
                "eduthu screenshot": "take screenshot",
                "screenshot edu": "take screenshot",
                "screenshot eduthu": "take screenshot",
                # App / website corrections
                "gugel": "google", "goggle": "google",
                "crome": "chrome", "krom": "chrome",
                "you tube": "youtube", "trading view": "tradingview",
                # System command corrections
                "walume": "volume", "bolume": "volume", "volum": "volume",
                "walum": "volume", "valom": "volume",
                "brightnes": "brightness", "brighness": "brightness",
                "brigtness": "brightness", "brighteness": "brightness",
                "screenshut": "screenshot", "screnshot": "screenshot",
                "screen shut": "screenshot", "screen shot": "screenshot",
                "increse": "increase", "increese": "increase",
                "decrese": "decrease", "decreese": "decrease",
                "meut": "mute", "mew": "mute", "meute": "mute",
                "unmew": "unmute", "unmeut": "unmute",
                "analize": "analyze", "analyse": "analyze",
                "blu tooth": "bluetooth", "blue tooth": "bluetooth",
                "wi fi": "wifi", "why fi": "wifi",
                "dark mold": "dark mode", "doc mode": "dark mode",
            }

            # Lowercase the command and clean basic punctuation for robust comparison
            command = command.lower().strip()
            for char in [".", ",", "!", "?", "-", ";", ":"]:
                command = command.replace(char, "")
            command = command.strip()

            for wrong, right in corrections.items():
                command = re.sub(r'\b' + re.escape(wrong) + r'\b', right, command)

            if len(command) < 2:
                continue

            command_lower = command

            if not is_awake:
                # Check for wake word
                wake_detected = any(w in command_lower for w in WAKE_WORDS) or "wake up" in command_lower
                if wake_detected:
                    print(f"\n*** WAKE WORD DETECTED: '{command}' ***\n")
                    is_awake = True
                    speak("Yes Professor")
                    wait_for_speech()
                else:
                    print(f"[Standby Mode - Ignored]: '{command}'")
            else:
                # Check for sleep command
                sleep_detected = any(s in command_lower for s in ["go to sleep", "sleep now", "goodbye", "bye", "exit system"])
                if sleep_detected:
                    print(f"\n*** GOING TO SLEEP ***\n")
                    is_awake = False
                    speak("Going to sleep professor")
                    wait_for_speech()
                else:
                    print(f"\nRAW COMMAND: {command}\n")

                    output_box.insert(
                        "end",
                        f"\nYou: {command}\n"
                    )
                    output_box.see("end")

                    response = handle_command(command)
                    speak(response)
                    wait_for_speech()

        except Exception as e:
            output_box.insert(
                "end",
                f"\nLoop Error: {e}\n"
            )
            output_box.see("end")


# =========================================================
# EXIT BUTTON
# =========================================================

exit_button = ctk.CTkButton(

    app,

    text="EXIT",

    width=200,

    height=60,

    font=("Arial", 22, "bold"),

    fg_color="red",

    command=lambda: os._exit(0)

)

exit_button.pack(pady=20)


# =========================================================
# START THREAD
# =========================================================

threading.Thread(

    target=assistant_loop,

    daemon=True

).start()


# =========================================================
# START GUI
# =========================================================

app.mainloop()

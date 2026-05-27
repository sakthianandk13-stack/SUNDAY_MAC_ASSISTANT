import customtkinter as ctk
import threading
import time
import speech_recognition as sr
import pyttsx3
import ollama

from smart_vision import analyze_screen


# =====================================================
# WINDOW
# =====================================================

ctk.set_appearance_mode("dark")

ctk.set_default_color_theme("blue")

app = ctk.CTk()

app.geometry("1000x700")

app.title("PROJECT SPYDER")


# =====================================================
# TTS
# =====================================================

engine = pyttsx3.init()

engine.setProperty("rate", 185)


def speak(text):

    response_box.insert(
        "end",
        f"\nSpyder: {text}\n"
    )

    response_box.see("end")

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
                    You are Project Spyder,
                    an advanced AI assistant.

                    Keep responses short,
                    intelligent,
                    and natural.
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
# COMMAND HANDLER
# =====================================================

def process_command(command):

    command = command.lower()

    if (
        "analyze screen" in command
        or "what is on my screen" in command
        or "analyze chart" in command
    ):

        return analyze_screen()

    if "open youtube" in command:

        import webbrowser

        webbrowser.open(
            "https://youtube.com"
        )

        return "Opening YouTube"

    if "open google" in command:

        import webbrowser

        webbrowser.open(
            "https://google.com"
        )

        return "Opening Google"

    return ask_ai(command)


# =====================================================
# LISTEN FUNCTION
# =====================================================

recognizer = sr.Recognizer()


def listen():

    status_label.configure(
        text="Listening..."
    )

    try:

        with sr.Microphone() as source:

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
            text="Processing..."
        )

        command = recognizer.recognize_google(
            audio
        )

        response_box.insert(
            "end",
            f"\nYou: {command}\n"
        )

        response_box.see("end")

        response = process_command(command)

        speak(response)

    except Exception as e:

        response_box.insert(
            "end",
            f"\nError: {e}\n"
        )

    status_label.configure(
        text="Idle"
    )


# =====================================================
# BUTTON THREAD
# =====================================================

def threaded_listen():

    threading.Thread(
        target=listen,
        daemon=True
    ).start()


# =====================================================
# TITLE
# =====================================================

title = ctk.CTkLabel(

    app,

    text="PROJECT SPYDER",

    font=(
        "Arial",
        36,
        "bold"
    )

)

title.pack(pady=20)


# =====================================================
# STATUS
# =====================================================

status_label = ctk.CTkLabel(

    app,

    text="Idle",

    font=(
        "Arial",
        20
    )

)

status_label.pack(pady=10)


# =====================================================
# RESPONSE BOX
# =====================================================

response_box = ctk.CTkTextbox(

    app,

    width=850,

    height=400,

    font=(
        "Arial",
        16
    )

)

response_box.pack(pady=20)


# =====================================================
# BUTTONS
# =====================================================

button_frame = ctk.CTkFrame(app)

button_frame.pack(pady=20)


listen_button = ctk.CTkButton(

    button_frame,

    text="🎤 Speak",

    width=200,

    height=60,

    font=(
        "Arial",
        20,
        "bold"
    ),

    command=threaded_listen

)

listen_button.grid(
    row=0,
    column=0,
    padx=20
)


vision_button = ctk.CTkButton(

    button_frame,

    text="👁 Analyze Screen",

    width=200,

    height=60,

    font=(
        "Arial",
        20,
        "bold"
    ),

    command=lambda: speak(
        analyze_screen()
    )

)

vision_button.grid(
    row=0,
    column=1,
    padx=20
)


exit_button = ctk.CTkButton(

    button_frame,

    text="❌ Exit",

    width=200,

    height=60,

    font=(
        "Arial",
        20,
        "bold"
    ),

    fg_color="red",

    command=app.destroy

)

exit_button.grid(
    row=0,
    column=2,
    padx=20
)


# =====================================================
# START
# =====================================================

app.mainloop()
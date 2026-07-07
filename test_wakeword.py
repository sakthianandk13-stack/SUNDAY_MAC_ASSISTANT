from openwakeword.model import Model
import sounddevice as sd
import numpy as np
import time

import openwakeword.utils

# Download models if they don't exist
openwakeword.utils.download_models()

# Load wakeword model using ONNX (since TFLite is missing)
model = Model(wakeword_models=["hey_jarvis"], inference_framework="onnx")

print("Listening for 'Hey Jarvis'...")

# Cooldown timer
last_detection_time = 0
COOLDOWN_SECONDS = 3

# Debug print timer
last_print_time = 0


def callback(indata, frames, time_info, status):
    global last_detection_time
    global last_print_time

    # OpenWakeWord requires raw int16 PCM audio (NOT float32 normalized)
    audio = indata.flatten().copy()

    prediction = model.predict(audio)

    score = prediction.get("hey_jarvis", 0)

    current_time = time.time()

    # Print score every 1 second
    if current_time - last_print_time > 1:
        print(f"hey_jarvis score: {score:.3f}")
        last_print_time = current_time

    # Wake word detection with cooldown
    if score > 0.5:  # Scores are 0.0–1.0; raise if false triggers, lower if not detecting

        if current_time - last_detection_time > COOLDOWN_SECONDS:
            print("\nWAKE WORD DETECTED!\n")

            last_detection_time = current_time


with sd.InputStream(
    samplerate=16000,
    channels=1,
    dtype="int16",
    blocksize=1280,
    callback=callback,
):
    while True:
        time.sleep(0.1)

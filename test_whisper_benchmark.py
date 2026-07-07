import time
import os
import numpy as np
from faster_whisper import WhisperModel

def run_benchmark():
    # Find a sample audio file to transcribe
    possible_files = ["wake.wav", "wake_check.wav", "command.wav", "temp.wav"]
    audio_file = None
    for f in possible_files:
        if os.path.exists(f):
            audio_file = f
            break
            
    if not audio_file:
        print("No sample WAV files found in workspace to benchmark.")
        return

    print(f"Using '{audio_file}' for benchmark...")
    
    # Initialize model
    print("Loading Whisper model (base, cpu, int8, 4 threads)...")
    start_load = time.time()
    model = WhisperModel("base", device="cpu", compute_type="int8", cpu_threads=4)
    print(f"Model loaded in {time.time() - start_load:.2f} seconds.")

    # Benchmark Beam Size = 3
    print("\n--- Running with Beam Size = 3 ---")
    start_time = time.time()
    segments, info = model.transcribe(audio_file, language="en", beam_size=3)
    text = "".join(s.text for s in segments)
    duration_beam_3 = time.time() - start_time
    print(f"Transcribed Text: '{text.strip()}'")
    print(f"Time Taken: {duration_beam_3:.4f} seconds")

    # Benchmark Beam Size = 1 (Greedy decoding)
    print("\n--- Running with Beam Size = 1 (Greedy) ---")
    start_time = time.time()
    segments, info = model.transcribe(audio_file, language="en", beam_size=1)
    text = "".join(s.text for s in segments)
    duration_beam_1 = time.time() - start_time
    print(f"Transcribed Text: '{text.strip()}'")
    print(f"Time Taken: {duration_beam_1:.4f} seconds")

    speedup = (duration_beam_3 / duration_beam_1) if duration_beam_1 > 0 else 0
    print(f"\nSpeedup: {speedup:.2f}x faster using Greedy Decoding (Beam Size = 1)!")

if __name__ == "__main__":
    run_benchmark()

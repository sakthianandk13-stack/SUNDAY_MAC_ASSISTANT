from vision import *

print("Capturing screen...")

save_screen()

print("Reading screen text...")

text = read_screen_text()

print("\nDetected Text:\n")

print(text)

import json
import os

MEMORY_FILE = "memory.json"


def load_memory():

    if not os.path.exists(MEMORY_FILE):
        return {}

    try:
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)

    except:
        return {}


def save_memory(memory):

    try:
        with open(MEMORY_FILE, "w") as f:
            json.dump(memory, f, indent=4)

    except Exception as e:
        print("Memory Save Error:", e)

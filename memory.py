import json

MEMORY_FILE = "memory.json"


def load_memory():

    try:
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)

    except:
        return {}


def save_memory(memory):

    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=4)


def remember(key, value):

    memory = load_memory()

    memory[key] = value

    save_memory(memory)

    return f"I will remember that {key} is {value}"


def recall(key):

    memory = load_memory()

    return memory.get(key, None)

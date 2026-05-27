import requests

OLLAMA_URL = "http://localhost:11434/api/generate"

SYSTEM_PROMPT = """
You are Project Spyder.

You are an advanced personal AI assistant inspired by Jarvis and Friday.

Rules:
- Always respond in English.
- Keep responses concise and natural.
- Speak like a futuristic assistant.
- Be intelligent, calm, and professional.
- Do not use Chinese or any other language.
- Give direct answers.
- Avoid overly long explanations unless asked.
"""


def ask_spyder(prompt):

    full_prompt = f"""
{SYSTEM_PROMPT}

User: {prompt}

Spyder:
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": "qwen2.5:7b",
            "prompt": full_prompt,
            "stream": False,
        },
    )

    data = response.json()

    return data["response"]

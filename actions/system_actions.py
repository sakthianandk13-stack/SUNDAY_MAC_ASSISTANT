import subprocess
import webbrowser
import os


def open_application(app_name):

    try:
        subprocess.run(["open", "-a", app_name])

        return f"Opened {app_name}"

    except Exception as e:
        return f"Failed to open {app_name}: {e}"


def open_website(url):

    try:
        webbrowser.open(url)

        return f"Opened {url}"

    except Exception as e:
        return f"Failed to open website: {e}"


def set_volume(level):

    try:
        os.system(f"osascript -e 'set volume output volume {level}'")

        return f"Volume set to {level}%"

    except Exception as e:
        return f"Failed to change volume: {e}"

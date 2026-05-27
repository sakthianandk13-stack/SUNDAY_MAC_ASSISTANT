import subprocess
import webbrowser
import os


def open_app(app_name):

    try:

        subprocess.run(
            ["open", "-a", app_name]
        )

        return f"Opened {app_name}"

    except:

        return f"Failed to open {app_name}"


def open_website(url):

    try:

        webbrowser.open(url)

        return "Website opened"

    except:

        return "Failed to open website"


def search_google(query):

    url = (
        "https://www.google.com/search?q="
        + query.replace(" ", "+")
    )

    webbrowser.open(url)

    return f"Searching Google for {query}"


def search_youtube(query):

    url = (
        "https://www.youtube.com/results?search_query="
        + query.replace(" ", "+")
    )

    webbrowser.open(url)

    return f"Searching YouTube for {query}"


def shutdown_mac():

    os.system(
        "osascript -e 'tell app \"System Events\" to shut down'"
    )

    return "Shutting down Mac"

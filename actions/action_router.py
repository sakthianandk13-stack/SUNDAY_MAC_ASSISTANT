from actions.system_actions import (
    open_application,
    open_website,
    set_volume,
)


def handle_action(command):

    command = command.lower()

    # -------------------------
    # OPEN CHROME
    # -------------------------

    if "open chrome" in command:

        return open_application("Google Chrome")

    # -------------------------
    # OPEN SAFARI
    # -------------------------

    if "open safari" in command:

        return open_application("Safari")

    # -------------------------
    # OPEN YOUTUBE
    # -------------------------

    if "open youtube" in command:

        return open_website("https://youtube.com")

    # -------------------------
    # OPEN TRADINGVIEW
    # -------------------------

    if "open tradingview" in command:

        return open_website("https://tradingview.com")

    # -------------------------
    # VOLUME UP
    # -------------------------

    if "volume up" in command:

        return set_volume(80)

    # -------------------------
    # VOLUME DOWN
    # -------------------------

    if "volume down" in command:

        return set_volume(20)

    return None

import re

from actions.system_actions import (
    open_chrome,
    open_safari,
    open_tradingview,
    volume_up,
    volume_down,
    set_volume_level,
    mute,
    unmute,
    play_pause_media,
    take_screenshot,
    get_battery,
    get_time_date,
    brightness_up,
    brightness_down,
    lock_screen,
    toggle_wifi,
    toggle_bluetooth,
    toggle_dark_mode,
    empty_trash,
    sleep_mac,
    start_recording,
    stop_recording,
    open_path,
    open_application,
    trash_recent_screenshots,
    trash_item,
    send_whatsapp_message,
    search_tradingview,
)


# =====================================================
# TANGLISH NORMALIZER
# Translates Tanglish action words to English so all
# routing logic below works uniformly.
# =====================================================

# --- Phase 1: Tanglish verbs → English verbs ---
TANGLISH_VERB_MAP = [
    # "edu/eduthu/edunga" = take
    (r'\bedu(?:thu|thuko|tha|kko|nga|go)?\b', 'take'),
    # "paaru/paru" = look/see → "show" (for screen commands)
    (r'\b(?:paaru|paru|parunga)\b', 'show'),
    # "sollu/sollunga" = tell
    (r'\b(?:sollu|sollunga|solu|chollu)\b', 'tell'),
    # "kaatu/kaattu" = show
    (r'\b(?:kaatu|kaattu|kaattunga|kattu)\b', 'show'),
    # "keelu/kelunga" = ask
    (r'\b(?:keelu|kelunga|kelu)\b', 'ask'),
    # "thulai/thulaiccfy" = delete/erase
    (r'\b(?:thulai|thulaichi|thulainga)\b', 'delete'),
    # "podu/podungo/pottu" (put/place) → context-handled below
    (r'\b(?:podu|podungo|podonga|pottu|potu|poo)\b', 'put'),
    # "vechi/vaai" = keep/save
    (r'\b(?:vechi|vechu|veichu|vechudu|vai|vaai)\b', 'save'),
    # "nirthu/niruthu" = stop
    (r'\b(?:nirthu|niruthu|niruthungo|niru)\b', 'stop'),
    # "aarambhi/start" = start
    (r'\b(?:aarambhi|aarambi|aarambhinga)\b', 'start'),
    # "pesa/pesalaam" = speak/talk → ignore (filler)
    (r'\b(?:pesa|pesalaam)\b', ''),
]

# --- Phase 2: Strip Tanglish suffixes from English verbs ---
# "open pannu" → "open", "delete panni" → "delete", etc.
TANGLISH_SUFFIX_STRIP = [
    (r'\b(open|close|delete|remove|move|launch|start|stop|record|play|'
     r'pause|mute|unmute|search|increase|decrease|take|save|show|capture|grab|'
     r'analyze|lock|empty|clear|toggle)\s+'
     r'(?:pannu|panni|pannunga|panniko|pannidu|panna|paro|paaro|paru|paaru)\b', r'\1'),
]

# --- Phase 3: Remove accusative/locative markers ---
# "screenshot ah" → "screenshot", "bin la" → "bin"
TANGLISH_MARKERS = [
    (r'\b(\w+)\s+(?:ah|la|ai|le|oda|uku|ku|um)\b', r'\1'),
]

# --- Phase 4: Tanglish compound phrases → English ---
TANGLISH_PHRASES = [
    # "bin/trash/dustbin podu/pottu" → "move to bin"
    (r'\b(?:bin|trash|dustbin|kuppai|kuppa)\s*(?:la\s+)?(?:podu|put|pottu|potu|poo|podungo|podonga|vechi|vechu)\b', 'move to bin'),
    # "thulai" standalone = delete
    (r'\bthulai\b', 'delete'),
    # trailing generic filler words
    (r'\s+(?:pannu|panni|pannunga|paro|paaro|na|inga|nga|da|di|bro|pa|la)\s*$', ''),
    # mid-sentence filler (careful — only common ones)
    (r'\b(?:oru|antha|intha|athu|ithu)\s+', ''),
]

# --- Phase 5: Word-order reordering ---
# "screenshot take" → "take screenshot", "chrome open" → "open chrome"
REORDER_VERBS = {'take', 'open', 'launch', 'start', 'stop', 'show',
                 'delete', 'remove', 'move', 'close', 'capture',
                 'play', 'pause', 'save', 'grab', 'record', 'tell', 'ask'}


def normalize_tanglish(text):
    """Apply Tanglish → English normalizations so routing works for Tanglish commands."""

    # Phase 1: Tanglish verbs → English
    for pattern, replacement in TANGLISH_VERB_MAP:
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)

    # Phase 2: Strip Tanglish suffixes from English verbs
    for pattern, replacement in TANGLISH_SUFFIX_STRIP:
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)

    # Phase 3: Remove accusative/locative markers
    for pattern, replacement in TANGLISH_MARKERS:
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)

    # Phase 4: Compound Tanglish phrases
    for pattern, replacement in TANGLISH_PHRASES:
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)

    # Collapse multiple spaces
    text = re.sub(r'\s+', ' ', text).strip()

    # Phase 5: Reorder "[noun] [verb]" → "[verb] [noun]"
    # e.g. "screenshot take" → "take screenshot"
    # Only applies when the LAST word is a known verb and first word isn't one
    words = text.split()
    if len(words) >= 2:
        last = words[-1].lower()
        first = words[0].lower()
        if last in REORDER_VERBS and first not in REORDER_VERBS:
            # Move the verb to the front
            words = [words[-1]] + words[:-1]
            text = ' '.join(words)

    return text


def route_command(command):

    text = command.lower().strip()

    # If the user is expressing inability/failure in Thanglish (e.g., "mudiyala", "mudila"),
    # do not route to system actions. Let it fall back to Ollama conversational model.
    if any(neg in text for neg in ["mudiyala", "mudila", "mudiyathu", "mudiyatha", "mudiyaathu"]):
        return None

    # Apply Tanglish normalization first so all patterns below work
    # for both English and Tanglish commands
    text = normalize_tanglish(text)

    # =====================================================
    # MUTE / UNMUTE
    # =====================================================

    if "unmute" in text:
        return unmute()

    if "mute" in text:
        return mute()

    # =====================================================
    # VOLUME UP / DOWN
    # =====================================================

    if any(phrase in text for phrase in [
        "volume up", "increase volume", "volume increase",
        "louder", "raise volume", "turn up volume",
        "sound up", "increase sound",
    ]):
        return volume_up()

    if any(phrase in text for phrase in [
        "volume down", "decrease volume", "volume decrease",
        "quieter", "lower volume", "turn down volume",
        "sound down", "decrease sound",
    ]):
        return volume_down()

    # Set specific volume level: "set volume to 50", "volume 80"
    volume_match = re.search(r'(?:set\s+)?volume\s+(?:to\s+)?(\d+)', text)
    if volume_match:
        level = int(volume_match.group(1))
        return set_volume_level(level)

    # =====================================================
    # BRIGHTNESS UP / DOWN
    # =====================================================

    if any(phrase in text for phrase in [
        "brightness up", "increase brightness", "brightness increase",
        "brighter", "raise brightness", "turn up brightness",
        "screen brighter",
    ]):
        return brightness_up()

    if any(phrase in text for phrase in [
        "brightness down", "decrease brightness", "brightness decrease",
        "dimmer", "lower brightness", "turn down brightness",
        "dim screen", "screen dimmer",
    ]):
        return brightness_down()

    # =====================================================
    # PLAY / PAUSE MEDIA
    # =====================================================

    if any(phrase in text for phrase in [
        "play music", "pause music", "play song", "pause song",
        "play spotify", "pause spotify", "play media", "pause media",
        "resume music", "stop music", "play track", "pause track",
    ]):
        return play_pause_media()

    # =====================================================
    # SCREEN RECORDING
    # =====================================================

    if any(phrase in text for phrase in [
        "start recording", "record screen", "start screen recording",
        "record my screen",
    ]):
        return start_recording()

    if any(phrase in text for phrase in [
        "stop recording", "stop screen recording", "stop record",
        "end recording",
    ]):
        return stop_recording()

    # =====================================================
    # TRASH / DELETE SCREENSHOTS  (check BEFORE screenshot take)
    # =====================================================

    # Match two screenshots delete/trash commands
    two_screenshot_trash = [
        "delete those two screenshots", "delete two screenshots", "delete the two screenshots",
        "remove those two screenshots", "trash those two screenshots",
        "move those two screenshots to bin", "move those two screenshots to trash",
        "delete last two screenshots", "two screenshots delete", "two screenshots trash",
        "two screenshots bin", "two screenshots move to bin",
        # Tanglish (post-normalization)
        "two screenshot move to bin", "delete 2 screenshots", "remove 2 screenshots",
    ]
    if any(phrase in text for phrase in two_screenshot_trash):
        return trash_recent_screenshots(count=2)
    # Regex: "2 screenshots" or "two screenshots" + delete/trash/bin action
    if re.search(r'\b(?:2|two)\b.{0,20}\bscreenshot', text) and \
       any(w in text for w in ["delete", "trash", "bin", "remove", "move"]):
        return trash_recent_screenshots(count=2)

    # Match single screenshot delete/trash commands
    one_screenshot_trash = [
        "delete the screenshot", "delete that screenshot", "delete screenshot",
        "move that screenshot to bin", "move screenshot to bin", "move screenshot to trash",
        "move that screenshot to trash", "trash that screenshot", "trash the screenshot",
        "remove the screenshot", "remove that screenshot", "delete last screenshot",
        # Tanglish (post-normalization)
        "screenshot move to bin", "screenshot delete", "screenshot trash",
        "screenshot remove", "screenshot bin", "last screenshot delete",
        "last screenshot trash", "last screenshot bin", "last screenshot move to bin",
        "that screenshot bin", "the screenshot bin",
    ]
    if any(phrase in text for phrase in one_screenshot_trash):
        return trash_recent_screenshots(count=1)
    # Regex catch-all: "screenshot" + delete/trash/bin word anywhere in text
    if "screenshot" in text and any(w in text for w in ["delete", "trash", "bin", "remove", "move to"]):
        return trash_recent_screenshots(count=1)

    # =====================================================
    # GENERIC TRASH / DELETE (files, folders, images)
    # =====================================================

    # Patterns: "delete <target>", "move <target> to bin/trash", "trash <target>"
    trash_generic_match = re.search(
        r'(?:delete|remove|trash)\s+(?:the\s+|that\s+|this\s+|my\s+)?(.+)',
        text
    )
    if trash_generic_match:
        target = trash_generic_match.group(1).strip()
        # Exclude if it's a system command keyword, not a file
        skip_keywords = [
            "screenshot", "trash", "history", "recording",
            "wifi", "bluetooth", "dark mode", "cache"
        ]
        if not any(kw in target for kw in skip_keywords) and len(target) > 1:
            return trash_item(target)

    move_to_bin_match = re.search(
        r'move\s+(?:the\s+|that\s+|this\s+|my\s+)?(.+?)\s+(?:to\s+)?(?:bin|trash|dustbin|kuppai)',
        text
    )
    if move_to_bin_match:
        target = move_to_bin_match.group(1).strip()
        if target and len(target) > 1:
            return trash_item(target)

    # =====================================================
    # SCREENSHOT  (take a new screenshot)
    # =====================================================

    if any(phrase in text for phrase in [
        "take a screenshot", "take screenshot", "capture the screen", 
        "capture screen", "take screen shot", "take a screen shot",
        "save screenshot", "grab screenshot",
        # Tanglish (post-normalization)
        "take screenshot", "screenshot take",
    ]) or text == "screenshot":
        return take_screenshot()

    # =====================================================
    # BATTERY
    # =====================================================

    if "battery" in text:
        return get_battery()

    # =====================================================
    # TIME / DATE
    # =====================================================

    if any(phrase in text for phrase in [
        "what time", "current time", "what's the time",
        "today's date", "what date", "day today",
        "what day", "tell me the time",
    ]):
        return get_time_date()

    # =====================================================
    # LOCK SCREEN
    # =====================================================

    if any(phrase in text for phrase in [
        "lock screen", "lock computer", "lock my mac",
        "lock the screen", "lock my screen", "lock my computer",
    ]):
        return lock_screen()

    # =====================================================
    # WIFI
    # =====================================================

    if any(phrase in text for phrase in [
        "turn on wifi", "enable wifi", "wifi on",
        "start wifi", "connect wifi",
    ]):
        return toggle_wifi(turn_on=True)

    if any(phrase in text for phrase in [
        "turn off wifi", "disable wifi", "wifi off",
        "stop wifi", "disconnect wifi",
    ]):
        return toggle_wifi(turn_on=False)

    # =====================================================
    # BLUETOOTH
    # =====================================================

    if any(phrase in text for phrase in [
        "turn on bluetooth", "enable bluetooth", "bluetooth on",
        "start bluetooth", "connect bluetooth",
    ]):
        return toggle_bluetooth(turn_on=True)

    if any(phrase in text for phrase in [
        "turn off bluetooth", "disable bluetooth", "bluetooth off",
        "stop bluetooth", "disconnect bluetooth",
    ]):
        return toggle_bluetooth(turn_on=False)

    # =====================================================
    # DARK MODE
    # =====================================================

    if any(phrase in text for phrase in [
        "dark mode", "light mode", "toggle dark mode",
        "toggle dark", "switch to dark", "switch to light",
        "enable dark mode", "disable dark mode",
    ]):
        return toggle_dark_mode()

    # =====================================================
    # EMPTY TRASH
    # =====================================================

    if any(phrase in text for phrase in [
        "empty trash", "clear trash", "delete trash",
        "empty the trash", "clear the trash",
    ]):
        return empty_trash()

    # =====================================================
    # SLEEP
    # =====================================================

    if any(phrase in text for phrase in [
        "sleep mac", "put to sleep", "mac sleep",
        "computer sleep", "put mac to sleep",
    ]):
        return sleep_mac()

    # =====================================================
    # WHATSAPP AUTOMATION
    # =====================================================
    # Matches variations of: "send <message> to <contact> on whatsapp", "whatsapp <message> to <contact>"
    wa_match1 = re.search(r'send\s+(.+?)\s+to\s+(.+?)\s+(?:on\s+)?whatsapp', text)
    wa_match2 = re.search(r'whatsapp\s+(?:message\s+)?(.+?)\s+to\s+(.+)', text)
    wa_match3 = re.search(r'send\s+to\s+(.+?)\s+(?:on\s+)?whatsapp\s+(?:message\s+)?(.+)', text)

    if wa_match1:
        message = wa_match1.group(1).strip()
        contact = wa_match1.group(2).strip()
        return send_whatsapp_message(contact, message)
    elif wa_match2:
        message = wa_match2.group(1).strip()
        contact = wa_match2.group(2).strip()
        return send_whatsapp_message(contact, message)
    elif wa_match3:
        contact = wa_match3.group(1).strip()
        message = wa_match3.group(2).strip()
        return send_whatsapp_message(contact, message)

    # =====================================================
    # TRADINGVIEW SEARCH
    # =====================================================
    symbol = None
    # 1. Matches: "open tradingview and search <symbol>" or "tradingview search <symbol>"
    m1 = re.search(r'(?:open\s+)?tradingview\s+(?:and\s+)?(?:search|show|open|view)\s+(.+)', text)
    if m1:
        symbol = m1.group(1).strip()
    else:
        # 2. Matches: "search <symbol> on tradingview" or "show <symbol> in tradingview"
        m2 = re.search(r'(?:search|show|open|view)\s+(.+?)\s+(?:on|in)\s+tradingview', text)
        if m2:
            symbol = m2.group(1).strip()
        else:
            # 3. Matches: "tradingview <symbol>"
            m3 = re.search(r'tradingview\s+(?:search\s+|show\s+|open\s+|view\s+)?(.+)', text)
            if m3:
                symbol = m3.group(1).strip()

    if symbol:
        symbol = re.sub(r'\b(?:chart|symbol|price|stock)\b', '', symbol).strip()
        if symbol:
            return search_tradingview(symbol)

    # =====================================================
    # OPEN APPS, FILES & FOLDERS
    # =====================================================

    open_match = re.search(
        r'^(?:open|launch|access|go\s+to|show|start)\s+(.+)',
        text
    )
    if open_match:
        target = open_match.group(1).strip()
        
        # Clean helper words from target
        target = re.sub(r'^(?:the|my|your|our)\s+', '', target)
        target = re.sub(r'\b(?:folder|directory|file|document|app|application)\s+(?:which\s+is\s+)?(?:named|called)\s+', '', target)
        target = re.sub(r'^(?:folder|directory|file|document|app|application|path)\s+', '', target)
        target = re.sub(r'\s+(?:folder|directory|file|document|app|application)$', '', target)
        # Strip any leftover Tanglish filler that survived normalization
        target = re.sub(r'\s+(?:pannu|panni|la|ah|ai|nga|inga)$', '', target)
        target = target.strip()
        
        # Route specific handlers first
        if "chrome" in target:
            return open_chrome()
        if "safari" in target:
            return open_safari()
        if "tradingview" in target:
            return open_tradingview()

        # Try app/file search — only return if we actually found something
        # If not found, return None to let the AI handle it
        from actions.system_actions import find_app_path, find_file_or_folder
        import os

        paths_map = {
            "desktop": "~/Desktop", "documents": "~/Documents",
            "downloads": "~/Downloads", "pictures": "~/Pictures",
            "music": "~/Music", "movies": "~/Movies", "home": "~"
        }
        if target.lower() in paths_map:
            return open_application(target)  # Standard folders always work

        app_path = find_app_path(target)
        if app_path:
            return open_application(target)  # Known app found

        file_path = find_file_or_folder(target)
        if file_path:
            return open_application(target)  # Known file/folder found

        # Nothing found — fall through to AI for a helpful response
        return None

    return None

import os
import subprocess


def run_applescript(script):
    """Helper to run AppleScript and print stderr on failure."""
    try:
        res = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, check=True)
        return True, res.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"\n[AppleScript Error] Command failed: {script.strip()}")
        print(f"Exit code: {e.returncode}")
        print(f"Stderr: {e.stderr.strip()}\n")
        return False, e.stderr.strip()


def run_shell(cmd):
    """Helper to run shell command and print stderr on failure."""
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return True, res.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"\n[Shell Error] Command failed: {' '.join(cmd)}")
        print(f"Exit code: {e.returncode}")
        print(f"Stderr: {e.stderr.strip()}\n")
        return False, e.stderr.strip()


def open_chrome():
    success, err = run_shell(["open", "-a", "Google Chrome"])
    if success:
        return "Opening Chrome."
    return f"Failed to open Google Chrome. error: {err}"




def open_safari():
    success, err = run_shell(["open", "-a", "Safari"])
    if success:
        return "Opening Safari."
    return f"Failed to open Safari. error: {err}"


def open_tradingview():
    success, err = run_shell(["open", "https://www.tradingview.com"])
    if success:
        return "Opening TradingView."
    return f"Failed to open TradingView. error: {err}"


def volume_up():
    # Key code 72 is Volume Up on Mac (simulate pressing the media key twice for a noticeable change)
    script = 'tell application "System Events" to key code 72'
    success1, err1 = run_applescript(script)
    success2, err2 = run_applescript(script)
    if success1 and success2:
        return "Increasing volume."
    return f"Failed to increase volume. error: {err1 or err2}"


def volume_down():
    # Key code 73 is Volume Down on Mac
    script = 'tell application "System Events" to key code 73'
    success1, err1 = run_applescript(script)
    success2, err2 = run_applescript(script)
    if success1 and success2:
        return "Decreasing volume."
    return f"Failed to decrease volume. error: {err1 or err2}"



def set_volume_level(level):
    """Set volume to a specific level (0-100)."""
    level = max(0, min(100, level))
    success, err = run_applescript(f"set volume output volume {level}")
    if success:
        return f"Volume set to {level}%."
    return f"Failed to set volume to {level}%. error: {err}"


def mute():
    success, err = run_applescript("set volume with output muted")
    if success:
        return "System muted."
    return f"Failed to mute. error: {err}"


def unmute():
    success, err = run_applescript("set volume without output muted")
    if success:
        return "System unmuted."
    return f"Failed to unmute. error: {err}"


def play_pause_media():
    # Try Spotify first, then Apple Music
    script = """
    tell application "System Events"
        set processList to name of every process
    end tell
    if processList contains "Spotify" then
        tell application "Spotify" to playpause
        return "Spotify toggled."
    else if processList contains "Music" then
        tell application "Music" to playpause
        return "Music toggled."
    else
        return "No active media player found."
    end if
    """
    cmd = ["osascript", "-e", script]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.stdout.strip()


def take_screenshot():
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filepath = os.path.expanduser(f"~/Desktop/Screenshot_{timestamp}.png")
    success, err = run_shell(["screencapture", "-x", filepath])
    if success:
        return f"Screenshot saved to Desktop as {os.path.basename(filepath)}."
    return f"Failed to take screenshot. error: {err}"



def get_battery():
    res = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True)
    # Sample output: Now drawing from 'Battery Power'
    # -InternalBattery-0 (id=12345)	98%; discharging; 10:15 remaining...
    output = res.stdout
    if "InternalBattery" in output:
        try:
            percent = output.split("%")[0].split("\t")[-1].strip()
            status = "discharging" if "discharging" in output else "charging"
            return f"Battery is at {percent}% and currently {status}."
        except Exception:
            pass
    return "Could not determine battery status."


def get_time_date():
    from datetime import datetime
    now = datetime.now()
    # Format e.g., 03:15 PM, Monday July 6
    time_str = now.strftime("%I:%M %p")
    date_str = now.strftime("%A, %B %d")
    return f"It is {time_str} on {date_str}."


# =========================================================
# NEW SYSTEM ACTIONS
# =========================================================

recording_process = None
import signal

def start_recording():
    global recording_process
    if recording_process is not None:
        return "Already recording."
    from datetime import datetime
    import time
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filepath = os.path.expanduser(f"~/Desktop/ScreenRecording_{timestamp}.mov")
    try:
        # Start screencapture in background, capturing output/stderr
        recording_process = subprocess.Popen(
            ["screencapture", "-v", filepath],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        # Wait briefly to check if it exits immediately (e.g. permission issues)
        time.sleep(0.5)
        poll = recording_process.poll()
        if poll is not None:
            err = recording_process.stderr.read().strip()
            recording_process = None
            print(f"[Screen Recording Error] Exited with code {poll}: {err}")
            return f"Failed to start recording. error: {err or 'exited immediately'}"
        return "Screen recording started."
    except Exception as e:
        recording_process = None
        print(f"[Screen Recording Error] Exception: {e}")
        return f"Failed to start recording. error: {e}"


def stop_recording():
    global recording_process
    if recording_process is None:
        return "No active recording found."
    # Send SIGINT to gracefully stop and save
    recording_process.send_signal(signal.SIGINT)
    try:
        recording_process.wait(timeout=3)
    except subprocess.TimeoutExpired:
        recording_process.kill()
    recording_process = None
    return "Screen recording stopped and saved to Desktop."


def open_path(path_name):
    # Map common names to actual paths
    paths = {
        "desktop": "~/Desktop",
        "documents": "~/Documents",
        "downloads": "~/Downloads",
        "pictures": "~/Pictures",
        "music": "~/Music",
        "movies": "~/Movies"
    }
    
    path = paths.get(path_name.lower())
    if path:
        expanded_path = os.path.expanduser(path)
        subprocess.run(["open", expanded_path])
        return f"Opening {path_name} folder."
    else:
        # Fallback: maybe they gave a generic word, let's just open their home dir
        expanded_path = os.path.expanduser("~")
        subprocess.run(["open", expanded_path])
        return f"Opened home folder. (Could not find a specific folder for {path_name})"


def brightness_up():
    """Increase screen brightness using the 'brightness' CLI or fallback."""
    # Try the 'brightness' CLI (brew install brightness)
    result = subprocess.run(["which", "brightness"], capture_output=True, text=True)
    if result.returncode == 0:
        # Get current brightness, increase by 0.1
        res = subprocess.run(["brightness", "-l"], capture_output=True, text=True)
        try:
            for line in res.stdout.split("\n"):
                if "brightness" in line.lower() and "display" not in line.lower():
                    current = float(line.strip().split()[-1])
                    new_val = min(1.0, current + 0.15)
                    subprocess.run(["brightness", str(new_val)])
                    return f"Brightness increased to {int(new_val * 100)}%."
        except Exception:
            pass
        subprocess.run(["brightness", "0.8"])
        return "Brightness increased."
    else:
        # Fallback: simulate brightness key via keyboard shortcut
        os.system(
            "osascript -e 'tell application \"System Events\" to key code 144' "
            "-e 'tell application \"System Events\" to key code 144' "
            "-e 'tell application \"System Events\" to key code 144'"
        )
        return "Brightness increased. (Install 'brightness' CLI for better control: brew install brightness)"


def brightness_down():
    """Decrease screen brightness using the 'brightness' CLI or fallback."""
    result = subprocess.run(["which", "brightness"], capture_output=True, text=True)
    if result.returncode == 0:
        res = subprocess.run(["brightness", "-l"], capture_output=True, text=True)
        try:
            for line in res.stdout.split("\n"):
                if "brightness" in line.lower() and "display" not in line.lower():
                    current = float(line.strip().split()[-1])
                    new_val = max(0.0, current - 0.15)
                    subprocess.run(["brightness", str(new_val)])
                    return f"Brightness decreased to {int(new_val * 100)}%."
        except Exception:
            pass
        subprocess.run(["brightness", "0.4"])
        return "Brightness decreased."
    else:
        os.system(
            "osascript -e 'tell application \"System Events\" to key code 145' "
            "-e 'tell application \"System Events\" to key code 145' "
            "-e 'tell application \"System Events\" to key code 145'"
        )
        return "Brightness decreased. (Install 'brightness' CLI for better control: brew install brightness)"


def lock_screen():
    """Lock the Mac screen using pmset."""
    success, err = run_shell(["pmset", "displaysleepnow"])
    if success:
        return "Locking screen."
    return f"Failed to lock screen. error: {err}"


def toggle_wifi(turn_on=True):
    """Turn Wi-Fi on or off."""
    state = "on" if turn_on else "off"
    success, err = run_shell(["networksetup", "-setairportpower", "en0", state])
    if success:
        return f"WiFi turned {state}."
    return f"Could not turn WiFi {state}. error: {err}"


def toggle_bluetooth(turn_on=True):
    """Turn Bluetooth on or off via AppleScript (System Settings)."""
    state_flag = "1" if turn_on else "0"
    state_word = "on" if turn_on else "off"
    result = subprocess.run(
        ["which", "blueutil"], capture_output=True, text=True
    )
    if result.returncode == 0:
        success, err = run_shell(["blueutil", "--power", state_flag])
        if success:
            return f"Bluetooth turned {state_word}."
        return f"Failed to turn Bluetooth {state_word}. error: {err}"
    else:
        # Fallback: use System Events
        script = f"""
        tell application "System Events"
            keystroke "b" using {{command down, shift down}}
        end tell
        """
        success, err = run_applescript(script)
        if success:
            return f"Attempted to toggle Bluetooth {state_word}. Install blueutil for reliable control."
        return f"Failed to toggle Bluetooth. error: {err}"


def toggle_dark_mode():
    """Toggle between dark and light mode on macOS."""
    script = """
    tell application "System Events"
        tell appearance preferences
            set dark mode to not dark mode
        end tell
    end tell
    """
    success, err = run_applescript(script)
    if success:
        return "Dark mode toggled."
    return f"Failed to toggle dark mode. error: {err}"


def empty_trash():
    """Empty the macOS Trash."""
    script = """
    tell application "Finder"
        empty the trash
    end tell
    """
    success, err = run_applescript(script)
    if success:
        return "Trash emptied."
    return f"Failed to empty trash. error: {err}"


def sleep_mac():
    """Put the Mac to sleep."""
    success, err = run_shell(["pmset", "sleepnow"])
    if success:
        return "Putting Mac to sleep."
    return f"Failed to put Mac to sleep. error: {err}"


def trash_recent_screenshots(count=1):
    """Scan Desktop for recent Screenshot_*.png files and move them to Trash via AppleScript."""
    import glob
    desktop = os.path.expanduser("~/Desktop")
    pattern = os.path.join(desktop, "Screenshot_*.png")
    files = glob.glob(pattern)
    if not files:
        return "No screenshots found on Desktop to delete professor."
    
    # Sort by modification time, newest first
    files.sort(key=os.path.getmtime, reverse=True)
    targets = files[:count]
    trashed = []
    failed = []
    err = "Unknown error"
    
    for filepath in targets:
        script = f'tell application "Finder" to delete POSIX file "{filepath}"'
        success, err_msg = run_applescript(script)
        if success:
            trashed.append(os.path.basename(filepath))
        else:
            failed.append(os.path.basename(filepath))
            err = err_msg
            
    if trashed:
        msg = f"Moved {', '.join(trashed)} to Trash professor."
        if failed:
            msg += f" (Could not move {', '.join(failed)}: {err})"
        return msg
    return f"Failed to delete screenshots. error: {err}"


def trash_item(target_name):
    """Find a file or folder by name (partial match) on Desktop/Downloads/Documents and move it to Trash."""
    import glob

    target_lower = target_name.lower().strip()

    # Define search locations (Desktop first, then common places)
    search_dirs = [
        os.path.expanduser("~/Desktop"),
        os.path.expanduser("~/Downloads"),
        os.path.expanduser("~/Documents"),
        os.path.expanduser("~/Pictures"),
    ]

    # Special aliases: "screenshot" → look for Screenshot_*.png on Desktop
    if "screenshot" in target_lower:
        return trash_recent_screenshots(count=1)

    # Build a list of candidate files/dirs
    candidates = []
    for base_dir in search_dirs:
        if not os.path.exists(base_dir):
            continue
        try:
            for item in os.listdir(base_dir):
                if item.startswith("."):
                    continue
                item_lower = item.lower()
                # Exact or partial match (case-insensitive)
                if target_lower in item_lower or item_lower in target_lower:
                    candidates.append(os.path.join(base_dir, item))
        except Exception:
            pass

    if not candidates:
        return f"Could not find '{target_name}' on Desktop, Downloads, or Documents professor."

    # Trash the best match (first / shortest name = most exact)
    candidates.sort(key=lambda p: len(os.path.basename(p)))
    filepath = candidates[0]

    script = f'tell application "Finder" to delete POSIX file "{filepath}"'
    success, err = run_applescript(script)
    if success:
        return f"Moved {os.path.basename(filepath)} to Trash professor."
    return f"Could not move '{os.path.basename(filepath)}' to Trash. error: {err}"


def find_app_path(app_name):
    """Search for a .app bundle matching app_name in common macOS application directories."""
    app_dirs = [
        "/Applications",
        "/System/Applications",
        "/System/Applications/Utilities",
        os.path.expanduser("~/Applications")
    ]
    
    normalized_target = app_name.lower().replace(" ", "").replace("-", "").replace("_", "")
    if normalized_target.endswith(".app"):
        normalized_target = normalized_target[:-4]
        
    exact_matches = []
    partial_matches = []
    
    for base_dir in app_dirs:
        if not os.path.exists(base_dir):
            continue
        try:
            for item in os.listdir(base_dir):
                if item.lower().endswith(".app"):
                    app_title = item[:-4]
                    normalized_item = app_title.lower().replace(" ", "").replace("-", "").replace("_", "")
                    if normalized_item == normalized_target:
                        exact_matches.append(os.path.join(base_dir, item))
                    elif normalized_target in normalized_item or normalized_item in normalized_target:
                        partial_matches.append(os.path.join(base_dir, item))
        except Exception:
            pass
            
    if exact_matches:
        return exact_matches[0]
    if partial_matches:
        partial_matches.sort(key=len)
        return partial_matches[0]
        
    return None


def find_file_or_folder(target_name):
    """Search for a file or directory matching target_name in workspace and standard directories."""
    search_dirs = [
        "/Users/sakthianand/project-spyder",
        os.path.expanduser("~/Desktop"),
        os.path.expanduser("~/Documents"),
        os.path.expanduser("~/Downloads"),
        os.path.expanduser("~")
    ]
    
    normalized_target = target_name.lower().replace(" ", "").replace("-", "").replace("_", "")
    
    # Check exact normalized matches
    for base_dir in search_dirs:
        if not os.path.exists(base_dir):
            continue
        try:
            for item in os.listdir(base_dir):
                if item.startswith("."):
                    continue
                normalized_item = item.lower().replace(" ", "").replace("-", "").replace("_", "")
                if normalized_item == normalized_target:
                    return os.path.join(base_dir, item)
        except Exception:
            pass
            
    # Check partial matches
    for base_dir in search_dirs:
        if not os.path.exists(base_dir):
            continue
        try:
            for item in os.listdir(base_dir):
                if item.startswith("."):
                    continue
                normalized_item = item.lower().replace(" ", "").replace("-", "").replace("_", "")
                if normalized_target in normalized_item or normalized_item in normalized_target:
                    return os.path.join(base_dir, item)
        except Exception:
            pass
            
    return None


def smart_open(target):
    """Intelligently opens an application, folder, or file by searching macOS."""
    if not target:
        return "What would you like me to open professor?"
        
    paths_map = {
        "desktop": "~/Desktop",
        "documents": "~/Documents",
        "downloads": "~/Downloads",
        "pictures": "~/Pictures",
        "music": "~/Music",
        "movies": "~/Movies",
        "home": "~"
    }
    
    # 1. Check for standard path keywords
    if target.lower() in paths_map:
        path = os.path.expanduser(paths_map[target.lower()])
        success, err = run_shell(["open", path])
        if success:
            return f"Opening {target} folder."
        return f"Failed to open {target} folder. error: {err}"
        
    # 2. Check for App bundles
    app_path = find_app_path(target)
    if app_path:
        success, err = run_shell(["open", app_path])
        if success:
            app_name = os.path.basename(app_path).replace(".app", "")
            return f"{app_name} open panren professor"
        return f"Failed to open {target}. error: {err}"
        
    # 3. Check for files or folders in common locations
    file_path = find_file_or_folder(target)
    if file_path:
        success, err = run_shell(["open", file_path])
        if success:
            item_name = os.path.basename(file_path)
            if os.path.isdir(file_path):
                return f"Opening folder {item_name} professor."
            else:
                return f"Opening file {item_name} professor."
        return f"Failed to open {target}. error: {err}"
        
    # 4. Fallback: try opening with 'open -a' directly in case it's a known CLI or system-recognized app name
    success, err = run_shell(["open", "-a", target])
    if success:
        return f"{target} open panren professor"
        
    return f"{target} open panna mudiyala professor. Could not find an application, file, or folder with that name."


def open_application(app_name):
    """Open any application, folder, or file using smart_open."""
    return smart_open(app_name)


def send_whatsapp_message(contact, message):
    """Open WhatsApp, search for contact, and send a message via AppleScript UI Automation."""
    script = f'''
    tell application "WhatsApp" to activate
    delay 1.0
    tell application "System Events"
        tell process "WhatsApp"
            -- focus search bar using Command + F
            keystroke "f" using command down
            delay 0.5
            -- type the contact name
            keystroke "{contact}"
            delay 1.2
            -- press return to select the contact and enter the chat
            key code 36
            delay 0.5
            -- type the message
            keystroke "{message}"
            delay 0.5
            -- press return to send
            key code 36
        end tell
    end tell
    '''
    success, err = run_applescript(script)
    if success:
        return f"WhatsApp message '{message}' sent to {contact} professor."
    return f"Failed to send WhatsApp message. error: {err}"


def search_tradingview(symbol):
    """Open a TradingView chart directly for the given symbol."""
    import webbrowser
    symbol = symbol.upper().strip()
    url = f"https://www.tradingview.com/chart/?symbol={symbol}"
    webbrowser.open(url)
    return f"TradingView chart for {symbol} open panren professor."

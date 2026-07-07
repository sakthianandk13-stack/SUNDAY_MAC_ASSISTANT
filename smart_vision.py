from vision import capture_screen
import cv2
import numpy as np
import easyocr


reader = easyocr.Reader(
    ['en'],
    gpu=False
)


def get_screen_scale_factor(img):
    import mss
    with mss.mss() as sct:
        monitor = sct.monitors[1]
        logical_width = monitor['width']
        physical_width = img.shape[1]
        return physical_width / logical_width


def find_text_on_screen(target_text):
    """
    Scans the screen for target_text.
    Returns (x, y) logical coordinates of the center of the bounding box if found, or None.
    """
    img = capture_screen()
    results = reader.readtext(img)
    target_lower = target_text.lower().strip()
    
    for bbox, text, confidence in results:
        if target_lower in text.lower().strip():
            # bbox is format: [[x1, y1], [x2, y2], [x3, y3], [x4, y4]]
            xs = [p[0] for p in bbox]
            ys = [p[1] for p in bbox]
            center_x = int(sum(xs) / len(xs))
            center_y = int(sum(ys) / len(ys))
            
            # Adjust for macOS Retina scaling
            scale = get_screen_scale_factor(img)
            logical_x = int(center_x / scale)
            logical_y = int(center_y / scale)
            return logical_x, logical_y
    return None


def click_text_on_screen(target_text):
    import pyautogui
    coords = find_text_on_screen(target_text)
    if coords:
        x, y = coords
        # Move mouse and click
        pyautogui.moveTo(x, y, duration=0.8)
        pyautogui.click()
        return f"Clicked on {target_text} professor."
    return f"Could not find {target_text} on the screen professor."


def get_financial_price(ticker):
    import yfinance as yf
    try:
        stock = yf.Ticker(ticker)
        todays_data = stock.history(period="1d")
        if not todays_data.empty:
            price = todays_data['Close'].iloc[-1]
            return f"The current price of {ticker} is {price:.2f} dollars professor."
    except Exception as e:
        pass
    return f"I couldn't fetch the price for {ticker} professor."


def analyze_screen():

    img = capture_screen()

    # --------------------------------------
    # OCR
    # --------------------------------------

    results = reader.readtext(img)

    text_data = []

    for result in results:

        text_data.append(result[1])

    detected_text = " ".join(text_data).upper()

    # --------------------------------------
    # DETECTIONS
    # --------------------------------------

    pair = None

    if "USDJPY" in detected_text:
        pair = "USDJPY"

    elif "BTC" in detected_text:
        pair = "BITCOIN"

    elif "XAUUSD" in detected_text:
        pair = "GOLD"

    # --------------------------------------
    # SETUP TYPE
    # --------------------------------------

    sell_detected = (
        "SELL" in detected_text
    )

    buy_detected = (
        "BUY" in detected_text
    )

    tp_detected = (
        "TP" in detected_text
    )

    sl_detected = (
        "SL" in detected_text
    )

    # --------------------------------------
    # IMAGE ANALYSIS
    # --------------------------------------

    gray = cv2.cvtColor(
        img,
        cv2.COLOR_BGR2GRAY
    )

    edges = cv2.Canny(
        gray,
        100,
        200
    )

    edge_count = np.sum(edges > 0)

    # --------------------------------------
    # AI RESPONSE
    # --------------------------------------

    response = []

    if pair:

        response.append(
            f"{pair} chart detected."
        )

    if sell_detected and not buy_detected:

        response.append(
            "Bearish sell setup visible."
        )

    elif buy_detected and not sell_detected:

        response.append(
            "Bullish buy setup visible."
        )

    elif buy_detected and sell_detected:

        response.append(
            "Both buy and sell elements detected."
        )

    if tp_detected:

        response.append(
            "Take profit levels visible."
        )

    if sl_detected:

        response.append(
            "Stop loss levels visible."
        )

    # --------------------------------------
    # MARKET COMPLEXITY
    # --------------------------------------

    if edge_count > 80000:

        response.append(
            "Chart structure appears complex."
        )

    elif edge_count > 40000:

        response.append(
            "Moderate chart activity detected."
        )

    else:

        response.append(
            "Low chart activity detected."
        )

    # --------------------------------------
    # FINAL
    # --------------------------------------

    if len(response) == 0:

        return (
            "No trading chart detected."
        )

    return " ".join(response)

from vision import capture_screen
import cv2
import numpy as np
import easyocr


reader = easyocr.Reader(
    ['en'],
    gpu=False
)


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

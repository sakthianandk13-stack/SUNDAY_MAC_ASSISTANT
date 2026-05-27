import cv2
import numpy as np


def analyze_chart(image_path):

    img = cv2.imread(image_path)

    height, width, _ = img.shape

    analysis = []

    # ------------------------------------------------
    # BASIC DETECTION
    # ------------------------------------------------

    analysis.append(
        f"Chart resolution: {width}x{height}"
    )

    # ------------------------------------------------
    # COLOR DETECTION
    # ------------------------------------------------

    mean_color = img.mean(axis=(0, 1))

    blue = mean_color[0]
    green = mean_color[1]
    red = mean_color[2]

    if red > blue:

        analysis.append(
            "Bearish/red dominance detected"
        )

    else:

        analysis.append(
            "Bullish/blue dominance detected"
        )

    # ------------------------------------------------
    # EDGE DETECTION
    # ------------------------------------------------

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

    analysis.append(
        f"Detected chart edges: {edge_count}"
    )

    # ------------------------------------------------
    # FINAL REPORT
    # ------------------------------------------------

    result = "\n".join(analysis)

    return result

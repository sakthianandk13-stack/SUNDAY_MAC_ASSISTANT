import mss
import cv2
import numpy as np
import easyocr
from PIL import Image


reader = easyocr.Reader(['en'])


def capture_screen():

    with mss.mss() as sct:

        monitor = sct.monitors[1]

        screenshot = sct.grab(monitor)

        img = np.array(screenshot)

        return img


def save_screen(filename="screen.png"):

    img = capture_screen()

    cv2.imwrite(filename, img)

    return filename


def read_screen_text():

    img = capture_screen()

    results = reader.readtext(img)

    detected_text = []

    for result in results:

        detected_text.append(result[1])

    return " ".join(detected_text)

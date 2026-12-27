"""Webcam capture, run as a separate process: python camera.py <output path>.

SPACE saves a photo, ESC cancels.
"""
import os
import sys

import cv2

WINDOW = "Press SPACE to capture, ESC to cancel"


def capture(outputPath: str) -> bool:
    os.makedirs(os.path.dirname(outputPath), exist_ok=True)
    cam = cv2.VideoCapture(0)
    try:
        while True:
            ok, frame = cam.read()
            if not ok:
                print("Could not read from the camera")
                return False
            cv2.imshow(WINDOW, frame)
            key = cv2.waitKey(1) % 256
            if key == 27:
                return False
            if key == 32:
                return cv2.imwrite(outputPath, frame)
    finally:
        cam.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    capture(sys.argv[1])

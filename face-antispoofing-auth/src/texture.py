"""
texture.py
-----------
Cheap texture-based spoof check using Laplacian variance.

Real skin photographed by a webcam at close range typically shows
fine micro-texture (pores, subtle shadows, slight noise) that produces
a moderate-to-high Laplacian variance. Printed photos and phone-screen
recaptures often look comparatively flat or show uniform glare, which
tends to produce a lower variance.

This is intentionally a simple, explainable heuristic - not a deep
learning model. It is meant to be a quick "second opinion" alongside
liveness detection, not a standalone solution. See README's Limitations
section for what this technique does and does not catch.
"""

import cv2
import numpy as np


def sharpness_score(gray_roi: np.ndarray) -> float:
    """
    Returns the variance of the Laplacian (second-derivative edge map)
    of a grayscale image region. Higher = more fine detail/texture.
    """
    if gray_roi is None or gray_roi.size == 0:
        return 0.0
    return float(cv2.Laplacian(gray_roi, cv2.CV_64F).var())


def extract_face_roi_gray(frame_bgr: np.ndarray, landmarks, frame_w: int, frame_h: int):
    """
    Builds a tight bounding box around all face mesh landmarks and
    returns the corresponding grayscale crop, along with the box
    coordinates (useful for drawing on screen).
    """
    xs = [lm.x * frame_w for lm in landmarks]
    ys = [lm.y * frame_h for lm in landmarks]

    x1, x2 = int(min(xs)), int(max(xs))
    y1, y2 = int(min(ys)), int(max(ys))
    x1, y1 = max(0, x1), max(0, y1)
    x2, y2 = min(frame_w, x2), min(frame_h, y2)

    roi_bgr = frame_bgr[y1:y2, x1:x2]
    roi_gray = cv2.cvtColor(roi_bgr, cv2.COLOR_BGR2GRAY) if roi_bgr.size else None

    return roi_gray, (x1, y1, x2, y2)

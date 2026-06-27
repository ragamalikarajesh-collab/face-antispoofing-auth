"""
liveness.py
------------
Blink-based liveness detection using the Eye Aspect Ratio (EAR).

A real, live face will blink naturally within a few seconds. A static
image (printed photo, phone screen photo) presented to the camera
cannot blink - its EAR value stays constant. This is the core
"presentation attack" defense in this project.

Reference concept: Soukupová & Čech, "Real-Time Eye Blink Detection
Using Facial Landmarks" (2016) - this module implements a simplified,
beginner-friendly version of that idea using Mediapipe Face Mesh
landmarks instead of dlib.
"""

import numpy as np


class BlinkDetector:
    """Tracks eye-openness over time and flags when a full blink (close
    -> reopen) has occurred within a rolling session."""

    def __init__(self, ear_threshold: float, left_eye_idx, right_eye_idx):
        self.ear_threshold = ear_threshold
        self.left_eye_idx = left_eye_idx
        self.right_eye_idx = right_eye_idx
        self._eyes_were_closed = False
        self.blink_detected = False

    def reset(self):
        """Call this when starting a new authentication attempt."""
        self._eyes_were_closed = False
        self.blink_detected = False

    @staticmethod
    def _eye_aspect_ratio(landmarks, eye_indices, frame_w, frame_h):
        """
        EAR = (sum of two vertical eye distances) / (2 * horizontal distance)

        Geometrically: when an eye is open, the vertical distance between
        the upper and lower eyelid landmarks is relatively large compared
        to the horizontal eye width. When the eye closes, that vertical
        distance shrinks toward zero, so EAR drops sharply.
        """
        pts = np.array([
            (landmarks[idx].x * frame_w, landmarks[idx].y * frame_h)
            for idx in eye_indices
        ])

        vertical_1 = np.linalg.norm(pts[1] - pts[5])
        vertical_2 = np.linalg.norm(pts[2] - pts[4])
        horizontal = np.linalg.norm(pts[0] - pts[3])

        if horizontal == 0:
            return 0.0
        return (vertical_1 + vertical_2) / (2.0 * horizontal)

    def update(self, landmarks, frame_w: int, frame_h: int) -> float:
        """
        Feed in the current frame's landmarks. Updates internal blink
        state and returns the current average EAR (useful for on-screen
        debug display).
        """
        left_ear = self._eye_aspect_ratio(landmarks, self.left_eye_idx, frame_w, frame_h)
        right_ear = self._eye_aspect_ratio(landmarks, self.right_eye_idx, frame_w, frame_h)
        avg_ear = (left_ear + right_ear) / 2.0

        if avg_ear < self.ear_threshold:
            self._eyes_were_closed = True
        elif self._eyes_were_closed and avg_ear >= self.ear_threshold:
            # Eyes were closed last frame and are open again now -> a blink completed
            self.blink_detected = True
            self._eyes_were_closed = False

        return avg_ear

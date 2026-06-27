"""
Unit tests for liveness.py - these run without a webcam by faking
landmark objects, so they work in CI / on any machine.
"""

import unittest
from types import SimpleNamespace

from src.liveness import BlinkDetector
from src.config import LEFT_EYE, RIGHT_EYE, EAR_THRESHOLD


def make_fake_landmarks(eye_open: bool):
    """
    Builds a minimal fake landmark list (478 mediapipe points, but we
    only populate the indices the eyes actually use) representing
    either an open eye (tall vertical gap) or a closed eye (near-zero
    vertical gap), for both LEFT_EYE and RIGHT_EYE indices.
    """
    num_points = 478
    landmarks = [SimpleNamespace(x=0.5, y=0.5) for _ in range(num_points)]

    vertical_gap = 0.04 if eye_open else 0.002
    horizontal_gap = 0.08

    for eye_indices in (LEFT_EYE, RIGHT_EYE):
        p0, p1, p2, p3, p4, p5 = eye_indices
        # p0/p3 = horizontal corners, p1/p5 and p2/p4 = vertical pairs
        landmarks[p0] = SimpleNamespace(x=0.40, y=0.50)
        landmarks[p3] = SimpleNamespace(x=0.40 + horizontal_gap, y=0.50)
        landmarks[p1] = SimpleNamespace(x=0.43, y=0.50 - vertical_gap)
        landmarks[p5] = SimpleNamespace(x=0.43, y=0.50 + vertical_gap)
        landmarks[p2] = SimpleNamespace(x=0.46, y=0.50 - vertical_gap)
        landmarks[p4] = SimpleNamespace(x=0.46, y=0.50 + vertical_gap)

    return landmarks


class TestBlinkDetector(unittest.TestCase):
    def setUp(self):
        self.detector = BlinkDetector(EAR_THRESHOLD, LEFT_EYE, RIGHT_EYE)

    def test_open_eyes_have_high_ear(self):
        landmarks = make_fake_landmarks(eye_open=True)
        ear = self.detector.update(landmarks, frame_w=640, frame_h=480)
        self.assertGreater(ear, EAR_THRESHOLD)

    def test_closed_eyes_have_low_ear(self):
        landmarks = make_fake_landmarks(eye_open=False)
        ear = self.detector.update(landmarks, frame_w=640, frame_h=480)
        self.assertLess(ear, EAR_THRESHOLD)

    def test_full_blink_sequence_is_detected(self):
        open_landmarks = make_fake_landmarks(eye_open=True)
        closed_landmarks = make_fake_landmarks(eye_open=False)

        # Sequence: open -> closed -> open  (a full blink)
        self.detector.update(open_landmarks, 640, 480)
        self.assertFalse(self.detector.blink_detected)

        self.detector.update(closed_landmarks, 640, 480)
        self.assertFalse(self.detector.blink_detected)  # not yet - still need reopen

        self.detector.update(open_landmarks, 640, 480)
        self.assertTrue(self.detector.blink_detected)  # blink completed

    def test_no_blink_if_eyes_stay_open(self):
        open_landmarks = make_fake_landmarks(eye_open=True)
        for _ in range(10):
            self.detector.update(open_landmarks, 640, 480)
        self.assertFalse(self.detector.blink_detected)

    def test_reset_clears_blink_state(self):
        open_landmarks = make_fake_landmarks(eye_open=True)
        closed_landmarks = make_fake_landmarks(eye_open=False)
        self.detector.update(open_landmarks, 640, 480)
        self.detector.update(closed_landmarks, 640, 480)
        self.detector.update(open_landmarks, 640, 480)
        self.assertTrue(self.detector.blink_detected)

        self.detector.reset()
        self.assertFalse(self.detector.blink_detected)


if __name__ == "__main__":
    unittest.main()

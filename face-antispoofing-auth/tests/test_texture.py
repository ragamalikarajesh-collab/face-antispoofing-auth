"""
Unit tests for texture.py - verifies the sharpness scoring behaves
sensibly on synthetic images (no webcam needed).
"""

import unittest
import numpy as np

from src.texture import sharpness_score


class TestSharpnessScore(unittest.TestCase):
    def test_flat_image_has_low_score(self):
        flat = np.full((100, 100), 128, dtype=np.uint8)
        score = sharpness_score(flat)
        self.assertAlmostEqual(score, 0.0, delta=1.0)

    def test_noisy_image_has_higher_score_than_flat(self):
        rng = np.random.default_rng(42)
        noisy = rng.integers(0, 255, size=(100, 100), dtype=np.uint8)
        flat = np.full((100, 100), 128, dtype=np.uint8)

        noisy_score = sharpness_score(noisy)
        flat_score = sharpness_score(flat)
        self.assertGreater(noisy_score, flat_score)

    def test_empty_array_returns_zero(self):
        empty = np.array([])
        self.assertEqual(sharpness_score(empty), 0.0)

    def test_none_input_returns_zero(self):
        self.assertEqual(sharpness_score(None), 0.0)


if __name__ == "__main__":
    unittest.main()

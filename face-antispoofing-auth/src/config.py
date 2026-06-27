"""
Central configuration for the Face Anti-Spoofing Authentication System.
Keeping every tunable value here means you never have to hunt through
the detection logic to adjust sensitivity.
"""

# --- Liveness (blink) detection ---
EAR_THRESHOLD = 0.21          # EAR below this = eyes considered "closed"
BLINK_WINDOW_SECONDS = 4.0    # must see one full blink within this window

# --- Texture (spoof) detection ---
SHARPNESS_THRESHOLD = 60.0    # Laplacian variance below this = "too flat" (likely photo)

# --- Mediapipe Face Mesh landmark indices for eyes (6 points each) ---
LEFT_EYE = [362, 385, 387, 263, 373, 380]
RIGHT_EYE = [33, 160, 158, 133, 153, 144]

# --- Mediapipe model settings ---
MAX_NUM_FACES = 1
MIN_DETECTION_CONFIDENCE = 0.5
MIN_TRACKING_CONFIDENCE = 0.5

# --- Logging ---
LOG_FILE = "logs/spoof_log.csv"

# --- Camera ---
CAMERA_INDEX = 0

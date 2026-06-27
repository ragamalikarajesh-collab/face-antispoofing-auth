"""
main.py
-------
Entry point for the Face Anti-Spoofing Authentication System.

Pipeline per session:
 1. Capture webcam frames, run Mediapipe Face Mesh.
 2. Track Eye Aspect Ratio (EAR) to detect a natural blink (liveness).
 3. Measure Laplacian variance on the face region (texture / flatness check).
 4. If a blink occurs AND texture passes -> ACCESS GRANTED.
    Otherwise, after the time window expires -> ACCESS DENIED.
 5. Every decision is timestamped and written to logs/spoof_log.csv.

Run with:  python -m src.main   (from the project root)
Controls:  'r' = retry attempt   |   'q' = quit
"""

import time

import cv2
import mediapipe as mp

from src import config
from src.liveness import BlinkDetector
from src.texture import sharpness_score, extract_face_roi_gray
from src.security_logger import SecurityLogger


def run():
    mp_face_mesh = mp.solutions.face_mesh
    face_mesh = mp_face_mesh.FaceMesh(
        max_num_faces=config.MAX_NUM_FACES,
        refine_landmarks=True,
        min_detection_confidence=config.MIN_DETECTION_CONFIDENCE,
        min_tracking_confidence=config.MIN_TRACKING_CONFIDENCE,
    )

    blink_detector = BlinkDetector(
        ear_threshold=config.EAR_THRESHOLD,
        left_eye_idx=config.LEFT_EYE,
        right_eye_idx=config.RIGHT_EYE,
    )
    logger = SecurityLogger(config.LOG_FILE)

    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    if not cap.isOpened():
        print("ERROR: Could not access webcam. Close other apps using the camera and retry.")
        return

    session_start = time.time()
    decision_made = False
    decision_text = ""
    decision_color = (255, 255, 255)

    print("=" * 60)
    print(" Face Anti-Spoofing Authentication - press 'q' to quit")
    print(" Look at the camera and blink naturally within the time window.")
    print(" Press 'r' at any time to retry the attempt.")
    print("=" * 60)

    while True:
        ret, frame = cap.read()
        if not ret:
            print("WARNING: Failed to read from camera.")
            break

        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb)

        elapsed = time.time() - session_start
        time_left = max(0.0, config.BLINK_WINDOW_SECONDS - elapsed)

        if results.multi_face_landmarks and not decision_made:
            landmarks = results.multi_face_landmarks[0].landmark

            avg_ear = blink_detector.update(landmarks, w, h)
            face_gray, (x1, y1, x2, y2) = extract_face_roi_gray(frame, landmarks, w, h)
            sharp_score = sharpness_score(face_gray)

            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 255), 2)
            cv2.putText(frame, f"EAR: {avg_ear:.2f}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(frame, f"Sharpness: {sharp_score:.1f}", (10, 55),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(frame, f"Time left: {time_left:.1f}s", (10, 80),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

            if blink_detector.blink_detected:
                if sharp_score >= config.SHARPNESS_THRESHOLD:
                    decision_text = "ACCESS GRANTED - Live face detected"
                    decision_color = (0, 200, 0)
                    logger.log("GRANTED", "blink + texture check passed")
                else:
                    decision_text = "ACCESS DENIED - Flat texture (possible photo)"
                    decision_color = (0, 0, 255)
                    logger.log("DENIED", "blink passed but texture too flat")
                decision_made = True

            elif time_left <= 0:
                decision_text = "ACCESS DENIED - No blink detected (possible spoof)"
                decision_color = (0, 0, 255)
                logger.log("DENIED", "no blink within time window")
                decision_made = True

        elif not results.multi_face_landmarks:
            cv2.putText(frame, "No face detected", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

        if decision_made:
            cv2.putText(frame, decision_text, (10, h - 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, decision_color, 2)
            cv2.putText(frame, "Press 'r' to retry, 'q' to quit", (10, h - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        cv2.imshow("Face Anti-Spoofing Auth", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('r'):
            blink_detector.reset()
            decision_made = False
            session_start = time.time()

    cap.release()
    cv2.destroyAllWindows()
    face_mesh.close()


if __name__ == "__main__":
    run()

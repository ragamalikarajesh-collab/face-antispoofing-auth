# Face Anti-Spoofing Authentication System

A webcam-based authentication demo that doesn't just detect a face — it checks whether the face is a **live person** or a **spoof** (printed photo, phone screen recapture) before granting access.

This is a classical-computer-vision implementation of **presentation attack detection (PAD)**, the security concept behind real biometric face-unlock systems (e.g. phone face ID). It defends against the simplest and most common attack: holding up a photo of someone's face to fool a face-recognition camera.

## How it works

The system runs two independent checks before granting access:

1. **Liveness detection (blink-based)** — Using [Mediapipe Face Mesh](https://github.com/google/mediapipe) landmarks, the system tracks the **Eye Aspect Ratio (EAR)** of both eyes every frame. EAR is the ratio of vertical eye-opening distance to horizontal eye width. A real blink causes EAR to drop sharply and recover — a static photo's EAR never changes. This technique is a simplified version of the method described in Soukupová & Čech (2016), *"Real-Time Eye Blink Detection Using Facial Landmarks."*

2. **Texture analysis (flatness check)** — The system crops the detected face region and computes the **variance of the Laplacian** (an edge-density / sharpness measure) on it. Real skin photographed up close typically shows more fine micro-texture than a printed photo or a phone-screen recapture, which tends to look comparatively flat.

If **both** checks pass within a time window → **ACCESS GRANTED**.
If either check fails → **ACCESS DENIED**, and the attempt is logged.

Every attempt (granted or denied) is written to `logs/spoof_log.csv` with a timestamp and reason — functioning as an intrusion/access log, the way a real access-control system would record entry attempts.

## Threat model

| | |
|---|---|
| **Asset being protected** | A face-based "access granted" decision |
| **Attacker goal** | Get "ACCESS GRANTED" without being the legitimate live user |
| **Attack vector covered** | Presentation attack using a printed photo or a static phone-screen photo of the victim's face |
| **Defense** | Liveness detection (blink) + texture analysis (flatness) |
| **Out of scope (see Limitations)** | Video replay attacks, deepfakes, 3D masks, infrared/depth spoofing |

## Demo / how to test it like an attacker

| Test case | Expected result |
|---|---|
| Your real face, webcam | ACCESS GRANTED (after a natural blink) |
| Printed photo of your face held up to webcam | ACCESS DENIED (no blink, or texture too flat) |
| Phone screen showing a *photo* of your face | ACCESS DENIED (no blink, or screen glare flattens texture) |
| Phone screen *playing a video* of your face | **Likely still bypasses this system** — documented honestly in Limitations below |

## Project structure

```
face-antispoofing-auth/
├── src/
│   ├── __init__.py
│   ├── config.py            # all tunable thresholds in one place
│   ├── liveness.py           # EAR calculation + blink detection
│   ├── texture.py            # Laplacian variance texture check
│   ├── security_logger.py    # CSV access-log writer/reader
│   └── main.py                # webcam loop, decision logic, UI overlay
├── tests/
│   ├── test_liveness.py      # unit tests for blink detection (no webcam needed)
│   └── test_texture.py       # unit tests for sharpness scoring
├── logs/                       # spoof_log.csv is generated here at runtime
├── view_log_summary.py        # CLI tool to summarize granted/denied attempts
├── requirements.txt
└── README.md
```

## Setup

Requires Python 3.9+ and a webcam.

```bash
git clone https://github.com/<your-username>/face-antispoofing-auth.git
cd face-antispoofing-auth
pip install -r requirements.txt
```

## Usage

Run the authentication system:

```bash
python -m src.main
```

- Look at the camera and blink naturally within the on-screen countdown.
- Press **`r`** to retry an attempt.
- Press **`q`** to quit.

After a few sessions, view a summary of all logged attempts:

```bash
python view_log_summary.py
```

Run the test suite:

```bash
python -m unittest discover -s tests -v
```

## Tuning

All thresholds live in `src/config.py`:

| Setting | Meaning | Default |
|---|---|---|
| `EAR_THRESHOLD` | EAR value below which eyes are considered closed | `0.21` |
| `BLINK_WINDOW_SECONDS` | Time allowed to detect one blink | `4.0` |
| `SHARPNESS_THRESHOLD` | Laplacian variance below which texture is "too flat" | `60.0` |

If your webcam is poorly lit or low-resolution, you may need to lower `SHARPNESS_THRESHOLD`, since darker/noisier video naturally has different baseline sharpness. Test against your own real face a few times and adjust based on the on-screen debug values before relying on the defaults.

## Limitations (read this before calling it "production-ready")

This project uses **classical, explainable computer-vision heuristics** — not a deep-learning spoof-detection model. That's intentional (it keeps the code understandable and dependency-light), but it means there are real gaps:

- **Video replay attacks bypass this system.** A video of the legitimate user playing on a phone or monitor will blink naturally and can have enough texture to pass — this implementation has no defense against that class of attack.
- **No defense against deepfakes or 3D masks.** Those require deep-learning-based liveness models trained on large spoof datasets, or hardware solutions (depth/IR sensors), which is out of scope for a single-webcam classical CV project.
- **Texture thresholds are camera- and lighting-dependent.** A value tuned on one webcam/lighting setup may need recalibration on another.
- **This is a single-factor demo**, not a hardened authentication system. It has no encryption, no secure enrollment/template storage, no rate-limiting, and is not intended to gate anything beyond a local demo.

These limitations are worth stating explicitly in any report or write-up — naming what a defense *doesn't* cover is itself good security practice, not a weakness to hide.

## Possible extensions

- Combine with a face-recognition step (e.g. `face_recognition` library) so it's not just "is this a live face" but "is this a live face *matching enrolled user X*."
- Add head-pose/parallax check (ask user to turn head slightly) as a third liveness signal.
- Train a small CNN spoof classifier (e.g. on the [CASIA-FASD](http://www.cbsr.ia.ac.cn/english/FASDB_Agreement/Agreement.pdf) or [Replay-Attack](https://www.idiap.ch/en/scientific-research/data/replayattack) datasets) to replace the heuristic texture check with a learned one.
- Build a small Flask/Streamlit dashboard over `spoof_log.csv` for a nicer visual demo.

## License

MIT — see `LICENSE`.

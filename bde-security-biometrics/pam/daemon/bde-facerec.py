#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode, kilo) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode, kilo) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
BDE Facial Recognition Sensor with Liveness Detection
Captures a face via camera (/dev/video0 by default), detects it with YuNet,
and extracts a 128-dim feature vector with SF face recognizer.

Liveness: captures multiple frames over LIVENESS_DURATION seconds and tracks
face position/scale across frames. A static photo or video replay shows no
natural micro-movement, so the liveness check rejects it. Requires the user
to move their head slightly during the capture window.

This is facial recognition geometry + movement liveness, not bioelectrical.
Movement liveness raises the bar against photo replay but is not
cryptographically strong against a high-quality video replay. Treat as a
convenience signal, never as the sole gate on a privileged action.
"""
import hashlib
import os
import struct
import sys
import time
from pathlib import Path

import cv2
import numpy as np

MODEL_DIR = os.environ.get(
    "BDE_MODELS_DIR",
    str(Path(__file__).resolve().parent.parent.parent / "models"),
)
DETECTION_MODEL = os.path.join(MODEL_DIR, "face_detection_yunet_2023mar.onnx")
RECOGNITION_MODEL = os.path.join(MODEL_DIR, "face_recognition_sface_2021dec.onnx")

CAMERA_INDEX = int(os.environ.get("BDE_CAMERA_INDEX", "0"))
CAMERA_WIDTH = int(os.environ.get("BDE_CAMERA_WIDTH", "640"))
CAMERA_HEIGHT = int(os.environ.get("BDE_CAMERA_HEIGHT", "480"))

LIVENESS_DURATION = float(os.environ.get("BDE_LIVENESS_DURATION", "2.5"))
LIVENESS_MIN_MOVE_PX = float(os.environ.get("BDE_LIVENESS_MIN_MOVE_PX", "12.0"))
LIVENESS_MIN_SCALE_RATIO = float(os.environ.get("BDE_LIVENESS_MIN_SCALE_RATIO", "0.03"))

_detector = None
_recognizer = None


def _load_models():
    global _detector, _recognizer
    if _detector is not None and _recognizer is not None:
        return
    if not os.path.exists(DETECTION_MODEL):
        raise RuntimeError(f"detection model not found: {DETECTION_MODEL}")
    if not os.path.exists(RECOGNITION_MODEL):
        raise RuntimeError(f"recognition model not found: {RECOGNITION_MODEL}")
    _detector = cv2.FaceDetectorYN_create(
        DETECTION_MODEL, "",
        (CAMERA_WIDTH, CAMERA_HEIGHT),
        score_threshold=0.6,
        nms_threshold=0.3,
        top_k=5000,
    )
    _recognizer = cv2.FaceRecognizerSF_create(RECOGNITION_MODEL, "")


def capture_frames(duration=LIVENESS_DURATION):
    """Capture frames for `duration` seconds, returning list of (frame, face_box_or_None)."""
    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        cap.release()
        raise RuntimeError(f"cannot open camera {CAMERA_INDEX}")
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)

    _detector.setInputSize((CAMERA_WIDTH, CAMERA_HEIGHT))
    samples = []
    deadline = time.time() + duration
    while time.time() < deadline:
        ret, frame = cap.read()
        if not ret or frame is None:
            continue
        _, faces = _detector.detect(frame)
        box = None
        if faces is not None and len(faces) > 0:
            box = max(faces, key=lambda f: f[4])  # x, y, w, h, confidence
        samples.append((frame, box))
        # Small sleep to avoid hammering the camera and to spread samples in time.
        time.sleep(0.08)

    cap.release()
    return samples


def _face_metrics(box):
    """Return (center_x, center_y, area) for a face box, or None."""
    if box is None:
        return None
    x, y, w, h = box[:4]
    return (x + w / 2.0, y + h / 2.0, float(w * h))


def check_liveness(samples):
    """
    Determine liveness from tracked face position/scale over time.
    Returns (is_live: bool, detail: str, best_box: np.ndarray or None).
    """
    tracked = []
    for frame, box in samples:
        m = _face_metrics(box)
        if m is not None:
            tracked.append((frame, box, m))

    if len(tracked) < 2:
        return False, "no_face_tracked", None

    positions = [(m[0], m[1]) for _, _, m in tracked]
    scales = [m[2] for _, _, m in tracked]

    # Max displacement in pixels between any two consecutive positions.
    max_move_px = 0.0
    for i in range(1, len(positions)):
        dx = positions[i][0] - positions[i - 1][0]
        dy = positions[i][1] - positions[i - 1][1]
        move = (dx * dx + dy * dy) ** 0.5
        if move > max_move_px:
            max_move_px = move

    # Scale variation ratio (max/min - 1), indicates moving toward/away.
    smin = min(scales)
    smax = max(scales)
    scale_ratio = (smax / smin - 1.0) if smin > 0 else 0.0

    # Pick the sharpest/highest-confidence frame for feature extraction.
    best = max(tracked, key=lambda t: t[1][4] if t[1] is not None else 0)
    best_box = best[1]

    live = (max_move_px >= LIVENESS_MIN_MOVE_PX) or (scale_ratio >= LIVENESS_MIN_SCALE_RATIO)
    detail = f"max_move_px={max_move_px:.1f} scale_ratio={scale_ratio:.3f}"
    return live, detail, best_box


def capture_signature(num_samples=1):
    """
    Capture face with liveness detection. Returns a signature dict:
    {features, hash, raw_bytes, source, num_features, num_samples, confidence,
     liveness, liveness_detail}
    """
    _load_models()
    samples = capture_frames(LIVENESS_DURATION)

    live, detail, best_box = check_liveness(samples)
    if not live:
        return {
            "status": "liveness_failed",
            "reason": "no_liveness_movement",
            "detail": detail,
            "source": "facerec",
        }

    # Extract feature from the best frame.
    frame = None
    for f, box in samples:
        if box is not None and np.allclose(box, best_box):
            frame = f
            break
    if frame is None:
        # Fall back to any frame with a face.
        for f, box in samples:
            if box is not None:
                frame = f
                best_box = box
                break

    if frame is None or best_box is None:
        return {
            "status": "error",
            "reason": "no_usable_frame",
            "source": "facerec",
        }

    face = np.array([best_box[0], best_box[1], best_box[2], best_box[3], 1.0])
    aligned = _recognizer.alignCrop(frame, face)
    feature = _recognizer.feature(aligned)  # shape (1, 128), float32
    feature = feature.flatten().astype(np.float64)

    sig_bytes = struct.pack(f"{len(feature)}d", *feature.tolist())
    bio_hash = hashlib.sha256(sig_bytes).hexdigest()

    return {
        "features": feature.tolist(),
        "hash": bio_hash,
        "raw_bytes": sig_bytes.hex(),
        "source": "facerec",
        "num_features": int(len(feature)),
        "num_samples": 1,
        "confidence": float(face[4]),
        "liveness": True,
        "liveness_detail": detail,
    }


if __name__ == "__main__":
    sig = capture_signature()
    if sig.get("status") == "liveness_failed":
        print(f"Liveness FAILED: {sig.get('detail')}")
    elif sig.get("status") == "error":
        print(f"Error: {sig.get('reason')}")
    else:
        print(f"Face signature ({sig['source']}):")
        print(f"  Hash: {sig['hash']}")
        print(f"  Features: {sig['num_features']} dims")
        print(f"  Liveness: {sig.get('liveness')} ({sig.get('liveness_detail')})")

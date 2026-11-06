# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Audio feature extraction via raw PCM + numpy FFT.

Streams decoded audio through ffmpeg into numpy arrays, then computes per-frame:
- RMS energy
- Spectral centroid (brightness)
- Spectral rolloff
- Zero crossing rate
- Vocal/bass energy via FFT band separation
- Beat onset detection via spectral flux peaks
"""
from __future__ import annotations
import json
import math
import subprocess
from pathlib import Path
from typing import List, Dict, Any, Tuple

import numpy as np


def _decode_mono(audio_path: str, target_sr: int = 16000) -> np.ndarray:
    """Decode audio to mono float32 numpy array at target_sr."""
    cmd = [
        "ffmpeg", "-i", audio_path,
        "-f", "s16le", "-acodec", "pcm_s16le",
        "-ac", "1", "-ar", str(target_sr),
        "-",
    ]
    res = subprocess.run(cmd, capture_output=True, timeout=120)
    if res.returncode != 0:
        raise RuntimeError(res.stderr[-300:])
    raw = np.frombuffer(res.stdout, dtype=np.int16)
    return raw.astype(np.float32) / 32768.0


def _frame_buffer(signal: np.ndarray, frame_len: int, hop: int) -> np.ndarray:
    """Return (n_frames, frame_len) framed signal."""
    n = max(1, (len(signal) - frame_len) // hop + 1)
    out = np.zeros((n, frame_len), dtype=np.float32)
    for i in range(n):
        start = i * hop
        end = start + frame_len
        if end <= len(signal):
            out[i] = signal[start:end]
        else:
            out[i, : len(signal) - start] = signal[start:]
    return out


def _rms(frames: np.ndarray) -> np.ndarray:
    return np.sqrt(np.mean(frames ** 2, axis=1))


def _zcr(frames: np.ndarray) -> np.ndarray:
    return np.mean(np.abs(np.diff(np.sign(frames), axis=1)), axis=1) / 2


def _spectral_centroid(frames: np.ndarray, sr: int) -> np.ndarray:
    n = frames.shape[1]
    freqs = np.fft.rfftfreq(n, d=1 / sr)
    mag = np.abs(np.fft.rfft(frames, axis=1))
    mag_sum = mag.sum(axis=1, keepdims=True) + 1e-9
    return (freqs * mag).sum(axis=1) / mag_sum[:, 0]


def _spectral_rolloff(frames: np.ndarray, sr: int, rolloff: float = 0.85) -> np.ndarray:
    n = frames.shape[1]
    freqs = np.fft.rfftfreq(n, d=1 / sr)
    mag = np.abs(np.fft.rfft(frames, axis=1))
    cum = np.cumsum(mag, axis=1)
    threshold = rolloff * cum[:, -1:]
    idx = np.argmax(cum >= threshold, axis=1)
    return freqs[idx]


def _band_energy(frames: np.ndarray, sr: int, lo: float, hi: float) -> np.ndarray:
    n = frames.shape[1]
    freqs = np.fft.rfftfreq(n, d=1 / sr)
    mask = (freqs >= lo) & (freqs <= hi)
    mag = np.abs(np.fft.rfft(frames, axis=1)) ** 2
    band = mag[:, mask].sum(axis=1)
    total = mag.sum(axis=1) + 1e-9
    return band / total


def _spectral_flux(frames: np.ndarray) -> np.ndarray:
    mag = np.abs(np.fft.rfft(frames, axis=1))
    diff = np.diff(mag, axis=0)
    flux = np.sqrt(np.sum(diff ** 2, axis=1))
    return np.concatenate([np.array([0.0]), flux])


def _detect_onsets(flux: np.ndarray, threshold: float = 1.5) -> List[int]:
    """Detect onset frame indices from spectral flux."""
    if len(flux) < 3:
        return []
    mean = np.mean(flux)
    std = np.std(flux)
    thresh = threshold * std
    peaks = []
    for i in range(1, len(flux) - 1):
        if flux[i] > mean + thresh and flux[i] > flux[i - 1] and flux[i] > flux[i + 1]:
            peaks.append(i)
    return peaks


def get_duration(audio_path: str) -> float:
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", audio_path],
            capture_output=True, text=True, timeout=30,
        ).stdout.strip()
        return float(out or 0)
    except Exception:
        return 0.0


def extract_segment_features(
    audio_path: str,
    segment_ms: int = 500,
    sr: int = 16000,
    frame_ms: int = 50,
    hop_ms: int = 25,
) -> List[Dict[str, Any]]:
    """Extract features per N-ms segment using FFT-based analysis."""
    try:
        signal = _decode_mono(audio_path, sr)
    except Exception:
        return []

    dur = len(signal) / sr
    if dur <= 0:
        return []

    frame_len = int(sr * frame_ms / 1000)
    hop = int(sr * hop_ms / 1000)
    frames = _frame_buffer(signal, frame_len, hop)

    rms = _rms(frames)
    zcr = _zcr(frames)
    centroid = _spectral_centroid(frames, sr)
    rolloff = _spectral_rolloff(frames, sr)
    vocal = _band_energy(frames, sr, 300, 3000)
    bass = _band_energy(frames, sr, 20, 150)
    flux = _spectral_flux(frames)

    # Convert frame-level to segment-level
    seg_frames = max(1, int(segment_ms / hop_ms))
    segments: List[Dict[str, Any]] = []
    t = 0.0
    idx = 0
    seg_idx = 0

    while t < dur:
        end_t = min(t + segment_ms / 1000.0, dur)
        start_f = int(t * 1000 / hop_ms)
        end_f = min(start_f + seg_frames, len(rms))

        if start_f < len(rms):
            seg_rms = float(np.mean(rms[start_f:end_f]))
            seg_zcr = float(np.mean(zcr[start_f:end_f]))
            seg_centroid = float(np.mean(centroid[start_f:end_f]))
            seg_rolloff = float(np.mean(rolloff[start_f:end_f]))
            seg_vocal = float(np.mean(vocal[start_f:end_f]))
            seg_bass = float(np.mean(bass[start_f:end_f]))
            seg_flux = float(np.mean(flux[start_f:end_f]))

            energy = max(0.0, min(1.0, (seg_rms * 3.0)))
            vocal_presence = max(0.0, min(1.0, seg_vocal * 2.5))
            bass_energy = max(0.0, min(1.0, seg_bass * 2.5))
            spectral_flux = max(0.0, min(1.0, seg_flux * 5.0))

            segments.append({
                "index": seg_idx,
                "start_ms": int(t * 1000),
                "end_ms": int(end_t * 1000),
                "rms": seg_rms,
                "peak": seg_rms * 1.2,
                "zcr": seg_zcr,
                "vocal_presence": vocal_presence,
                "bass_energy": bass_energy,
                "spectral_flux": spectral_flux,
                "energy": energy,
                "spectral_centroid": seg_centroid,
                "spectral_rolloff": seg_rolloff,
            })
            seg_idx += 1

        t = end_t

    return segments


def analyze_audio(audio_path: str, segment_ms: int = 500) -> Dict[str, Any]:
    """Full analysis: features + beat map."""
    feats = extract_segment_features(audio_path, segment_ms)
    duration = get_duration(audio_path)
    beats = _detect_beats_from_flux(audio_path, feats)
    return {
        "duration_ms": int(duration * 1000),
        "segment_ms": segment_ms,
        "features": feats,
        "beats": beats,
    }


def _detect_beats_from_flux(audio_path: str, features: List[Dict[str, Any]]) -> List[int]:
    if not features:
        return []
    energies = [f.get("energy", 0.0) for f in features]
    if len(energies) < 3:
        return []
    mean_e = sum(energies) / len(energies)
    std_e = (sum((e - mean_e) ** 2 for e in energies) / len(energies)) ** 0.5
    threshold = mean_e + 1.2 * std_e if std_e > 0 else mean_e * 1.3
    return [f["start_ms"] for f in features if f.get("energy", 0) > threshold and f.get("energy", 0) > 0.25]


def save_analysis(audio_path: str, out_path: str, segment_ms: int = 500) -> str:
    data = analyze_audio(audio_path, segment_ms)
    Path(out_path).write_text(json.dumps(data, indent=2))
    return out_path

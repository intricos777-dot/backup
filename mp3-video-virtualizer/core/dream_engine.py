# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Dream overlay engine: maps audio features to visual params, image selection,
procedural dream overlays, and per-frame pixel refinement."""
from __future__ import annotations
import hashlib
import math
import random
import subprocess
import tempfile
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

from .audio_features import analyze_audio, get_duration


def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def audio_feature_at(timeline: List[Dict[str, Any]], ts_ms: int) -> Dict[str, float]:
    """Return interpolated features at a given timestamp.

    Accepts either the full dream_timeline items or raw feature dicts.
    """
    if not timeline:
        return {"energy": 0.5, "vocal_presence": 0.5, "bass_energy": 0.5, "spectral_flux": 0.0}
    # Support both full timeline items and raw feature dicts
    if "start_ms" in timeline[0]:
        features = timeline
    else:
        features = [{"start_ms": 0, **f} for f in timeline]

    best = features[0]
    best_dt = abs(best["start_ms"] - ts_ms)
    for f in features:
        dt = abs(f["start_ms"] - ts_ms)
        if dt < best_dt:
            best_dt = dt
            best = f

    idx = features.index(best)
    nxt = features[idx + 1] if idx + 1 < len(features) else None
    if nxt and nxt["start_ms"] != best["start_ms"]:
        alpha = _clamp((ts_ms - best["start_ms"]) / (nxt["start_ms"] - best["start_ms"]), 0.0, 1.0)
        return {
            "energy": best.get("energy", 0.5) + alpha * (nxt.get("energy", 0.5) - best.get("energy", 0.5)),
            "vocal_presence": best.get("vocal_presence", 0.5) + alpha * (nxt.get("vocal_presence", 0.5) - best.get("vocal_presence", 0.5)),
            "bass_energy": best.get("bass_energy", 0.5) + alpha * (nxt.get("bass_energy", 0.5) - best.get("bass_energy", 0.5)),
            "spectral_flux": best.get("spectral_flux", 0.0) + alpha * (nxt.get("spectral_flux", 0.0) - best.get("spectral_flux", 0.0)),
        }
    return {
        "energy": best.get("energy", 0.5),
        "vocal_presence": best.get("vocal_presence", 0.5),
        "bass_energy": best.get("bass_energy", 0.5),
        "spectral_flux": best.get("spectral_flux", 0.0),
    }


def query_for_features(feats: Dict[str, float], base_query: str = "") -> str:
    """Map audio features to an image-search query."""
    parts: List[str] = []
    if base_query:
        parts.append(base_query)
    if feats.get("vocal_presence", 0) > 0.6:
        parts.append("portrait face dramatic lighting")
    if feats.get("bass_energy", 0) > 0.6:
        parts.append("dark abstract texture")
    if feats.get("energy", 0) > 0.7:
        parts.append("vibrant dynamic motion")
    if feats.get("spectral_flux", 0) > 0.3:
        parts.append("shimmering ethereal particles")
    if not parts:
        parts.append("cinematic atmospheric")
    return " ".join(parts)


def color_shift_for_features(feats: Dict[str, float]) -> Tuple[float, float, float]:
    """Return RGB color-shift multipliers based on audio features."""
    r = 0.8 + 0.4 * feats.get("bass_energy", 0.5)
    g = 0.8 + 0.4 * feats.get("vocal_presence", 0.5)
    b = 0.8 + 0.4 * feats.get("spectral_flux", 0.0)
    return (_clamp(r, 0.6, 1.4), _clamp(g, 0.6, 1.4), _clamp(b, 0.6, 1.4))


def blur_for_flux(flux: float, base: float = 0.0) -> float:
    """More spectral flux = more motion blur feel."""
    return _clamp(base + flux * 4.0, 0.0, 3.0)


def brightness_for_energy(energy: float, base: float = 1.0) -> float:
    return _clamp(base + energy * 0.5 - 0.25, 0.5, 1.8)


def generate_dream_overlay(
    width: int, height: int,
    seed: int,
    feats: Dict[str, float],
    base_image_path: Optional[str] = None,
) -> str:
    """Generate a single dream-overlay PNG for one frame.

    - Uses feats to pick colors, blur, brightness, and noise texture.
    - Optionally composites over base_image_path.
    """
    rng = random.Random(seed)
    r_mul, g_mul, b_mul = color_shift_for_features(feats)
    energy = feats.get("energy", 0.5)
    flux = feats.get("spectral_flux", 0.0)

    if base_image_path and Path(base_image_path).exists():
        img = Image.open(base_image_path).convert("RGB").resize((width, height))
    else:
        # Procedural dream background
        arr = np.zeros((height, width, 3), dtype=np.uint8)
        for y in range(height):
            for x in range(width):
                n = rng.randint(0, 255)
                arr[y, x] = [
                    int(_clamp((n * r_mul) % 256, 0, 255)),
                    int(_clamp((n * g_mul) % 256, 0, 255)),
                    int(_clamp((n * b_mul) % 256, 0, 255)),
                ]
        img = Image.fromarray(arr, mode="RGB")

    # Apply dream effects
    # 1. Color tint
    channels = img.split()
    r = channels[0].point(lambda p: int(_clamp(p * r_mul, 0, 255)))
    g = channels[1].point(lambda p: int(_clamp(p * g_mul, 0, 255)))
    b = channels[2].point(lambda p: int(_clamp(p * b_mul, 0, 255)))
    img = Image.merge("RGB", (r, g, b))

    # 2. Blur based on spectral flux
    blur_amt = blur_for_flux(flux, 0.5)
    if blur_amt > 0.1:
        img = img.filter(ImageFilter.GaussianBlur(radius=blur_amt))

    # 3. Brightness
    bright = brightness_for_energy(energy)
    img = ImageEnhance.Brightness(img).enhance(bright)

    # 4. Dream noise texture
    noise = Image.fromarray(
        np.random.randint(0, 40, (height, width, 3), dtype=np.uint8), mode="RGB"
    )
    img = Image.blend(img, noise, alpha=_clamp(flux * 0.3, 0.0, 0.3))

    # 5. Soft vignette
    vignette = Image.new("L", (width, height), 0)
    vdraw = ImageDraw.Draw(vignette)
    vdraw.ellipse([width * 0.1, height * 0.1, width * 0.9, height * 0.9], fill=180)
    vignette = vignette.filter(ImageFilter.GaussianBlur(radius=min(width, height) // 3))
    img = Image.composite(img, Image.new("RGB", (width, height), (0, 0, 0)), vignette)

    # Save
    out = Path(tempfile.mkdtemp(prefix="dream_")) / f"dream_{seed:06d}.png"
    img.save(out, quality=90)
    return str(out)


def build_dream_frame_timeline(
    audio_path: str,
    segment_ms: int = 250,
) -> List[Dict[str, Any]]:
    """Build per-frame dream parameters from audio analysis."""
    analysis = analyze_audio(audio_path, segment_ms)
    feats = analysis.get("features", [])
    timeline: List[Dict[str, Any]] = []
    for f in feats:
        seed = int(hashlib.md5(f"{audio_path}:{f['start_ms']}".encode()).hexdigest()[:8], 16)
        timeline.append({
            "start_ms": f["start_ms"],
            "end_ms": f["end_ms"],
            "features": {k: f.get(k, 0.0) for k in ["energy", "vocal_presence", "bass_energy", "spectral_flux"]},
            "seed": seed,
        })
    return timeline


def select_image_for_segment(
    feats: Dict[str, float],
    base_query: str,
    scraper_map: Dict[str, Any],
    limit: int = 5,
) -> Optional[str]:
    """Pick the best image URL from scrapers for a segment based on audio mood."""
    query = query_for_features(feats, base_query)
    results: List[Dict[str, Any]] = []
    for name, scraper in scraper_map.items():
        try:
            results.extend(scraper.search(query, limit=limit // len(scraper_map)))
        except Exception:
            continue
    if not results:
        return None
    # Prefer images with dimensions closest to 16:9
    best = None
    best_score = 1e9
    for r in results:
        w = r.get("width") or 1280
        h = r.get("height") or 720
        ratio = (w / h) if h else 1.7
        score = abs(ratio - 16 / 9)
        if score < best_score:
            best_score = score
            best = r.get("url")
    return best

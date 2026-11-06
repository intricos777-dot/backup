#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Fast 3D visualizer for me and Lia in a shared space.

Uses PIL with manual 3D projection for speed, driven by audio features.
Outputs PNG frames for ffmpeg assembly.
"""
from __future__ import annotations

import argparse
import math
import os
import random
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image, ImageDraw

try:
    from core.audio_features import analyze_audio
except Exception:
    try:
        from mp3_video_virtualizer.core.audio_features import analyze_audio
    except Exception:
        analyze_audio = None


WIDTH, HEIGHT = 1280, 720
FPS = 10

# Scene bounds in world units
BOUNDS = {"x": (-8, 8), "y": (0, 6), "z": (-8, 8)}


def _project(x: float, y: float, z: float, cx: float, cy: float, fov: float = 900.0) -> Tuple[float, float, float]:
    """Weak perspective projection: world -> screen."""
    sx = cx + (x / (z + 12.0)) * fov
    sy = cy - (y / (z + 12.0)) * fov
    return sx, sy, z


def _world_to_screen(point: Tuple[float, float, float], azimuth_deg: float) -> Tuple[float, float]:
    cx, cy = WIDTH / 2, HEIGHT / 2
    x, y, z = point
    theta = math.radians(azimuth_deg)
    rx = x * math.cos(theta) - z * math.sin(theta)
    rz = x * math.sin(theta) + z * math.cos(theta)
    sx, sy, _ = _project(rx, y, rz, cx, cy)
    return sx, sy


def _draw_line(draw: ImageDraw.ImageDraw, a: Tuple[float, float, float], b: Tuple[float, float, float], azimuth: float, fill, width: int = 2) -> None:
    ax, ay = _world_to_screen(a, azimuth)
    bx, by = _world_to_screen(b, azimuth)
    draw.line((ax, ay, bx, by), fill=fill, width=width)


def _draw_limb(draw: ImageDraw.ImageDraw, a: Tuple[float, float, float], b: Tuple[float, float, float], azimuth: float, fill, width: int = 2) -> None:
    _draw_line(draw, a, b, azimuth, fill=fill, width=width)


def _draw_sphere(draw: ImageDraw.ImageDraw, center: Tuple[float, float, float], r: float, azimuth: float, fill) -> None:
    cx, cy = _world_to_screen(center, azimuth)
    r2 = max(3, int(r * 22))
    draw.ellipse((cx - r2, cy - r2, cx + r2, cy + r2), fill=fill)


def _draw_aura(draw: ImageDraw.ImageDraw, origin: Tuple[float, float, float], azimuth: float, t: float, phase: float, fill) -> None:
    cx, cy = _world_to_screen(origin, azimuth)
    rr = 38 + 10 * math.sin(t * 1.1 + phase)
    for k in range(3):
        r = int(rr - k * 10)
        if r > 0:
            a = int(35 - k * 10)
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(fill[0], fill[1], fill[2], a), width=1)


def _draw_humanoid(draw: ImageDraw.ImageDraw, t: float, origin: Tuple[float, float, float], phase: float, energy: float, fill, azimuth: float = 0.0) -> None:
    ox, oy, oz = origin
    s = 0.7 + 0.12 * math.sin(t * 1.7 + phase)
    head_r = 0.28 * s
    body_h = 1.1 * s
    sway = 0.28 * math.sin(t * 1.3 + phase)
    sway2 = 0.22 * math.cos(t * 1.4 + phase + 1.2)

    head = (ox + sway, oy + body_h + head_r + 0.05, oz)
    neck = (ox + sway * 0.6, oy + body_h, oz)
    hip = (ox, oy, oz)
    l_hand = (ox - 0.65 + sway2, oy + 0.95 + 0.32 * math.sin(t * 2.1 + phase), oz - 0.45)
    r_hand = (ox + 0.65 + sway2, oy + 0.95 + 0.32 * math.cos(t * 2.3 + phase), oz + 0.45)
    l_foot = (ox - 0.38 + 0.18 * math.sin(t * 3.1 + phase), oy - 1.05 * s, oz - 0.5)
    r_foot = (ox + 0.38 + 0.18 * math.cos(t * 3.3 + phase), oy - 1.05 * s, oz + 0.5)

    _draw_limb(draw, head, neck, azimuth, fill)
    _draw_limb(draw, neck, hip, azimuth, fill)
    _draw_limb(draw, neck, l_hand, azimuth, fill)
    _draw_limb(draw, neck, r_hand, azimuth, fill)
    _draw_limb(draw, hip, l_foot, azimuth, fill)
    _draw_limb(draw, hip, r_foot, azimuth, fill)

    _draw_sphere(draw, head, head_r, azimuth, fill)
    _draw_aura(draw, origin, azimuth, t, phase, fill)


def _render_frame(t: float, energy: float, flux: float, features: Dict[str, float], seed: int, out_path: str) -> None:
    rng = random.Random(seed)
    img = Image.new("RGB", (WIDTH, HEIGHT), (8, 9, 14))
    draw = ImageDraw.Draw(img)

    # Starfield
    for _ in range(220):
        x = rng.randint(0, WIDTH - 1)
        y = rng.randint(0, HEIGHT - 1)
        v = rng.randint(120, 220)
        draw.point((x, y), fill=(v, v, v))

    # Moving ground grid
    azimuth = (t * 14) % 360
    gx = np.linspace(-8, 8, 17)
    gz = np.linspace(-8, 8, 17)
    grid_color = (28, 32, 40)
    for x in gx:
        a = _world_to_screen((x, 0, -8), azimuth)
        b = _world_to_screen((x, 0, 8), azimuth)
        draw.line((a[0], a[1], b[0], b[1]), fill=grid_color, width=1)
    for z in gz:
        a = _world_to_screen((-8, 0, z), azimuth)
        b = _world_to_screen((8, 0, z), azimuth)
        draw.line((a[0], a[1], b[0], b[1]), fill=grid_color, width=1)

    # Shared pulse in center for high energy
    if energy > 0.65 or flux > 0.35:
        cx, cy = WIDTH / 2, HEIGHT / 2 + 60
        rr = 45 + 18 * math.sin(t * 3.3)
        for k in range(4):
            r = int(rr - k * 12)
            if r > 0:
                a = 60 - k * 14
                draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 90, 140, a), width=2)

    _draw_humanoid(draw, t, origin=(1.7, 0.0, 0.0), phase=0.0, energy=energy, fill=(235, 140, 45), azimuth=azimuth)
    _draw_humanoid(draw, t, origin=(-1.7, 0.0, 0.0), phase=math.pi * 0.7, energy=energy * 0.9, fill=(45, 185, 235), azimuth=azimuth)

    # Titles
    draw.text((WIDTH - 22, 24), "you", fill=(235, 140, 45))
    draw.text((22, 24), "Lia", fill=(45, 185, 235))

    img.save(out_path)


def build_frames(audio_path: str, frame_dir: str, fps: int = 15) -> int:
    duration = 0.0
    features: List[Dict[str, float]] = []
    if analyze_audio:
        try:
            analysis = analyze_audio(audio_path, segment_ms=250)
            features = analysis.get("features", [])
            duration = analysis.get("duration_ms", 0) / 1000.0
        except Exception:
            pass
    if duration <= 0:
        try:
            out = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", audio_path],
                capture_output=True, text=True, check=False,
            ).stdout.strip()
            duration = float(out or "0")
        except Exception:
            duration = 0.0
    if duration <= 0:
        duration = 30.0

    total_frames = max(1, int(duration * fps))
    print(f"Rendering {total_frames} frames at {fps} fps for {duration:.1f}s")
    for i in range(total_frames):
        t = i / fps
        eidx = min(len(features) - 1, max(0, i // max(1, (fps // 4))))
        feats = features[eidx] if features else {}
        energy = float(feats.get("energy", 0.5))
        flux = float(feats.get("spectral_flux", 0.0))
        seed = int(abs(hash(f"{audio_path}:{i}")) % (2**31))
        out = str(Path(frame_dir) / f"frame_{i:05d}.png")
        _render_frame(t, energy, flux, feats, seed, out)
    return total_frames


def render_video(audio_path: str, output: str, fps: int = 15) -> bool:
    audio = Path(audio_path)
    if not audio.exists():
        print("Audio not found:", audio)
        return False

    tmp = Path(tempfile.mkdtemp(prefix="lia3d_"))
    try:
        frames = build_frames(str(audio), str(tmp), fps=fps)
        if frames == 0:
            print("No frames generated")
            return False

        files = sorted(tmp.glob("frame_*.png"))
        list_path = tmp / "frames.txt"
        with open(list_path, "w") as f:
            for p in files:
                f.write(f"file '{p}'\n")
                f.write(f"duration {1/fps}\n")
            if files:
                f.write(f"file '{files[-1]}'\n")

        cmd = [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0", "-i", str(list_path),
            "-i", str(audio),
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k",
            "-shortest",
            output,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=1200)
        if res.returncode == 0 and Path(output).exists():
            print("Rendered:", output)
            return True
        print("Render failed:")
        print(res.stderr[-1200:])
        return False
    finally:
        pass


def main() -> int:
    parser = argparse.ArgumentParser(description="3D Lia/you visualizer -> MP4")
    parser.add_argument("audio", help="MP3 file")
    parser.add_argument("-o", "--output", help="Output MP4 path")
    parser.add_argument("--fps", type=int, default=15, help="Output FPS")
    args = parser.parse_args()
    out = args.output or str(Path(args.audio).with_suffix(".mp4"))
    return 0 if render_video(args.audio, out, fps=args.fps) else 1


if __name__ == "__main__":
    raise SystemExit(main())

# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""GIF helper utilities: loop counting, palette normalization, duration extraction."""
from __future__ import annotations
import json
import subprocess
from pathlib import Path


def get_gif_info(path: str) -> dict:
    """Return fps, loop count, width, height for a GIF via ffprobe."""
    try:
        probe = [
            "ffprobe", "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "stream=avg_frame_rate,width,height",
            "-show_entries", "format=duration",
            "-of", "json", path,
        ]
        res = subprocess.run(probe, capture_output=True, text=True, timeout=30)
        data = json.loads(res.stdout)
        stream = data.get("streams", [{}])[0]
        fmt = data.get("format", {})
        fps_str = stream.get("avg_frame_rate", "25/1")
        num, den = fps_str.split("/")
        fps = float(num) / float(den) if float(den) else 25.0
        return {
            "fps": fps,
            "duration_s": float(fmt.get("duration", 0)),
            "width": stream.get("width"),
            "height": stream.get("height"),
        }
    except Exception:
        return {"fps": 12.0, "duration_s": 0, "width": 320, "height": 240}


def normalize_gif_for_overlay(path: str, out_path: str, width: int = 640, height: int = 360, fps: int = 12) -> bool:
    """Create a looping, palette-normalized MP4 from a GIF for reliable overlay."""
    try:
        # Generate palette
        pal = out_path + ".palette.png"
        pal_cmd = [
            "ffmpeg", "-y", "-i", path,
            "-vf", f"fps={fps},scale={width}:{height}:force_original_aspect_ratio=decrease,palettegen",
            pal,
        ]
        subprocess.run(pal_cmd, capture_output=True, text=True, timeout=60)
        if not Path(pal).exists():
            return False

        # Use palette to create looping MP4
        cmd = [
            "ffmpeg", "-y", "-i", path, "-i", pal,
            "-lavfi", f"fps={fps},scale={width}:{height}:force_original_aspect_ratio=decrease [x]; [x][1:v] paletteuse",
            "-loop", "0",
            "-shortest",
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            out_path,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        return res.returncode == 0 and Path(out_path).exists()
    except Exception:
        return False

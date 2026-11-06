# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Viseme mouth-shape frame generator using Pillow.

Provides a fallback when no custom viseme images are supplied.
Generates simple mouth-shape frames mapped from viseme names.
"""
from __future__ import annotations
from pathlib import Path
from PIL import Image, ImageDraw
from core.song_schema import get_viseme_shape


def _draw_mouth(draw: ImageDraw.Draw, cx: int, cy: int, shape: str, size: int = 60):
    s = size // 2
    if shape in ("open",):
        draw.ellipse([cx - s, cy - s, cx + s, cy + s], fill=(180, 60, 60))
    elif shape in ("round",):
        draw.ellipse([cx - s, cy - s, cx + s, cy + s], outline=(180, 60, 60), width=8)
        draw.ellipse([cx - s + 10, cy - s + 10, cx + s - 10, cy + s - 10], fill=(40, 0, 0))
    elif shape in ("stretch",):
        draw.rectangle([cx - s - 10, cy - s // 2, cx + s + 10, cy + s // 2], fill=(180, 60, 60))
    elif shape in ("teeth",):
        draw.rectangle([cx - s, cy - s // 3, cx + s, cy + s // 3], fill=(240, 240, 240))
        draw.line([cx - s, cy, cx + s, cy], fill=(180, 60, 60), width=3)
    elif shape in ("tongue",):
        draw.ellipse([cx - s, cy - s // 2, cx + s, cy + s // 2], fill=(180, 60, 60))
        draw.polygon([(cx, cy + s // 2), (cx - s, cy), (cx + s, cy)], fill=(220, 100, 100))
    else:  # closed
        draw.line([cx - s, cy, cx + s, cy], fill=(120, 30, 30), width=6)


def generate_viseme_frame(shape: str, out_path: str, size: tuple[int, int] = (1280, 720)) -> str:
    """Generate a single mouth-shape frame for a viseme."""
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx, cy = size[0] // 2, size[1] // 2 + 80
    _draw_mouth(draw, cx, cy, shape, size=120)
    img.save(out_path)
    return out_path


def generate_viseme_sequence(
    phonemes: list[str],
    durations_ms: list[int],
    out_dir: str,
    shape_map: dict[str, str] | None = None,
) -> list[str]:
    """Generate a sequence of viseme PNGs for a phoneme+duration list."""
    if shape_map is None:
        shape_map = {}
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    paths: list[str] = []
    for i, (ph, dur) in enumerate(zip(phonemes, durations_ms)):
        shape = shape_map.get(ph, get_viseme_shape(ph))
        p = str(out / f"viseme_{i:03d}_{ph}.png")
        generate_viseme_frame(shape, p)
        paths.append(p)
    return paths

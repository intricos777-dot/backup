#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Simple MP3 to video virtualizer with AI-generated images.

Creates a video from an MP3 by:
1. Detecting word segments via silence-based splitting
2. Generating an image per segment via AI image generation
3. Rendering a slideshow video synced to audio with ffmpeg
"""
from __future__ import annotations
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

@dataclass
class Segment:
    start: float
    end: float
    text: str

def detect_segments_ffmpeg(audio_path: str, silence_db: float = -30.0, min_dur: float = 0.8) -> List[Segment]:
    """Detect speech segments using ffmpeg silencedetect."""
    cmd = [
        "ffmpeg", "-i", audio_path,
        "-af", f"silencedetect=noise={silence_db}dB:d={min_dur}",
        "-f", "null", "-"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    segments: List[Segment] = []
    starts: List[float] = []
    ends: List[float] = []
    for line in res.stderr.splitlines():
        if "silence_start:" in line:
            starts.append(float(line.split("silence_start:")[1].strip()))
        if "silence_end:" in line:
            parts = line.split("silence_end:")[1].strip().split(" ")
            ends.append(float(parts[0]))

    # Build segments from non-silent regions
    if starts and ends:
        starts.sort()
        ends.sort()
        paired = list(zip(starts, ends))
        for s, e in paired:
            if e - s >= min_dur:
                segments.append(Segment(start=s, end=e, text=f"segment {len(segments)+1}"))
    if not segments:
        # fallback: one segment for whole file
        dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration",
                                    "-of","csv=p=0", audio_path], capture_output=True, text=True, check=False).stdout.strip() or "0")
        segments = [Segment(start=0.0, end=float(dur), text="opening segment")]
    return segments

def generate_image(prompt: str, out_path: str) -> bool:
    """Generate an image from prompt using available tools."""
    # Prefer local image generation if available
    try:
        from hermes_tools import image_generate
        res = image_generate(prompt=prompt, aspect_ratio="landscape")
        path = res.get("image") or res.get("agent_visible_image")
        if path and os.path.exists(path):
            import shutil
            shutil.copy2(path, out_path)
            return True
    except Exception:
        pass
    # Fallback: create a placeholder with Pillow
    try:
        from PIL import Image, ImageDraw, ImageFont
        img = Image.new("RGB", (1280, 720), (20, 20, 30))
        draw = ImageDraw.Draw(img)
        text = prompt[:60]
        draw.text((40, 340), text, fill=(240, 240, 240))
        img.save(out_path)
        return True
    except Exception:
        return False

def build_video(segments: List[Segment], image_paths: List[str], audio_path: str, output_path: str) -> bool:
    """Render video from image sequence and audio."""
    list_path = Path(output_path).parent / "ffmpeg_images.txt"
    if len(image_paths) != len(segments):
        return False
    with open(list_path, "w") as f:
        for img, seg in zip(image_paths, segments):
            dur = max(0.1, seg.end - seg.start)
            f.write(f"file '{img}'\n")
            f.write(f"duration {dur}\n")
        # repeat last frame to avoid ffmpeg truncation
        if image_paths:
            f.write(f"file '{image_paths[-1]}'\n")

    cmd = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0", "-i", str(list_path),
        "-i", audio_path,
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-shortest",
        output_path,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    return res.returncode == 0

def create_desktop_link(script_path: str, theme: str = "biosynthetic") -> None:
    """Create a desktop launcher for the virtualizer."""
    desktop = Path.home() / "Desktop"
    desktop.mkdir(parents=True, exist_ok=True)
    launcher = desktop / "MP3 Video Virtualizer.desktop"
    launcher.write_text(
        f"""[Desktop Entry]
Type=Application
Name=MP3 Video Virtualizer
Comment=Create AI-generated videos from MP3s
Exec={sys.executable} {script_path} --theme {theme}
Icon=applications-multimedia
Terminal=false
Categories=AudioVideo;"""
    )
    launcher.chmod(0o755)

def lia_prompt(audio_stem: str, index: int, total: int, theme: str = "biosynthetic") -> str:
    try:
        sys.path.insert(0, '/home/livings/Projects/metals-alloy-engineering')
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "bio_augmentation_patterns",
            '/home/livings/Projects/metals-alloy-engineering/bio_augmentation_patterns.py'
        )
        bap = importlib.util.module_from_spec(spec)
        sys.modules["bio_augmentation_patterns"] = bap
        spec.loader.exec_module(bap)
        patterns = bap.list_patterns()
        pattern = patterns[index % len(patterns)]
        p = bap.get_pattern(pattern)
        return (
            f"{theme} scene {index + 1}/{total}: {audio_stem}. "
            f"{p.name}, {p.structure_type.replace('_',' ')}, "
            f"{', '.join(p.material_analogs[:2])}. "
            f"Seamless biological and nonorganic fusion."
        )
    except Exception:
        return f"{theme} scene {index + 1}/{total}: {audio_stem}"

def run(audio_path: str, output: str, model: Optional[str] = None, theme: str = "biosynthetic") -> int:
    audio = Path(audio_path)
    if not audio.exists():
        print("Audio not found:", audio)
        return 1
    print("Detecting segments from:", audio)
    segments = detect_segments_ffmpeg(str(audio))
    print(f"Found {len(segments)} segments")
    tmpdir = Path(tempfile.mkdtemp(prefix="mp3viz_"))
    image_paths: List[str] = []
    for i, seg in enumerate(segments, 1):
        prompt = lia_prompt(audio.stem, i - 1, len(segments), theme=theme)
        out_img = str(tmpdir / f"frame_{i:03d}.png")
        print(f"Generating image {i}/{len(segments)}: {prompt[:80]}")
        ok = generate_image(prompt, out_img)
        if not ok:
            from PIL import Image
            Image.new("RGB", (1280, 720), (10, 10, 20)).save(out_img)
        image_paths.append(out_img)

    out = output or str(audio.with_suffix(".mp4"))
    print("Rendering video:", out)
    ok = build_video(segments, image_paths, str(audio), out)
    if ok:
        print("Done:", out)
        return 0
    print("Video build failed")
    return 2

def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description="MP3 to video virtualizer")
    parser.add_argument("audio", nargs="?", help="MP3 file")
    parser.add_argument("-o", "--output", help="Output MP4 path")
    parser.add_argument("--gui", action="store_true", help="Create desktop link only")
    args = parser.parse_args()
    if args.gui:
        create_desktop_link(str(Path(__file__).resolve()))
        print("Desktop link created.")
        return 0
    if not args.audio:
        parser.print_help()
        return 1
    return run(args.audio, args.output)

if __name__ == "__main__":
    sys.exit(main())

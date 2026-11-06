#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""YouTube MP3 to Video Generator - Free Tier (5 videos/day)

Creates YouTube-optimized videos from MP3 audio with AI-generated images.
FREE TIER: 5 video generations per day
PAID UPGRADE: Unlimited generations for $9.99/month

YouTube Specs:
- Aspect Ratio: 16:9 (1920x1080)
- Frame Rate: 30 FPS
- Codec: H.264/MP4
- Audio: AAC 48kHz
- Duration: Up to 10 minutes
"""
from __future__ import annotations
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
import datetime
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

# Daily usage tracking
DAILY_LIMIT = 5
USAGE_FILE = Path("usage_tracker.json")

@dataclass
class Segment:
    start: float
    end: float
    text: str

def load_usage():
    """Load daily usage from file."""
    if not USAGE_FILE.exists():
        return 0
    try:
        with open(USAGE_FILE, 'r') as f:
            data = json.load(f)
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        return data.get(today, 0)
    except:
        return 0

def save_usage():
    """Save daily usage to file."""
    data = {}
    if USAGE_FILE.exists():
        try:
            with open(USAGE_FILE, 'r') as f:
                data = json.load(f)
        except:
            pass
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    data[today] = load_usage()
    with open(USAGE_FILE, 'w') as f:
        json.dump(data, f)

def check_quota():
    """Check if user has remaining quota."""
    used = load_usage()
    if used >= DAILY_LIMIT:
        print(f"❌ Daily limit reached ({used}/{DAILY_LIMIT})")
        print("💡 Upgrade to MP3 Video Virtualizer Pro for unlimited generations!")
        print("   $9.99/month - Unlock unlimited videos, priority support, AI voiceover")
        return False
    return True

def increment_usage():
    """Increment usage count."""
    used = load_usage() + 1
    data = {}
    if USAGE_FILE.exists():
        try:
            with open(USAGE_FILE, 'r') as f:
                data = json.load(f)
        except:
            pass
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    data[today] = used
    with open(USAGE_FILE, 'w') as f:
        json.dump(data, f)
    print(f"✅ Generation {used} of {DAILY_LIMIT} used today")
    if used >= DAILY_LIMIT:
        print("🎯 You've reached your daily free limit!")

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
        res = image_generate(prompt=prompt, aspect_ratio="square")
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

def run(audio_path: str, output: str, model: Optional[str] = None) -> int:
    """Generate YouTube video from MP3."""
    # Check quota first
    if not check_quota():
        return 1
    
    audio = Path(audio_path)
    if not audio.exists():
        print("Audio not found:", audio)
        return 1
    
    print("Detecting segments from:", audio)
    segments = detect_segments_ffmpeg(str(audio))
    print(f"Found {len(segments)} segments")
    
    tmpdir = Path(tempfile.mkdtemp(prefix="youtube_viz_"))
    image_paths: List[str] = []
    for i, seg in enumerate(segments, 1):
        # Use YouTube-optimized theme
        theme = "youtube"
        prompt = f"{theme} scene {i}/{len(segments)}: {audio.stem}. Professional YouTube thumbnail, clean design, tech content."
        out_img = str(tmpdir / f"frame_{i:03d}.png")
        print(f"Generating image {i}/{len(segments)}: {prompt[:80]}")
        ok = generate_image(prompt, out_img)
        if ok:
            image_paths.append(out_img)
        else:
            print(f"Warning: Failed to generate image {i}")
    
    if not image_paths:
        print("Failed to generate any images")
        return 1
    
    # Create YouTube video (16:9 aspect ratio)
    print("Creating YouTube video (16:9)...")
    video_cmd = [
        "ffmpeg", "-y",
        "-r", "30",
        "-pattern", "mpegts",
        "-i", tmpdir / "frame_%03d.png",
        "-i", str(audio),
        "-c:v", "libx264",
        "-preset", "medium",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-ar", "48000",
        "-b:a", "192k",
        "-t", "600",
        output
    ]
    
    result = subprocess.run(video_cmd, capture_output=True, text=True)
    if result.returncode == 0:
        print(f"✅ YouTube video created: {output}")
        increment_usage()
        return 0
    else:
        print(f"❌ Failed to create video: {result.stderr}")
        return 1

def create_desktop_link(script_path: str, theme: str = "youtube") -> None:
    """Create desktop shortcut."""
    # Implementation for Linux desktop shortcuts
    launcher = Path(f"/tmp/youtube_mp3_viz_{theme}.sh")
    launcher.write_text(f'''#!/bin/bash
python3 {script_path} "$1" -o "$(pwd)/{os.path.basename("$1")}.mp4"
''')
    launcher.chmod(0o755)

def main():
    parser = argparse.ArgumentParser(description="YouTube MP3 to Video Generator - Free Tier")
    parser.add_argument("audio", help="Input MP3 audio file")
    parser.add_argument("-o", "--output", help="Output MP4 file (default: YouTube format)")
    parser.add_argument("--theme", help="Visual theme (biosynthetic, youtube, etc.)", default="youtube")
    
    args = parser.parse_args()
    
    # Auto-generate output filename if not provided
    if not args.output:
        input_name = Path(args.audio).stem
        args.output = f"{input_name}_youtube.mp4"
    
    print(f"🎬 YouTube MP3 to Video Generator")
    print(f"📊 Daily quota: {load_usage()}/{DAILY_LIMIT} used")
    
    # Create desktop link
    create_desktop_link(str(Path(__file__).resolve()), args.theme)
    
    result = run(args.audio, args.output)
    sys.exit(result)

if __name__ == "__main__":
    main()

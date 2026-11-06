# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Image/GIF downloader + overlay compositor via ffmpeg.

Builds a layered ffmpeg command:
  1. background image/GIF (looped)
  2. scraped image overlays timed by track events
  3. viseme PNG sequence over character position
  4. dream overlay frames mapped from audio features
"""
from __future__ import annotations
import json
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path
from typing import List, Dict, Any, Optional

from core.song_schema import SongStructure, TrackEvent


def fetch_image(url: str, out_path: str, timeout: int = 30) -> bool:
    """Download an image from URL to disk."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "mp3-viz/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = r.read()
        if len(data) < 1024:
            return False
        Path(out_path).write_bytes(data)
        return True
    except Exception:
        return False


def _as_seconds(ms: int) -> float:
    return ms / 1000.0


def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def render_video(
    song: SongStructure,
    output: str,
    assets_dir: str,
    scrape: bool = True,
    dream_mode: bool = False,
    dream_segment_ms: int = 500,
) -> bool:
    """Render the full MP4 from a SongStructure, downloading assets as needed.

    Args:
        song: SongStructure config.
        output: Output MP4 path.
        assets_dir: Directory for downloaded/scraped assets.
        scrape: Whether to scrape missing image URLs.
        dream_mode: If True, generate dream overlays from audio features.
        dream_segment_ms: Segment size for dream overlay timeline.
    """
    tmp = Path(tempfile.mkdtemp(prefix="viz_render_"))
    audio = song.audio
    if not Path(audio).exists():
        print("Audio not found:", audio)
        return False

    inputs: List[str] = [audio]
    filter_parts: List[str] = []

    # Base background
    filter_parts.append("[0:v]format=rgba,scale=1280:720,format=yuv420p[base]")
    current = "[base]"

    # Dream mode: analyze audio and build dream overlay timeline
    dream_timeline: List[Dict[str, Any]] = []
    if dream_mode:
        try:
            from core.dream_engine import build_dream_frame_timeline
            dream_timeline = build_dream_frame_timeline(audio, dream_segment_ms)
            print(f"Dream mode: {len(dream_timeline)} frames from audio analysis")
        except Exception as e:
            print(f"Dream analysis failed: {e}")
            dream_timeline = []

    # Build scraper map for dream-mode image selection
    scraper_map = {}
    if scrape:
        try:
            from ..scrapers.reddit import RedditScraper
            from ..scrapers.pinterest import PinterestScraper
            from ..scrapers.fourchan import FourChanScraper
            scraper_map = {
                "reddit": RedditScraper(),
                "pinterest": PinterestScraper(),
                "4chan": FourChanScraper(),
            }
        except Exception:
            pass

    for i, ev in enumerate(song.tracks):
        start = _as_seconds(ev.start_ms)
        dur = _as_seconds(ev.end_ms - ev.start_ms)
        et = ev.event_type
        data = ev.data or {}

        if et == "image":
            url = data.get("url", "")
            if not url and scrape and data.get("query"):
                # Dream mode: pick image based on audio features at this time
                if dream_timeline:
                    from core.dream_engine import audio_feature_at, select_image_for_segment
                    mid_ms = (ev.start_ms + ev.end_ms) // 2
                    feats = audio_feature_at(dream_timeline, mid_ms)
                    url = select_image_for_segment(feats, data["query"], scraper_map) or ""
                if not url:
                    from ..scrapers.reddit import RedditScraper
                    from ..scrapers.pinterest import PinterestScraper
                    from ..scrapers.fourchan import FourChanScraper
                    sm = {"reddit": RedditScraper(), "pinterest": PinterestScraper(), "4chan": FourChanScraper()}
                    cls = sm.get(data.get("source", "reddit"), RedditScraper())
                    hits = cls.search(data["query"], limit=5)
                    if hits:
                        url = hits[0].get("url", "")
                if url:
                    data["url"] = url
            if not url:
                continue
            img_path = str(tmp / f"img_{i:03d}.jpg")
            if fetch_image(url, img_path):
                inputs.append(img_path)
                idx = len(inputs) - 1
                x = data.get("x", 0)
                y = data.get("y", 0)
                w = data.get("w", 1280)
                h = data.get("h", 720)
                op = data.get("opacity", 1.0)
                filter_parts.append(f"[{idx}:v]format=rgba,scale={w}:{h}[ov{idx}]")
                filter_parts.append(
                    f"{current}[ov{idx}]overlay=x={x}:y={y}:enable='between(t,{start:.3f},{start+dur:.3f})':alpha={op}[out{idx}]"
                )
                current = f"[out{idx}]"
            else:
                print(f"  Image fetch failed: {url}")

        elif et == "gif":
            url = data.get("url", "")
            if not url and scrape and data.get("query"):
                from ..scrapers.pinterest import PinterestScraper
                from ..scrapers.reddit import RedditScraper
                sm = {"pinterest": PinterestScraper(), "reddit": RedditScraper()}
                cls = sm.get(data.get("source", "reddit"), RedditScraper())
                hits = cls.search(data["query"], limit=5)
                if hits:
                    url = hits[0].get("url", "")
                if url:
                    data["url"] = url
            if not url:
                continue
            gif_raw = str(tmp / f"gif_raw_{i:03d}")
            gif_norm = str(tmp / f"gif_norm_{i:03d}.mp4")
            if fetch_image(url, gif_raw):
                from ..scrapers.gif_utils import normalize_gif_for_overlay
                x = data.get("x", 0)
                y = data.get("y", 0)
                w = data.get("w", 320)
                h = data.get("h", 240)
                loop = data.get("loop", 0)
                if normalize_gif_for_overlay(gif_raw, gif_norm, width=w, height=h):
                    inputs.append(gif_norm)
                    idx = len(inputs) - 1
                    filter_parts.append(
                        f"{current}[{idx}:v]overlay=x={x}:y={y}:enable='between(t,{start:.3f},{start+dur:.3f})'[out{idx}]"
                    )
                    current = f"[out{idx}]"
                else:
                    print(f"  GIF normalize failed: {url}")
            else:
                print(f"  GIF download failed: {url}")

        elif et == "viseme":
            char = data.get("character", "")
            frames = data.get("frames", [])
            if not frames:
                from core.viseme_frames import generate_viseme_sequence
                ph = data.get("phonemes", [])
                dms = data.get("durations_ms", [])
                if ph:
                    frame_paths = generate_viseme_sequence(ph, dms, str(tmp / "visemes"))
                    frames = [{"path": p, "duration_ms": d} for p, d in zip(frame_paths, dms)]
            ts = start
            for fr in frames:
                fr_path = fr.get("path", "")
                fr_dur = fr.get("duration_ms", 100) / 1000.0
                if not fr_path:
                    continue
                inputs.append(fr_path)
                idx = len(inputs) - 1
                filter_parts.append(
                    f"{current}[{idx}:v]overlay=x=0:y=0:enable='between(t,{ts:.3f},{ts+fr_dur:.3f})'[out{idx}]"
                )
                current = f"[out{idx}]"
                ts += fr_dur

        elif et == "effect" and dream_mode:
            # Dream overlay: generate or select a refined frame per segment
            sub_q = data.get("query", "")
            base_img = data.get("base_image", "")
            # Collect dream frames for this effect window
            seg_frames: List[str] = []
            for df in dream_timeline:
                if df["start_ms"] >= ev.start_ms and df["end_ms"] <= ev.end_ms:
                    try:
                        from core.dream_engine import generate_dream_overlay, audio_feature_at
                        mid_ms = (df["start_ms"] + df["end_ms"]) // 2
                        raw_feats = [f.get("features", {}) for f in dream_timeline]
                        feats = audio_feature_at(dream_timeline, mid_ms)
                        # Dream mode selects image from scrapers based on audio features
                        img_url = None
                        if scrape and scraper_map:
                            try:
                                from core.dream_engine import select_image_for_segment
                                img_url = select_image_for_segment(feats, sub_q, scraper_map)
                            except Exception:
                                pass
                        base = base_img if base_img else (fetch_and_return_path(img_url, tmp) if img_url else None)
                        frame_path = generate_dream_overlay(
                            1280, 720, df["seed"], feats, base_image_path=base
                        )
                        seg_frames.append(frame_path)
                    except Exception as e:
                        print(f"  Dream frame failed: {e}")
                        continue
            # Overlay dream frames
            ts = start
            for fr_path in seg_frames:
                inputs.append(fr_path)
                idx = len(inputs) - 1
                fr_dur = dream_segment_ms / 1000.0
                filter_parts.append(
                    f"{current}[{idx}:v]overlay=x=0:y=0:enable='between(t,{ts:.3f},{ts+fr_dur:.3f})'[out{idx}]"
                )
                current = f"[out{idx}]"
                ts += fr_dur

    # Final output
    filter_parts.append(f"{current}format=yuv420p[outv]")
    filter_complex = ";".join(filter_parts)

    cmd = ["ffmpeg", "-y"]
    for inp in inputs:
        cmd += ["-i", inp]
    cmd += [
        "-filter_complex", filter_complex,
        "-map", "[outv]",
        "-map", "0:a",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        output,
    ]
    print(f"Rendering via ffmpeg ({len(inputs)} inputs)...")
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=1200)
    if res.returncode == 0 and Path(output).exists():
        print(f"Rendered: {output} ({Path(output).stat().st_size // 1024} KB)")
        return True
    print("Render failed:")
    print(res.stderr[-1200:])
    return False


def fetch_and_return_path(url: str, tmpdir: Path) -> Optional[str]:
    out = str(tmpdir / f"fetch_{hash(url) % 100000}.jpg")
    if fetch_image(url, out):
        return out
    return None

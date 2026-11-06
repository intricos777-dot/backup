#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Character-aware song visualizer with Reddit/4chan/Pinterest image scraping,
lip-sync viseme overlay, GIF looping, ffmpeg compositing, and CLI entry point.
Supports --dream-mode for audio-feature-driven per-frame image selection and
procedural pixel refinement.
"""
from __future__ import annotations

import argparse
import hashlib
import random
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Ensure project root is on the path so core/ and scrapers/ are importable
sys.path.insert(0, str(Path(__file__).resolve().parent))

from core.song_schema import SongStructure, DEFAULT_VISEMES, get_viseme_shape
from scrapers.base import ImageScraper, load_cache, save_cache
from scrapers.reddit import RedditScraper
from scrapers.fourchan import FourChanScraper
from scrapers.pinterest import PinterestScraper

SCRAPERS: Dict[str, ImageScraper] = {
    "reddit": RedditScraper(),
    "4chan": FourChanScraper(),
    "pinterest": PinterestScraper(),
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def download_url(url: str, dest: Path) -> bool:
    """Download *url* to *dest*. Returns True on success."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "mp3-viz/1.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            data = r.read()
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        return True
    except Exception:
        return False


def get_audio_duration(audio_path: str) -> float:
    """Return audio duration in seconds via ffprobe."""
    try:
        res = subprocess.run(
            [
                "ffprobe",
                "-v", "error",
                "-show_entries", "format=duration",
                "-of", "csv=p=0",
                audio_path,
            ],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        val = float(res.stdout.strip() or 0)
        return val if val > 0 else 0.0
    except Exception:
        return 0.0


def check_ffmpeg() -> bool:
    """Verify ffmpeg and ffprobe are available."""
    ok = True
    for exe in ("ffmpeg", "ffprobe"):
        try:
            subprocess.run(
                [exe, "-version"],
                capture_output=True,
                check=True,
                timeout=10,
            )
        except Exception:
            print(f"Required tool not found: {exe}")
            ok = False
    return ok


def generate_fallback_frame(
    size: Tuple[int, int],
    text: str,
    shape: str,
    dest: Path,
) -> Optional[str]:
    """Generate a colored fallback PNG with a mouth-shape indicator."""
    try:
        from PIL import Image, ImageDraw  # type: ignore
    except Exception:
        return None

    try:
        img = Image.new(
            "RGBA",
            size,
            (
                random.randint(20, 80),
                random.randint(20, 80),
                random.randint(40, 120),
                255,
            ),
        )
        draw = ImageDraw.Draw(img)
        cx, cy = size[0] // 2, size[1] // 2

        if shape == "open":
            draw.ellipse([cx - 40, cy - 15, cx + 40, cy + 15], outline=(255, 255, 255, 255), width=4)
        elif shape == "round":
            draw.ellipse([cx - 25, cy - 25, cx + 25, cy + 25], outline=(255, 255, 255, 255), width=4)
        elif shape == "stretch":
            draw.rectangle([cx - 50, cy - 8, cx + 50, cy + 8], outline=(255, 255, 255, 255), width=4)
        elif shape == "teeth":
            draw.rectangle([cx - 40, cy - 6, cx + 40, cy + 6], fill=(255, 255, 255, 255))
        elif shape == "tongue":
            draw.polygon(
                [(cx, cy + 20), (cx - 12, cy - 8), (cx + 12, cy - 8)],
                fill=(255, 255, 255, 255),
            )
        else:
            draw.rectangle([cx - 20, cy - 20, cx + 20, cy + 20], outline=(255, 255, 255, 255), width=4)

        draw.text((12, 12), text[:40], fill=(255, 255, 255, 255))
        dest.parent.mkdir(parents=True, exist_ok=True)
        img.save(dest)
        return str(dest)
    except Exception:
        return None


def resolve_asset(
    data: Dict[str, Any],
    song: SongStructure,
    scrapers: Dict[str, ImageScraper],
    tmpdir: Path,
    scrape_enabled: bool,
    dream_mode: bool = False,
    audio_path: str = "",
    segment_ms: int = 500,
) -> Optional[str]:
    """Resolve a local/remote asset path from a track data dict.

    In dream mode, selects images based on audio features at the track midpoint.
    """
    url = data.get("url")
    if url:
        ext = Path(urllib.parse.urlparse(str(url)).path).suffix or ".png"
        safe_name = hashlib.md5(str(url).encode()).hexdigest()[:10] + ext
        dest = tmpdir / safe_name
        if not dest.exists():
            if not download_url(str(url), dest):
                return None
        return str(dest)

    for key in ("image", "gif"):
        val = data.get(key)
        if not val:
            continue
        val = str(val)
        if val.startswith("http://") or val.startswith("https://"):
            ext = Path(urllib.parse.urlparse(val).path).suffix or ".png"
            safe_name = hashlib.md5(val.encode()).hexdigest()[:10] + ext
            dest = tmpdir / safe_name
            if not dest.exists():
                if not download_url(val, dest):
                    continue
            return str(dest)
        else:
            p = Path(val)
            if not p.is_absolute():
                base = Path(song.audio).parent if song.audio else Path(__file__).parent
                p = base / p
            if p.exists():
                return str(p)

    if scrape_enabled and data.get("query"):
        query = str(data["query"])
        source = str(data.get("source", "reddit"))
        scraper = scrapers.get(source) or SCRAPERS.get("reddit")

        # Dream mode: refine query with audio features
        if dream_mode and audio_path:
            try:
                from core.dream_engine import audio_feature_at, build_dream_frame_timeline, query_for_features
                timeline = build_dream_frame_timeline(audio_path, segment_ms)
                if timeline:
                    mid_ms = (data.get("start_ms", 0) + data.get("end_ms", 0)) // 2 or 0
                    raw_feats = [f.get("features", {}) for f in timeline]
                    feats = audio_feature_at(raw_feats, mid_ms)
                    query = query_for_features(feats, query)
                    print(f"  Dream query: {query[:80]}")
            except Exception as e:
                print(f"  Dream query refine failed: {e}")

        if scraper:
            try:
                results = scraper.search(query, limit=5)
                if results:
                    return resolve_asset(
                        {"url": results[0]["url"]},
                        song,
                        scrapers,
                        tmpdir,
                        False,
                    )
            except Exception:
                pass

    return None


def probe_image_size(path: str) -> Tuple[int, int]:
    """Return (width, height) of an image using Pillow."""
    try:
        from PIL import Image as PILImage  # type: ignore

        with PILImage.open(path) as img:
            return img.width, img.height
    except Exception:
        return 0, 0


def get_gif_frame_count(path: str) -> int:
    """Return the number of frames in a GIF via ffprobe."""
    try:
        res = subprocess.run(
            [
                "ffprobe",
                "-v", "error",
                "-select_streams", "v:0",
                "-count_frames",
                "-show_entries", "stream=nb_read_frames",
                "-of", "csv=p=0",
                path,
            ],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        return int(res.stdout.strip() or 0)
    except Exception:
        return 0


# ---------------------------------------------------------------------------
# Overlay list builder
# ---------------------------------------------------------------------------

def build_overlay_list(
    song: SongStructure,
    tmpdir: Path,
    scrapers: Dict[str, ImageScraper],
    scrape_enabled: bool,
    dream_mode: bool = False,
    audio_path: str = "",
    dream_segment_ms: int = 500,
) -> Tuple[List[Dict[str, Any]], Optional[str]]:
    """Build an ordered list of overlay descriptors for ffmpeg."""
    overlays: List[Dict[str, Any]] = []

    # Resolve duration from audio if JSON duration is missing
    duration_sec = song.duration_ms / 1000.0
    if duration_sec <= 0:
        duration_sec = get_audio_duration(song.audio)
    if duration_sec <= 0:
        duration_sec = 1.0
    song.duration_ms = int(duration_sec * 1000)

    width = song.width
    height = song.height

    # --- Background --------------------------------------------------------
    bg_data: Dict[str, Any] = {}
    if song.background_image:
        bg_data["image"] = song.background_image
    elif song.background_gif:
        bg_data["gif"] = song.background_gif

    bg_path: Optional[str] = None
    bg_is_gif = False
    if bg_data:
        bg_path = resolve_asset(bg_data, song, scrapers, tmpdir, scrape_enabled)
        if bg_path:
            bg_is_gif = bg_path.lower().endswith(".gif")

    if not bg_path:
        bg_path = str(tmpdir / "_bg_fallback.png")
        generate_fallback_frame(
            (width, height),
            f"{song.title} background",
            "closed",
            Path(bg_path),
        )

    overlays.append(
        {
            "label": "background",
            "path": bg_path,
            "start": 0.0,
            "end": duration_sec,
            "x": 0,
            "y": 0,
            "is_gif": bg_is_gif,
        }
    )

    # --- Character idle layers ---------------------------------------------
    for char in song.characters:
        cx, cy = 0, 0
        if char.idle_image:
            p = resolve_asset(
                {"image": char.idle_image}, song, scrapers, tmpdir, scrape_enabled
            )
            if p:
                iw, ih = probe_image_size(p)
                if iw and ih:
                    cx = (width - iw) // 2
                    cy = (height - ih) // 2
                overlays.append(
                    {
                        "label": f"idle_{char.name}",
                        "path": p,
                        "start": 0.0,
                        "end": duration_sec,
                        "x": cx,
                        "y": cy,
                        "is_gif": False,
                    }
                )
        if char.idle_gif:
            p = resolve_asset(
                {"gif": char.idle_gif}, song, scrapers, tmpdir, scrape_enabled
            )
            if p:
                overlays.append(
                    {
                        "label": f"idle_{char.name}",
                        "path": p,
                        "start": 0.0,
                        "end": duration_sec,
                        "x": cx,
                        "y": cy,
                        "is_gif": True,
                    }
                )

    # --- Track events ------------------------------------------------------
    for track in song.tracks:
        asset: Optional[str] = None

        # Viseme tracks: try character viseme_map first
        if track.event_type == "viseme":
            char_name = track.data.get("character")
            viseme_name = str(
                track.data.get("viseme", track.data.get("shape", "silence"))
            )
            if char_name:
                char = next((c for c in song.characters if c.name == char_name), None)
                if char and viseme_name in char.viseme_map:
                    asset = resolve_asset(
                        {"image": char.viseme_map[viseme_name]},
                        song,
                        scrapers,
                        tmpdir,
                        scrape_enabled,
                    )

        if not asset:
            # Enrich track data with timing for dream-mode query refinement
            enriched = dict(track.data)
            enriched["start_ms"] = track.start_ms
            enriched["end_ms"] = track.end_ms
            asset = resolve_asset(
                enriched,
                song,
                scrapers,
                tmpdir,
                scrape_enabled,
                dream_mode=dream_mode,
                audio_path=audio_path,
                segment_ms=dream_segment_ms,
            )

        if not asset:
            viseme_name = ""
            if track.event_type == "viseme":
                viseme_name = str(
                    track.data.get("viseme", track.data.get("shape", "silence"))
                )
            shape = get_viseme_shape(viseme_name) if viseme_name else "closed"
            fallback_name = f"fallback_{track.event_type}_{track.start_ms}.png"
            asset = str(tmpdir / fallback_name)
            generate_fallback_frame(
                (width // 3, height // 3),
                f"{track.event_type}:{viseme_name}",
                shape,
                Path(asset),
            )

        is_gif = asset.lower().endswith(".gif")
        x = int(track.data.get("x", 0))
        y = int(track.data.get("y", 0))
        overlays.append(
            {
                "label": f"{track.event_type}_{track.start_ms}",
                "path": asset,
                "start": track.start_ms / 1000.0,
                "end": track.end_ms / 1000.0,
                "x": x,
                "y": y,
                "is_gif": is_gif,
            }
        )

    return overlays, bg_path


# ---------------------------------------------------------------------------
# ffmpeg command builder
# ---------------------------------------------------------------------------

def build_ffmpeg_command(
    audio_path: str,
    overlays: List[Dict[str, Any]],
    output_path: str,
    width: int,
    height: int,
) -> List[str]:
    """Build the ffmpeg CLI list with a chained overlay filter graph."""
    if not overlays:
        raise ValueError("No overlays provided for compositing")

    cmd: List[str] = ["ffmpeg", "-y", "-i", audio_path]

    # Input options for each overlay asset
    for ov in overlays:
        if ov["is_gif"]:
            fc = get_gif_frame_count(ov["path"])
            if fc > 0:
                pass
            else:
                cmd += ["-stream_loop", "-1"]
        else:
            cmd += ["-loop", "1"]
        cmd += ["-i", ov["path"]]

    filter_parts: List[str] = []

    # Background (input index 1) -> normalized base stream
    filter_parts.append(
        f"[1:v]scale={width}:{height}:force_original_aspect_ratio=decrease,"
        f"pad={width}:{height}:-1:-1:color=black@0,fps=24,format=rgba[bg]"
    )
    current = "[bg]"

    for idx, ov in enumerate(overlays[1:], start=2):
        is_gif = ov["is_gif"]
        fc = get_gif_frame_count(ov["path"]) if is_gif else 0

        if is_gif and fc > 0:
            filter_parts.append(
                f"[{idx}:v]loop=loop=-1:size={fc}:start=0,"
                f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
                f"pad={width}:{height}:-1:-1:color=black@0,fps=24,format=rgba[ov{idx}]"
            )
        else:
            filter_parts.append(
                f"[{idx}:v]scale={width}:{height}:force_original_aspect_ratio=decrease,"
                f"pad={width}:{height}:-1:-1:color=black@0,fps=24,format=rgba[ov{idx}]"
            )

        enable = f"enable='between(t,{ov['start']},{ov['end']})'"
        next_label = f"[v{idx - 1}]"
        filter_parts.append(
            f"{current}[ov{idx}]overlay={ov['x']}:{ov['y']}:{enable}{next_label}"
        )
        current = next_label

    filter_parts.append(f"{current}format=yuv420p[video]")
    filter_complex = ";".join(filter_parts)

    cmd += [
        "-filter_complex",
        filter_complex,
        "-map",
        "[video]",
        "-map",
        "0:a?",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-shortest",
        str(output_path),
    ]
    return cmd


# ---------------------------------------------------------------------------
# Main execution
# ---------------------------------------------------------------------------

def run(
    song_json: str,
    audio_path: Optional[str],
    output: Optional[str],
    scrape: bool,
    dream_mode: bool = False,
    dream_segment_ms: int = 500,
) -> int:
    """Render a video from a SongStructure JSON and audio file."""
    if not check_ffmpeg():
        return 1

    try:
        song = SongStructure.load(song_json)
    except Exception as exc:
        print(f"Failed to load song JSON: {exc}")
        return 1

    # Resolve audio
    audio = Path(audio_path) if audio_path else Path(song.audio)
    if not audio.is_absolute():
        audio = Path(song_json).parent / audio
    if not audio.exists() or not audio.is_file():
        print("Audio not found:", audio)
        return 1

    # Determine duration from audio if missing
    duration_sec = get_audio_duration(str(audio))
    if duration_sec > 0:
        song.duration_ms = int(duration_sec * 1000)
    elif song.duration_ms <= 0:
        print("Could not determine audio duration and JSON duration is 0.")
        return 1

    tmpdir = Path(tempfile.mkdtemp(prefix="mp3viz_"))
    try:
        overlays, _ = build_overlay_list(
            song,
            tmpdir,
            SCRAPERS,
            scrape,
            dream_mode=dream_mode,
            audio_path=str(audio),
            dream_segment_ms=dream_segment_ms,
        )
        if not overlays:
            print("No overlays generated.")
            return 1

        out = str(Path(output) if output else audio.with_suffix(".mp4"))
        cmd = build_ffmpeg_command(str(audio), overlays, out, song.width, song.height)

        print("Compositing with ffmpeg ...")
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        if proc.returncode == 0:
            print("Done:", out)
            return 0

        # ffmpeg failed
        stderr = proc.stderr.strip()
        print("ffmpeg failed:")
        print(stderr[-2000:] if stderr else "Unknown error")
        return 2

    except Exception as exc:
        print(f"Error during visualization: {exc}")
        return 2


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Character-aware song visualizer with scraper support and dream mode"
    )
    parser.add_argument("song_json", help="Path to SongStructure JSON config")
    parser.add_argument("--audio", help="Audio file path (overrides JSON audio field)")
    parser.add_argument("-o", "--output", help="Output MP4 path")
    parser.add_argument(
        "--scrape",
        action="store_true",
        default=False,
        help="Scrape images from Reddit, 4chan, and Pinterest",
    )
    parser.add_argument(
        "--dream-mode",
        action="store_true",
        default=False,
        help="Enable dream overlay: audio-feature-driven image selection and pixel refinement",
    )
    parser.add_argument(
        "--dream-segment-ms",
        type=int,
        default=500,
        help="Segment size in ms for dream overlay timeline (default: 500)",
    )
    args = parser.parse_args()

    json_path = Path(args.song_json)
    if not json_path.exists():
        print("Song JSON not found:", json_path)
        return 1

    return run(
        str(json_path),
        args.audio,
        args.output,
        args.scrape,
        dream_mode=args.dream_mode,
        dream_segment_ms=args.dream_segment_ms,
    )


if __name__ == "__main__":
    sys.exit(main())

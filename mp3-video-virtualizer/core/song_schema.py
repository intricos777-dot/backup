# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Song structure and timing-track schema for character/video sync."""
from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Dict, Any
import json


@dataclass
class Viseme:
    name: str
    duration_ms: int
    image: Optional[str] = None
    gif: Optional[str] = None
    hold_ms: int = 0


@dataclass
class TrackEvent:
    start_ms: int
    end_ms: int
    event_type: str  # lyric, viseme, image, gif, effect
    data: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Character:
    name: str
    viseme_map: Dict[str, str] = field(default_factory=dict)
    idle_image: Optional[str] = None
    idle_gif: Optional[str] = None
    lip_sync_enabled: bool = True


@dataclass
class SongStructure:
    title: str
    audio: str  # relative path
    duration_ms: int
    characters: List[Character] = field(default_factory=list)
    tracks: List[TrackEvent] = field(default_factory=list)
    background_image: Optional[str] = None
    background_gif: Optional[str] = None
    fps: int = 24
    width: int = 1280
    height: int = 720

    def to_dict(self) -> Dict[str, Any]:
        return {
            "title": self.title,
            "audio": self.audio,
            "duration_ms": self.duration_ms,
            "fps": self.fps,
            "width": self.width,
            "height": self.height,
            "background_image": self.background_image,
            "background_gif": self.background_gif,
            "characters": [
                {
                    "name": c.name,
                    "viseme_map": c.viseme_map,
                    "idle_image": c.idle_image,
                    "idle_gif": c.idle_gif,
                    "lip_sync_enabled": c.lip_sync_enabled,
                }
                for c in self.characters
            ],
            "tracks": [
                {
                    "start_ms": t.start_ms,
                    "end_ms": t.end_ms,
                    "event_type": t.event_type,
                    "data": t.data,
                }
                for t in self.tracks
            ],
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "SongStructure":
        chars = [
            Character(
                name=c["name"],
                viseme_map=c.get("viseme_map", {}),
                idle_image=c.get("idle_image"),
                idle_gif=c.get("idle_gif"),
                lip_sync_enabled=c.get("lip_sync_enabled", True),
            )
            for c in d.get("characters", [])
        ]
        tracks = [
            TrackEvent(
                start_ms=t["start_ms"],
                end_ms=t["end_ms"],
                event_type=t["event_type"],
                data=t.get("data", {}),
            )
            for t in d.get("tracks", [])
        ]
        return cls(
            title=d["title"],
            audio=d["audio"],
            duration_ms=d.get("duration_ms", 0),
            characters=chars,
            tracks=tracks,
            background_image=d.get("background_image"),
            background_gif=d.get("background_gif"),
            fps=d.get("fps", 24),
            width=d.get("width", 1280),
            height=d.get("height", 720),
        )

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=2))

    @classmethod
    def load(cls, path: str | Path) -> "SongStructure":
        d = json.loads(Path(path).read_text())
        return cls.from_dict(d)


# Default viseme set (13-shape phonetic viseme map)
DEFAULT_VISEMES = {
    "silence": {"shape": "closed", "duration_ms": 80},
    "A": {"shape": "open", "duration_ms": 100},
    "E": {"shape": "stretch", "duration_ms": 100},
    "I": {"shape": "stretch", "duration_ms": 100},
    "O": {"shape": "round", "duration_ms": 100},
    "U": {"shape": "round", "duration_ms": 100},
    "M": {"shape": "closed", "duration_ms": 80},
    "B": {"shape": "closed", "duration_ms": 80},
    "P": {"shape": "closed", "duration_ms": 80},
    "F": {"shape": "teeth", "duration_ms": 80},
    "V": {"shape": "teeth", "duration_ms": 80},
    "TH": {"shape": "teeth", "duration_ms": 80},
    "L": {"shape": "tongue", "duration_ms": 80},
    "R": {"shape": "round", "duration_ms": 100},
    "W": {"shape": "round", "duration_ms": 100},
    "J": {"shape": "open", "duration_ms": 100},
    "Z": {"shape": "stretch", "duration_ms": 80},
    "S": {"shape": "stretch", "duration_ms": 80},
    "CH": {"shape": "open", "duration_ms": 100},
    "T": {"shape": "tongue", "duration_ms": 80},
    "D": {"shape": "tongue", "duration_ms": 80},
    "N": {"shape": "tongue", "duration_ms": 80},
    "K": {"shape": "open", "duration_ms": 100},
    "G": {"shape": "open", "duration_ms": 100},
}


def get_viseme_shape(phoneme: str) -> str:
    up = phoneme.upper().strip()
    return DEFAULT_VISEMES.get(up, {}).get("shape", "closed")

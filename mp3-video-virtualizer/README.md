<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# MP3 Video Virtualizer

Create simple MP4 videos synced to an MP3, with AI-generated images.

## Requirements

- Python 3.9+
- `ffmpeg`
- Optional: Lia.CLI image server at `http://localhost:4124` for real AI-generated visuals
- Optional: xAI/OpenAI-compatible image backend configured in `~/.config/lia-cli/config.json`

## Install

```bash
git clone https://github.com/intricos777-dot/mp3-video-virtualizer.git
cd mp3-video-virtualizer
chmod +x mp3_video_virtualizer.py
```

## Usage

### From desktop
Double-click `MP3 Video Virtualizer.desktop` (Linux desktop environments).

### From terminal
```bash
# Default biosynthetic theme
python3 mp3_video_virtualizer.py "/path/to/audio.mp3"

# Custom output
python3 mp3_video_virtualizer.py "/path/to/audio.mp3" -o "/path/to/video.mp4"

# List supported themes
python3 mp3_video_virtualizer.py --themes

# Use a different theme
python3 mp3_video_virtualizer.py "/path/to/audio.mp3" --theme <theme>

# Regenerate desktop link
python3 mp3_video_virtualizer.py --gui
```

## Themes

Themes are loaded from `metals-alloy-engineering` if installed.

```bash
python3 mp3_video_virtualizer.py --themes
```

## Lia.CLI image server

Start the image backend service:
```bash
systemctl --user enable --now lia-image-server.service
```

Configure an image provider in `~/.config/lia-cli/config.json`:
```json
{
  "image": {
    "provider": "openai",
    "endpoint": "https://api.openai.com/v1/images/generations",
    "headers": { "Authorization": "Bearer YOUR_KEY" }
  }
}
```

When no provider is configured, the virtualizer falls back to local placeholder frames.

## How it works

1. Splits the MP3 into segments using `ffmpeg` silence detection.
2. Generates one image per segment.
3. Renders an MP4 matching each segment’s duration.
4. Exports to the chosen output path.

## License

MIT

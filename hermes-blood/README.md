<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Blood Build — Black & Red System Theme

Complete black-background, blood-red system theme for KDE Plasma, Alacritty, Konsole, OpenCode, Hermes Agent, Fish shell, and GTK apps.

## Colors

- Background: `#050507` (blood black)
- Foreground: `#C8102E` (blood red)
- Bright: `#FF1744`
- Dim: `#8B0000`

## Font

- **All system fonts**: Great Vibes (cursive)
- Installed to: `~/.local/share/fonts/GreatVibes-Regular.ttf`

## What's included

| Component | File | Installs to |
|-----------|------|-------------|
| Alacritty | `alacritty/alacritty.toml` | `~/.config/alacritty/alacritty.toml` |
| Konsole colorscheme | `konsole/BlackRed.colorscheme` | `~/.local/share/konsole/BlackRed.colorscheme` |
| Konsole profile | `konsole/Garuda.profile` | `~/.local/share/konsole/Garuda.profile` |
| Konsole config | `konsole/konsolerc` | `~/.config/konsolerc` |
| OpenCode theme | `opencode/voidlit.json` | `~/.config/opencode/themes/voidlit.json` |
| Hermes skin | `themes/blood.yaml` | `~/.hermes/skins/blood.yaml` |
| GTK settings | `gtk/settings.ini` | `~/.config/gtk-3.0/` + `gtk-4.0/settings.ini` |
| GTK2 config | `gtk/.gtkrc-2.0` | `~/.gtkrc-2.0` |
| KDE globals | `gtk/kdeglobals` | `~/.config/kdeglobals` |
| Fonts | `fonts/GreatVibes-Regular.ttf` | `~/.local/share/fonts/` |

## Install

```bash
git clone https://github.com/intricos777-dot/hermes-blood.git ~/.hermes/hermes-blood
cd ~/.hermes/hermes-blood
./scripts/install.sh
```

Log out and back in to see all changes.

## Structure

```
alacritty/alacritty.toml
fonts/DancingScript-VariableFont_wght.ttf
fonts/GreatVibes-Regular.ttf
gtk/.gtkrc-2.0
gtk/kdeglobals
gtk/settings.ini
konsole/BlackRed.colorscheme
konsole/Garuda.profile
konsole/konsolerc
opencode/voidlit.json
themes/blood.yaml
scripts/install.sh
README.md
```

## Notes

- Blood icon theme inherits from BeautyLine + hicolor (safe fallback)
- Great Vibes is variable-width — alignment in terminals/code editors may differ
- Fish shell colors are set via `fish_variables` (not included — set separately)

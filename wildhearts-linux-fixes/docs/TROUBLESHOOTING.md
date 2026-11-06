<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Wild Hearts on Linux - Troubleshooting Guide

## Table of Contents
1. [EA App Issues](#ea-app-issues)
2. [Game Won't Launch](#game-wont-launch)
3. [Performance Issues](#performance-issues)
4. [Online Co-op](#online-co-op)
5. [Audio Issues](#audio-issues)
6. [Crash Fixes](#crash-fixes)
7. [Save Data](#save-data)
8. [Proton Version Issues](#proton-version-issues)

---

## EA App Issues

### EA App Sign-in Loop
**Symptom:** EA App opens but keeps asking to sign in, or crashes during sign-in.

**Fix:**
```bash
# Kill all EA processes
pkill -9 -f EADesktop
pkill -9 -f EABackgroundService
pkill -9 -f EAappInstaller

# Clear EA cache
rm -rf ~/.local/share/Steam/steamapps/compatdata/1938010/pfx/drive_c/users/steamuser/AppData/Local/EADesktop
rm -rf ~/.local/share/Steam/steamapps/compatdata/1938010/pfx/drive_c/users/steamuser/AppData/Local/Electronic\ Arts

# Relaunch from Steam
```

### EA App Thinks It's a New Computer
**Symptom:** "Too many computers" error after multiple launches.

**Cause:** Each Proton prefix recreation looks like a new PC to EA's servers.

**Fix:**
1. Don't recreate the prefix unnecessarily
2. If locked out, wait 24 hours
3. Keep the same prefix across Proton version changes
4. Don't switch between Proton versions frequently

### EA App Won't Install
**Symptom:** First launch fails, no EA App window appears.

**Fix:**
1. Verify game files: Steam → Right-click → Properties → Local Files → Verify
2. Try an older Proton version temporarily:
   - Set to Proton 6.3-8 for first launch
   - After EA App installs, switch back to Proton Experimental
3. Delete prefix and retry: `rm -rf ~/.local/share/Steam/steamapps/compatdata/1938010`

---

## Game Won't Launch

### Black Screen on Launch
**Fix:**
1. Delete the Proton prefix: `rm -rf ~/.local/share/Steam/steamapps/compatdata/1938010`
2. Launch from Steam (prefix will be recreated)
3. Sign in to EA App when prompted

### Game Crashes Immediately
**Fix:**
1. Check Proton version: Use Proton Experimental or Proton 9.0-3+
2. Kill any overlay processes
3. Check GPU drivers are up to date
4. Verify game files in Steam

### Intro Video Causes Crash
**Fix:**
- Use Proton Experimental (has video codec fixes)
- If still crashing, the intro videos can be skipped by pressing keys during the black screen
- The game will show a static image instead of video on some configurations

### "Failed to Launch" Error
**Fix:**
1. Make sure EA App is not already running (kill it first)
2. Delete the EA cache directory
3. Ensure no other EA games are running
4. Try running: `STEAM_COMPAT_DATA_PATH=~/.local/share/Steam/steamapps/compatdata/1938010 steam steam://rungameid/1938010`

---

## Performance Issues

### General Stuttering
**Fix:**
1. Apply performance fixes: `./scripts/perf-fix.sh`
2. Let game idle at title screen for 10 minutes (shader compilation)
3. Set in-game graphics: Shadows/Clouds/Foliage to Low
4. Cap framerate to 30 or 60 FPS

### EA Overlay Performance Hit
**The EA overlay is a massive performance killer on Linux.**

**Fix:** The `ea-fix.sh` script disables it. Manual steps:
1. Open EA App (if it launches separately)
2. Go to Settings → Application → In-Game Overlay
3. Disable the overlay

### CPU Bottleneck
Wild Hearts has known CPU optimization issues (even on Windows).

**Mitigations:**
- Lower shadow quality (CPU-intensive)
- Reduce crowd density if available
- Cap framerate to reduce CPU load
- Use DXVK_ASYNC=1 in launch options

### GPU Memory Issues
**Fix:**
- Set textures to Medium (not Ultra)
- Reduce texture filtering
- Close other GPU-heavy applications

---

## Online Co-op

### Co-op Doesn't Work
**This is a known, unfixable issue.** EA and Koei Tecmo have not enabled EasyAntiCheat (EAC) for Linux/Proton.

- Solo play: Works perfectly
- Online co-op: Broken
- This is unlikely to be fixed as the game is in maintenance mode

---

## Audio Issues

### No Audio
**Fix:**
1. Check PulseAudio/PipeWire is running
2. Verify Proton audio:
   ```bash
   # In the Proton prefix
   WINEPREFIX=~/.local/share/Steam/steamapps/compatdata/1938010/pfx wine control
   ```
3. Try adding to launch options: `PULSE_LATENCY_MSEC=60 %command%`

### Crackling Audio
**Fix:**
- Add `PULSE_LATENCY_MSEC=30` to launch options
- Or use `WINEDLLOVERRIDES="winealsa.drv=n,b"` 

### Audio Desync
**Fix:**
- Disable audio enhancements in the game settings
- Set audio to stereo (5.1/7.1 can cause issues)

---

## Crash Fixes

### Crash on Startup (After Proton Update)
**Fix:**
1. Delete prefix: `rm -rf ~/.local/share/Steam/steamapps/compatdata/1938010`
2. Restart Steam
3. Launch game (fresh prefix created)

### Crash During Gameplay
**Fix:**
1. Check GPU temperature: `nvidia-smi` or `sensors`
2. Reduce graphics settings
3. Disable background applications
4. Check for memory leaks: `ps aux | grep "WILD HEARTS" | awk '{print $5}'`

### Crash with "Signal 11" or Segfault
**Fix:**
1. Update Proton to latest Experimental
2. Update GPU drivers
3. Try a clean prefix

---

## Save Data

### Save Location
Saves are stored in the Proton prefix:
```
~/.local/share/Steam/steamapps/compatdata/1938010/pfx/drive_c/users/steamuser/Documents/WILD HEARTS/
```

### Backup Saves
```bash
cp -r ~/.local/share/Steam/steamapps/compatdata/1938010/pfx/drive_c/users/steamuser/Documents/WILD\ HEARTS/ ~/wild_hearts_saves_backup/
```

### Restore Saves
```bash
cp -r ~/wild_hearts_saves_backup/WILD\ HEARTS/ ~/.local/share/Steam/steamapps/compatdata/1938010/pfx/drive_c/users/steamuser/Documents/
```

### Save Sync Not Working
Steam Cloud sync may not work due to EA's own save sync through the EA App. 
- Verify EA App settings for cloud save sync
- Manual backup is recommended

---

## Proton Version Issues

### Recommended Versions
1. **Proton Experimental** (best compatibility, latest fixes)
2. **Proton 9.0-3+** (stable, well-tested)
3. **GE-Proton** (community build, may have additional fixes)

### Version-Specific Notes
- **Proton 7.x**: May have video playback issues
- **Proton 8.x**: EA App install can fail
- **Proton 9.x**: Best overall compatibility
- **Proton Experimental**: Latest fixes, recommended

### Switching Proton Versions
1. Steam → Right-click Wild Hearts → Properties → Compatibility
2. Check "Force the use of a specific Steam Play compatibility tool"
3. Select desired version
4. **Warning:** Changing versions too often can trigger EA's "too many computers" lock

---

## Useful Commands

```bash
# Run full diagnostics
./scripts/diagnose.sh

# Fix EA App issues
./scripts/ea-fix.sh

# Fix performance
./scripts/perf-fix.sh [low|mid|high|auto]

# Kill all EA processes
pkill -9 -f EADesktop && pkill -9 -f EABackgroundService

# Delete and recreate prefix (LAST RESORT)
rm -rf ~/.local/share/Steam/steamapps/compatdata/1938010

# Check game process
ps aux | grep -i "wild"

# View Proton logs
PROTON_LOG=1 steam steam://rungameid/1938010
# Logs saved to: ~/steam-1938010.log
```

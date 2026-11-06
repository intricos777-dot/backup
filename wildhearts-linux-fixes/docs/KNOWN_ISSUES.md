<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Wild Hearts on Linux - Known Issues & Status

## Issue Tracker

### CRITICAL - Blocks Gameplay

| # | Issue | Status | Fix Available |
|---|-------|--------|---------------|
| 1 | EA App required for authentication | Partially Fixed | Sign-in works after first launch |
| 2 | EA App auth loops on relaunch | Fixed | `ea-fix.sh` kills stale processes |
| 3 | EA App "too many computers" lockout | Workaround | Don't recreate prefix frequently |
| 4 | Game crashes on first launch (no EA App) | Fixed | EA App installs automatically |

### HIGH - Major Impact

| # | Issue | Status | Fix Available |
|---|-------|--------|---------------|
| 5 | Online co-op broken (EAC) | **Unfixable** | Developer must opt-in to EAC Linux |
| 6 | EA overlay performance hit | Fixed | `ea-fix.sh` disables overlay |
| 7 | Shader compilation stutter | Partial | Let game idle 10 min at title screen |
| 8 | Poor PC optimization (CPU bottleneck) | Mitigated | Lower settings, cap framerate |

### MEDIUM - Moderate Impact

| # | Issue | Status | Fix Available |
|---|-------|--------|---------------|
| 9 | Intro video crash | Workaround | Skip with keypress, use Proton Experimental |
| 10 | Steam Cloud save sync unreliable | Workaround | Manual backup recommended |
| 11 | Audio crackling on some setups | Fixed | `PULSE_LATENCY_MSEC=30` |
| 12 | Performance ~10-15% below Windows | Expected | Proton overhead, optimize settings |

### LOW - Minor Impact

| # | Issue | Status | Fix Available |
|---|-------|--------|---------------|
| 13 | Game in maintenance mode (no updates) | N/A | No fix expected |
| 14 | OneDrive folder can interfere | Fixed | Disable OneDrive in prefix |
| 15 | 5.1/7.1 audio can desync | Fixed | Set audio to stereo |

---

## Detailed Issue Analysis

### Issue 1: EA App Authentication
**What:** Wild Hearts requires the EA App for authentication, even for solo play.

**Impact:** First launch requires EA App sign-in. The EA App runs inside the Proton prefix.

**Fix:** The EA App installs automatically on first launch. Sign in once, and it persists across sessions.

**Workaround:** None needed - this works correctly with Proton Experimental.

### Issue 2: EA App Auth Loops
**What:** After the first successful launch, subsequent launches may show the EA App asking to sign in again.

**Impact:** Frustrating user experience, may trigger "too many computers" lockout.

**Fix:** `ea-fix.sh` script kills stale EA processes and clears cache. The auth should persist after first successful sign-in.

### Issue 3: EA "Too Many Computers" Lockout
**What:** EA's servers track "computers" by Proton prefix. Recreating the prefix looks like a new PC.

**Impact:** After ~5 prefix recreations in a day, EA locks you out for 24 hours.

**Fix:** Don't recreate the prefix unnecessarily. Keep the same prefix when switching Proton versions.

### Issue 5: Online Co-op Broken (EAC)
**What:** Wild Hearts uses EasyAntiCheat for online co-op. EA/Koei Tecmo have not opted into EAC's Linux/Proton support.

**Impact:** Online co-op sessions fail to connect or disconnect immediately. Solo play is unaffected.

**Fix:** None available. This requires the developer to opt-in to EAC Linux support. Since the game is in maintenance mode (no updates since 2024), this is unlikely to be fixed.

**Workaround:** Play solo only.

### Issue 6: EA Overlay Performance
**What:** The EA App overlay renders through Wine's D3D layer, adding significant GPU overhead.

**Impact:** 15-30% FPS reduction on some systems.

**Fix:** The overlay is disabled via registry override in `ea-fix.sh`. Can also be disabled in EA App settings.

### Issue 7: Shader Compilation Stutter
**What:** First-time shader compilation causes stuttering during gameplay.

**Impact:** Game stutters for the first 5-15 minutes of each session.

**Fix:** Let the game idle at the title screen for 10 minutes before playing. DXVK_ASYNC=1 helps by compiling shaders asynchronously.

### Issue 8: PC Performance Optimization
**What:** Wild Hearts has severe CPU optimization issues inherited from the Windows version.

**Impact:** CPU-bound stuttering even on high-end hardware.

**Fix:** Lower CPU-intensive settings (Shadows, Crowd Density). Cap framerate. The game was patched but remains poorly optimized.

---

## Compatibility Matrix

| Component | Status | Notes |
|-----------|--------|-------|
| Solo Play | Working | Core game fully functional |
| Online Co-op | Broken | EAC not opted-in for Linux |
| EA App | Working | Installs automatically on first launch |
| Save System | Working | Local saves work; cloud sync may not |
| DLSS | Working | Via Proton NVAPI |
| FSR | Working | Via WINE_FULLSCREEN_FSR |
| Controller | Working | Via Steam Input |
| Audio | Working | May need PULSE_LATENCY_MSEC tweak |
| Intro Videos | Partial | May show static image or crash |
| Shader Cache | Working | Builds on first launch |

---

## ProtonDB Rating

**Silver** - ~320 community reports

- Solo play works with workarounds
- EA App sign-in required on first launch
- Online co-op broken
- Performance is playable but not optimal

---

## Last Updated

Based on community reports up to August 2026.
Game last patched: 2024 (maintenance mode).

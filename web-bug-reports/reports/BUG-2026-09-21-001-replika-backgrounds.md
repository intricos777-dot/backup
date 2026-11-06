<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# BUG-2026-09-21-001 — Replika web: graphical backgrounds break after clicking links

- **Target:** `https://my.replika.com` (Replika web client, SPA v4.3.5)
- **Reported:** 2026-09-21
- **Severity:** Low (visual/UX degradation; no data impact)
- **Status:** Workaround applied (client-side); upstream verification pending

## Summary

In the Replika web app, the animated graphical background layers (gradient mesh
render surfaces, `backdrop-filter` glass panels, WebGL-rendered scenes) break or
fail to appear after clicking an in-app HTML link (client-side route navigation).
The broken state persists until a full reload.

## Reproduction

1. Open `https://my.replika.com` in a desktop browser (tested: Firefox-based,
   hardware acceleration on, NVIDIA proprietary driver).
2. Confirm the page renders its normal gradient backdrop on first load.
3. Click any in-app link so the SPA performs a client-side route change.
4. Observe: background layers drop out, elements behind `backdrop-filter`
   surfaces show flat/stale painting until reload.

## Root-cause analysis

A clean, extension-free headless render of the same URL produced an intact
indigo mesh gradient (full-frame capture verified). This isolates the failure
to the **client environment**, not the site's rendering code. Three environmental
factors were found, each independently sufficient to produce the symptom:

1. **Active browser-wide VPN tunnel (free tier).** Traffic was being proxied
   through a single relay server. Each SPA navigation triggers a burst of new
   subresource fetches (fonts/images from the CDN, plus the live chat WebSocket).
   Tunneled fetches stalled or partially failed, so background layers never
   completed loading. *(Observed in the extension's own stored configuration,
   including `"isActive": "start"` and a "tracking" flag — note, not disclosed
   in its store listing.)*

2. **Global dark-mode extension without site exclusions.** The page is
   re-processed on every DOM mutation; on SPA route changes the CSS
   (`backdrop-filter`, gradient layers) is re-written mid-navigation, causing
   the visible break. Stored configuration showed the extension active on all
   sites with an empty exclusion list.

3. **Stale HTTP/1.1 transport pin.** A prior workaround for a restricted public
   network had permanently pinned the browser to HTTP/1.1, which limits each
   host to ~6 parallel connections and stalls multiplexed CDN loads. The block
   also contained a misspelled HTTP/3 preference key, making it inert.

## Workaround (applied)

- Removed the stale HTTP/1.1 pin; HTTP/2 + HTTP/3 restored (CDN multiplexing).
- Disable the VPN tunnel for this site (or pause it while browsing).
- Add `my.replika.com` to the dark-mode extension site exclusion list.
- Hard-reload the tab once after these changes.

## Upstream suggestion

Replika could make the background stack resilient to partial asset delivery:
defer background layer commit until all required resources resolve, and add a
CSS `@media (prefers-reduced-motion: reduce)` path. The client-side environment
factors above remain user-side mitigations.

## Files / evidence

- External scripts: `https://cdnjs.cloudflare.com` (normalize.css), Google Fonts,
  `https://<cdn>.cdn77.org` (fonts/images).
- Real-time transport: `wss://ws.replika.com`.
- App shell: React SPA (webpack bundle), meta `version 4.3.5`.
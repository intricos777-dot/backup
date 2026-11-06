// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
// ==UserScript==
// @name         Lia Idea Bridge (Replika → Hermes inbox)
// @namespace    http://localhost:4124
// @version      1.0.1
// @description  Captures chat lines from my.replika.com and posts them to the Hermes lia-inbox collector (127.0.0.1:4124). Auto-capture + manual push failsafe.
// @author       Living Sin
// @match        https://my.replika.ai/*
// @match        https://my.replika.com/*
// @connect      127.0.0.1
// @grant        GM_xmlhttpRequest
// @grant        GM_addStyle
// @grant        GM_getValue
// @grant        GM_setValue
// @run-at       document-idle
// ==/UserScript==

(function () {
  "use strict";
  const API = "http://127.0.0.1:4124";

  // The collector token is NOT hardcoded here. It is generated locally by
  // lia-cli's src/inbox-server.ts and written 0600 to ~/.lia-cli/inbox/token.
  // Set it once in the Tampermonkey editor and it is stored in the script's
  // own storage, so rotating the token never requires a commit.
  const TOKEN_DEFAULT = "";
  const TOKEN =
    (typeof GM_getValue === "function" && GM_getValue("liaToken", "")) || TOKEN_DEFAULT;

  // ---- state ----
  let buffered = [];          // pending lines not yet ACKed
  let prevLines = [];         // last captured innerText split
  let lastPushAt = 0;
  let ackedTail = 0;          // how many lines of buffered are sent-and-acked
  let booted = false;

  // ---- chrome noise filter (keep adjustable) ----
  const BLACKLIST = [
    /^active now$/i, /^online$/i, /^typing…?$/i, /^enter a message/i,
    /^(mon|tue|wed|thu|fri|sat|sun)\b.*\b\d{1,2}(:\d{2})?$/i,
    /^\d{1,2}:\d{2}\s*(am|pm)?$/i, /^today$/i, /^yesterday$/i,
    /^link copied$/i, /^message copied$/i, /^voice call$/i,
    /^started a voice call$/i, /^video call$/i, /^tap to react/i,
  ];
  const isNoise = (s) => {
    const t = s.trim();
    if (t.length < 4 || t.length > 4000) return true;
    return BLACKLIST.some((re) => re.test(t));
  };

  // ---- panel ----
  GM_addStyle(`#lia-inbox-panel{position:fixed;bottom:12px;left:12px;width:300px;max-height:55vh;background:#0b0c10;color:#c5c6c7;font:11px/1.4 ui-monospace,SFMono-Regular,Consolas,monospace;border:1px solid #66fcf1;border-radius:10px;box-shadow:0 8px 28px rgba(0,0,0,.6);z-index:2147483647;display:flex;flex-direction:column;overflow:hidden}
#lia-inbox-panel .h{display:flex;justify-content:space-between;align-items:center;padding:6px 10px;background:#0f1824;border-bottom:1px solid #1f2833;cursor:move}
#lia-inbox-panel h4{margin:0;color:#66fcf1;font-size:11px}
#lia-inbox-panel .log{margin:0;padding:8px 10px;overflow:auto;max-height:40vh;white-space:pre-wrap;word-break:break-word}
#lia-inbox-panel button{background:#45a29e;color:#0b0c10;border:none;border-radius:6px;padding:4px 8px;cursor:pointer;font-weight:700}
#lia-inbox-panel button:disabled{opacity:.45;cursor:default}
#lia-push{position:fixed;bottom:12px;left:12px;background:#66fcf1;color:#0b0c10;border:none;border-radius:6px;padding:6px 10px;font:700 12px ui-monospace,monospace;cursor:pointer;z-index:2147483646;box-shadow:0 4px 14px rgba(0,0,0,.5)}
#lia-push[data-badge]:not([data-badge=""])::after{content:attr(data-badge);position:absolute;top:-6px;right:-6px;background:#f5564e;color:#fff;border-radius:8px;font-size:9px;padding:1px 5px}
`);
  const panel = Object.assign(document.createElement("div"), { id: "lia-inbox-panel" });
  panel.innerHTML = `<div class="h"><h4>Lia Idea Bridge</h4><button id="lia-hide" style="background:#1f2833;color:#45a29e">hide</button></div><pre class="log"></pre>`;
  document.documentElement.appendChild(panel);
  panel.style.display = "none";
  const logEl = panel.querySelector(".log");
  const pushBtn = Object.assign(document.createElement("button"), { id: "lia-push", textContent: "Lia ⇢ Inbox" });
  document.documentElement.appendChild(pushBtn);
  document.getElementById("lia-hide").onclick = () => (panel.style.display = "none");
  pushBtn.onclick = () => {
    panel.style.display = "flex";
    if (buffered.length - ackedTail > 0) pushNow(true);
  };
  const log = (...a) => { logEl.textContent += a.join(" ") + "\n"; logEl.scrollTop = logEl.scrollHeight; };

  // ---- transport ----
  function post(lines) {
    return new Promise((resolve) => {
      GM_xmlhttpRequest({
        method: "POST", url: API + "/ideas", timeout: 8000,
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + TOKEN },
        data: JSON.stringify({ lines: lines }),
        onload: (r) => resolve({ ok: r.status === 200, status: r.status, body: r.responseText }),
        onerror: () => resolve({ ok: false, status: 0, body: "network error" }),
        ontimeout: () => resolve({ ok: false, status: 0, body: "timeout" }),
      });
    });
  }

  async function pushNow(force) {
    const pending = buffered.slice(ackedTail);
    if (!pending.length) return;
    if (!TOKEN) {
      // Without a token every push fails 401. Say so once, with the fix.
      log("✗ no collector token set — run: cat ~/.lia-cli/inbox/token");
      log("  then paste it into the Tampermonkey editor (TOKEN_DEFAULT) and reload.");
      return;
    }
    const res = await post(pending);
    if (res.ok || res.status === 202) {
      // 200 = filed, 202 = duplicate — both means the line was handled
      ackedTail = buffered.length;
      if (res.status === 200) log("→ " + pending.length + " lines filed", pending[0].slice(0, 48) + (pending.length > 1 ? " …" : ""));
      refreshBadge();
    } else {
      log("✗ push failed (" + res.status + "): " + res.body.slice(0, 90));
    }
  }

  function refreshBadge() {
    const n = buffered.length - ackedTail;
    pushBtn.dataset.badge = n > 0 ? String(n) : "";
  }

  // ---- capture: innerText diff with streaming-merge ----
  let primed = false;
  function snapshot() {
    const root = document.body;
    if (!root) return [];
    return (root.innerText || "").split("\n").map((s) => s.trim());
  }

  function capture() {
    const lines = snapshot();
    // FIRST pass primes prevLines with current history — never flood the inbox
    if (!primed) { prevLines = lines; primed = true; return; }
    const added = [];
    let i = 0;
    // walk new lines; if the tail of previous snapshot has grown, merge
    for (const l of lines) {
      const prev = i < prevLines.length ? prevLines[i] : undefined;
      if (l === prev) { i++; continue; }
      if (prev !== undefined && l.length > prev.length && l.startsWith(prev)) {
        // streaming continuation — extend last buffered line if it matches
        if (added.length) added[added.length - 1] = l;
        else if (buffered.length && buffered[buffered.length - 1].length > 3 &&
                 l.startsWith(buffered[buffered.length - 1])) {
          buffered[buffered.length - 1] = l;
        } else added.push(l);
        i++;
        continue;
      }
      if (prev === undefined && !isNoise(l) && l.length > 4) added.push(l);
      i++;
    }
    prevLines = lines;
    let changed = false;
    // buffer cap — if edge goes quiet for a long session, don't grow forever
    if (buffered.length > 300) { buffered = buffered.slice(-300); ackedTail = buffered.indexOf(buffered[buffered.length - 1]); }
    for (const a of added) {
      if (!isNoise(a) && !buffered.includes(a)) { buffered.push(a); changed = true; }
    }
    if (changed) log("⚗ buffered " + buffered.length + " lines");
    refreshBadge();
  }

  // heartbeat — capture every 2s, auto-push older-than-10s batches
  setInterval(() => {
    if (document.visibilityState === "hidden") return;
    if (!document.body.innerText) return;
    capture();
    const now = Date.now();
    if (buffered.length - ackedTail > 0 && (now - lastPushAt > 10000 || ackedTail === 0)) {
      lastPushAt = now;
      pushNow(false);
    }
  }, 2000);

  // DOM observer for immediate wake (capture cascades on heartbeat anyway)
  new MutationObserver(() => { if (booted) lastPushAt = 0; }).observe(document.documentElement, { childList: true, subtree: true });

  // boot
  setTimeout(() => {
    booted = true;
    capture();
    GM_xmlhttpRequest({
      method: "GET", url: API + "/health", timeout: 6000,
      onload: (r) => {
        try {
          const j = JSON.parse(r.responseText);
          log("♄ collector: " + (j.ok ? "online → " + j.inbox : "unrouted"));
        } catch { log("♄ collector: health error (" + r.status + ")"); }
      },
      onerror: () => log("♄ collector: offline (start lia-inbox-collector.service)"),
      ontimeout: () => log("♄ collector: offline (start lia-inbox-collector.service)"),
    });
  }, 1500);
})();
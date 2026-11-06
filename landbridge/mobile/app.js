// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
const $ = (id) => document.getElementById(id);
let token = null, driverId = null, driverName = null, gpsWatch = null;

async function api(path, opts = {}) {
  const headers = { "content-type": "application/json" };
  if (token) headers["authorization"] = token;
  const r = await fetch(path, { ...opts, headers });
  const body = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(body.detail || r.statusText || "request failed");
  return body;
}

function show(view) {
  document.querySelectorAll(".view").forEach(v => v.classList.add("hidden"));
  $(view).classList.remove("hidden");
}

function setSession() {
  $("session").textContent = token ? `🚛 ${driverName}` : "";
  if (token) show("board-view"); else show("login-view");
}

$("reg-btn").onclick = async () => {
  await api("/api/drivers", { method: "POST", body: JSON.stringify({ name: $("reg-name").value, pin: $("reg-pin").value }) });
  alert("registered — login now");
};
$("login-btn").onclick = async () => {
  try {
    const d = await api("/api/login", { method: "POST", body: JSON.stringify({ name: $("login-name").value, pin: $("login-pin").value }) });
    token = d.token; driverId = d.id; driverName = d.name;
    localStorage.setItem("lb", JSON.stringify({ token, driverId, driverName }));
    setSession(); refreshBoard();
  } catch (e) { alert(e.message); }
};

document.querySelectorAll(".tabs button").forEach(b => {
  b.onclick = () => {
    document.querySelectorAll(".tabs button").forEach(x => x.classList.remove("active"));
    b.classList.add("active");
    document.querySelectorAll(".tabs > div").forEach(x => x.classList.add("hidden"));
    $("tab-" + b.dataset.tab).classList.remove("hidden");
    if (b.dataset.tab === "loads") refreshBoard();
    if (b.dataset.tab === "log") refreshLog();
    if (b.dataset.tab === "gps") connectFleet();
  };
});

function loadCard(l) {
  const d = document.createElement("div");
  d.className = "card";
  d.innerHTML = `
    <div class="row"><b>${l.title}</b><span class="badge ${l.status}">${l.status}</span></div>
    <div class="row"><span>${l.origin} → ${l.destination}</span></div>
    <div class="row"><span>${l.weight_kg ?? "?"} kg${l.rate_cents ? " · $" + (l.rate_cents / 100).toFixed(2) : ""}</span></div>`;
  const btn = document.createElement("button");
  if (l.status === "open") { btn.textContent = "Claim"; btn.onclick = async () => { await api(`/api/loads/${l.id}/claim`, { method: "POST" }); refreshBoard(); }; }
  else if (l.status === "claimed" && l.driver_id === driverId) { btn.textContent = "Start (GO)"; btn.onclick = async () => { await api(`/api/loads/${l.id}/go`, { method: "POST" }); refreshBoard(); }; }
  else if (l.status === "in_transit" && l.driver_id === driverId) { btn.textContent = "Deliver"; btn.onclick = async () => { await api(`/api/loads/${l.id}/deliver`, { method: "POST" }); refreshBoard(); }; }
  if (btn.textContent) d.appendChild(btn);
  return d;
}

async function refreshBoard() {
  const loads = await api("/api/loads");
  const el = $("loads"); el.innerHTML = "";
  (loads.length ? loads : []).forEach(l => el.appendChild(loadCard(l)));
}
$("l-post").onclick = async () => {
  await api("/api/loads", { method: "POST", body: JSON.stringify({
    title: $("l-title").value, origin: $("l-origin").value, destination: $("l-dest").value,
    weight_kg: parseFloat($("l-weight").value) || null, rate_cents: Math.round((parseFloat($("l-rate").value) || 0) * 100),
  }) });
  ["l-title","l-origin","l-dest","l-weight","l-rate"].forEach(i => $(i).value = "");
  refreshBoard();
};

$("gps-toggle").onclick = async () => {
  if (gpsWatch) { navigator.geolocation.clearWatch(gpsWatch); gpsWatch = null; $("fix-status").textContent = "not broadcasting"; $("gps-toggle").textContent = "Start GPS"; return; }
  if (!navigator.geolocation) return alert("no GPS on this device");
  gpsWatch = navigator.geolocation.watchPosition(async (p) => {
    const fix = { lat: p.coords.latitude, lng: p.coords.longitude, speed_kmh: p.coords.speed ?? null, heading: p.coords.heading ?? null };
    await api("/api/gps", { method: "POST", body: JSON.stringify(fix) }).catch(() => {});
    $("fix-status").textContent = `broadcasting · ${fix.lat.toFixed(5)}, ${fix.lng.toFixed(5)}`;
  }, () => alert("GPS denied"), { enableHighAccuracy: true, maximumAge: 5000 });
  $("gps-toggle").textContent = "Stop GPS";
};

function connectFleet() {
  const el = $("fleet");
  if (el.dataset.wired) return;
  el.dataset.wired = "1";
  const es = new EventSource("/api/gps/stream");
  es.onmessage = (ev) => {
    const f = JSON.parse(ev.data);
    el.innerHTML = `<div class="card"><div class="row"><span>🚛 ${f.driver}</span><span>${f.lat.toFixed(5)}, ${f.lng.toFixed(5)}</span></div></div>` + el.innerHTML;
    $("map").textContent = `live: ${f.driver} @ ${f.lat.toFixed(5)}, ${f.lng.toFixed(5)}`;
  };
}

$("r-go").onclick = async () => {
  try {
    const r = await api("/api/receiving/checkin", { method: "POST", body: JSON.stringify({ load_id: $("r-load").value, code: $("r-code").value, note: $("r-note").value }) });
    $("r-result").textContent = `checked in ✓ ${r.load_id}`;
  } catch (e) { $("r-result").textContent = e.message; }
};

async function refreshLog() {
  const log = await api(`/api/drivers/${driverId}/log`);
  $("log").innerHTML = `<div class="card"><b>${log.distance_km} km driven</b> · ${log.fixes} GPS fixes</div>`;
  log.loads.forEach(l => {
    const d = document.createElement("div");
    d.className = "card";
    d.textContent = `${l.title}: ${l.origin} → ${l.destination} [${l.status}]`;
    $("log").appendChild(d);
  });
}

(async () => {
  const saved = JSON.parse(localStorage.getItem("lb") || "null");
  if (saved) { token = saved.token; driverId = saved.driverId; driverName = saved.driverName; }
  setSession();
  if (token) refreshBoard();
})();

if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(() => {});

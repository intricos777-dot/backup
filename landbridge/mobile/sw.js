// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
self.addEventListener("install", (e) => self.skipWaiting());
self.addEventListener("activate", (e) => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET") return;
  e.respondWith(
    caches.open("landbridge-v1").then((c) =>
      c.match(e.request).then((hit) => hit || fetch(e.request).then((r) => {
        c.put(e.request, r.clone());
        return r;
      }))
    )
  );
});

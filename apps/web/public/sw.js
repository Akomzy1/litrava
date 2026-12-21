// Only this exact public shell is cacheable. Never store navigations or API responses.
const version = "litrava-shell-2";
const files = ["/offline.html", "/app-192.png", "/app-512.png", "/maskable-192.png", "/maskable-512.png", "/manifest.webmanifest"];
self.addEventListener("install", event => {
  event.waitUntil(caches.open(version).then(cache => cache.addAll(files)));
});
self.addEventListener("activate", event => event.waitUntil((async () => {
  for (const key of await caches.keys()) {
    if (key.startsWith("litrava-shell-") && key !== version) await caches.delete(key);
  }
  await self.clients.claim();
})()));
self.addEventListener("message", event => {
  if (event.data === "activate-after-review") event.waitUntil(self.skipWaiting());
});
self.addEventListener("fetch", event => {
  const url = new URL(event.request.url);
  if (url.origin !== location.origin || event.request.method !== "GET") return;
  if (files.includes(url.pathname) && !url.search) {
    event.respondWith(caches.open(version).then(async cache =>
      (await cache.match(event.request)) || fetch(event.request)));
  } else if (event.request.mode === "navigate" && ["/", "/workspace"].includes(url.pathname)) {
    event.respondWith(fetch(event.request).catch(async () =>
      (await caches.match("/offline.html", {cacheName:version})) ||
      new Response("First visit needs internet access. Reconnect and refresh.", {status:503})));
  }
});

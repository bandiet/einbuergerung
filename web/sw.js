// Maakt de quiz offline bruikbaar. De versie hieronder verandert vanzelf bij elke nieuwe bouw.
const CACHE = "einbuerg-5a7c26ea16";
const BESTANDEN = [
 "./",
 "apple-touch-icon.png",
 "bw-01-01.png",
 "bw-01-02.png",
 "bw-01-03.png",
 "bw-01-04.png",
 "bw-08-01.png",
 "data.js",
 "de-021-01.png",
 "de-021-02.png",
 "de-021-03.png",
 "de-021-04.png",
 "de-055-01.jpg",
 "de-070-01.jpg",
 "de-130-01.png",
 "de-176-01.png",
 "de-181-01.jpg",
 "de-187-01.png",
 "de-209-01.png",
 "de-209-02.png",
 "de-209-03.png",
 "de-209-04.png",
 "de-216-01.jpg",
 "de-226-01.png",
 "de-226-02.png",
 "de-226-03.png",
 "de-226-04.png",
 "de-235-01.jpg",
 "icon-192.png",
 "icon-512.png",
 "manifest.webmanifest"
];
self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(BESTANDEN)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys()
    .then((keys) => Promise.all(keys.filter((k) => k.startsWith("einbuerg-") && k !== CACHE).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET") return;
  e.respondWith(caches.match(e.request, { ignoreSearch: true }).then((hit) => hit || fetch(e.request)));
});

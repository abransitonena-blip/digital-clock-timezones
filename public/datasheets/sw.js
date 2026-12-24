// DATASHEET AP sin internet: todo se pide primero a la red y se guarda;
// si no hay conexión, sale la copia de lo que ya abriste.
const CAJA = "datasheet-ap-2";
const BASE = ["./", "index.html", "catalog.js", "cautin.js", "manifest.webmanifest", "img/logo-datasheet-ap.png"];
self.addEventListener("install", (e) => e.waitUntil(caches.open(CAJA).then((c) => c.addAll(BASE)).then(() => self.skipWaiting())));
self.addEventListener("activate", (e) => e.waitUntil(caches.keys()
  .then((ks) => Promise.all(ks.filter((k) => k.startsWith("datasheet-ap-") && k !== CAJA).map((k) => caches.delete(k))))
  .then(() => self.clients.claim())));
self.addEventListener("fetch", (e) => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET" || u.origin !== location.origin) return;
  const clave = u.origin + u.pathname;
  const red = () => fetch(clave).then((r) => { // sin Range, para guardar el archivo completo
    if (r.status === 200) { const copia = r.clone(); e.waitUntil(caches.open(CAJA).then((c) => c.put(clave, copia)).catch(() => {})); }
    return r;
  });
  const copia = () => caches.match(clave);
  e.respondWith(red().catch(() => copia().then((r) => r || Response.error())));
});

// Tu Bình — Service Worker (đợt 12b): PWA hóa — precache vỏ app, chạy offline phần vỏ.
// Viết thuần JS, không thư viện. Quy tắc fetch:
//   1) /api/  → LUÔN mạng (không cache, không fallback cache).
//   2) navigate → mạng trước, lỗi → trả /index.html từ cache (offline shell).
//   3) tài nguyên tĩnh cùng origin → cache-first (có trong cache → trả; không → fetch + put).
const CACHE = 'tu-binh-v1';
const PRECACHE = ['/', '/index.html', '/manifest.webmanifest', '/icon.svg'];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE).then((cache) => cache.addAll(PRECACHE))
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(keys.filter((key) => key !== CACHE).map((key) => caches.delete(key)))
      )
      .then(() => self.skipWaiting())
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const { request: req } = event;
  if (req.method !== 'GET') return;

  const url = new URL(req.url);

  // 1) API: luôn mạng — không respondWith, trình duyệt tự đi mạng.
  if (url.pathname.startsWith('/api/')) return;

  // 2) Điều hướng: mạng trước, lỗi → offline shell từ cache.
  if (req.mode === 'navigate') {
    event.respondWith(fetch(req).catch(() => caches.match('/index.html')));
    return;
  }

  // 3) Tĩnh cùng origin: cache-first.
  if (url.origin === self.location.origin) {
    event.respondWith(
      caches.match(req).then((cached) => {
        if (cached) return cached;
        return fetch(req).then((res) => {
          if (res.ok) {
            const copy = res.clone();
            caches.open(CACHE).then((cache) => cache.put(req, copy));
          }
          return res;
        });
      })
    );
  }
});

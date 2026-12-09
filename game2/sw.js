/* Apex Rush offline service worker */
const CACHE_NAME = 'apex-rush-v1';
const APP_SHELL = ["./assets/audio/engines/audi.wav", "./assets/audio/engines/engines.json", "./assets/audio/engines/ferrari.wav", "./assets/audio/engines/honda.wav", "./assets/audio/engines/mercedes.wav", "./assets/audio/engines/redbull.wav", "./assets/audio/radio_en.json", "./assets/audio/radio_en.wav", "./assets/audio/radio_open_orig.wav", "./assets/audio/theme.mp3", "./assets/cars/README.md", "./assets/cars/_template.png", "./assets/cars/aurora.jpg", "./assets/cars/aurora.png", "./assets/cars/aurora_3d.png", "./assets/cars/aurora_side.png", "./assets/cars/cobalt.jpg", "./assets/cars/cobalt.png", "./assets/cars/cobalt_3d.png", "./assets/cars/cobalt_side.png", "./assets/cars/ember.jpg", "./assets/cars/ember.png", "./assets/cars/ember_3d.png", "./assets/cars/ember_side.png", "./assets/cars/falcon.jpg", "./assets/cars/falcon.png", "./assets/cars/falcon_3d.png", "./assets/cars/falcon_side.png", "./assets/cars/mistral.jpg", "./assets/cars/mistral.png", "./assets/cars/mistral_3d.png", "./assets/cars/mistral_sf26.png", "./assets/cars/mistral_side.png", "./assets/cars/obsidian.jpg", "./assets/cars/obsidian.png", "./assets/cars/obsidian_3d.png", "./assets/cars/obsidian_side.png", "./assets/cars/orion.jpg", "./assets/cars/orion.png", "./assets/cars/orion_3d.png", "./assets/cars/orion_side.png", "./assets/cars/safetycar.png", "./assets/cars/solaris.jpg", "./assets/cars/solaris.png", "./assets/cars/solaris_3d.png", "./assets/cars/solaris_side.png", "./assets/cars/titan.jpg", "./assets/cars/titan.png", "./assets/cars/titan_3d.png", "./assets/cars/titan_side.png", "./assets/cars/vortex.jpg", "./assets/cars/vortex.png", "./assets/cars/vortex_3d.png", "./assets/cars/vortex_side.png", "./assets/cars/zephyr.jpg", "./assets/cars/zephyr.png", "./assets/cars/zephyr_3d.png", "./assets/cars/zephyr_side.png", "./assets/driver.png", "./assets/fonts/Formula1-Bold.ttf", "./assets/fonts/Formula1-Regular.ttf", "./champ.js", "./crash.js", "./engine.js", "./game.js", "./garage.js", "./home3d.js", "./icon-180.png", "./icon-192.png", "./icon-512.png", "./incident.js", "./index.html", "./manifest.webmanifest", "./music.js", "./phys.js", "./pit.js", "./pitfx.js", "./radio.js", "./setup.js", "./strat.js", "./style.css", "./sys.js", "./teams.js", "./three.min.js", "./tracks.js", "./tyres.js", "./sw.js"];

self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE_NAME);
    // Cache each local resource independently: one optional file must not block installation.
    const results = await Promise.allSettled(APP_SHELL.map(async path => {
      const response = await fetch(path, { cache: 'reload' });
      if (!response.ok) throw new Error(`HTTP ${response.status}: ${path}`);
      await cache.put(path, response);
    }));
    const failed = results.map((r, i) => r.status === 'rejected' ? APP_SHELL[i] : null).filter(Boolean);
    await self.skipWaiting();
    if (failed.length) console.warn('[Apex Rush] Risorse non precaricate:', failed);
  })());
});

self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    for (const key of await caches.keys()) if (key !== CACHE_NAME && key.startsWith('apex-rush-')) await caches.delete(key);
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', event => {
  const request = event.request;
  if (request.method !== 'GET') return;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;
  event.respondWith((async () => {
    const cache = await caches.open(CACHE_NAME);
    const cached = await cache.match(request, { ignoreSearch: true });
    if (cached) return cached;
    try {
      const response = await fetch(request);
      if (response && response.ok) cache.put(request, response.clone());
      return response;
    } catch (error) {
      if (request.mode === 'navigate') {
        const fallback = await cache.match('./index.html');
        if (fallback) return fallback;
      }
      return new Response('Contenuto non disponibile offline.', { status: 503, headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
    }
  })());
});

// Keeps the game on the phone, so the app opens fast and works without internet.
// When a new version is online, it is saved quietly and used the next time the game opens.
const STORE = 'hpaan-1', SMALL = ['/manifest.webmanifest', '/icon-192.png', '/icon-512.png', '/apple-touch-icon.png'];
const tag = r => (r.headers.get('etag') || r.headers.get('last-modified') || '').replace(/^W\//, '');

self.addEventListener('install', e => e.waitUntil((async () => {
  const c = await caches.open(STORE);
  // the page was just downloaded, so take the browser's own copy if it still has it
  const r = await fetch('/', { cache: 'force-cache' });
  if (!r.ok) throw Error('The game could not be saved');
  await c.put('/', r);
  await Promise.all(SMALL.map(u => c.add(u)));
  await self.skipWaiting();
})()));

self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k.startsWith('hpaan-') && k !== STORE) await caches.delete(k);
  await self.clients.claim();
})()));

let looking = null;
const lookForNew = () => looking ??= (async () => {
  try {
    const c = await caches.open(STORE), old = await c.match('/');
    const head = await fetch('/', { method: 'HEAD', cache: 'no-store' });
    if (!head.ok || (old && tag(head) && tag(head) === tag(old))) return;
    const r = await fetch('/', { cache: 'no-cache' });
    if (!r.ok || (old && tag(r) && tag(r) === tag(old))) return;
    await c.put('/', r);
    for (const u of SMALL) await c.add(new Request(u, { cache: 'no-cache' })).catch(() => {});
    if (old) for (const w of await self.clients.matchAll({ type: 'window' })) w.postMessage('new-version');
  } catch (err) { /* no internet: keep the saved game */ } finally { looking = null; }
})();

self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  const page = e.request.mode === 'navigate' && (u.pathname === '/' || u.pathname === '/index.html');
  if (!page && !SMALL.includes(u.pathname)) return;
  e.respondWith((async () => {
    const hit = await (await caches.open(STORE)).match(page ? '/' : u.pathname);
    return hit || fetch(e.request);
  })());
  if (page) e.waitUntil(new Promise(r => setTimeout(r, 4000)).then(lookForNew));
});

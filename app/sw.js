// Keeps the game on the phone, so the app opens fast and works without internet.
// When a new version is online, it is saved quietly. The game then opens it by itself (see template.html).
const STORE = 'hpaan-2', SMALL = ['/manifest.webmanifest', '/icon-192.png', '/icon-512.png', '/apple-touch-icon.png'];
const tag = r => (r.headers.get('etag') || r.headers.get('last-modified') || '').replace(/^W\//, '');
// the big files that a page needs: their names are written in the page, and change when their content changes
const files = async r => [...new Set((await r.clone().text()).match(/\/a\/[a-z]+\.[0-9a-f]{10}\.[a-z]+/g) || [])];
const LATER = /\/a\/tex(md|hi)\./;

// the page tells which version it is; an app that was only hidden can still be an old one
self.addEventListener('message', e => {
  if (!e.data || !e.data.look) return;
  e.waitUntil((async () => {
    await lookForNew();
    const r = await (await caches.open(STORE)).match('/'), m = r && (await r.text()).match(/VER='([0-9a-f]{10})'/);
    if (m && m[1] !== e.data.look && e.source) e.source.postMessage('new-version');
  })());
});

// saves the files first and the page last, so that a saved page always has its files
async function keep(c, r) {
  const need = await files(r);
  for (const u of need) if (!LATER.test(u) && !(await c.match(u))) await c.add(u);
  await c.put('/', r);
  return need;
}

self.addEventListener('install', e => e.waitUntil((async () => {
  const c = await caches.open(STORE);
  // everything was just downloaded, so take the browser's own copy if it still has it
  const r = await fetch('/', { cache: 'force-cache' });
  if (!r.ok) throw Error('The game could not be saved');
  await keep(c, r);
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
    const need = await keep(c, r);
    for (const q of await c.keys()) { const p = new URL(q.url).pathname; if (p.startsWith('/a/') && !need.includes(p)) await c.delete(q); }
    for (const u of SMALL) await c.add(new Request(u, { cache: 'no-cache' })).catch(() => {});
    if (old) for (const w of await self.clients.matchAll({ type: 'window' })) w.postMessage('new-version');
  } catch (err) { /* no internet: keep the saved game */ } finally { looking = null; }
})();

self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  const page = e.request.mode === 'navigate' && (u.pathname === '/' || u.pathname === '/index.html'), big = u.pathname.startsWith('/a/');
  if (!page && !big && !SMALL.includes(u.pathname)) return;
  e.respondWith((async () => {
    const c = await caches.open(STORE), hit = await c.match(page ? '/' : u.pathname);
    if (hit) return hit;
    const r = await fetch(e.request);
    if (big && r.ok && r.status === 200) { const copy = r.clone(); e.waitUntil(c.put(u.pathname, copy).catch(() => {})); }
    return r;
  })());
  if (page) e.waitUntil(new Promise(r => setTimeout(r, 600)).then(lookForNew));
});

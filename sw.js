const CACHE_PREFIX='offline-fieldwork-core:';
const CACHE=CACHE_PREFIX+'0.1.0-alpha.2-dev';
const ASSETS=['./','./index.html','./style.css','./manifest.webmanifest','./src/archive.js','./src/exif.js','./src/storage.js','./src/validation.js','./src/protection.js','./src/app.js','./src/offline.js','./docs/privacy.md'];
const allowed=new Set(ASSETS.map(p=>new URL(p,self.registration.scope).href));
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS))));
self.addEventListener('activate',e=>e.waitUntil((async()=>{for(const k of await caches.keys())if(k.startsWith(CACHE_PREFIX)&&k!==CACHE)await caches.delete(k);await self.clients.claim()})()));
self.addEventListener('fetch',e=>{if(e.request.method!=='GET'||!allowed.has(e.request.url))return;e.respondWith((async()=>{const c=await caches.open(CACHE);return (await c.match(e.request))||fetch(e.request)})())});

const CACHE='plano-biblico-coram-deo-2027-shell-v32';
const APP_BASE=self.location.pathname.replace(/sw\.js$/, '');
const SHELL=['./','./index.html','./manifest.webmanifest','./supabase-config.js','./assets/supabase.js','./assets/coram-deo-logo.webp','./assets/icon-192.png','./assets/icon-512.png'];
self.addEventListener('install',event=>event.waitUntil(caches.open(CACHE).then(cache=>cache.addAll(SHELL)).then(()=>self.skipWaiting())));
self.addEventListener('activate',event=>event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',event=>{
  const url=new URL(event.request.url);
  if(event.request.method!=='GET'||url.origin!==self.location.origin||!url.pathname.startsWith(APP_BASE))return;
  if(url.pathname.includes('/rest/v1/')||url.pathname.includes('/auth/v1/'))return;
  event.respondWith(fetch(event.request).then(response=>{
    if(response.ok&&response.type==='basic'){const copy=response.clone();caches.open(CACHE).then(cache=>cache.put(event.request,copy));}
    return response;
  }).catch(()=>caches.match(event.request).then(r=>r||caches.match('./index.html'))));
});

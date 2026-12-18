const C='note-catcher-v79',F=['./','index.html','manifest.webmanifest','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(F)));self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))));self.clients.claim()});
const put=(r,res)=>{if(res.ok){const cp=res.clone();caches.open(C).then(c=>c.put(r,cp))}return res};
self.addEventListener('fetch',e=>{if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;
// The Training Model parts are kept by the app itself (no second copy here).
if(e.request.url.includes('/tk/'))return;
// The trained model is large and changes rarely: keep it on the phone after the first download.
if((e.request.url.includes('nc_model_weights')||e.request.url.includes('nc_kinds_')||e.request.url.includes('nc_fill')||e.request.url.includes('nc_pedal'))){e.respondWith(caches.match(e.request).then(m=>m||fetch(e.request).then(res=>put(e.request,res))));return}
// Everything else: always ask the site for the latest copy (no stale browser cache), fall back to the saved copy offline.
e.respondWith(fetch(e.request,{cache:'no-cache'}).then(res=>put(e.request,res)).catch(()=>caches.match(e.request)))});

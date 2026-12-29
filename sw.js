/* opens from the phone first, so a slow or missing network never holds her up; fetches the newer copy behind and says so */
const C='scarf-4',HOME=new URL('./',self.registration.scope).href;
self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>c.addAll(['./','icon.png','app.webmanifest'].map(u=>new Request(u,{cache:'reload'})))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C&&x!=='scarf-photos').map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
const tag=r=>r&&(r.headers.get('etag')||r.headers.get('last-modified'));
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET'||!e.request.url.startsWith(self.registration.scope))return;
  const photo=/\/photos\//.test(e.request.url),page=e.request.url.split(/[?#]/)[0]===HOME;
  e.respondWith(caches.open(photo?'scarf-photos':C).then(async c=>{
    const hit=await c.match(e.request,{ignoreSearch:!photo});
    if(hit&&photo)return hit;
    const net=fetch(e.request,photo?{}:{cache:'no-cache'}).then(async r=>{if(r.ok){await c.put(e.request,r.clone());if(photo){const u=e.request.url.split('?')[0];for(const o of await c.keys())if(o.url!==e.request.url&&o.url.split('?')[0]===u)await c.delete(o)}if(page&&hit&&tag(hit)!==tag(r))for(const w of await self.clients.matchAll())w.postMessage('new')}return r});
    if(!hit)return net;
    e.waitUntil(net.catch(()=>{}));return hit}))});

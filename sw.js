/* OSA service worker: lets the site be installed as an app.
   It keeps nothing in a cache, so a new index.html is always seen at once. */
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',()=>{});

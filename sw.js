/* OSA service worker: lets the site be installed as an app and shows phone notifications.
   It keeps nothing in a cache, so a new index.html is always seen at once. */
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',()=>{});

/* a notification sent by the osa-push function: new message or a lesson that started */
self.addEventListener('push',e=>{let d={};try{d=e.data?e.data.json():{}}catch(_){d={body:e.data?e.data.text():''}}
  e.waitUntil(self.registration.showNotification(d.title||'Onlayn Sınaq Akademiyası',{
    body:d.body||'',icon:'/icon-192.png',badge:'/icon-192.png',lang:'az',
    tag:d.tag||undefined,renotify:!!d.tag,data:{url:d.url||'/'}}))});

/* a tap opens the site (or the open window) at the message or the lesson */
self.addEventListener('notificationclick',e=>{e.notification.close();
  const url=new URL((e.notification.data&&e.notification.data.url)||'/',self.location.origin).href;
  e.waitUntil(self.clients.matchAll({type:'window',includeUncontrolled:true}).then(ws=>{
    for(const w of ws){if(new URL(w.url).origin===self.location.origin){
      return w.focus().then(f=>{(f||w).postMessage({osaGo:new URL(url).searchParams.get('go')||''});return f})}}
    return self.clients.openWindow(url)}))});

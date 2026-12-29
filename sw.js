// App startet auch ohne Netz: erst Netz (3 s), dann letzte gespeicherte Fassung
var C="kraft-1";
self.addEventListener("install",function(){self.skipWaiting();});
self.addEventListener("activate",function(e){e.waitUntil(self.clients.claim());});
self.addEventListener("fetch",function(e){
  if(e.request.mode!=="navigate"||new URL(e.request.url).origin!==location.origin)return;
  e.respondWith((async function(){var c=await caches.open(C);
    var netz=fetch(e.request.url,{cache:"no-cache"}).then(function(r){if(r.ok)c.put("app",r.clone());return r;});netz.catch(function(){});
    var alt=await c.match("app");if(!alt)return netz;
    return Promise.race([netz,new Promise(function(ok){setTimeout(function(){ok(null);},3000);})]).then(function(r){return r&&r.ok?r:alt;},function(){return alt;});
  })());});
// Scanner einmal laden, danach auch ohne Netz
self.addEventListener("fetch",function(e){var u=new URL(e.request.url);if(u.origin!==location.origin||u.pathname.indexOf("/scan/")<0)return;
  e.respondWith(caches.open("kraft-scan-1").then(function(c){return c.match(e.request.url).then(function(a){return a||fetch(e.request).then(function(r){if(r.ok)c.put(e.request.url,r.clone());return r;});});}));});
// Pausenende auf dem Sperrbildschirm
self.addEventListener("push",function(e){var d={};try{d=e.data.json();}catch(x){}e.waitUntil(self.registration.showNotification(d.titel||"Kraft",{body:d.text||"",tag:"pause",renotify:true}));});
self.addEventListener("notificationclick",function(e){e.notification.close();e.waitUntil(self.clients.matchAll({type:"window",includeUncontrolled:true}).then(function(a){return a.length?a[0].focus():self.clients.openWindow(self.registration.scope);}));});

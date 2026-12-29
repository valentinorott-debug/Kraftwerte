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

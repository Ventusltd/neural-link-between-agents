/* Drone View offline service worker: WITHDRAWN (rollback). Kept at explore-code/pilot/sw.js on purpose: a deleted
   worker file would leave installed workers serving old caches. This version deletes only its own pilot-offline-*
   caches, never touches other caches, never answers fetches, and unregisters itself. Licence: Apache-2.0 (as the theme). */
'use strict';
var PREFIX = 'pilot-offline-';
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (ks) {
    return Promise.all(ks.filter(function (k) { return k.indexOf(PREFIX) === 0; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.registration.unregister(); })
    .then(function () { return self.clients.matchAll({ type: 'window' }); })
    .then(function (cs) { cs.forEach(function (c) { try { c.navigate(c.url); } catch (err) { /* reload is best effort */ } }); }));
});

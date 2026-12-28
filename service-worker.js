const CACHE_NAME = 'sudoku-v6-compact';
const APP_SHELL = [
    './',
    './index.html',
    './sudoku.js',
    './sudoku.css',
    './favicon.svg',
    './icon-192.png',
    './icon-512.png',
    './manifest.webmanifest'
];

self.addEventListener('install', event => {
    event.waitUntil(
        // A new offline cache must not inherit stale HTML/JS from the HTTP cache.
        caches.open(CACHE_NAME).then(cache =>
            cache.addAll(APP_SHELL.map(url => new Request(url, { cache: 'reload' })))
        )
    );
    self.skipWaiting();
});

self.addEventListener('activate', event => {
    event.waitUntil(
        caches.keys().then(names => Promise.all(
            names.filter(name => name.startsWith('sudoku-') && name !== CACHE_NAME).map(name => caches.delete(name))
        ))
    );
    self.clients.claim();
});

self.addEventListener('fetch', event => {
    if (event.request.method !== 'GET') return;

    event.respondWith(
        caches.match(event.request).then(cachedResponse =>
            cachedResponse || fetch(event.request)
        )
    );
});

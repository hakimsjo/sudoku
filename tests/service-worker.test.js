const { test } = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { runInNewContext } = require('node:vm');

test('offline install includes local styles and activation preserves other apps', async () => {
    const listeners = {};
    const deleted = [];
    let installedAssets;
    runInNewContext(readFileSync('service-worker.js', 'utf8'), {
        Request: function (url, options) { this.url = url; this.cache = options.cache; },
        self: {
            addEventListener: (name, callback) => { listeners[name] = callback; },
            skipWaiting() {},
            clients: { claim() {} }
        },
        caches: {
            open: async () => ({ addAll: async assets => { installedAssets = Array.from(assets); } }),
            keys: async () => ['other-app-v1', 'sudoku-v3', 'sudoku-v4-design', 'sudoku-v5-design', 'sudoku-v6-compact'],
            delete: async name => { deleted.push(name); }
        }
    });
    let pending;
    const event = { waitUntil: promise => { pending = promise; } };
    listeners.install(event);
    await pending;
    for (const asset of ['./', './index.html', './sudoku.css', './sudoku.js', './manifest.webmanifest']) {
        assert.ok(installedAssets.some(request => request.url === asset), `${asset} is available offline`);
    }
    assert.ok(installedAssets.every(request => request.cache === 'reload'), 'new offline cache bypasses stale HTTP entries');
    listeners.activate(event);
    await pending;
    assert.deepEqual(deleted, ['sudoku-v3', 'sudoku-v4-design', 'sudoku-v5-design']);
});

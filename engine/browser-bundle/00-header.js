// Derived from pbakaus/impeccable@c28cabf, modified
/**
 * Anti-Pattern Browser Detector for uie
 * Copyright (c) 2026 Paul Bakaus
 *
 * GENERATED -- do not edit. Source: crates/core/src/browser (rules, WASM) +
 * browser-bundle/*.js (DOM probe, overlay UI).
 * Rebuild: cargo xtask bundle
 *
 * Usage: <script src="detect-antipatterns-browser.js"></script>
 * Re-scan: window.uieScan()
 */
(function () {
if (typeof window === 'undefined') return;

/* Anagnosis living margins v2 — vanilla JS, no dependencies or network calls.
   Mounted by js/app.js on the reading column #text (see placeMargins there). Change for this site: the overlay is put back
   when the reader re-renders the column with innerHTML (renderText), so one instance serves a whole reading page. */
(function (global) {
  'use strict';
  const instances = new WeakMap();
  const declaredScript = document.currentScript && document.currentScript.src;
  const defaultAssetBase = new URL('assets/', declaredScript || document.baseURI).href;
  const RATIO = { left: 293 / 1600, right: 321 / 1600 };
  const MAX_RATIO = Math.max(RATIO.left, RATIO.right);
  function layoutMetrics(rect, viewport, options) {
    const free = Math.min(rect.left, viewport - rect.right) - options.gap - options.edge;
    const height = Math.floor(Math.min(options.maxTileHeight, free / MAX_RATIO));
    if (!Number.isFinite(height) || height < options.minTileHeight || rect.height < 1) return null;
    const overlap = Math.max(7, Math.round(height * .014));
    const step = height - overlap;
    const start = 22; // Keep the first raised wing safely below the upper edge.
    const count = Math.max(1, Math.ceil((rect.height - start - height) / step) + 1);
    return { height, overlap, step, count, start, left: height * RATIO.left, right: height * RATIO.right };
  }
  function mount(reader, input = {}) {
    if (!reader || reader.nodeType !== 1) throw new Error('Pass the existing reading column element to mountAnagnosisMargins().');
    if (instances.has(reader)) return instances.get(reader);
    const options = Object.assign({
      gap: 40, edge: 14, minTileHeight: 520, maxTileHeight: 820,
      decorations: true, motion: true, assetBase: defaultAssetBase, assets: {},
    }, input);
    if (!Number.isFinite(options.gap) || options.gap < 8 ||
        !Number.isFinite(options.edge) || options.edge < 0 ||
        !Number.isFinite(options.minTileHeight) || options.minTileHeight < 100 ||
        !Number.isFinite(options.maxTileHeight) || options.maxTileHeight < options.minTileHeight) {
      throw new Error('Invalid ornament dimensions.');
    }
    const path = (f) => options.assets[f] || new URL(f, options.assetBase).href;
    const madeRelative = getComputedStyle(reader).position === 'static';
    if (madeRelative) reader.classList.add('am-reader-positioning');
    const overlay = document.createElement('div');
    overlay.className = 'anagnosis-margins-v2';
    overlay.setAttribute('aria-hidden', 'true');
    overlay.style.setProperty('--am2-gap', options.gap + 'px');
    overlay.hidden = true;
    const rails = {};
    for (const side of ['left', 'right']) {
      const rail = document.createElement('div');
      rail.className = 'am2-rail am2-' + side;
      overlay.append(rail);
      rails[side] = rail;
    }
    reader.prepend(overlay);
    let frame = 0, destroyed = false, last = '';
    function img(name, cls) {
      const el = document.createElement('img');
      el.src = path(name); el.className = cls; el.alt = '';
      el.draggable = false; el.decoding = 'async';
      return el;
    }
    function makeBird(side) {
      const box = document.createElement('div');
      box.className = 'am2-bird am2-bird--' + side;
      const posture = document.createElement('div');
      posture.className = 'am2-posture';
      const facing = document.createElement('div');
      facing.className = 'am2-facing';
      facing.append(img('bird.png', 'am2-body'), img('wing.png', 'am2-wing'));
      posture.append(facing); box.append(posture);
      return box;
    }
    function render() {
      frame = 0;
      if (destroyed) return;
      overlay.dataset.motion = options.motion ? 'on' : 'off';
      if (!options.decorations || !reader.isConnected) { overlay.hidden = true; return; }
      if (overlay.parentNode !== reader) { reader.prepend(overlay); last = ''; }
      const rect = reader.getBoundingClientRect();
      // documentElement.clientWidth excludes the vertical scrollbar.
      const m = layoutMetrics(rect, document.documentElement.clientWidth, options);
      if (!m) { overlay.hidden = true; return; }
      overlay.hidden = false;
      const key = [m.height, m.count, m.overlap].join('/');
      if (key === last) return;
      last = key;
      overlay.style.setProperty('--am2-tile-height', m.height + 'px');
      for (const side of ['left', 'right']) {
        const rail = rails[side];
        rail.style.setProperty('--am2-rail-width', m[side] + 'px');
        const fragment = document.createDocumentFragment();
        for (let i = 0; i < m.count; i++) {
          const tile = document.createElement('div');
          tile.className = 'am2-tile' + (i % 2 ? ' am2-tile--reverse' : '');
          tile.style.top = (m.start + i * m.step) + 'px';
          tile.append(img('vine-' + side + '.png', 'am2-vine'));
          // Add a bird to each upright tile, not to flipped tiles.
          if (i % 2 === 0) tile.append(makeBird(side));
          fragment.append(tile);
        }
        rail.replaceChildren(fragment);
      }
    }
    function refresh() {
      if (destroyed || frame) return;
      frame = requestAnimationFrame(render);
    }
    const ro = typeof ResizeObserver === 'function' ? new ResizeObserver(refresh) : null;
    if (ro) { ro.observe(reader); if (reader.parentElement) ro.observe(reader.parentElement); }
    global.addEventListener('resize', refresh, { passive: true });
    const api = {
      refresh,
      setMotion(value) { options.motion = !!value; refresh(); },
      setDecorations(value) { options.decorations = !!value; refresh(); },
      destroy() {
        destroyed = true;
        if (frame) cancelAnimationFrame(frame);
        if (ro) ro.disconnect();
        global.removeEventListener('resize', refresh);
        overlay.remove();
        if (madeRelative) reader.classList.remove('am-reader-positioning');
        instances.delete(reader);
      },
    };
    instances.set(reader, api);
    render();
    return api;
  }
  global.mountAnagnosisMargins = mount;
  // Exposed for deterministic layout tests, not a required production API.
  mount.layoutMetrics = layoutMetrics;
})(window);

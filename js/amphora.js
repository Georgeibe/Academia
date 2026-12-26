/* A turning amphora: amphora(canvas) paints it once round from the unrolled skin named in data-skin (tools/vase/amphora.py).
   Every point of the vase is looked up on the skin, so the figures really go round the belly. It stands still for readers who
   ask for less motion, and stops when it is out of sight or taken from the page. */
(() => {
  const H = 200, W = 150, CX = W / 2;                                    // units of the shape
  const P = [[4, 33], [14, 35], [16, 26], [24, 23], [46, 24], [54, 33], [62, 48], [74, 60], [90, 66], [106, 66], [124, 60], [142, 48], [158, 35], [172, 23], [180, 18], [184, 19], [188, 32], [196, 34]];
  const rad = y => {                                                    // radius at height y, smooth between the points
    if (y < P[0][0] || y > P[P.length - 1][0]) return 0;
    let i = 0; while (i < P.length - 2 && y > P[i + 1][0]) i++;
    const m = j => { const a = P[Math.max(0, j - 1)], b = P[Math.min(P.length - 1, j + 1)], d1 = P[j][1] - a[1], d2 = b[1] - P[j][1]; return d1 * d2 <= 0 ? 0 : (b[1] - a[1]) / (b[0] - a[0]); };
    const [x0, r0] = P[i], [x1, r1] = P[i + 1], h = x1 - x0, t = (y - x0) / h, t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * r0 + (t3 - 2 * t2 + t) * h * m(i) + (3 * t2 - 2 * t3) * r1 + (t3 - t2) * h * m(i + 1);
  };
  window.amphora = async cv => {
    if (!cv || !cv.getContext) return;
    const w = cv.width, h = cv.height, k = h / H, g = cv.getContext('2d'), im = new Image();
    im.crossOrigin = 'anonymous';   // a copy of the site may send its pictures on to another address; the pixels must stay readable
    im.src = cv.dataset.skin; try { await im.decode(); } catch (e) { return; }
    const TW = Math.round(2 * Math.PI * 66 * k), tc = document.createElement('canvas'); tc.width = TW; tc.height = h;
    const tg = tc.getContext('2d', { willReadFrequently: true }); tg.imageSmoothingQuality = 'high'; tg.drawImage(im, 0, 0, TW, h);
    const T = tg.getImageData(0, 0, TW, h).data, body = document.createElement('canvas'); body.width = w; body.height = h;
    const bg = body.getContext('2d'), out = bg.createImageData(w, h), O = out.data, at = [], col = [], row = [], sh = [], sp = [];
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const r = rad((y + .5) / k), d = (x + .5) / k - CX, e = (r - Math.abs(d)) * k + .5; if (r <= 0 || e <= 0) continue;
      const nx = Math.max(-1, Math.min(1, d / r)), nz = Math.sqrt(1 - nx * nx), v = Math.min(h - 1, Math.max(0, Math.round(y + (1 - nz) * r * .13 * k)));
      const i = (y * w + x) * 4; O[i + 3] = Math.min(1, e) * 255;
      at.push(i); col.push(Math.asin(nx) / (2 * Math.PI) * TW); row.push(v * TW); sh.push(.42 + .66 * Math.max(0, -.42 * nx + .9 * nz)); sp.push(72 * Math.pow(Math.max(0, -.5 * nx + .866 * nz), 26) + 14 * (1 - nz));
    }
    const handles = () => { g.lineCap = 'round'; for (const s of [-1, 1]) for (const [c, z] of [['#120c09', 8.5], ['#3a291f', 2.2]]) { g.beginPath(); g.moveTo((CX + s * 23) * k, 21 * k); g.bezierCurveTo((CX + s * 62) * k, 12 * k, (CX + s * 60) * k, 44 * k, (CX + s * 47) * k, 65 * k); g.strokeStyle = c; g.lineWidth = z * k; g.stroke(); } };
    const paint = ph => {
      for (let j = 0; j < at.length; j++) { const c = ((Math.round(col[j] + ph) % TW) + TW) % TW, t = (row[j] + c) * 4, i = at[j], a = sh[j], b = sp[j]; O[i] = T[t] * a + b; O[i + 1] = T[t + 1] * a + b * .92; O[i + 2] = T[t + 2] * a + b * .8; }
      bg.putImageData(out, 0, 0); g.clearRect(0, 0, w, h); handles(); g.drawImage(body, 0, 0);
    };
    let ph = TW * .07, last = 0, seen = true; paint(ph);
    if (matchMedia('(prefers-reduced-motion:reduce)').matches) return;
    new IntersectionObserver(E => { seen = E[E.length - 1].isIntersecting; }).observe(cv);
    const go = t => { if (!cv.isConnected) return; if (seen && t - last > 30) { ph += TW / 26000 * Math.min(60, t - last); last = t; paint(ph); } requestAnimationFrame(go); };
    requestAnimationFrame(go);
  };
})();

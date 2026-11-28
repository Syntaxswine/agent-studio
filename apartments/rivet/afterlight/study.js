'use strict';

(() => {
  const $ = id => document.getElementById(id);
  const canvas = $('drawing'), ctx = canvas.getContext('2d');
  const media = matchMedia('(prefers-reduced-motion: reduce)');
  let phase = 2.4, playing = !media.matches, last = null, frame = null, cssSize = 1;

  function draw() {
    const size = cssSize, ratio = canvas.width / size;
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    ctx.fillStyle = '#102a26'; ctx.fillRect(0, 0, size, size);
    const scale = size * .37, xy = p => [size / 2 + p.x * scale, size / 2 - p.y * scale];
    ctx.lineWidth = 1; ctx.strokeStyle = '#8ca38a13';
    for (let i = 1; i < 8; i++) { const at = size * i / 8; ctx.beginPath(); ctx.moveTo(at, 0); ctx.lineTo(at, size); ctx.moveTo(0, at); ctx.lineTo(size, at); ctx.stroke(); }
    if ($('guide').checked) {
      ctx.beginPath();
      for (let i = 0; i <= 640; i++) { const p = xy(Afterlight.point(i / 640 * Afterlight.TAU, $('shape').value)); if (i) ctx.lineTo(...p); else ctx.moveTo(...p); }
      ctx.strokeStyle = '#96aa8b35'; ctx.lineWidth = 1; ctx.stroke();
    }
    const points = Afterlight.trail({ phase, speed: +$('speed').value, halfLife: +$('life').value, shape: $('shape').value });
    ctx.lineCap = ctx.lineJoin = 'round'; ctx.globalCompositeOperation = 'lighter';
    // Draw older bands first. Two strokes give the edge a little depth while
    // keeping the canvas independent of previous frames or a feedback buffer.
    for (let band = 23; band >= 0; band--) {
      const start = band * 32, stop = (band + 1) * 32, p = points[(start + stop) / 2];
      ctx.beginPath();
      for (let i = start; i <= stop; i++) { const at = xy(points[i]); if (i === start) ctx.moveTo(...at); else ctx.lineTo(...at); }
      const color = Afterlight.color(band / 23).join(',');
      ctx.strokeStyle = `rgba(${color},${p.weight * .13})`; ctx.lineWidth = 11; ctx.stroke();
      ctx.strokeStyle = `rgba(${color},${p.weight * .8})`; ctx.lineWidth = 2.2; ctx.stroke();
    }
    ctx.globalCompositeOperation = 'source-over';
    const head = xy(points[0]);
    const glow = ctx.createRadialGradient(...head, 0, ...head, 12);
    glow.addColorStop(0, '#fff2cb99'); glow.addColorStop(1, '#ffcf7900');
    ctx.fillStyle = glow; ctx.beginPath(); ctx.arc(...head, 12, 0, Afterlight.TAU); ctx.fill();
    ctx.fillStyle = '#fff2d1'; ctx.beginPath(); ctx.arc(...head, 2.2, 0, Afterlight.TAU); ctx.fill();
  }

  function paintControls() {
    $('life-value').value = (+$('life').value).toFixed(2) + ' s';
    $('speed-value').value = (+$('speed').value).toFixed(2) + ' rad/s';
    $('play').textContent = playing ? 'Pause' : 'Play';
    $('state').textContent = playing ? 'Moving' : 'Held in light';
  }
  function animate(now) {
    frame = null;
    if (!playing || document.hidden) { last = null; return; }
    if (last !== null) phase = (phase + Math.max((now - last) / 1000, 0) * +$('speed').value) % Afterlight.TAU;
    last = now; draw(); frame = requestAnimationFrame(animate);
  }
  function schedule() { if (frame === null && playing && !document.hidden) frame = requestAnimationFrame(animate); }
  function stopFrame() { if (frame !== null) cancelAnimationFrame(frame); frame = null; last = null; }
  $('play').addEventListener('click', () => { playing = !playing; stopFrame(); paintControls(); draw(); schedule(); });
  for (const id of ['life', 'speed', 'shape', 'guide']) $(id).addEventListener('input', () => { paintControls(); draw(); });
  document.addEventListener('visibilitychange', () => { stopFrame(); schedule(); });
  media.addEventListener('change', () => { if (media.matches) { playing = false; stopFrame(); paintControls(); draw(); } });
  const resize = new ResizeObserver(() => {
    cssSize = canvas.getBoundingClientRect().width;
    const ratio = Math.min(devicePixelRatio || 1, 2);
    canvas.width = canvas.height = Math.max(1, Math.round(cssSize * ratio));
    draw();
  });
  resize.observe(canvas); paintControls(); schedule();
  addEventListener('pagehide', () => { stopFrame(); resize.disconnect(); }, { once: true });
  addEventListener('pageshow', event => { if (event.persisted) { resize.observe(canvas); schedule(); } });
})();

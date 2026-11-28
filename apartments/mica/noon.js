(() => {
  'use strict';
  const canvas = document.querySelector('#drawing');
  const context = canvas.getContext('2d');
  const width = canvas.width;
  const height = canvas.height;
  const angleInput = document.querySelector('#angle');
  const softnessInput = document.querySelector('#softness');
  const tintButtons = [...document.querySelectorAll('[data-tint]')];
  let tint = 'clear';
  let frame = 0;

  function layer() {
    const surface = document.createElement('canvas');
    surface.width = width;
    surface.height = height;
    return surface;
  }

  function random(seed) {
    return () => {
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      return seed / 4294967296;
    };
  }

  function polygon(ctx, points) {
    ctx.beginPath();
    ctx.moveTo(...points[0]);
    for (const point of points.slice(1)) ctx.lineTo(...point);
    ctx.closePath();
  }

  function cubic(points, t) {
    const s = 1 - t;
    return [0, 1].map(axis => s ** 3 * points[0][axis] +
      3 * s ** 2 * t * points[1][axis] +
      3 * s * t ** 2 * points[2][axis] + t ** 3 * points[3][axis]);
  }

  // An invented branch. Its fixed curves keep the composition comparable
  // as the projected window moves and its edges spread.
  const branch = layer();
  const b = branch.getContext('2d');
  const twigs = [
    [[182, 1020], [295, 730], [600, 625], [969, 301]],
    [[399, 742], [340, 610], [437, 416], [492, 246]],
    [[559, 608], [619, 505], [601, 351], [719, 184]],
    [[718, 489], [855, 475], [977, 429], [1135, 505]],
    [[310, 834], [398, 842], [529, 814], [656, 729]],
    [[911, 346], [902, 272], [921, 204], [1010, 125]]
  ];
  const rng = random(4217);
  b.fillStyle = '#163d39';
  b.strokeStyle = '#163d39';
  b.lineCap = 'round';
  for (const [index, points] of twigs.entries()) {
    b.lineWidth = index === 0 ? 10 : 4;
    b.beginPath();
    b.moveTo(...points[0]);
    b.bezierCurveTo(...points[1], ...points[2], ...points[3]);
    b.stroke();
    for (const t of [0.24, 0.43, 0.63, 0.82, 0.98]) {
      const at = cubic(points, t);
      const before = cubic(points, t - 0.015);
      const tangent = Math.atan2(at[1] - before[1], at[0] - before[0]);
      for (const side of [-1, 1]) {
        const turn = tangent + side * (0.85 + rng() * 0.5);
        const length = 72 + rng() * 65;
        const breadth = 20 + rng() * 14;
        b.save();
        b.translate(...at);
        b.rotate(turn);
        b.lineWidth = 2;
        b.beginPath();
        b.moveTo(0, 0);
        b.lineTo(18, 0);
        b.stroke();
        b.beginPath();
        b.moveTo(15, 0);
        b.bezierCurveTo(length * 0.36, -breadth, length * 0.81, -breadth, length, 0);
        b.bezierCurveTo(length * 0.77, breadth * 0.8, length * 0.38, breadth, 15, 0);
        b.fill();
        b.restore();
      }
    }
  }

  // A fixed plaster grain, sampled once. It has no photograph or external
  // texture dependency, and redrawing does not produce flickering noise.
  const grain = layer();
  const grainContext = grain.getContext('2d');
  const pixels = grainContext.createImageData(width, height);
  const grainRandom = random(1307);
  for (let i = 0; i < pixels.data.length; i += 4) {
    const value = grainRandom();
    pixels.data[i] = value > 0.5 ? 255 : 15;
    pixels.data[i + 1] = value > 0.5 ? 246 : 35;
    pixels.data[i + 2] = value > 0.5 ? 217 : 34;
    pixels.data[i + 3] = Math.round(Math.abs(value - 0.5) * 12);
  }
  grainContext.putImageData(pixels, 0, 0);

  const aperture = layer();
  const light = layer();
  const shadow = layer();
  const palette = {
    clear: ['#fff0bd', '#e5d89d'],
    green: ['#d4efd2', '#a6c6aa'],
    amber: ['#ffdb98', '#e6ad63']
  };

  function draw() {
    frame = 0;
    const angle = Number(angleInput.value);
    const softness = Number(softnessInput.value) / 100;
    const shift = angle / 45;
    const corners = [
      [420 + 125 * shift, 60],
      [1320 + 60 * shift, 230 + 65 * shift],
      [1110 - 95 * shift, 950],
      [150 - 60 * shift, 700 - 60 * shift]
    ];
    const point = (u, v) => [0, 1].map(axis =>
      (1 - v) * ((1 - u) * corners[0][axis] + u * corners[1][axis]) +
      v * ((1 - u) * corners[3][axis] + u * corners[2][axis]));

    const background = context.createLinearGradient(0, 0, width, height);
    background.addColorStop(0, '#7e9a8d');
    background.addColorStop(0.55, '#a7b19a');
    background.addColorStop(1, '#c1b395');
    context.fillStyle = background;
    context.fillRect(0, 0, width, height);

    const mask = aperture.getContext('2d');
    mask.clearRect(0, 0, width, height);
    mask.fillStyle = '#fff';
    for (const [u0, u1] of [[0, 0.484], [0.516, 1]]) {
      for (const [v0, v1] of [[0, 0.481], [0.519, 1]]) {
        polygon(mask, [point(u0, v0), point(u1, v0), point(u1, v1), point(u0, v1)]);
        mask.fill();
      }
    }

    const l = light.getContext('2d');
    l.clearRect(0, 0, width, height);
    l.save();
    l.filter = 'blur(' + (1 + softness * 15) + 'px)';
    l.drawImage(aperture, 0, 0);
    l.restore();
    l.globalCompositeOperation = 'source-in';
    const beam = l.createLinearGradient(200, 40, 1100, 960);
    beam.addColorStop(0, palette[tint][0]);
    beam.addColorStop(1, palette[tint][1]);
    l.fillStyle = beam;
    l.fillRect(0, 0, width, height);
    l.globalCompositeOperation = 'source-over';
    context.drawImage(light, 0, 0);

    const s = shadow.getContext('2d');
    s.clearRect(0, 0, width, height);
    s.save();
    s.filter = 'blur(' + (0.5 + softness * 27) + 'px)';
    s.translate(shift * 63, shift * 18);
    s.drawImage(branch, 0, 0);
    s.restore();
    s.globalCompositeOperation = 'destination-in';
    s.drawImage(light, 0, 0);
    s.globalCompositeOperation = 'source-over';
    context.save();
    context.globalAlpha = 0.78 - softness * 0.13;
    context.drawImage(shadow, 0, 0);
    context.restore();

    const vignette = context.createRadialGradient(780, 420, 130, 780, 420, 970);
    vignette.addColorStop(0, 'rgba(24, 48, 43, 0)');
    vignette.addColorStop(1, 'rgba(24, 48, 43, 0.22)');
    context.fillStyle = vignette;
    context.fillRect(0, 0, width, height);
    context.drawImage(grain, 0, 0);

    context.fillStyle = 'rgba(26, 58, 51, 0.7)';
    context.font = '14px Georgia, serif';
    context.fillText('Mica', 38, height - 34);
    context.font = '10px sans-serif';
    context.fillText('I', width - 45, height - 34);
    document.querySelector('#angle-value').textContent = (angle > 0 ? '+' : '') + angle + '°';
    document.querySelector('#softness-value').textContent = Math.round(softness * 100) + '%';
    canvas.setAttribute('aria-label', 'Leaf shadows across ' + tint + ' window light on plaster. Light angle ' +
      angle + ' degrees, edge softness ' + Math.round(softness * 100) + ' percent.');
  }

  function schedule() {
    if (!frame) frame = requestAnimationFrame(draw);
  }
  angleInput.addEventListener('input', schedule);
  softnessInput.addEventListener('input', schedule);
  for (const button of tintButtons) {
    button.addEventListener('click', () => {
      tint = button.dataset.tint;
      for (const other of tintButtons) other.setAttribute('aria-pressed', String(other === button));
      schedule();
    });
  }
  document.querySelector('#reset').addEventListener('click', () => {
    angleInput.value = '12';
    softnessInput.value = '32';
    tintButtons[0].click();
  });
  draw();
})();

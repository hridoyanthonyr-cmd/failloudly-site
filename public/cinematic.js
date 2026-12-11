(() => {
  const film = document.querySelector('.cinematic');
  const canvas = film.querySelector('canvas');
  const context = canvas.getContext('2d');
  if (!context) return;

  const frame = film.querySelector('.cinematic-frame');
  const captions = [...film.querySelectorAll('.cinematic-chapters li')];
  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  const stations = [
    { z: 0, label: 'WEBHOOK', task: '202 ACCEPTED', color: '#ff775b', symbol: 'route' },
    { z: 8, label: 'CRM API', task: '429 RATE LIMIT', color: '#fca68e', symbol: 'warning' },
    { z: 16, label: 'RETRY QUEUE', task: 'REPLAY DISPATCHED', color: '#c3d1d1', symbol: 'queue' },
    { z: 24, label: 'CRM SYNC', task: '200 OK', color: '#b0e1cf', symbol: 'check' }
  ];

  let width = 0;
  let height = 0;
  let scheduled = 0;
  let current = -1;
  let camera = -6;
  let angle = 0;
  const max = (value, limit = 1) => Math.min(limit, Math.max(0, value));

  function project(x, y, z) {
    const depth = z - camera;
    if (depth < .6) return null;
    const distance = Math.min(width * 1.04, height * 1.34);
    const scale = distance / depth;
    const compact = width <= 680;
    return {
      x: width * (compact ? .5 : .73) + (x + angle * depth) * scale,
      y: height * (compact ? .64 : .53) - (y - .64) * scale,
      scale
    };
  }

  function line(a, b, color, size = 1) {
    if (!a || !b) return;
    context.beginPath();
    context.moveTo(a.x, a.y);
    context.lineTo(b.x, b.y);
    context.strokeStyle = color;
    context.lineWidth = size;
    context.stroke();
  }

  function rounded(x, y, w, h, radius, fill, border) {
    context.beginPath();
    context.roundRect(x, y, w, h, radius);
    if (fill) {
      context.fillStyle = fill;
      context.fill();
    }
    if (border) {
      context.strokeStyle = border;
      context.lineWidth = 1;
      context.stroke();
    }
  }

  function drawSymbol(kind, x, y, size, color) {
    context.save();
    context.translate(x, y);
    context.scale(size, size);
    context.strokeStyle = color;
    context.fillStyle = color;
    context.lineWidth = .055;
    context.lineJoin = 'round';
    context.lineCap = 'round';
    context.beginPath();
    if (kind === 'warning') {
      context.moveTo(0,-.43); context.lineTo(.44,.34); context.lineTo(-.44,.34); context.closePath();
      context.moveTo(0,-.16); context.lineTo(0,.07);
      context.moveTo(0,.2); context.lineTo(0,.22);
    } else if (kind === 'route') {
      context.moveTo(-.37,-.2); context.lineTo(.04,-.2); context.lineTo(.04,.18); context.lineTo(.36,.18);
      context.moveTo(.19,.01); context.lineTo(.36,.18); context.lineTo(.19,.35);
      context.moveTo(-.37,-.3); context.lineTo(-.37,-.1);
    } else if (kind === 'queue') {
      for (const row of [-.26, 0, .26]) context.roundRect(-.38,row-.075,.76,.15,.035);
    } else {
      context.moveTo(-.37,.01); context.lineTo(-.1,.28); context.lineTo(.43,-.29);
    }
    context.stroke();
    context.restore();
  }

  function drawStation(station, index, active) {
    const p = project(0, .66, station.z);
    const rear = project(.35, .9, station.z + 1.25);
    if (!p || !rear) return;
    const size = p.scale;
    const w = size * 1.78;
    const h = size * 2.12;
    const x = p.x - w / 2;
    const y = p.y - h / 2;
    const tint = index === active ? station.color : '#65787c';
    const offsetX = rear.x - p.x + size * .29;
    const offsetY = rear.y - p.y - size * .08;
    context.save();
    context.globalAlpha = max((station.z - camera - 3.25) / 1.4);
    context.beginPath();
    context.moveTo(x, y);
    context.lineTo(x + offsetX, y + offsetY);
    context.lineTo(x + w + offsetX, y + offsetY);
    context.lineTo(x + w + offsetX, y + h + offsetY);
    context.lineTo(x + w, y + h);
    context.lineTo(x + w, y);
    context.closePath();
    context.fillStyle = '#4a493f';
    context.fill();
    context.strokeStyle = '#89999c';
    context.stroke();

    const fill = context.createLinearGradient(x, y, x + w, y + h);
    fill.addColorStop(0, '#516366');
    fill.addColorStop(1, '#253234');
    rounded(x, y, w, h, size * .075, fill, tint);
    rounded(x + size * .12, y + size * .12, w - size * .24, h * .53, size * .05, '#1f292b', '#64787b');
    drawSymbol(station.symbol, p.x, y + h * .31, size * .86, station.color);
    for (let rack = 0; rack < 2; rack++) {
      const row = y + h * .62 + rack * size * .18;
      rounded(x + size * .12, row, w - size * .24, size * .12, 2, '#1c1e19', '#687b7e');
      rounded(x + size * .2, row + size * .04, size * .17, size * .045, 2, station.color);
      for (let pin = 0; pin < 5; pin++) {
        const pinX = x + w - size * (.24 + pin * .13);
        rounded(pinX, row + size * .04, size * .045, size * .045, 1, '#a1acae');
      }
    }
    if (size >= 32) {
      context.textAlign = 'center';
      context.fillStyle = station.color;
      context.font = `700 ${Math.max(9, size * .115)}px monospace`;
      context.fillText(station.label, p.x, y + h * .858);
      context.fillStyle = '#f3f4ee';
      context.font = `${Math.max(8, size * .08)}px monospace`;
      context.fillText(station.task, p.x, y + h * .94);
    }
    context.restore();
  }

  function draw(progress) {
    const chapter = max(progress * 3.65 - .15, 3);
    const active = Math.min(3, Math.round(chapter));
    camera = -6.5 + chapter * 8;
    angle = Math.sin(chapter * Math.PI * .83) * .09;
    context.clearRect(0, 0, width, height);

    const close = Math.max(-12, camera + .62);
    for (let x = -12; x <= 12; x++) {
      line(project(x, -.75, close), project(x, -.75, 58), '#8c9fa180');
    }
    for (let z = Math.ceil(close); z <= 58; z++) {
      line(project(-12, -.75, z), project(12, -.75, z), '#78898a80');
    }
    function routeX(z) {
      return Math.sin(max((z - 6) / 15) * Math.PI) * 1.55;
    }

    for (let z = close; z < 40; z += .35) {
      const next = z + .35;
      const color = z >= 8 && z < 18 ? '#c3d1d1c0' : '#ff775bc0';
      line(project(routeX(z), -.46, z), project(routeX(next), -.46, next), color, 3);
    }

    for (let index = stations.length - 1; index >= 0; index--) {
      if (stations[index].z - camera >= 3.25) drawStation(stations[index], index, active);
    }

    const packetZ = chapter * 8 - 1.5;
    const packet = project(routeX(packetZ), -.46, packetZ);
    if (packet) {
      const tone = stations[active].color;
      const glow = context.createRadialGradient(packet.x, packet.y, 0, packet.x, packet.y, packet.scale * .52);
      glow.addColorStop(0, tone + 'bb');
      glow.addColorStop(1, tone + '00');
      context.fillStyle = glow;
      context.fillRect(packet.x - packet.scale, packet.y - packet.scale, 2 * packet.scale, 2 * packet.scale);
      rounded(packet.x - 11, packet.y - 7, 22, 14, 4, tone, '#eefbff');
      rounded(packet.x - 4, packet.y - 2, 8, 4, 1, '#29383a');
    }

    const veil = width <= 680 ? context.createLinearGradient(0, 0, 0, height) :
      context.createLinearGradient(0, 0, width, 0);
    veil.addColorStop(0, '#182022f0');
    veil.addColorStop(.34, '#182022aa');
    veil.addColorStop(.61, '#18202200');
    context.fillStyle = veil;
    context.fillRect(0, 0, width, height);
    if (active !== current) {
      captions.forEach((caption, index) => { caption.hidden = index !== active; });
      current = active;
    }
  }

  function render() {
    scheduled = 0;
    if (film.hidden) return;
    const bounds = film.getBoundingClientRect();
    const length = bounds.height - frame.clientHeight;
    const progress = length > 0 ? max(-bounds.top / length) : 0;
    film.style.setProperty('--cinematic-progress', progress);
    draw(progress);
  }

  function schedule() {
    if (!scheduled && !film.hidden) scheduled = requestAnimationFrame(render);
  }

  function resize() {
    if (film.hidden) return;
    width = frame.clientWidth;
    height = frame.clientHeight;
    const density = Math.min(2, devicePixelRatio || 1);
    canvas.width = Math.round(width * density);
    canvas.height = Math.round(height * density);
    context.setTransform(density, 0, 0, density, 0, 0);
    schedule();
  }

  function setMotion() {
    film.hidden = preference.matches;
    resize();
  }

  addEventListener('scroll', schedule, { passive: true });
  addEventListener('resize', resize);
  addEventListener('pageshow', schedule);
  preference.addEventListener('change', setMotion);
  setMotion();
})();

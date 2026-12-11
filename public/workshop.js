(() => {
  const film = document.querySelector('.workshop');
  const canvas = film.querySelector('canvas');
  const context = canvas.getContext('2d');
  if (!context) return;

  const media = matchMedia('(prefers-reduced-motion: reduce)');
  const header = document.querySelector('.site-header');
  const screen = film.querySelector('.workshop-screen');
  const beats = [...film.querySelectorAll('[data-beat]')];
  const framesPerSheet = 6;
  const sheets = new Map();
  let activeBeat = 0;
  let wantedFrame = 0;
  let drawnFrame = -1;
  let queued = false;
  let failed = false;

  function setBeat(index) {
    if (activeBeat === index) return;
    beats[activeBeat].hidden = true;
    beats[index].hidden = false;
    activeBeat = index;
    film.toggleAttribute('data-ending', index === 4);
  }

  function draw() {
    const index = Math.floor(wantedFrame / framesPerSheet);
    const image = sheets.get(index);
    if (!image?.naturalWidth || !image.complete || wantedFrame === drawnFrame) return;
    const cell = wantedFrame % framesPerSheet;
    const { width, height } = canvas;
    context.drawImage(image, (cell % 3) * width, Math.floor(cell / 3) * height,
      width, height, 0, 0, width, height);
    drawnFrame = wantedFrame;
    film.setAttribute('data-drawn', '');
    setBeat(wantedFrame < 16 ? 0 : wantedFrame < 31 ? 1 : wantedFrame < 53 ? 2 : wantedFrame < 78 ? 3 : 4);
  }

  function loadSheet(index) {
    if (index < 0 || index >= 14 || sheets.has(index)) return;
    const image = new Image();
    sheets.set(index, image);
    image.decoding = 'async';
    image.onload = () => { if (!media.matches && !failed) draw(); };
    image.onerror = () => {
      failed = true;
      configure();
    };
    image.src = '/workflow/sequence-' + String(index).padStart(2, '0') + '.webp';
  }

  function update() {
    queued = false;
    if (!film.hasAttribute('data-active')) return;
    const rect = film.getBoundingClientRect();
    const travel = rect.height - screen.offsetHeight;
    const progress = Math.max(0, Math.min(1, (header.offsetHeight - rect.top) / travel));
    const previous = wantedFrame;
    wantedFrame = Math.round(progress * 76) + 7;
    const current = Math.floor(wantedFrame / framesPerSheet);
    film.style.setProperty('--progress', progress.toFixed(5));
    loadSheet(current);
    loadSheet(current + (previous > wantedFrame ? -1 : 1));
    for (const index of sheets.keys()) {
      if (Math.abs(index - current) > 2) sheets.delete(index);
    }
    draw();
  }

  function schedule() {
    if (queued) return;
    queued = true;
    requestAnimationFrame(update);
  }

  function configure() {
    film.style.setProperty('--header-height', header.offsetHeight + 'px');
    if (media.matches || failed || innerHeight - header.offsetHeight < 350) {
      film.removeAttribute('data-active');
      film.removeAttribute('data-drawn');
      setBeat(0);
      drawnFrame = -1;
      sheets.clear();
      return;
    }
    film.setAttribute('data-active', '');
    update();
  }

  addEventListener('scroll', schedule, { passive: true });
  addEventListener('resize', configure);
  media.addEventListener('change', configure);
  if ('ResizeObserver' in window) new ResizeObserver(configure).observe(header);
  configure();
})();

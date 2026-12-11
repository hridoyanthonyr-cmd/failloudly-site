(() => {
  const film = document.querySelector('.workshop');
  const canvas = film.querySelector('canvas');
  const renderFrame = createStudioFrameRenderer(canvas, 1280, 800, '#20282a');
  if (!renderFrame) return;

  const media = matchMedia('(prefers-reduced-motion: reduce)');
  const header = document.querySelector('.site-header');
  const screen = film.querySelector('.workshop-screen');
  const beats = [...film.querySelectorAll('[data-beat]')];
  const label = film.querySelector('.scene-label');
  const sceneLabels = [
    'Studio workflow · Client intake to billing', 'Google Drive · Project folder',
    'Google Docs · Prepared contract', 'Client action · Signed contract',
    'QuickBooks · Draft invoice', 'QuickBooks · Draft invoice'
  ];
  const steps = film.querySelector('.chapter-steps');
  const buttons = [...steps.querySelectorAll('button')];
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
    label.textContent = sceneLabels[index];
    film.toggleAttribute('data-ending', index === 5);
  }

  function draw() {
    const index = Math.floor(wantedFrame / framesPerSheet);
    const image = sheets.get(index);
    if (!image?.naturalWidth || !image.complete || wantedFrame === drawnFrame) return;
    const cell = wantedFrame % framesPerSheet;
    renderFrame(image, cell % 3, Math.floor(cell / 3));
    drawnFrame = wantedFrame;
    film.setAttribute('data-drawn', '');
    const beat = wantedFrame < 16 ? 0 : wantedFrame < 30 ? 1 :
      wantedFrame < 47 ? 2 : wantedFrame < 58 ? 3 : wantedFrame < 78 ? 4 : 5;
    setBeat(beat);
    const currentStep = Math.min(3, Math.max(0, beat - 1));
    buttons.forEach((button, index) => {
      if (index === currentStep) button.setAttribute('aria-current', 'step');
      else button.removeAttribute('aria-current');
    });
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
    drawnFrame = -1;
    if (media.matches || failed || innerHeight - header.offsetHeight < 350) {
      steps.hidden = true;
      film.removeAttribute('data-active');
      film.removeAttribute('data-drawn');
      setBeat(0);
      drawnFrame = -1;
      sheets.clear();
      return;
    }
    steps.hidden = false;
    film.setAttribute('data-active', '');
    update();
  }

  for (const button of buttons) {
    button.addEventListener('click', () => {
      const travel = film.offsetHeight - screen.offsetHeight;
      const start = scrollY + film.getBoundingClientRect().top - header.offsetHeight;
      const progress = (Number(button.dataset.frame) - 7) / 76;
      scrollTo({ top: start + progress * travel, behavior: 'instant' });
    });
  }
  addEventListener('scroll', schedule, { passive: true });
  addEventListener('resize', configure);
  media.addEventListener('change', configure);
  if ('ResizeObserver' in window) new ResizeObserver(configure).observe(header);
  configure();
})();

(() => {
  const panel = document.querySelector('.studio-object');
  if (!panel) return;
  const canvas = panel.querySelector('canvas');
  const renderFrame = createStudioFrameRenderer(canvas, 720, 480, '#b5baba');
  if (!renderFrame) return;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const hero = panel.closest('.page-intro');
  let sheet;
  let previous = -1;
  let scheduled = false;

  function draw() {
    scheduled = false;
    if (reduced.matches || !sheet?.complete || !sheet.naturalWidth) return;
    const rect = hero.getBoundingClientRect();
    const header = document.querySelector('.site-header').offsetHeight;
    const progress = Math.max(0, Math.min(1, (header - rect.top) / (rect.height * .70)));
    const frame = Math.round(progress * 11);
    if (frame === previous) return;
    renderFrame(sheet, frame % 4, Math.floor(frame / 4));
    previous = frame;
    panel.setAttribute('data-drawn', '');
  }

  function schedule() {
    if (!scheduled && !reduced.matches) {
      scheduled = true;
      requestAnimationFrame(draw);
    }
  }

  function configure() {
    if (reduced.matches) {
      panel.removeAttribute('data-drawn');
      previous = -1;
    } else if (!sheet) {
      sheet = new Image();
      sheet.decoding = 'async';
      sheet.onload = schedule;
      sheet.src = '/studio/' + panel.dataset.instrument + '-motion.webp';
    } else schedule();
  }
  reduced.addEventListener('change', configure);
  addEventListener('scroll', schedule, { passive: true });
  addEventListener('resize', () => { previous = -1; schedule(); });
  configure();
})();

const motionPreference = matchMedia('(prefers-reduced-motion: reduce)');

if (!motionPreference.matches && 'IntersectionObserver' in window) {
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      entry.target.classList.add('motion-enter');
      observer.unobserve(entry.target);
    }
  }, { threshold: 0.05 });

  document.querySelectorAll('h1, .hero .lede, main .lede, main section, main .service-list li, body > .wrap > section')
    .forEach(element => observer.observe(element));
}

const filter = document.querySelector('.service-filter');
if (filter) {
  const input = filter.querySelector('input');
  const status = filter.querySelector('[role="status"]');
  const cards = [...document.querySelectorAll('.service-list > li')];
  const searchText = cards.map(card => card.textContent.toLowerCase());

  function updateServices() {
    const terms = input.value.toLowerCase().trim().split(/\s+/);
    let count = 0;
    cards.forEach((card, index) => {
      const match = terms.every(term => searchText[index].includes(term));
      card.hidden = !match;
      if (match) count++;
    });
    status.textContent = count === 0 ? 'No matching services. Try a tool name or a shorter search.' :
      count + (count === 1 ? ' service' : ' services');
  }

  input.addEventListener('input', updateServices);
  window.addEventListener('pageshow', updateServices);
  updateServices();
  filter.hidden = false;
}

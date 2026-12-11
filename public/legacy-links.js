const previousSections = {
  tracks: '/services/',
  maintenance: '/services/automation-maintenance/',
  pricing: '/pricing/',
  process: '/contact/',
  log: '/work/#log',
  book: '/contact/#book',
  contact: '/contact/'
};

function followSection() {
  const section = location.hash.slice(1);
  if (location.pathname === '/') {
    const path = Object.hasOwn(previousSections, section) ? previousSections[section] : null;
    if (path) location.replace(path);
    else if (/^work-\d+$/.test(section)) location.replace('/work/' + location.hash);
  } else {
    const entry = document.getElementById(section);
    if (entry instanceof HTMLDetailsElement) entry.open = true;
  }
}

addEventListener('hashchange', followSection);
followSection();

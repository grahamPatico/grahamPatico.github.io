/* Rebind after navigation in the portable review. Hosted pages initialize once. */
let pageController;
function activatePage() {
  pageController?.abort();
  pageController = new AbortController();
  const { signal } = pageController;
  const menu = document.querySelector('.menu-button');
  const nav = document.querySelector('.main-nav');
  const narrow = window.matchMedia('(max-width: 860px)');

  function updateMenu(open) {
    menu.setAttribute('aria-expanded', String(open));
    nav.classList.toggle('open', open);
  }

  function syncNavigation() {
    menu.hidden = !narrow.matches;
    nav.classList.toggle('collapsible', narrow.matches);
    updateMenu(false);
  }

  syncNavigation();
  narrow.addEventListener('change', syncNavigation, {signal});
  menu.addEventListener('click', () => updateMenu(menu.getAttribute('aria-expanded') !== 'true'), {signal});
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
      updateMenu(false);
      menu.focus();
    }
  }, {signal});

  const search = document.querySelector('[data-search]');
  if (search) {
    const items = Array.from(document.querySelectorAll('[data-entry]'));
    const filter = document.querySelector('[data-filter]');
    const count = document.querySelector('[data-count]');
    const empty = document.querySelector('[data-empty]');
    function updateEntries() {
      const query = search.value.trim().toLocaleLowerCase();
      let visible = 0;
      for (const item of items) {
        const categoryMatch = !filter || !filter.value || item.dataset.category === filter.value;
        const searchable = item.textContent + ' ' + (item.dataset.keywords || '');
        item.hidden = !(categoryMatch && searchable.toLocaleLowerCase().includes(query));
        if (!item.hidden) visible += 1;
      }
      count.textContent = visible + (visible === 1 ? ' entry' : ' entries');
      empty.hidden = visible !== 0;
    }
    document.querySelector('[data-controls]').hidden = false;
    search.addEventListener('input', updateEntries);
    filter?.addEventListener('change', updateEntries);
    updateEntries();
  }
}
activatePage();

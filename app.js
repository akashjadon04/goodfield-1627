(() => {
  const cards = [...document.querySelectorAll('.card')];
  const buttons = [...document.querySelectorAll('[data-filter]')];
  const search = document.querySelector('#search');
  const count = document.querySelector('#count');
  let active = 'All', saved = new Set();
  try { saved = new Set(JSON.parse(localStorage.getItem('goodfield-saved') || '[]')); } catch {}
  function update() {
    const term = search.value.trim().toLocaleLowerCase();
    let n = 0;
    for (const card of cards) {
      const isSaved = saved.has(card.dataset.id);
      const save = card.querySelector('.save');
      save.textContent = isSaved ? '✓ Saved' : 'Save story';
      save.setAttribute('aria-pressed', String(isSaved));
      const match = (active === 'All' || (active === 'Saved' ? isSaved : card.dataset.lens === active)) &&
        card.dataset.search.toLocaleLowerCase().includes(term);
      card.hidden = !match;
      if (match) n++;
    }
    count.textContent = n ? `${n} ${n === 1 ? 'story' : 'stories'} shown` : 'No stories found. Try another filter or search.';
    for (const button of buttons) button.setAttribute('aria-pressed', String(button.dataset.filter === active));
  }
  cards.forEach(card => card.querySelector('.save').addEventListener('click', () => {
    const id = card.dataset.id;
    if (saved.has(id)) saved.delete(id); else saved.add(id);
    try { localStorage.setItem('goodfield-saved', JSON.stringify([...saved])); } catch {}
    update();
  }));
  buttons.forEach(button => button.addEventListener('click', () => {active = button.dataset.filter; update();}));
  search.addEventListener('input', update);
  update();
})();

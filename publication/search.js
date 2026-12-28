(() => {
  const input = document.getElementById('standard-search');
  const status = document.getElementById('search-status');
  const results = document.getElementById('search-results');
  const retry = document.getElementById('retry-search');
  const panel = document.getElementById('search-panel');
  const action = document.querySelector('.hero-actions a[href="#standards"]');
  if (!input || !status || !results || !retry || !panel || !action) return;

  // The rendered catalog is the source of valid destinations for this edition.
  const catalog = document.querySelectorAll('#standards .std-catalog a');
  function validateIndex(entries) {
    const expected = new Set(Array.from(catalog, link => link.getAttribute('href')));
    if (!Array.isArray(entries) || !entries.length || entries.length !== expected.size) {
      throw new Error('Incomplete search index');
    }
    for (const entry of entries) {
      if (!entry || typeof entry.title !== 'string' || !entry.title.trim() ||
          typeof entry.text !== 'string' || !entry.text.trim() || !expected.delete(entry.url)) {
        throw new Error('Invalid search entry');
      }
    }
    return entries;
  }

  let entriesPromise;
  let sequence = 0;
  async function search() {
    const request = ++sequence;
    const query = input.value.trim().toLowerCase();
    retry.hidden = true;
    results.replaceChildren();
    if (!query) {
      status.textContent = 'Enter a word or phrase to search';
      return;
    }
    status.textContent = 'Searching…';
    try {
      if (!entriesPromise) {
        entriesPromise = fetch(input.dataset.searchIndex)
          .then(response => {
            if (!response.ok) throw new Error('Search index unavailable');
            return response.json();
          })
          .then(validateIndex)
          .catch(error => {
            entriesPromise = undefined;
            throw error;
          });
      }
      const entries = await entriesPromise;
      if (request !== sequence) return;
      const matches = entries.filter(entry => `${entry.title}\n${entry.text}`.toLowerCase().includes(query));
      for (const match of matches) {
        const li = document.createElement('li');
        const a = document.createElement('a');
        a.href = match.url;
        a.textContent = match.title;
        li.append(a);
        results.append(li);
      }
      status.textContent = matches.length === 1 ? '1 standard found' : `${matches.length} standards found`;
    } catch {
      if (request !== sequence) return;
      status.textContent = 'Search is unavailable. Try again or browse the standards below.';
      retry.hidden = false;
    }
  }
  input.addEventListener('input', search);
  retry.addEventListener('click', () => {
    input.focus();
    search();
  });
  panel.hidden = false;
  action.href = '#standard-search';
  action.textContent = 'Search Standards';
})();

(() => {
  const input = document.getElementById('standard-search');
  const status = document.getElementById('search-status');
  const results = document.getElementById('search-results');
  if (!input || !status || !results) return;

  let entriesPromise;
  let sequence = 0;
  async function search() {
    const request = ++sequence;
    const query = input.value.trim().toLocaleLowerCase();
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
          .catch(error => {
            entriesPromise = undefined;
            throw error;
          });
      }
      const entries = await entriesPromise;
      if (request !== sequence) return;
      const matches = entries.filter(entry => `${entry.title}\n${entry.text}`.toLocaleLowerCase().includes(query));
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
      if (request === sequence) status.textContent = 'Search is unavailable. Use the standards list below';
    }
  }
  input.addEventListener('input', search);
})();

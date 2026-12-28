const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync(`${__dirname}/search.js`, 'utf8');

function harness(index = '/search-index.json') {
  const input = { dataset: { searchIndex: index }, value: '', addEventListener(_type, callback) { this.callback = callback; } };
  const makeUrl = index.replace('search-index.json', 'make/');
  const valid = { title: 'Make', text: 'required check', url: makeUrl };
  const panel = { hidden: true };
  const action = {};
  const retry = { hidden: true, addEventListener(_type, callback) { this.click = callback; } };
  input.focus = () => { input.focused = true; };
  const status = { textContent: '' };
  const results = {
    children: [],
    replaceChildren() { this.children = []; },
    append(element) { this.children.push(element); },
  };
  const document = {
    querySelector() { return action; },
    querySelectorAll() { return [{ getAttribute() { return makeUrl; } }]; },
    getElementById(id) { return { 'search-panel': panel, 'retry-search': retry, 'standard-search': input, 'search-status': status, 'search-results': results }[id]; },
    createElement() { return { append(element) { this.child = element; } }; },
  };
  let resolve;
  let reject;
  let requests = 0;
  let requestedIndex;
  const response = new Promise((accept, fail) => { resolve = accept; reject = fail; });
  const fetch = url => {
    requests += 1;
    requestedIndex = url;
    if (requests === 1) return response;
    return Promise.resolve({ ok: true, json: async () => [valid] });
  };
  vm.runInNewContext(source, { document, fetch });
  function type(value) { input.value = value; input.callback(); }
  return { type, resolve, reject, status, results, retry, input, panel, action, requestCount: () => requests, requestedIndex: () => requestedIndex };
}

(async () => {
  const h = harness();
  assert.equal(h.panel.hidden, false);
  assert.equal(h.action.href, '#standard-search');
  h.type('required');
  h.type('required check');
  h.type('required');
  assert.equal(h.requestCount(), 1, 'overlapping searches share a single fetch');
  h.resolve({ ok: true, json: async () => [{ title: 'Make', text: 'required check', url: '/make/' }] });
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(h.results.children.length, 1, 'stale results must not append duplicates');
  assert.equal(h.status.textContent, '1 standard found');

  const archived = harness('/v0.9.0/search-index.json');
  archived.type('make');
  assert.equal(archived.requestedIndex(), '/v0.9.0/search-index.json', 'archived search loads its own index');

  archived.resolve({ ok: true, json: async () => [{ title: 'Make', text: 'older', url: '/make/' }] });
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(archived.retry.hidden, false, 'the current index cannot replace an archived edition');
  archived.retry.click();
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(archived.results.children[0].child.href, '/v0.9.0/make/');

  const failure = harness();
  failure.type('required');
  failure.type('');
  failure.reject(new Error('offline'));
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(failure.status.textContent, 'Enter a word or phrase to search', 'stale errors cannot replace current status');
  assert.equal(failure.results.children.length, 0);
  assert.equal(failure.retry.hidden, true);
  const offline = harness();
  offline.type('make');
  offline.reject(new Error('offline'));
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(offline.retry.hidden, false);
  offline.retry.click();
  assert.equal(offline.input.focused, true);
  assert.equal(offline.retry.hidden, true);
  assert.equal(offline.requestCount(), 2);
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(offline.status.textContent, '1 standard found');
  for (const invalid of [{ error: 'unavailable' }, [], [{ title: 'Make', text: 'make' }]]) {
    const malformed = harness();
    malformed.type('make');
    malformed.resolve({ ok: true, json: async () => invalid });
    await new Promise(resolve => setImmediate(resolve));
    assert.equal(malformed.retry.hidden, false);
    assert.equal(malformed.results.children.length, 0);
    malformed.retry.click();
    await new Promise(resolve => setImmediate(resolve));
    assert.equal(malformed.requestCount(), 2);
    assert.equal(malformed.results.children[0].child.href, '/make/');
  }
  console.log('Search concurrency and recovery checks passed.');
})().catch(error => { console.error(error); process.exitCode = 1; });

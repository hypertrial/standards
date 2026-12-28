const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync(`${__dirname}/search.js`, 'utf8');

function harness(index = '/search-index.json') {
  const input = { dataset: { searchIndex: index }, value: '', addEventListener(_type, callback) { this.callback = callback; } };
  const status = { textContent: '' };
  const results = {
    children: [],
    replaceChildren() { this.children = []; },
    append(element) { this.children.push(element); },
  };
  const document = {
    getElementById(id) { return { 'standard-search': input, 'search-status': status, 'search-results': results }[id]; },
    createElement() { return { append(element) { this.child = element; } }; },
  };
  let resolve;
  let reject;
  let requests = 0;
  let requestedIndex;
  const response = new Promise((accept, fail) => { resolve = accept; reject = fail; });
  const fetch = url => { requests += 1; requestedIndex = url; return response; };
  vm.runInNewContext(source, { document, fetch });
  function type(value) { input.value = value; input.callback(); }
  return { type, resolve, reject, status, results, requestCount: () => requests, requestedIndex: () => requestedIndex };
}

(async () => {
  const h = harness();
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

  const failure = harness();
  failure.type('required');
  failure.type('');
  failure.reject(new Error('offline'));
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(failure.status.textContent, 'Enter a word or phrase to search', 'stale errors cannot replace current status');
  assert.equal(failure.results.children.length, 0);
  console.log('Search concurrency checks passed.');
})().catch(error => { console.error(error); process.exitCode = 1; });

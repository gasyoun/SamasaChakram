#!/usr/bin/env node
/**
 * Security & payload-bloat regression test for Drumam (PR 2, 23-12-2026).
 *
 * Verifies:
 *   1. Content-Security-Policy meta present in docs/drumam/index.html.
 *   2. Zero inline onclick="...loadExample(" string concatenation.
 *   3. Zero unreachable space/" VERB" entries inside FIRST_MEMBERS_LIST.
 *   4. Actual UTF-8 byte size of docs/drumam/index.html stays under 500_000 bytes.
 *   5. escHtml() neutralizes HTML/attribute XSS payloads inside renderWordInput,
 *      renderAdmin, renderWordLog, reviewWord, drawResult, and renderLB.
 */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const srcPath = path.join(root, 'drumam/src/drumam.js');
const htmlPath = path.join(root, 'docs/drumam/index.html');
const src = fs.readFileSync(srcPath, 'utf8');
const html = fs.readFileSync(htmlPath, 'utf8');

// 1. CSP + no inline loadExample JS concatenation
assert.match(html, /http-equiv="Content-Security-Policy"/, 'missing CSP meta in docs/drumam/index.html');
assert.doesNotMatch(src, /onclick="[^"]*loadExample\(/, 'inline onclick loadExample concatenation forbidden');
assert.doesNotMatch(html, /onclick="[^"]*loadExample\(/, 'built page still contains inline loadExample concatenation');

// 2. Dead " VERB" entries removed from FIRST_MEMBERS_LIST
const fmMatch = src.match(/var FIRST_MEMBERS_LIST\s*=\s*(\[[^\n]+\]);/);
assert.ok(fmMatch, 'could not locate FIRST_MEMBERS_LIST');
const fmList = JSON.parse(fmMatch[1]);
const badEntries = fmList.filter((x) => x.includes(' '));
assert.equal(badEntries.length, 0, `unreachable space/VERB entries in FIRST_MEMBERS_LIST: ${badEntries.slice(0, 5).join(', ')}`);

// 3. UTF-8 byte budget (not UTF-16 code units!)
const utf8Bytes = Buffer.byteLength(html, 'utf8');
assert.ok(utf8Bytes < 500_000, `docs/drumam/index.html exceeds 500_000 UTF-8 bytes (${utf8Bytes})`);

// 4. Execute escHtml + DOM renderers with XSS payloads
const els = {};
const makeEl = (id) => ({
  id,
  innerHTML: '',
  textContent: '',
  value: '',
  style: {},
  classList: { add() {}, remove() {}, toggle() {} },
  addEventListener() {},
  focus() {},
  setAttribute() {},
  getAttribute() { return null; },
});
const getEl = (id) => (els[id] ||= makeEl(id));
const storage = {};
const doc = {
  getElementById: getEl,
  querySelector: () => makeEl('qs'),
  querySelectorAll: () => [],
  createElement: () => makeEl('ce'),
  addEventListener() {},
  activeElement: null,
};
const ctx = {
  window: {},
  document: doc,
  localStorage: {
    getItem: (k) => (k in storage ? storage[k] : null),
    setItem: (k, v) => { storage[k] = String(v); },
  },
  location: { href: 'https://example.test/', search: '' },
  history: { replaceState() {} },
  navigator: { language: 'ru' },
  URL,
  URLSearchParams,
  Date,
  Math,
  JSON,
  Set,
  Object,
  Array,
  String,
  Number,
  Boolean,
  RegExp,
  console,
  setTimeout,
  clearTimeout,
};

const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/gi)].map((m) => m[1]).join('\n');
vm.runInNewContext(scripts, ctx);

const payload = `"><img src=x onerror="alert(1)">'`;
const escaped = ctx.escHtml(payload);
assert.equal(escaped, '&quot;&gt;&lt;img src=x onerror=&quot;alert(1)&quot;&gt;&#39;');

// Seed poisoned state & leaderboard entry
storage['samasa_lb_nick'] = payload;
storage['samasa_lb_entries'] = JSON.stringify([
  { nick: payload, word: payload, result: payload, correct: false, wrongStep: payload, ts: Date.now(), elapsed: 1, usedHint: false },
]);
vm.runInNewContext(
  `var _rk = Object.keys(RESULTS)[0];
   currentWord = ${JSON.stringify(payload)};
   adminRefWord = ${JSON.stringify(payload)};
   wordLog = [{
     id: 'id<script>1',
     word: ${JSON.stringify(payload)},
     result: ${JSON.stringify(payload)},
     resultKey: _rk,
     refKey: _rk,
     refResult: ${JSON.stringify(payload)},
     steps: [{ qShort: ${JSON.stringify(payload)}, label: ${JSON.stringify(payload)}, yes: true, jump: false }],
     answers: 1,
     verdict: 'wrong',
     timestamp: Date.now(),
     elapsed: 2,
     teacherRef: true,
   }];
   stepHistory = [{ qShort: ${JSON.stringify(payload)}, label: ${JSON.stringify(payload)}, yes: true }];
   renderWordInput();
   renderAdmin();
   renderWordLog();
   renderStepHistory();
   reviewWord(0);
   drawResult(wordLog[0]);
   drawResult(Object.assign({}, wordLog[0], { teacherRef: false, canonNotFound: true, matchedWord: null }));
   renderLB();`,
  ctx,
);

for (const id of ['word-input-area', 'admin-area', 'word-log', 'step-history', 'main-area', 'lb-list', 'lb-err-words', 'lb-hard-types']) {
  const out = getEl(id).innerHTML;
  assert.ok(!out.includes('<img src=x'), `unescaped <img> XSS in #${id}`);
  assert.ok(!out.includes('<script>'), `unescaped <script> XSS in #${id}`);
}
assert.ok(getEl('word-input-area').innerHTML.includes('&lt;img'), 'expected escaped payload in #word-input-area');
assert.ok(getEl('lb-err-words').innerHTML.includes('data-load-word="'), 'expected delegated data-load-word in #lb-err-words');
assert.ok(!ctx.mwLink(payload).includes('<img src=x'), 'unescaped <img> XSS in mwLink()');
assert.ok(!ctx.dcsLink(payload).includes('<img src=x'), 'unescaped <img> XSS in dcsLink()');
assert.ok(!ctx.inriaLink(payload).includes('<img src=x'), 'unescaped <img> XSS in inriaLink()');

// Regression: stripHtmlTags eliminates nested tag reconstruction (CodeQL js/incomplete-multi-character-sanitization)
assert.equal(ctx.stripHtmlTags('<b>hi</b> <em>world</em>'), 'hi world');
assert.ok(!ctx.stripHtmlTags('<scr<script>ipt>alert(1)</scr</script>ipt>').includes('<script'));
assert.ok(!ctx.stripHtmlTags('<scr<script>ipt>alert(1)</scr</script>ipt>').includes('<'));

// Regression: getAutoSuggestion escapes DOM-sourced word text (CodeQL js/xss-through-dom)
for (const nid of ['start', 'ask_tp_prefix', 'ask_tp_aluk']) {
  const sug = ctx.getAutoSuggestion(nid, payload);
  if (sug && sug.msg) {
    assert.ok(!sug.msg.includes('<img src=x'), `unescaped <img> XSS in getAutoSuggestion(${nid})`);
  }
}

// Regression: ask_dvandva treats plural -āḥ as ambiguous (fixes 2 OOD harms) while preserving ask_samahara 'no'
for (const w of ['huta-bhāgāḥ', 'anyonya-prayojakāḥ', 'devāsurāḥ']) {
  assert.equal(ctx.compoundNumberEnding(w), 'pl', `expected 'pl' for ${w}`);
  assert.equal(ctx.getAutoSuggestion('ask_dvandva', w).suggest, 'ambiguous', `expected ambiguous ask_dvandva for ${w}`);
  assert.equal(ctx.getAutoSuggestion('ask_samahara', w).suggest, 'no', `expected 'no' ask_samahara for ${w}`);
}
assert.equal(ctx.compoundNumberEnding('mātāpitarau'), 'du');
assert.equal(ctx.getAutoSuggestion('ask_dvandva', 'mātāpitarau').suggest, 'yes');

console.log(`OK: Drumam security & bloat checks green (0 VERB entries, ${utf8Bytes} UTF-8 bytes, 8/8 sinks escaped, CSP present)`);

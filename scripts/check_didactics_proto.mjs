#!/usr/bin/env node
/**
 * Regression test for docs/didactics-proto/index.html (PR 1, 23-12-2026).
 *
 * Verifies:
 *   1. Offline-clean HTML (zero external URLs) + strict Content-Security-Policy meta.
 *   2. Zero innerHTML usage (safe DOM construction only).
 *   3. Executes the inline script across all 8 Core 8 items x steps 0..3 x
 *      revealed {false, true} x script {IAST, Devanagari}:
 *        - Pre-reveal pills, meta badges, Step 1 bracket badge, and Step 2
 *          SVG text leak zero class marks, leaf IDs, share tags, or head boxes.
 *        - Post-reveal pradhana modes obey Sanskrit grammar:
 *            tp -> right-member box + uttarapada caption
 *            av -> left-member box + purvapada caption
 *            bv -> external dashed badge (#pradhana-external), NO internal head box
 *            dv -> NO head box at all (headIdx === null)
 *        - panipadamukham (canonical flat 3-member samahara) is not flagged ambig.
 *        - yathasakti and pratigramam display explicit vigraha order-inversion notes.
 */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const htmlPath = path.join(root, 'docs/didactics-proto/index.html');
const html = fs.readFileSync(htmlPath, 'utf8');

// 1. Offline + CSP + safe DOM checks
assert.match(html, /http-equiv="Content-Security-Policy"/, 'missing CSP meta tag');
const htmlNoSvgNs = html.replaceAll('http://www.w3.org/2000/svg', '');
assert.doesNotMatch(htmlNoSvgNs, /https?:\/\//i, 'unexpected external URL in offline prototype');
assert.doesNotMatch(html, /\.innerHTML\b/, 'innerHTML must not be used in didactics prototype');

// 2. Minimal DOM stub to execute the prototype script across all states
class FakeNode {
  constructor(tag, ns = '') {
    this.tagName = tag.toUpperCase();
    this.ns = ns;
    this.attrs = {};
    this.dataset = {};
    this.style = { setProperty: (k, v) => { this.style[k] = v; } };
    this.children = [];
    this.listeners = {};
    this._text = '';
    this.className = '';
    this.hidden = false;
    this.value = '';
    this.title = '';
  }
  get textContent() {
    if (this.children.length === 0) return this._text;
    return this._text + this.children.map((c) => c.textContent).join('');
  }
  set textContent(v) {
    this._text = String(v);
    this.children = [];
  }
  setAttribute(k, v) {
    this.attrs[k] = String(v);
    if (k.startsWith('data-')) this.dataset[k.slice(5)] = String(v);
    if (k === 'id') this.id = String(v);
  }
  getAttribute(k) { return this.attrs[k] ?? null; }
  appendChild(c) { this.children.push(c); return c; }
  removeChild(c) {
    const idx = this.children.indexOf(c);
    if (idx >= 0) this.children.splice(idx, 1);
  }
  replaceChildren(...nodes) { this._text = ''; this.children = nodes; }
  addEventListener(ev, fn) {
    (this.listeners[ev] ||= []).push(fn);
  }
  click() {
    for (const fn of this.listeners.click || []) fn({});
  }
  get lastChild() { return this.children[this.children.length - 1]; }
}

function findAll(node, pred, out = []) {
  if (pred(node)) out.push(node);
  for (const ch of node.children || []) findAll(ch, pred, out);
  return out;
}

const byId = {};
for (const id of [
  'pillNav', 'kd', 'mainCard', 'wordTitle', 'altScript', 'metaBadges',
  'socraticList', 'btnReveal', 'solutionBox', 'atlasStatus', 'contrastGate',
  'contrastBox', 'sourceLine', 'btnScript', 'btnTheme', 'btnPrint',
]) {
  byId[id] = new FakeNode(id === 'kd' ? 'svg' : 'div');
}
byId.kd.appendChild(new FakeNode('title'));
byId.kd.appendChild(new FakeNode('desc'));

const stepBtns = [0, 1, 2, 3].map((s) => {
  const b = new FakeNode('button');
  b.dataset.step = String(s);
  return b;
});

const doc = {
  documentElement: { dataset: {} },
  getElementById: (id) => byId[id] || (byId[id] = new FakeNode('div')),
  createElement: (tag) => new FakeNode(tag),
  createElementNS: (ns, tag) => new FakeNode(tag, ns),
  createTextNode: (t) => { const n = new FakeNode('#text'); n._text = String(t); return n; },
  querySelectorAll: (sel) => (sel === '.step-btn' ? stepBtns : []),
  addEventListener: () => {},
};

const scriptMatch = html.match(/<script>([\s\S]*?)<\/script>/i);
assert.ok(scriptMatch, 'missing inline <script>');
vm.runInNewContext(scriptMatch[1], { document: doc, window: {}, console });

// Also extract static ITEMS via JSON-like evaluation for invariant checks
const expectedModes = [
  ['grāmagataḥ', 'tp', 'right', false],
  ['rājaputraḥ', 'tp', 'right', false],
  ['pītāmbaraḥ', 'bv', 'external', true],
  ['cakrapāṇiḥ', 'bv', 'external', false],
  ['rāmakṛṣṇau', 'dv', 'none', false],
  ['pāṇipādamukham', 'dv', 'none', false],
  ['yathāśakti', 'av', 'left', false],
  ['pratigrāmam', 'av', 'left', false],
];

const spoilerLeafIds = ['dvitiya', 'sasthi', 'sasthyartha', 'loc-bv', 'itaretara', 'samahara-dv', 'yatha', 'vipsa'];

let statesChecked = 0;
for (let i = 0; i < expectedModes.length; i++) {
  const [word, cls, mode, isAmbig] = expectedModes[i];
  const pills = () => byId.pillNav.children;
  // Click pill i (starts step=0, revealed=false)
  if (byId.btnScript.getAttribute('aria-pressed') === 'true') byId.btnScript.click();
  pills()[i].click();
  assert.equal(byId.wordTitle.textContent, word, `item ${i + 1} word mismatch`);

  for (const deva of [false, true]) {
    if ((byId.btnScript.getAttribute('aria-pressed') === 'true') !== deva) {
      byId.btnScript.click();
    }
    for (const step of [0, 1, 2, 3]) {
      stepBtns[step].click();
      // Ensure unrevealed first
      if (byId.btnReveal.getAttribute('aria-expanded') === 'true') byId.btnReveal.click();
      stepBtns[step].click();

      // Zero pre-reveal spoilers
      assert.equal(byId.mainCard.dataset.cls, 'neutral', `pre-reveal card class leak on ${word}`);
      assert.equal(byId.solutionBox.hidden, true, `solution visible before reveal on ${word}`);
      assert.equal(byId.contrastBox.hidden, true, `contrast visible before reveal on ${word}`);
      const pillText = pills().map((p) => p.textContent).join(' | ');
      for (const lid of spoilerLeafIds) {
        assert.ok(!pillText.includes(lid), `pill leaks leaf id ${lid} before reveal`);
      }
      for (const p of pills()) {
        assert.equal(p.dataset.cls, 'neutral', `pill leaks data-cls before reveal on ${word}`);
      }
      const badgeTxt = byId.metaBadges.textContent;
      assert.ok(!/(T6|Bs6|A1|40,56%|6,39%|~9%|~3%|~2,0%)/.test(badgeTxt), `metaBadges leaks share before reveal on ${word}: ${badgeTxt}`);
      if (isAmbig) {
        assert.ok(badgeTxt.includes('неоднозначность'), `expected ambig badge on ${word}`);
      } else {
        assert.ok(!badgeTxt.includes('неоднозначность'), `unexpected ambig badge on ${word}`);
      }
      const svgTextPre = byId.kd.textContent;
      assert.equal(findAll(byId.kd, (n) => n.id === 'pradhana-box').length, 0, `head box leaked pre-reveal on ${word}`);
      assert.equal(findAll(byId.kd, (n) => n.id === 'pradhana-external').length, 0, `external badge leaked pre-reveal on ${word}`);
      if (step >= 1) {
        assert.ok(!svgTextPre.includes('· D') && !svgTextPre.includes('· T') && !svgTextPre.includes('· B') && !svgTextPre.includes('· A'), `bracket leaks class mark pre-reveal on ${word}: ${svgTextPre}`);
      }
      if (step === 2) {
        assert.ok(svgTextPre.includes('где главный член'), `step 2 missing neutral prompt on ${word}`);
      }
      statesChecked++;

      // Now reveal
      byId.btnReveal.click();
      stepBtns[step].click();
      assert.equal(byId.mainCard.dataset.cls, cls, `post-reveal card class mismatch on ${word}`);
      const svgTextPost = byId.kd.textContent;
      const boxes = findAll(byId.kd, (n) => n.id === 'pradhana-box');
      const exts = findAll(byId.kd, (n) => n.id === 'pradhana-external');

      if (step >= 2) {
        if (mode === 'right') {
          assert.equal(boxes.length, 1, `tp ${word} must highlight right member`);
          assert.equal(exts.length, 0);
          assert.ok(svgTextPost.includes('uttarapada'));
        } else if (mode === 'left') {
          assert.equal(boxes.length, 1, `av ${word} must highlight left member`);
          assert.equal(exts.length, 0);
          assert.ok(svgTextPost.includes('pūrvapada / avyaya'));
        } else if (mode === 'external') {
          assert.equal(boxes.length, 0, `bv ${word} MUST NOT highlight an internal member as head`);
          assert.equal(exts.length, 1, `bv ${word} must render external anyapadartha badge`);
          assert.ok(svgTextPost.includes('anyapadārthapradhāna'));
        } else {
          assert.equal(boxes.length, 0, `dv ${word} MUST NOT highlight a head box`);
          assert.equal(exts.length, 0);
          assert.ok(svgTextPost.includes('ubhayapada'));
        }
      }
      if (step === 3 && (word === 'yathāśakti' || word === 'pratigrāmam')) {
        assert.ok(svgTextPost.includes('⇄'), `missing vigraha order-inversion note on ${word}`);
      }
      statesChecked++;
    }
  }
}

console.log(`OK: didactics-proto verified (${expectedModes.length} items, ${statesChecked} states, 0 spoilers, 0 innerHTML, 4 pradhana modes)`);

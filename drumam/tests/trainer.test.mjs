#!/usr/bin/env node
// Integrity test for the Drumam trainer page (docs/drumam/samasa_trainer.html).
//
// The trainer is a live teaching page with four question banks and no tests of
// its own. This test loads its real code in a stubbed DOM and checks:
//
//   1. every TYPE_QUESTIONS entry offers its own correct answer (label ∈ opts)
//      in four distinct options, with the fields the renderer needs;
//   2. every VIGRAHA_QUESTIONS / LONG_QUESTIONS entry has its required fields;
//   3. every CONTEXT_QUESTIONS step has exactly one correct option;
//   4. for the labels that map 1:1 to a tree result, every compound shared with
//      docs/drumam/index.html agrees with the tree's canonical classification
//      (the trainer and the tree may not contradict each other);
//   5. no compound credited to source 'JNU' (the net-new e-learning harvest)
//      is already canonical in the tree - Leitan-anchored examples must not
//      be re-attributed (nīlotpalam / nṛpatiḥ, fixed one by one on
//      15-12-2026; this check closes that class).
//
// The page declares its banks as top-level `const`, which a vm context does not
// expose, so the test appends one export line to the extracted script.
//
// Run: node drumam/tests/trainer.test.mjs

import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';

const HERE = path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1'));
const REPO = path.resolve(HERE, '..', '..');
const PAGE = process.env.DRUMAM_TRAINER
  ? path.resolve(process.env.DRUMAM_TRAINER)
  : path.join(REPO, 'docs', 'drumam', 'samasa_trainer.html');
const TREE = path.join(REPO, 'docs', 'drumam', 'index.html');

// ── DOM stub ────────────────────────────────────────────────────────────────
function makeEl(id) {
  return {
    id, innerHTML: '', textContent: '', value: '', style: {}, children: [],
    classList: { add() {}, remove() {}, contains() { return false; }, toggle() {} },
    appendChild(c) { this.children.push(c); c.parentNode = this; return c; },
    insertBefore(c) { this.children.push(c); c.parentNode = this; return c; },
    remove() {},
    addEventListener() {},
    querySelector() { return null; },
    querySelectorAll() { return []; },
    focus() {},
    setAttribute() {},
  };
}

function boot(file, exportLine = '') {
  const elements = new Map();
  const getEl = (id) => {
    if (!elements.has(id)) elements.set(id, makeEl(id));
    return elements.get(id);
  };
  const storage = new Map();
  const document = {
    activeElement: null,
    getElementById: getEl,
    querySelector: () => null,
    querySelectorAll: () => [],
    createElement: (tag) => makeEl(tag),
    addEventListener() {},
  };
  const sandbox = {
    document,
    location: { search: '' },
    URLSearchParams,
    window: { open() {} },
    localStorage: {
      getItem: (k) => (storage.has(k) ? storage.get(k) : null),
      setItem: (k, v) => storage.set(k, String(v)),
      removeItem: (k) => storage.delete(k),
    },
    alert() {},
    console,
    setTimeout() { return 0; },
    clearTimeout() {},
  };
  sandbox.globalThis = sandbox;
  const ctx = vm.createContext(sandbox);
  const html = fs.readFileSync(file, 'utf8');
  const m = html.match(/<script>([\s\S]*?)<\/script>/i);
  if (!m) throw new Error('no inline <script> found in ' + file);
  vm.runInContext(m[1] + exportLine, ctx, { filename: file });
  return ctx;
}

// ── Main ────────────────────────────────────────────────────────────────────
const trainer = boot(PAGE, '\n;globalThis.__T = {TYPE_QUESTIONS, VIGRAHA_QUESTIONS, LONG_QUESTIONS, CONTEXT_QUESTIONS};');
const tree = boot(TREE);
const T = trainer.__T;

const problems = [];
let entries = 0;
const requireFields = (where, e, fields) => {
  for (const f of fields) {
    if (e[f] === undefined || e[f] === null || e[f] === '') problems.push(`${where}: '${e.compound || '?'}' misses ${f}`);
  }
};

// 1. Type quiz: the correct answer must be one of the offered options.
for (const e of T.TYPE_QUESTIONS) {
  entries++;
  requireFields('TYPE_QUESTIONS', e, ['compound', 'type', 'label', 'para', 'hint', 'opts']);
  if (!Array.isArray(e.opts) || e.opts.length !== 4) {
    problems.push(`TYPE_QUESTIONS: '${e.compound}' has ${e.opts ? e.opts.length : 0} options instead of 4`);
    continue;
  }
  if (new Set(e.opts).size !== e.opts.length) problems.push(`TYPE_QUESTIONS: '${e.compound}' repeats an option`);
  if (!e.opts.includes(e.label)) problems.push(`TYPE_QUESTIONS: '${e.compound}' correct answer '${e.label}' is not among its options`);
}

// 2. The other banks: required fields for the renderers.
for (const e of T.VIGRAHA_QUESTIONS) {
  entries++;
  requireFields('VIGRAHA_QUESTIONS', e, ['compound', 'vigraha', 'type', 'para']);
}
for (const e of T.LONG_QUESTIONS) {
  entries++;
  requireFields('LONG_QUESTIONS', e, ['compound', 'parts', 'types', 'steps']);
  if (!Array.isArray(e.steps) || !e.steps.length) problems.push(`LONG_QUESTIONS: '${e.compound}' has no steps`);
}
for (const e of T.CONTEXT_QUESTIONS) {
  entries++;
  requireFields('CONTEXT_QUESTIONS', e, ['compound', 'opts', 'feedback_ok', 'feedback_fail']);
  const correct = (e.opts || []).filter((o) => o.correct).length;
  if (correct !== 1) problems.push(`CONTEXT_QUESTIONS: '${e.compound}' has ${correct} correct options instead of 1`);
}

// 3. Trainer ↔ tree: shared compounds must agree where the labels map 1:1.
const LABEL_TO_RESULT = {
  'ṣaṣṭhī-tatpuruṣa': 'r_tp_gen',
  'dvitīyā-tatpuruṣa': 'r_tp_acc',
  'tṛtīyā-tatpuruṣa': 'r_tp_inst',
  'caturthī-tatpuruṣa': 'r_tp_dat',
  'pañcamī-tatpuruṣa': 'r_tp_abl',
  'saptamī-tatpuruṣa': 'r_tp_loc',
  'nañ-tatpuruṣa': 'r_tp_nan',
  'upapada-tatpuruṣa': 'r_tp_upapada',
  'prādi-tatpuruṣa': 'r_tp_pradi',
  'avyayībhāva': 'r_avyayibhava',
  'bahuvrīhi': 'r_bahuvrishi',
  'dvandva': 'r_dv_itaretara',
  'dvigu': 'r_km_dvigu',
};
let crossChecked = 0;
for (const bank of [T.TYPE_QUESTIONS, T.VIGRAHA_QUESTIONS]) {
  for (const e of bank) {
    const label = e.label || e.type;
    const want = LABEL_TO_RESULT[label];
    if (!want) continue;
    const base = (e.compound || '').replace(/\s*\[.*?\]\s*/, '').trim();
    const canon = tree.lookupCanonical(base);
    if (!canon) continue;
    crossChecked++;
    if (canon.key !== want) {
      problems.push(`trainer/tree: '${base}' is '${label}' in the trainer (${want}) but '${canon.key}' in the tree (${canon.src})`);
    }
  }
}

// 4. JNU attribution: the JNU harvest is curated net-new compounds only, so a
//    JNU-credited compound must not already resolve in the tree's canonical DB.
let jnuChecked = 0;
for (const e of T.TYPE_QUESTIONS) {
  if (e.source !== 'JNU') continue;
  jnuChecked++;
  const base = (e.compound || '').replace(/\s*\[.*?\]\s*/, '').trim();
  const canon = tree.lookupCanonical(base);
  if (canon) {
    problems.push(`JNU attribution: '${base}' is canonical in the tree (${canon.key}, ${canon.src}) but credited to JNU`);
  }
}

console.log(`trainer banks: ${entries} entries, ${crossChecked} compounds cross-checked against the tree, ${jnuChecked} JNU-credited entries checked against the canonical tree`);
if (problems.length) {
  console.error(`FAIL ${problems.length} problem(s):`);
  for (const p of problems) console.error('   ' + p);
  process.exit(1);
}
console.log('trainer integrity: OK (every quiz offers its correct answer, no trainer/tree contradiction, no JNU-credited canonical compound)');

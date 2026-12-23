#!/usr/bin/env node
// Click-through regression test for the Samāsa decision tree (docs/drumam/index.html).
//
// For EVERY example in CANONICAL_DB (the Leitan-anchored reference answer table)
// this test proves that its correct classification can actually be reached by
// clicking through the decision tree from the start screen:
//
//   1. BFS over the clickable graph (a button disabled by getFormalStatus is
//      not clickable) finds the shortest click path to the canonical result;
//   2. the path is replayed in the real page code (the inline <script> of
//      docs/drumam/index.html, executed in a stubbed DOM): at every step the
//      corresponding button must be present and enabled in the rendered HTML,
//      the click must not throw, and the final screen must be the canonical
//      result;
//   3. the case-selection screen (ask_tp_case) must render for every example
//      word, whichever path led there — this is the "stuck at step 6" class:
//      a render exception leaves the previous screen in place, so the "No"
//      button appears to do nothing.
//
// On top of the per-example gate it keeps the tree's structural invariants
// (every result leaf reachable, no dangling targets, every leaf has an
// example), checks that every example printed on a result card can reach that
// card's own result, and reports the ⚡ hint quality against the canonical paths with
// an explicit harm metric (a disagreeing hint is harmful when following it
// makes the canonical result unreachable). The hint numbers are a research
// metric ratcheted at their recorded baseline, not a shipping gate.
//
// A word whose canonical result is unreachable, whose button is missing or
// disabled, or whose click throws fails with the word, the step and the error.
//
// Run: node drumam/tests/clickthrough.test.mjs

import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';

const HERE = path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1'));
const REPO = path.resolve(HERE, '..', '..');
// DRUMAM_PAGE lets a mutation run point the same test at an older/patched copy.
const PAGE = process.env.DRUMAM_PAGE
  ? path.resolve(process.env.DRUMAM_PAGE)
  : path.join(REPO, 'docs', 'drumam', 'index.html');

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

let ctx, getEl;

function boot() {
  const elements = new Map();
  getEl = (id) => {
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
    window: { open() {} },
    localStorage: {
      getItem: (k) => (storage.has(k) ? storage.get(k) : null),
      setItem: (k, v) => storage.set(k, String(v)),
      removeItem: (k) => storage.delete(k),
    },
    alert() {},
    console,
    setTimeout() { return 0; },   // never auto-restart during a scripted run
    clearTimeout() {},
  };
  sandbox.globalThis = sandbox;
  const c = vm.createContext(sandbox);
  const html = fs.readFileSync(PAGE, 'utf8');
  const m = html.match(/<script>([\s\S]*?)<\/script>/i);
  if (!m) throw new Error('no inline <script> found in ' + PAGE);
  vm.runInContext(m[1], c, { filename: PAGE });
  ctx = c;
}

// ── Clickable-graph helpers ──────────────────────────────────────────────────
function transitions(nodeId, word) {
  const node = ctx.NODES[nodeId];
  if (!node) return [];
  if (node.options) {
    return node.options
      .map((opt, i) => ({ kind: 'option', index: i, next: opt.next, label: opt.label() }))
      .filter((t) => ctx.getFormalStatus(t.next, word).status !== 'impossible');
  }
  const out = [];
  if (node.yes && node.yes !== 'undefined') out.push({ kind: 'yes', next: node.yes, label: 'Да →' });
  if (node.no && node.no !== 'undefined') out.push({ kind: 'no', next: node.no, label: 'Нет →' });
  return out;
}

function shortestPath(word, target) {
  const queue = [{ node: 'start', path: [] }];
  const seen = new Set(['start']);
  while (queue.length) {
    const { node, path } = queue.shift();
    for (const t of transitions(node, word)) {
      const step = { from: node, ...t };
      if (t.next === target) return path.concat([step]);
      if (t.next.startsWith('r_') || seen.has(t.next)) continue;
      seen.add(t.next);
      queue.push({ node: t.next, path: path.concat([step]) });
    }
  }
  return null;
}

// Does the currently rendered screen offer this click as an enabled button?
function buttonPresent(step) {
  const html = getEl('main-area').innerHTML;
  if (step.kind === 'option') {
    // enabled options render onclick="goResult('<key>'", disabled ones render
    // disabled onclick="return false"
    return html.includes(`goResult('${step.next}'`);
  }
  return html.includes(`goNode('${step.next}'`);
}

// ── Replay on the live page code ────────────────────────────────────────────
function replay(word, target, path) {
  ctx.currentWord = word;
  ctx.restart(true);
  const problems = [];
  for (let i = 0; i < path.length; i++) {
    const step = path[i];
    if (ctx.current !== step.from) {
      problems.push(`step ${i + 1}: expected to be on '${step.from}', actually '${ctx.current}'`);
      break;
    }
    if (!buttonPresent(step)) {
      problems.push(`step ${i + 1} (${step.from}): button for '${step.next}' is missing or disabled`);
      break;
    }
    try {
      if (step.kind === 'option') ctx.goResult(step.next, step.label);
      else ctx.goNode(step.next, step.label, step.kind === 'yes');
    } catch (e) {
      problems.push(`step ${i + 1} (${step.from} → ${step.next}): click threw ${e && e.stack ? e.stack.split('\n')[0] : e}`);
      break;
    }
  }
  const last = ctx.wordLog[ctx.wordLog.length - 1];
  if (!problems.length) {
    if (!ctx.isResultState) problems.push(`did not reach a result screen (still on '${ctx.current}')`);
    else if (!last || last.resultKey !== target) problems.push(`reached '${last ? last.resultKey : '?'}' instead of '${target}'`);
  }
  return problems;
}

// The case-selection screen must render for any word, whichever path led there.
function caseScreenProblem(word) {
  ctx.currentWord = word;
  ctx.current = 'ask_tp_case';
  try {
    ctx.render();
    return null;
  } catch (e) {
    return `ask_tp_case render threw ${e && e.stack ? e.stack.split('\n')[0] : e}`;
  }
}

// A shadowed duplicate top-level `var` (the original bug: a second
// UTTARAPADA_MARKERS silently replaced the first with incompatible keys).
function duplicateTopLevelVars() {
  const script = fs.readFileSync(PAGE, 'utf8').match(/<script>([\s\S]*?)<\/script>/i)[1];
  const seen = new Map();
  for (const line of script.split(/\r?\n/)) {
    const m = line.match(/^var (\w+)/);
    if (m) seen.set(m[1], (seen.get(m[1]) || 0) + 1);
  }
  return [...seen].filter(([, n]) => n > 1).map(([name]) => name);
}

// ── Structural invariants ───────────────────────────────────────────────────
// The tree as a whole: every result leaf must be clickable from start, nothing
// may point at a result that does not exist, and every leaf needs an example.
function structuralProblems() {
  const problems = [];
  const reachable = new Set();
  const queue = ['start'];
  const seen = new Set(['start']);
  while (queue.length) {
    const n = queue.shift();
    const node = ctx.NODES[n];
    if (!node) { problems.push(`node '${n}' does not exist`); continue; }
    const outs = node.options ? node.options.map((o) => o.next) : [node.yes, node.no];
    for (const o of outs) {
      if (!o) { problems.push(`node '${n}' has a missing target`); continue; }
      if (o.startsWith('r_')) { reachable.add(o); continue; }
      if (!seen.has(o)) { seen.add(o); queue.push(o); }
    }
  }
  for (const r of Object.keys(ctx.RESULTS)) {
    if (!reachable.has(r)) problems.push(`result '${r}' is unreachable from start`);
  }
  for (const r of reachable) {
    if (!ctx.RESULTS[r]) problems.push(`the tree points at unknown result '${r}'`);
  }
  for (const [w, c] of Object.entries(ctx.CANONICAL_DB)) {
    if (!ctx.RESULTS[c.key]) problems.push(`canonical '${w}' points at unknown result '${c.key}'`);
  }
  const covered = new Set(Object.values(ctx.CANONICAL_DB).map((c) => c.key));
  for (const r of Object.keys(ctx.RESULTS)) {
    if (!covered.has(r)) problems.push(`result '${r}' has no canonical example`);
  }
  return problems;
}

// ── Result-card examples ────────────────────────────────────────────────────
// Every example printed on a result card must be able to reach that card's own
// result by clicking, and must not be canonical for a different result.
function reachableResults(word) {
  const out = new Set();
  const queue = ['start'];
  const seen = new Set(['start']);
  while (queue.length) {
    const n = queue.shift();
    for (const t of transitions(n, word)) {
      if (t.next.startsWith('r_')) { out.add(t.next); continue; }
      if (!seen.has(t.next)) { seen.add(t.next); queue.push(t.next); }
    }
  }
  return out;
}

function exampleProblems() {
  const problems = [];
  let total = 0;
  for (const [r, res] of Object.entries(ctx.RESULTS)) {
    for (const e of res.examples || []) {
      total++;
      if (!reachableResults(e.iast).has(r)) problems.push(`${r}: example '${e.iast}' cannot reach ${r} by clicking`);
      const canon = ctx.lookupCanonical(e.iast);
      if (canon && canon.key !== r) problems.push(`${r}: example '${e.iast}' is canonical ${canon.key} (${canon.src})`);
    }
  }
  return { total, problems };
}

// ── Hint safety (research metric) ──────────────────────────────────────────
// The ⚡ hint is a prediction shown at each step; gold is the click the
// canonical path takes. A disagreeing yes/no hint is HARMFUL when following it
// makes the canonical result unreachable (the student lands on a terminal
// wrong answer); benign when the same target is still reachable.
// Baseline recorded 08-12-2026; lower these constants as hints are fixed.
// 20 → 11 (prādi data fix + aluk-ending gate) → 0 (split-confirmed prefix and
// numeral hints, 08-12-2026). Any harmful hint now fails the gate.
const HINT_HARM_BASELINE = 0;
const HINT_CASE_MISMATCH_BASELINE = 0; // Q1–Q5 applied 08-12-2026 (was 5)
const ALL_STATES_HINT_HARM_BASELINE = 0; // 0 harmful across every reachable state (08-12-2026)
const OPTION_HINT_HARM_BASELINE = 0; // a suggested option must keep the canonical result reachable

function reachableFrom(node, target, word) {
  if (node === target) return true;
  if (!node || node.startsWith('r_')) return false;
  const queue = [node];
  const seen = new Set([node]);
  while (queue.length) {
    const n = queue.shift();
    for (const t of transitions(n, word)) {
      if (t.next === target) return true;
      if (t.next.startsWith('r_') || seen.has(t.next)) continue;
      seen.add(t.next);
      queue.push(t.next);
    }
  }
  return false;
}

function hintSafety() {
  const stats = { agree: 0, benign: 0, harmful: 0, ambiguous: 0, none: 0, caseAgree: 0, caseMismatch: 0, optionAgree: 0, optionHarmful: 0 };
  const harmful = [];
  for (const word of Object.keys(ctx.CANONICAL_DB).sort()) {
    const target = ctx.CANONICAL_DB[word].key;
    const path = shortestPath(word, target);
    if (!path) continue;
    for (const step of path) {
      const sug = ctx.getAutoSuggestion(step.from, word);
      if (!sug) { stats.none++; continue; }
      if (sug.suggest === 'ambiguous' || sug.suggest === 'check') { stats.ambiguous++; continue; }
      if (step.kind === 'option') {
        assert.ok(sug.option, word + ' @' + step.from + ': actionable hint must name its option');
        if (step.from === 'ask_tp_case') {
          const cases = ctx.suggestCaseByUttarapada(word) || [];
          if (!cases.length) continue;
          const key = cases[0].info.key;
          assert.equal(sug.option, key, word + ': display and suggested case must agree');
          if (key === target) stats.caseAgree++;
          else { stats.caseMismatch++; harmful.push(`${word} @${step.from}: case hint ${key}, target ${target} (misleading, option still visible)`); }
          continue;
        }
        if (sug.option) {
          if (reachableFrom(sug.option, target, word)) stats.optionAgree++;
          else {
            stats.optionHarmful++;
            harmful.push(`${word} @${step.from}: option hint ${sug.option}, target ${target} unreachable via it (harmful)`);
          }
        }
        continue;
      }
      if (sug.suggest === step.kind) { stats.agree++; continue; }
      const altNext = sug.suggest === 'yes' ? ctx.NODES[step.from].yes : ctx.NODES[step.from].no;
      if (reachableFrom(altNext, target, word)) stats.benign++;
      else { stats.harmful++; harmful.push(`${word} @${step.from}: hint ${sug.suggest}, target ${target} unreachable via ${altNext} (harmful)`); }
    }
  }
  return { stats, harmful };
}

// Harm over ALL reachable states, not just the canonical path. A hint can only
// be blamed at a state where the canonical result is still reachable: if the
// state is already a dead end, the hint did not cause it. So: for every yes/no
// node reachable with a word, if the target is reachable from there and
// following the hint makes it unreachable, the hint is harmful.
function allStatesHintHarm() {
  const stats = { states: 0, live: 0, hinted: 0, harmful: 0, optionHinted: 0, optionHarmful: 0 };
  const harmful = [];
  for (const word of Object.keys(ctx.CANONICAL_DB).sort()) {
    const target = ctx.CANONICAL_DB[word].key;
    const queue = ['start'];
    const seen = new Set(['start']);
    while (queue.length) {
      const n = queue.shift();
      stats.states++;
      const node = ctx.NODES[n];
      if (node && reachableFrom(n, target, word)) {
        stats.live++;
        const sug = ctx.getAutoSuggestion(n, word);
        if (node.options) {
          if (sug && sug.suggest !== 'ambiguous' && sug.suggest !== 'check') {
            assert.ok(transitions(n, word).some(t => t.next === sug.option), word + ' @' + n + ': suggestion must point to an enabled option');
            stats.optionHinted++;
            if (!reachableFrom(sug.option, target, word)) {
              stats.optionHarmful++;
              harmful.push(`${word} @${n}: option hint ${sug.option}, target ${target} unreachable (but reachable before the hint)`);
            }
          }
        } else if (sug && (sug.suggest === 'yes' || sug.suggest === 'no')) {
          stats.hinted++;
          const altNext = sug.suggest === 'yes' ? node.yes : node.no;
          if (altNext && !reachableFrom(altNext, target, word)) {
            stats.harmful++;
            harmful.push(`${word} @${n}: hint ${sug.suggest} → ${altNext}, target ${target} unreachable (but reachable before the hint)`);
          }
        }
      }
      for (const t of transitions(n, word)) {
        if (t.next.startsWith('r_') || seen.has(t.next)) continue;
        seen.add(t.next);
        queue.push(t.next);
      }
    }
  }
  return { stats, harmful };
}

// Independent oracle: enumerate every legal click sequence. A wrong answer
// first blocks the reference where no successful sequence shares its prefix.
// No use of the page's reachability functions to compute expected answers.
function feedbackChecks() {
  function paths(word, node = 'start', path = []) {
    if (node.startsWith('r_')) return [path];
    return transitions(node, word).flatMap(t =>
      paths(word, t.next, path.concat([{ nodeId: node, nextId: t.next, label: t.label, yes: t.kind === 'yes' }])));
  }
  const main = { right: 0, wrong: 0 }, drafts = { right: 0, wrong: 0 };
  for (const [word, canon] of Object.entries(ctx.CANONICAL_DB)) {
    ctx.currentWord = word;
    const counts = ctx.CANONICAL_DB_EDITORIAL[word] === canon ? drafts : main;
    const routes = paths(word);
    const goals = routes.filter(p => p.at(-1).nextId === canon.key);
    for (const route of routes) {
      const result = route.at(-1).nextId;
      const got = ctx.findWrongStep(result, canon.key, route, word);
      if (result === canon.key) {
        assert.equal(got, null, word + ': accepts every valid route');
        counts.right++;
        continue;
      }
      const idx = route.findIndex((_, i) =>
        !goals.some(p => route.slice(0, i + 1).every((s, j) => s.nextId === p[j]?.nextId)));
      const why = word + ': ' + route.map(s => s.nextId).join(' → ');
      assert.equal(got?.stepNum, idx + 1, why);
      assert.equal(got.nodeId, route[idx].nodeId, why);
      assert.equal(got.stepIndex, idx, why);
      assert.ok(goals.some(p => p[idx]?.nextId === got.correctNext &&
        route.slice(0, idx).every((s, j) => s.nextId === p[j].nextId)), why);
      counts.wrong++;
    }
  }
  console.log('feedback paths: ' + main.right + ' valid, ' + main.wrong + ' wrong; separately '
    + drafts.right + ' valid, ' + drafts.wrong + ' wrong on draft references');

  for (const node of Object.keys(ctx.NODES)) {
    assert.ok(ctx.contrastFor(node, ''), node + ': missing diagnostic explanation');
    const lengths = paths('', node).map(p => p.length);
    assert.equal(ctx.REMAINING[node].min, Math.min(...lengths), node);
    assert.equal(ctx.REMAINING[node].max, Math.max(...lengths), node);
  }
}

function sessionChecks() {
  const main = () => getEl('main-area').innerHTML;
  const answer = yes => ctx.goNode(yes ? ctx.NODES[ctx.current].yes : ctx.NODES[ctx.current].no,
    yes ? ctx.L('Да →','Yes →') : ctx.L('Нет →','No →'), yes);
  const choose = id => ctx.goResult(id, ctx.NODES[ctx.current].options.find(o => o.next === id).label());
  ctx.saveLBNick('test');
  ctx.loadExample('trilokaḥ');
  assert.ok(ctx.JUMP_TARGETS.some(t => t.id === 'ask_tp_numeral'));
  answer(false);
  ctx.setLang('en');
  answer(false);
  answer(false);
  answer(false);  // different case, still a valid path to dvigu
  assert.equal(ctx.current, 'ask_tp_numeral');
  assert.match(main(), /Step 5/);
  vm.runInContext('Date.now = () => 100000', ctx);
  ctx.startTime = 86300;
  answer(false);  // first answer to rule out dvigu
  answer(true);
  const entry = ctx.wordLog.at(-1);
  assert.equal(entry.wrongNode, 'ask_tp_numeral');
  assert.equal(entry.wrongStep, 5);
  assert.equal(entry.elapsed, 14);
  assert.match(main(), /Error at step <strong>5/);
  assert.match(main(), /A numeral alone/);
  const logLen = ctx.wordLog.length;
  ctx.setLang('ru');
  assert.equal(ctx.isResultState, true);
  assert.equal(ctx.wordLog.length, logLen);
  assert.match(main(), /Ошибка на шаге <strong>5/);
  assert.match(main(), /Одного числительного/);
  assert.doesNotMatch(ctx.bcHtml(), /No →|Yes →/);
  assert.equal(ctx.answerCountLabel(1), '1 шаг');
  assert.equal(ctx.answerCountLabel(3), '3 шага');
  assert.equal(ctx.answerCountLabel(11), '11 шагов');
  const lb = ctx.getLBEntries('week');
  assert.equal(lb.length, 1);
  assert.equal(lb[0].wrongStep, 5);
  assert.equal(lb[0].elapsed, entry.elapsed);
  ctx.bcJump(4);
  assert.equal(ctx.current, 'ask_tp_numeral');
  answer(true);
  assert.equal(ctx.wordLog.at(-1).verdict, 'correct');
  ctx.onWordInput('vidyādhanam');
  assert.equal(ctx.currentWord, 'vidyādhanam');
  assert.equal(ctx.current, 'start');
  assert.equal(ctx.stepHistory.length, 0);
  ctx.jumpTo('ask_km_type');
  assert.match(main(), /1–8/);
  choose('r_km_adj');
  assert.equal(ctx.wordLog.at(-1).wrongStep, 1);
  assert.match(main(), /onclick="bcJump\(1\)" title="Вернуться/);
  assert.match(main(), /Метафора \(eva\)/);
  ctx.bcJump(1);
  assert.equal(ctx.current, 'ask_km_type');
  choose('r_km_rupaka');
  assert.equal(ctx.wordLog.at(-1).verdict, 'correct');
  ctx.loadExample('rāmaputraḥ');
  ctx.jumpTo('ask_km_type');
  choose('r_km_adj');
  assert.equal(ctx.wordLog.at(-1).wrongStep, null);
  assert.match(main(), /Прямой переход/);
  ctx.loadExample('rāmaputraḥ'.normalize('NFD'));
  ctx.jumpTo('ask_tp_case');
  choose('r_tp_acc');
  assert.equal(ctx.wordLog.at(-1).wrongStep, 1);
  assert.match(main(), /ṣaṣṭhī-tp/);
  assert.equal(ctx.getLBEntries('week').at(-1).wrongStep, 1);
  const before = ctx.getLBEntries('week').length;
  for (const word of ['karmaśūraḥ', 'rāmaputram', 'xyzunknown']) {
    ctx.loadExample(word);
    answer(true);
    answer(true);
    assert.equal(ctx.wordLog.at(-1).verdict, null, word);
    assert.equal(ctx.wordLog.at(-1).wrongStep, null, word);
    assert.doesNotMatch(main(), /Ошибка на шаге/);
  }
  assert.equal(ctx.getLBEntries('week').length, before);
  console.log('feedback: bilingual replay, jump/back, timing and ungraded attempts OK');
}

// ── Main ────────────────────────────────────────────────────────────────────
boot();
const editorial = ctx.CANONICAL_DB_EDITORIAL || {};
const rows = Object.keys(ctx.CANONICAL_DB).sort();
const isEditorial = (word) => !!(editorial[word] && editorial[word].key === ctx.CANONICAL_DB[word].key);
let failedWords = 0;
let failedChecks = 0;
let failedEditorial = 0;
const editorialReport = [];
let longest = { word: '', path: null };

const dups = duplicateTopLevelVars();
if (dups.length) {
  failedChecks++;
  console.error(`FAIL duplicate top-level var declaration(s): ${dups.join(', ')}`);
}

for (const word of rows) {
  const canon = ctx.CANONICAL_DB[word];
  const target = canon.key;
  let bad = false;
  const path = shortestPath(word, target);
  if (!path) {
    bad = true;
    console.error(`FAIL ${word} → ${target} (${canon.src}): result UNREACHABLE by clicking from start`);
  } else {
    if (!longest.path || path.length > longest.path.length) longest = { word, path, target };
    const problems = replay(word, target, path);
    if (problems.length) {
      bad = true;
      console.error(`FAIL ${word} → ${target} (${canon.src}):`);
      for (const p of problems) console.error('   ' + p);
    }
  }
  const cs = caseScreenProblem(word);
  if (cs) {
    bad = true;
    console.error(`FAIL ${word}: ${cs}`);
  }
  if (bad) failedWords++;
  if (isEditorial(word)) {
    if (bad) failedEditorial++;
    editorialReport.push({ word, target, vigraha: editorial[word].vigraha, conf: editorial[word].conf, clicks: path ? path.length : '—', ok: !bad });
  }
}

if (longest.path) {
  console.log(`longest click path: ${longest.word} → ${longest.target} (${longest.path.length} clicks)`);
  console.log('  ' + longest.path.map((s) => `${s.from}→${s.next}`).join(' → '));
}
const mainTotal = rows.length - editorialReport.length;
console.log(`\n${mainTotal - (failedWords - failedEditorial)}/${mainTotal} Leitan-anchored examples click through to their canonical classification`);
console.log(`\neditorial sublist (draft references, separate from CANONICAL_DB proper):`);
for (const e of editorialReport) {
  console.log(`  ${e.ok ? '✓' : '✗'} ${e.word} → ${e.target} (${e.clicks} clicks, conf ${e.conf})  ${e.vigraha}`);
}
console.log(`${editorialReport.length - failedEditorial}/${editorialReport.length} editorial examples click through to their proposed classification`);

// Structural invariants (hard gate)
const structural = structuralProblems();
if (structural.length) {
  failedChecks += structural.length;
  console.error(`\nFAIL structural invariants:`);
  for (const p of structural) console.error('   ' + p);
} else {
  console.log(`\nstructural invariants: OK (${Object.keys(ctx.RESULTS).length}/${Object.keys(ctx.RESULTS).length} result leaves reachable from start, no dangling targets, every leaf has an example)`);
}

// Result-card examples (hard gate)
const examples = exampleProblems();
if (examples.problems.length) {
  failedChecks += examples.problems.length;
  console.error(`\nFAIL result-card examples:`);
  for (const p of examples.problems) console.error('   ' + p);
} else {
  console.log(`result-card examples: OK (${examples.total}/${examples.total} examples reach their own result)`);
}

// Hint quality (research metric, ratcheted at the recorded baseline)
const hints = hintSafety();
const hs = hints.stats;
const decisive = hs.agree + hs.benign + hs.harmful;
console.log(`\nhint quality (research metric): ${hs.agree}/${decisive} agree on decisive yes/no steps`
  + ` (${(100 * hs.agree / decisive).toFixed(1)}%), ${hs.benign} benign disagreements, ${hs.harmful} HARMFUL,`
  + ` ${hs.ambiguous} ambiguous, ${hs.none} no suggestion; case hints ${hs.caseAgree} agree / ${hs.caseMismatch} mismatch;`
  + ` option hints ${hs.optionAgree} agree / ${hs.optionHarmful} harmful`);
for (const h of hints.harmful) console.log('   ' + h);
if (hs.harmful > HINT_HARM_BASELINE) {
  failedChecks++;
  console.error(`FAIL hint harm rose above baseline: ${hs.harmful} > ${HINT_HARM_BASELINE}`);
}
if (hs.caseMismatch > HINT_CASE_MISMATCH_BASELINE) {
  failedChecks++;
  console.error(`FAIL misleading case hints rose above baseline: ${hs.caseMismatch} > ${HINT_CASE_MISMATCH_BASELINE}`);
}
if (hs.optionHarmful > OPTION_HINT_HARM_BASELINE) {
  failedChecks++;
  console.error(`FAIL harmful option hints rose above baseline: ${hs.optionHarmful} > ${OPTION_HINT_HARM_BASELINE}`);
}

// Same question, but for every state reachable with the word, not only the
// canonical path.
const allStates = allStatesHintHarm();
console.log(`\nhint harm over ALL reachable states: ${allStates.stats.harmful} harmful of ${allStates.stats.hinted} hinted`
  + ` (${allStates.stats.states} states scanned across ${rows.length} words);`
  + ` option hints ${allStates.stats.optionHinted} hinted / ${allStates.stats.optionHarmful} harmful`);
for (const h of allStates.harmful) console.log('   ' + h);
if (allStates.stats.harmful > ALL_STATES_HINT_HARM_BASELINE) {
  failedChecks++;
  console.error(`FAIL all-states hint harm rose above baseline: ${allStates.stats.harmful} > ${ALL_STATES_HINT_HARM_BASELINE}`);
}
if (allStates.stats.optionHarmful > OPTION_HINT_HARM_BASELINE) {
  failedChecks++;
  console.error(`FAIL all-states option hint harm rose above baseline: ${allStates.stats.optionHarmful} > ${OPTION_HINT_HARM_BASELINE}`);
}

if (failedWords || failedChecks) process.exit(1);
boot();
feedbackChecks();
sessionChecks();

#!/usr/bin/env node
/**
 * M3.2 regression test:
 *   - 64 tasks x 4 steps = 256 steps in docs/drumam/samasa_trainer.html
 *   - Day 0 / Day 1 / Day 7 SRS queue logic with deterministic clock
 *   - held_out_control isolation & Ruling #4 canonical short yasya norm
 *   - m3Esc XSS neutralization + m3SafeHref allowlist
 *   - No Step 1 placeholder spoiler
 *   - sūryacandrou typo removed from every live trainer/data surface
 *   - ?hints=socratic|yesno & CONTRAST_VIGRAHA in docs/drumam/index.html
 */
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { tmpdir } from 'node:os';
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const trainerHtml = fs.readFileSync(path.join(root, 'docs/drumam/samasa_trainer.html'), 'utf8');
const trainerSrc = fs.readFileSync(path.join(root, 'drumam/src/trainer_data.js'), 'utf8');
const drumamSrc = fs.readFileSync(path.join(root, 'drumam/src/drumam.js'), 'utf8');
const drumamHtml = fs.readFileSync(path.join(root, 'docs/drumam/index.html'), 'utf8');
const dataSurfaces = [
  ['drumam/src/drumam.js', drumamSrc],
  ['drumam/src/trainer_data.js', trainerSrc],
  ['docs/drumam/index.html', drumamHtml],
  ['docs/drumam/samasa_trainer.html', trainerHtml],
  ['data/csl_mw_headwords.json', fs.readFileSync(path.join(root, 'data/csl_mw_headwords.json'), 'utf8')],
  ['data/systema_samasa_pack.json', fs.readFileSync(path.join(root, 'data/systema_samasa_pack.json'), 'utf8')],
];

// 1. Typo fixed on every live trainer/data surface (historical reports and archive keep the old text)
assert.ok(!trainerSrc.includes('sūryacandrou'), 'typo sūryacandrou still in trainer_data.js');
assert.ok(trainerSrc.includes('sūryacandrau'), 'sūryacandrau missing from trainer_data.js');
assert.ok(drumamSrc.includes("'sūryacandrau'"), 'sūryacandrau key missing from drumam.js');
for (const [name, text] of dataSurfaces) {
  assert.ok(!text.includes('sūryacandrou'), `typo sūryacandrou still in ${name}`);
  assert.ok(text.includes('sūryacandrau'), `sūryacandrau missing from ${name}`);
}

// 2. No Step 1 spoiler in placeholder
assert.ok(!trainerHtml.includes('placeholder="напр. ${m3Esc(s1.expected'), 'Step 1 placeholder leaks expected split');

// 3. Execute trainer page script in vm
function makeEl() {
  return {
    innerHTML: '',
    textContent: '',
    value: '',
    style: {},
    dataset: {},
    classList: { add() {}, remove() {}, toggle() {} },
    addEventListener() {},
    focus() {},
    setAttribute() {},
    getAttribute() { return null; },
    querySelectorAll: () => [],
    querySelector: () => null,
    onclick: null,
    oninput: null,
  };
}
function loadTrainer(html) {
  const els = {};
  const storage = {};
  const trainerCtx = {
    window: {},
    document: {
      getElementById: (id) => (els[id] ||= makeEl()),
      querySelector: () => makeEl(),
      querySelectorAll: () => [],
      createElement: () => makeEl(),
      addEventListener() {},
    },
    localStorage: {
      getItem: (k) => (k in storage ? storage[k] : null),
      setItem: (k, v) => { storage[k] = String(v); },
    },
    location: { href: 'https://example.test/samasa_trainer.html', search: '' },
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
  };
  const trainerScripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/gi)].map((m) => m[1]).join('\n');
  vm.runInNewContext(trainerScripts, trainerCtx);

  return { trainerCtx, els, storage, cards: vm.runInNewContext('M3_CORE8_TASKS', trainerCtx) };
}

// Build isolated pages with the real compiler. Never modify editorial decisions in the source bank.
const bank = JSON.parse(fs.readFileSync(path.join(root, 'drumam/src/m3_core8_bank.json'), 'utf8'));
const ids = (rows) => Array.from(rows, (row) => row.id);
const live = loadTrainer(trainerHtml);
assert.deepEqual(ids(live.cards), ids(bank.tasks.filter(t =>
  ['approved', 'mined_awaiting_review'].includes(t.review.status))));

function buildFixture(tasks) {
  const dir = fs.mkdtempSync(path.join(tmpdir(), 'm3-review-'));
  try {
    fs.mkdirSync(path.join(dir, 'scripts'));
    fs.mkdirSync(path.join(dir, 'docs/drumam'), { recursive: true });
    const builder = 'scripts/build_drumam.mjs';
    fs.copyFileSync(path.join(root, builder), path.join(dir, builder));
    fs.cpSync(path.join(root, 'drumam/src'), path.join(dir, 'drumam/src'), { recursive: true });
    fs.writeFileSync(path.join(dir, 'drumam/src/m3_core8_bank.json'), JSON.stringify({ ...bank, tasks }));
    execFileSync(process.execPath, [builder], { cwd: dir });
    return loadTrainer(fs.readFileSync(path.join(dir, 'docs/drumam/samasa_trainer.html'), 'utf8'));
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
}

// Keep full-bank content and scheduling coverage as real decisions change.
const preview = bank.tasks.map(t => ({ ...t, review: { status: 'mined_awaiting_review' } }));
const { trainerCtx, els, storage } = buildFixture(preview);
assert.match(els['q6-area'].innerHTML, /ожидает ревью/);

const mixed = structuredClone(preview);
const roles = ['train', 'next_day_review', 'held_out_control'];
const removed = roles.map(role => {
  const pool = mixed.filter(t => t.split_role === role);
  const rejected = pool.find(t => t.scientific_commentary.alternatives?.length) || pool[0];
  rejected.review.status = 'rejected';
  pool.find(t => t !== rejected).review.status = 'approved';
  return rejected;
});
const page = buildFixture(mixed);
const ctx = page.trainerCtx;
const history = { log: [], due: {} };
for (const t of removed) {
  ctx.m3ScheduleReview(history, t.id, 'miss', '1_split', 'none', 0);
  assert.ok(!ids(page.cards).includes(t.id), t.id + ' leaked into the learner bank');
  assert.ok(!ids(ctx.m3FilterTasks(t.split_role, t.taxonomy_key)).includes(t.id));
  assert.ok(!ids(ctx.m3BuildAdvancedItems()).includes(t.id));
}
for (const role of roles) {
  const expected = mixed.filter(t => t.split_role === role && t.review.status !== 'rejected');
  assert.deepEqual(ids(ctx.m3FilterTasks(role, 'all')), ids(expected));
  assert.deepEqual(ids(ctx.m3DueTasks(history, role, 86400000)), ids(expected));
}
const bar = page.els['q6-area'].innerHTML;
assert.doesNotMatch(bar, /ожидает ревью/);
assert.match(bar, /train \(31\/31\)/);
assert.match(bar, /review \(15\/15\)/);
assert.match(bar, /held-out \(15\)/);
const empty = buildFixture(removed);
assert.equal(empty.cards.length, 0);
assert.match(empty.els['q6-area'].innerHTML, /Нет заданий для выбранного фильтра/);
assert.match(empty.els['q6-area'].innerHTML, /train \(0\/0\)/);

const tasks = vm.runInNewContext('M3_CORE8_TASKS', trainerCtx);
assert.equal(tasks.length, 64, `expected 64 M3 tasks, got ${tasks.length}`);
assert.equal(vm.runInNewContext('M3_ADVANCED_DEFERRED.length', trainerCtx), 1, 'expected 1 deferred advanced candidate');

// Check all 64 tasks x 4 steps = 256 steps
let stepsChecked = 0;
const labels = vm.runInNewContext('M3_SUBTYPE_LABELS', trainerCtx);
for (const t of tasks) {
  const s1 = t.steps['1_split'];
  assert.equal(trainerCtx.m3CheckSplit(t, s1.expected.join(' + ')), true, `s1 failed on ${t.id}`);
  assert.equal(trainerCtx.m3CheckSplit(t, t.surface_form), false, `s1 accepted unsplit word on ${t.id}`);
  stepsChecked++;

  const s2 = t.steps['2_relation'];
  assert.ok(s2.options.some((o) => o.key === s2.expected_key), `s2 missing expected_key on ${t.id}`);
  stepsChecked++;

  const s3 = t.steps['3_vigraha'];
  const exp = s3.accepted_sequences[0];
  assert.ok(exp.every((tok) => s3.token_bank.includes(tok)), `s3 token missing from bank on ${t.id}`);
  if (t.compound_class === 'bahuvrihi') {
    assert.match(s3.vigraha_canonical, /(?:^|\s)(yasya|yasyāḥ|yeṣām|yayoḥ|yāsām|yasmin)(?:\s|$)/, `bv missing yasya on ${t.id}`);
    assert.doesNotMatch(s3.vigraha_canonical, /(?:^|\s)(saḥ|sā|te|tau|tāḥ|tat)$/, `bv trailing pronoun on ${t.id}`);
  }
  stepsChecked++;

  const s4 = t.steps['4_classify'];
  assert.equal(s4.expected_subtype, t.taxonomy_key, `s4 subtype mismatch on ${t.id}`);
  assert.ok(s4.expected_subtype in labels, `s4 label missing on ${t.id}`);
  stepsChecked++;
}
assert.equal(stepsChecked, 256, `expected 256 steps checked, got ${stepsChecked}`);

// Check held_out_control isolation
const trainIds = new Set(trainerCtx.m3FilterTasks('train', 'all').map((t) => t.id));
const reviewIds = new Set(trainerCtx.m3FilterTasks('next_day_review', 'all').map((t) => t.id));
const ctrlIds = new Set(trainerCtx.m3FilterTasks('held_out_control', 'all').map((t) => t.id));
assert.equal(trainIds.size, 32);
assert.equal(reviewIds.size, 16);
assert.equal(ctrlIds.size, 16);
for (const cid of ctrlIds) {
  assert.ok(!trainIds.has(cid) && !reviewIds.has(cid), `held_out_control leaked: ${cid}`);
}

// Check Day 0 / Day 1 / Day 7 SRS queue logic with deterministic clock
const day0Ms = 20_000 * 86_400_000;
const day1Ms = day0Ms + 86_400_000;
const day7Ms = day0Ms + 7 * 86_400_000;
const srs = { log: [], due: {} };
trainerCtx.m3ScheduleReview(srs, 'm3-dvitiya-001', 'miss', '1_split', 'guiding_question', day0Ms);
assert.equal(srs.due['m3-dvitiya-001'].dueDay, 20_000, 'miss should reschedule for Day 0');
assert.ok(trainerCtx.m3DueTasks(srs, 'train', day0Ms).some((t) => t.id === 'm3-dvitiya-001'));

trainerCtx.m3ScheduleReview(srs, 'm3-dvitiya-002', 'next_day', '4_classify', 'none', day0Ms);
assert.equal(srs.due['m3-dvitiya-002'].dueDay, 20_001, 'completed train should schedule Day 1');
assert.ok(!trainerCtx.m3DueTasks(srs, 'train', day0Ms).some((t) => t.id === 'm3-dvitiya-002'));
assert.ok(trainerCtx.m3DueTasks(srs, 'train', day1Ms).some((t) => t.id === 'm3-dvitiya-002'));

trainerCtx.m3ScheduleReview(srs, 'm3-dvitiya-005', 'week', '4_classify', 'none', day0Ms);
assert.equal(srs.due['m3-dvitiya-005'].dueDay, 20_007, 'completed review should schedule Day 7');
assert.ok(!trainerCtx.m3DueTasks(srs, 'next_day_review', day1Ms).some((t) => t.id === 'm3-dvitiya-005'));
assert.ok(trainerCtx.m3DueTasks(srs, 'next_day_review', day7Ms).some((t) => t.id === 'm3-dvitiya-005'));

// Check escaping & safe Cologne href allowlist
assert.equal(trainerCtx.m3Esc('"><script>x</script>'), '&quot;&gt;&lt;script&gt;x&lt;/script&gt;');
assert.equal(trainerCtx.m3SafeHref('javascript:alert(1)'), '');
assert.equal(trainerCtx.m3SafeHref('https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?key=rAjaputra'), 'https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?key=rAjaputra');

// 4. Verify ?hints=socratic|yesno & CONTRAST_VIGRAHA in docs/drumam/index.html
function bootDrumam(search) {
  const dEls = {};
  const ctx = {
    window: {},
    document: {
      getElementById: (id) => (dEls[id] ||= makeEl()),
      querySelector: () => makeEl(),
      querySelectorAll: () => [],
      createElement: () => makeEl(),
      addEventListener() {},
      activeElement: null,
    },
    localStorage: { getItem: () => null, setItem() {} },
    location: { href: `https://example.test/drumam/${search}`, search },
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
  const scripts = [...drumamHtml.matchAll(/<script>([\s\S]*?)<\/script>/gi)].map((m) => m[1]).join('\n');
  vm.runInNewContext(scripts, ctx);
  return { ctx, els: dEls };
}

const dSoc = bootDrumam('');
assert.equal(vm.runInNewContext('hintMode', dSoc.ctx), 'socratic', 'default hintMode should be socratic');
vm.runInNewContext(`current = 'ask_dvandva'; currentWord = 'rāmakṛṣṇau'; render();`, dSoc.ctx);
assert.match(dSoc.els['main-area'].innerHTML, /hint-socratic/, 'default render should show socratic box');
assert.doesNotMatch(dSoc.els['main-area'].innerHTML, /hint-yesno/, 'default socratic render must not leak Yes/No box');

const dYn = bootDrumam('?hints=yesno');
assert.equal(vm.runInNewContext('hintMode', dYn.ctx), 'yesno', '?hints=yesno should activate yesno mode');
vm.runInNewContext(`current = 'ask_dvandva'; currentWord = 'rāmakṛṣṇau'; hintRevealed = true; render();`, dYn.ctx);
assert.match(dYn.els['main-area'].innerHTML, /hint-yesno/, 'yesno revealed render should show Yes/No box');

const contrastKeys = vm.runInNewContext('Object.keys(CONTRAST_VIGRAHA)', dSoc.ctx);
for (const ck of ['r_tp_acc', 'r_tp_gen', 'r_bahuvrishi', 'r_dvandva_itaretara', 'r_dvandva_samahara', 'r_avyayi', 'r_tp_nan']) {
  assert.ok(contrastKeys.includes(ck), `missing CONTRAST_VIGRAHA entry for ${ck}`);
}

// 5. M3.3: Edition & locus on all 64 fill-in-the-blank cards + isolated Advanced mode
for (const t of tasks) {
  assert.ok(t.citation.edition && t.citation.edition.trim().length > 0, `missing citation.edition on ${t.id}`);
  assert.ok(t.citation.locus && t.citation.locus.trim().length > 0, `missing citation.locus on ${t.id}`);
  assert.ok(t.citation.ru_translation_with_blank && t.citation.ru_translation_with_blank.trim().length > 0, `missing ru_translation_with_blank on ${t.id}`);
}
assert.match(els['q6-area'].innerHTML, /Издание и место:/, 'primary card must display edition and locus next to blank translation');
assert.match(els['q6-area'].innerHTML, /data-m3-role="advanced"/, 'role bar must include advanced mode chip');

const primaryIds = new Set(tasks.map((t) => t.id));
const advDeferred = vm.runInNewContext('M3_ADVANCED_DEFERRED', trainerCtx);
for (const a of advDeferred) {
  assert.ok(!primaryIds.has(a.id), `quarantined advanced id collides with primary pool: ${a.id}`);
}
const advItems = trainerCtx.m3BuildAdvancedItems();
const quarantined = advItems.filter((a) => a.kind === 'quarantined');
const disputed = advItems.filter((a) => a.kind === 'disputed_alternative');
assert.equal(quarantined.length, 1, 'expected 1 quarantined candidate');
assert.equal(quarantined[0].id, 'm3-adv-dvitiya-001');
assert.equal(disputed.length, 6, `expected 6 disputed-alternative comparison cards, got ${disputed.length}`);
assert.ok(disputed.some((d) => d.surface_form === 'agnivarṇaḥ'), 'agnivarṇaḥ alternative missing from advanced mode');
assert.ok(disputed.some((d) => d.surface_form === 'gajānīkam'), 'gajānīkam alternative missing from advanced mode');
assert.ok(disputed.some((d) => d.surface_form === 'hastyaśvāḥ'), 'hastyaśvāḥ alternative missing from advanced mode');

// Verify advanced mode renders safely and never writes to primary SRS
const beforeSrs = storage['samasa_m3_srs_v1'] || null;
const advTemplateSrc = fs.readFileSync(path.join(root, 'drumam/src/samasa_trainer.template.html'), 'utf8');
const advBlock = advTemplateSrc.slice(
  advTemplateSrc.indexOf("if (role === 'advanced') {"),
  advTemplateSrc.indexOf("const dictLinks = m3DictLinksHtml"),
);
assert.doesNotMatch(advBlock, /m3ScheduleReview|m3SaveSrs/, 'advanced mode must never mutate primary SRS');
assert.equal(storage['samasa_m3_srs_v1'] || null, beforeSrs, 'building advanced items must not touch SRS');
assert.equal(trainerCtx.m3FilterAdvanced('dvitiya').length, 2, 'dvitiya advanced filter should return gṛhajātaḥ + aśvārūḍhaḥ');
assert.equal(trainerCtx.m3FilterAdvanced('sasthi').length, 2, 'sasthi advanced filter should return agnivarṇaḥ + gajānīkam');

// Check Cologne URLs inside advanced items stay strictly allowlisted
for (const a of advItems) {
  if (a.mw_url) assert.ok(trainerCtx.m3SafeHref(a.mw_url).length > 0, `unsafe mw_url on ${a.id}`);
  if (a.pw_url) assert.ok(trainerCtx.m3SafeHref(a.pw_url).length > 0, `unsafe pw_url on ${a.id}`);
}

console.log(`M3.2/M3.3 workflow & hints: OK (64 tasks, ${stepsChecked} steps, ${advItems.length} advanced [1 quarantined + 6 comparison], 64/64 edition+locus, SRS Day 0/1/7, socratic/yesno, ${contrastKeys.length} contrast vigrahas)`);

#!/usr/bin/env node
/**
 * Audit Leitan §§ coverage in CANONICAL_DB and CANONICAL_DB_EDITORIAL.
 * Writes reports/LEITAN_COVERAGE_AUDIT_15-12-2026.md.
 *
 * W1.1 reconciliation (Issue #197, @DECIDE-A / @DECIDE-B):
 *   Reconciles the two sets explicitly instead of dividing different sets:
 *     - docs/paragrafy/index.html: 67 §§
 *     - CANONICAL_DB Leitan-anchored: 59 §§
 *     - Overlap: 51 §§
 *     - paragrafy-only (uncovered): 16 §§ (14 structural "примера нет" + §10.2 / §12.3 pending export headings)
 *     - CANONICAL_DB-only (missing from paragrafy index): 8 §§
 *     - Union: 51 + 16 + 8 = 75 §§
 */
import fs from 'node:fs';
import vm from 'node:vm';

const UNCOVERED_CLASSIFICATION = {
  '5.1': { status: 'примера нет', kind: '(a) structural', note: 'Заголовок-родитель (§5.1.1–§5.1.9 покрыты)' },
  '5.2': { status: 'примера нет', kind: '(a) structural', note: 'Заголовок-родитель (§5.2.1–§5.2.2 покрыты)' },
  '5.3': { status: 'примера нет', kind: '(a) structural', note: 'Классификация-II: семантическая (теория)' },
  '6.1': { status: 'примера нет', kind: '(a) structural', note: 'Заголовок-родитель (§6.1.1–§6.1.4 покрыты)' },
  '6.2': { status: 'примера нет', kind: '(a) structural', note: 'Заголовок-родитель (§6.2.2–§6.2.3 покрыты)' },
  '10': { status: 'примера нет', kind: '(a) structural', note: 'Введение к многочленным композитам' },
  '10.1': { status: 'примера нет', kind: '(a) structural', note: 'Правила разбора многочленных композитов' },
  '10.2': {
    status: 'примера нет (нет §10.2 в экспорте leitan/)',
    kind: '(b) compound-bearing',
    note: 'Заголовка §10.2 в leitan-samasa-konspekt-export-15-07-2026.txt нет; без якорного §10.2 в CANONICAL_DB не добавлено (D-5). Многочленные примеры в тексте экспорта: стр. 633–656 (`yatpādāmbhojasevāruciśucimanasāṃ`, `uddāmājñānarūpaprabalatamatamaḥstomasomasvabhāvāṃ`) — решение за МГ.',
  },
  '11': { status: 'примера нет', kind: '(a) structural', note: 'Западная терминология (таблица соответствий)' },
  '12': { status: 'примера нет', kind: '(a) structural', note: 'Заголовок-родитель таблиц формальных признаков' },
  '12.1': { status: 'примера нет', kind: '(a) structural', note: 'Таблица «от признака → к типу самасы»' },
  '12.2': { status: 'примера нет', kind: '(a) structural', note: 'Таблица «от типа → к формальным признакам»' },
  '12.3': {
    status: 'примера нет (нет §12.3 в экспорте leitan/)',
    kind: '(b) compound-bearing (probable)',
    note: 'Заголовка §12.3 в leitan-samasa-konspekt-export-15-07-2026.txt нет; без якорного §12.3 в CANONICAL_DB не добавлено (D-5). Упоминания kṛt-примеров в экспорте: стр. 33 (`pādapa-`, `mantradṛś-`), стр. 259 (`mantrakṛt`) — решение за МГ.',
  },
  '12.4': { status: 'примера нет', kind: '(a) structural', note: 'Матрица частей речи по типам' },
  '13': { status: 'примера нет', kind: '(a) structural', note: 'Дерево решений (визуальная схема)' },
  '14': { status: 'примера нет', kind: '(a) structural', note: 'Матрица частотности подтипов (см. `pilot_data.json`)' },
};

const html = fs.readFileSync('docs/drumam/index.html', 'utf8');
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/gi)].map((m) => m[1]).join('\n');
const noopEl = () => ({
  classList: { add: () => {}, remove: () => {} },
  style: {},
  addEventListener: () => {},
  innerHTML: '',
  textContent: '',
});
const ctx = {
  window: {},
  document: { getElementById: noopEl, querySelectorAll: () => [], createElement: noopEl, addEventListener: () => {} },
  localStorage: { getItem: () => null, setItem: () => {} },
  navigator: { language: 'ru' },
  L: (ru) => ru,
};
vm.createContext(ctx);
vm.runInContext(scripts, ctx);

const db = ctx.CANONICAL_DB;
const ed = ctx.CANONICAL_DB_EDITORIAL || {};
const leitanSecs = {};
let nonLeitan = 0;

for (const [w, v] of Object.entries(db)) {
  const m = (v.src || '').match(/Leitan\s*§+([0-9]+(?:\.[0-9]+)*)/i);
  if (m) {
    const s = m[1];
    if (!leitanSecs[s]) leitanSecs[s] = [];
    leitanSecs[s].push(w);
  } else {
    nonLeitan++;
  }
}

const byNum = (a, b) => a.localeCompare(b, undefined, { numeric: true });
const sorted = Object.keys(leitanSecs).sort(byNum);
const leitanCount = Object.values(leitanSecs).reduce((a, b) => a + b.length, 0);

const paragrafyHtml = fs.readFileSync('docs/paragrafy/index.html', 'utf8');
const allParagrafy = [...new Set([...paragrafyHtml.matchAll(/§\s*(\d+(?:\.\d+)*)/g)].map((m) => m[1]))].sort(byNum);
const paragrafySet = new Set(allParagrafy);
const coveredSet = new Set(sorted);

const overlap = allParagrafy.filter((s) => coveredSet.has(s));
const uncovered = allParagrafy.filter((s) => !coveredSet.has(s));
const dbOnly = sorted.filter((s) => !paragrafySet.has(s));
const unionCount = overlap.length + uncovered.length + dbOnly.length;

const lines = [
  '# Leitan §§ Coverage Audit in CANONICAL_DB (W1.1)',
  '',
  '_Generated: 23-12-2026 from `docs/drumam/index.html` and `docs/paragrafy/index.html` (filename retained for link stability)_',
  '',
  `- **\`CANONICAL_DB\` total:** ${Object.keys(db).length} entries`,
  `- **Leitan-anchored entries:** ${leitanCount} across **${sorted.length}** distinct \`Leitan §\` sections`,
  `- **\`docs/paragrafy/index.html\` total:** **${allParagrafy.length}** numbered \`§§\``,
  `- **Denominator reconciliation (\`@DECIDE-B\`):** **${overlap.length}** in both + **${uncovered.length}** \`paragrafy\`-only (uncovered) + **${dbOnly.length}** \`CANONICAL_DB\`-only (not listed in \`paragrafy\`) = **${unionCount}** union \`§§\``,
  `- **Non-Leitan / other-source entries:** ${nonLeitan}`,
  `- **\`CANONICAL_DB_EDITORIAL\` (MG-approved since PR #211):** ${Object.keys(ed).length} entries`,
  '',
  '## Covered Leitan §§',
  '',
  '| Section | Count | In `paragrafy` | Examples |',
  '|---|---:|:---:|---|',
  ...sorted.map(
    (s) =>
      `| §${s} | ${leitanSecs[s].length} | ${paragrafySet.has(s) ? 'yes' : 'no'} | ${leitanSecs[s]
        .slice(0, 5)
        .map((w) => `\`${w}\``)
        .join(', ')}${leitanSecs[s].length > 5 ? ', …' : ''} |`
  ),
  '',
  '## Uncovered Leitan §§ (`@DECIDE-A`, explicit `"примера нет"` rows)',
  '',
  ...(uncovered.length
    ? [
        '| Section | Class | Status | Note |',
        '|---|---|---|---|',
        ...uncovered.map((s) => {
          const info = UNCOVERED_CLASSIFICATION[s] || { status: 'примера нет', kind: 'unclassified', note: '' };
          return `| §${s} | ${info.kind} | ${info.status} | ${info.note} |`;
        }),
      ]
    : ['_None — all sections covered._']),
  '',
  '## `CANONICAL_DB`-only §§ (absent from `docs/paragrafy/index.html`, explains `67` vs `75`)',
  '',
  ...(dbOnly.length
    ? [
        '| Section | Count | Examples |',
        '|---|---:|---|',
        ...dbOnly.map((s) => `| §${s} | ${leitanSecs[s].length} | ${leitanSecs[s].map((w) => `\`${w}\``).join(', ')} |`),
      ]
    : ['_None._']),
  '',
  '## Editorial Entries (`CANONICAL_DB_EDITORIAL`, promoted to `MG-approved` in PR #211)',
  '',
  '| Word | Target | Source |',
  '|---|---|---|',
  ...Object.entries(ed).map(([w, v]) => `| \`${w}\` | \`${v.key}\` | ${v.src || ''} |`),
  '',
];

const outPath = 'reports/LEITAN_COVERAGE_AUDIT_15-12-2026.md';
fs.writeFileSync(outPath, lines.join('\n'), 'utf8');
console.log(
  `Wrote ${outPath} (overlap=${overlap.length}, uncovered=${uncovered.length}, dbOnly=${dbOnly.length}, union=${unionCount})`
);

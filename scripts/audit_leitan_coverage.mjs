#!/usr/bin/env node
/**
 * Audit Leitan §§ coverage in CANONICAL_DB and CANONICAL_DB_EDITORIAL.
 * Writes reports/LEITAN_COVERAGE_AUDIT_15-12-2026.md.
 */
import fs from 'node:fs';
import vm from 'node:vm';

const html = fs.readFileSync('docs/drumam/index.html', 'utf8');
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map((m) => m[1]).join('\n');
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

const sorted = Object.keys(leitanSecs).sort((a, b) => a.localeCompare(b, undefined, { numeric: true }));
const leitanCount = Object.values(leitanSecs).reduce((a, b) => a + b.length, 0);

const lines = [
  '# Leitan §§ Coverage Audit in CANONICAL_DB (W1.1)',
  '',
  '_Generated: 15-12-2026 from `docs/drumam/index.html`_',
  '',
  `- **\`CANONICAL_DB\` total:** ${Object.keys(db).length} entries`,
  `- **Leitan-anchored entries:** ${leitanCount} across **${sorted.length}** distinct \`Leitan §\` sections`,
  `- **Non-Leitan / other-source entries:** ${nonLeitan}`,
  `- **\`CANONICAL_DB_EDITORIAL\` (drafts):** ${Object.keys(ed).length} entries`,
  '',
  '## Covered Leitan §§',
  '',
  '| Section | Count | Examples |',
  '|---|---:|---|',
  ...sorted.map(
    (s) =>
      `| §${s} | ${leitanSecs[s].length} | ${leitanSecs[s]
        .slice(0, 5)
        .map((w) => `\`${w}\``)
        .join(', ')}${leitanSecs[s].length > 5 ? ', …' : ''} |`
  ),
  '',
  '## Editorial Drafts (`CANONICAL_DB_EDITORIAL`)',
  '',
  '| Word | Target | Source |',
  '|---|---|---|',
  ...Object.entries(ed).map(([w, v]) => `| \`${w}\` | \`${v.key}\` | ${v.src || ''} |`),
  '',
];

const outPath = 'reports/LEITAN_COVERAGE_AUDIT_15-12-2026.md';
fs.writeFileSync(outPath, lines.join('\n'), 'utf8');
console.log(`Wrote ${outPath} (${lines.length} lines)`);

#!/usr/bin/env node
/**
 * Generate per-node hint-coverage dashboard from docs/drumam/index.html (W1.4).
 * Writes reports/DRUMAM_HINT_COVERAGE.md; pass --date=YYYY-MM-DD to record a new date.
 */
import fs from 'node:fs';
import vm from 'node:vm';

const outPath = 'reports/DRUMAM_HINT_COVERAGE.md';
const existing = fs.existsSync(outPath) ? fs.readFileSync(outPath, 'utf8') : null;
const dateArgs = process.argv.slice(2).filter(arg => arg === '--date' || arg.startsWith('--date='));
const stamp = dateArgs.length
  ? dateArgs[0].slice('--date='.length)
  : existing?.match(/^_Generated: ([0-9-]+) from /m)?.[1];
const date = /^\d{4}-\d{2}-\d{2}$/.test(stamp ?? '') ? new Date(stamp) : null;
if (dateArgs.length > 1 || !date || !Number.isFinite(date.valueOf()) || date.toISOString().slice(0, 10) !== stamp) {
  console.error('Supply a valid report date using --date=YYYY-MM-DD.');
  process.exit(2);
}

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

function shortestPath(word, target) {
  const q = [['start', []]];
  const seen = new Set(['start']);
  while (q.length) {
    const [n, p] = q.shift();
    if (n === target) return p;
    const node = ctx.NODES[n];
    if (!node) continue;
    const nexts = [];
    if (node.yes) nexts.push({ from: n, kind: 'yes', next: node.yes });
    if (node.no) nexts.push({ from: n, kind: 'no', next: node.no });
    if (node.options) for (const o of node.options) nexts.push({ from: n, kind: 'option', next: o.next });
    for (const t of nexts) {
      if (!seen.has(t.next)) {
        seen.add(t.next);
        q.push([t.next, [...p, t]]);
      }
    }
  }
  return null;
}

const byNode = {};
for (const word of Object.keys(ctx.CANONICAL_DB).sort()) {
  const target = ctx.CANONICAL_DB[word].key;
  const path = shortestPath(word, target);
  if (!path) continue;
  for (const step of path) {
    if (!byNode[step.from]) {
      byNode[step.from] = { total: 0, agree: 0, other: 0, ambiguous: 0, none: 0 };
    }
    const row = byNode[step.from];
    row.total++;
    const sug = ctx.getAutoSuggestion(step.from, word);
    if (!sug) {
      row.none++;
    } else if (sug.suggest === 'ambiguous' || sug.suggest === 'check') {
      row.ambiguous++;
    } else if (step.kind === 'option') {
      if (sug.option === step.next) row.agree++;
      else row.other++;
    } else if (sug.suggest === step.kind) {
      row.agree++;
    } else {
      row.other++;
    }
  }
}

const rows = Object.entries(byNode).sort((a, b) => b[1].total - a[1].total);
const totals = rows.reduce(
  (acc, [, r]) => {
    acc.total += r.total;
    acc.agree += r.agree;
    acc.other += r.other;
    acc.ambiguous += r.ambiguous;
    acc.none += r.none;
    return acc;
  },
  { total: 0, agree: 0, other: 0, ambiguous: 0, none: 0 }
);

const pct = (n, d) => (d ? ((n / d) * 100).toFixed(1) + '%' : '0.0%');

const lines = [
  '# Drumam Per-Node Hint Coverage Dashboard (W1.4)',
  '',
  `_Generated: ${stamp} from \`docs/drumam/index.html\` (\`CANONICAL_DB\`)_`,
  '',
  '| Node | Total | Hinted | Agree | Ambiguous | Other | No Suggestion | Coverage |',
  '|---|---:|---:|---:|---:|---:|---:|---:|',
  ...rows.map(([node, r]) => {
    const hinted = r.total - r.none;
    return `| \`${node}\` | ${r.total} | ${hinted} | ${r.agree} | ${r.ambiguous} | ${r.other} | ${r.none} | ${pct(hinted, r.total)} |`;
  }),
  `| **Total** | **${totals.total}** | **${totals.total - totals.none}** | **${totals.agree}** | **${totals.ambiguous}** | **${totals.other}** | **${totals.none}** | **${pct(totals.total - totals.none, totals.total)}** |`,
  '',
];

const content = lines.join('\n');
// --check (retro 16-12-2026, candidate 3): parity gate wired into
// scripts/run_all_checks.py; a report describing a different page than the
// committed one fails instead of drifting silently.
if (process.argv.includes('--check')) {
  if (existing !== content) {
    console.error(`hint-coverage gate: ${outPath} is out of date - regenerate:`);
    console.error('  node scripts/hint_coverage_dashboard.mjs');
    process.exit(1);
  }
  console.log(`hint-coverage gate: ${outPath} byte-current (${rows.length} nodes, ${totals.total} steps, ${pct(totals.total - totals.none, totals.total)} coverage)`);
} else {
  fs.writeFileSync(outPath, content, 'utf8');
  console.log(`Wrote ${outPath} (${rows.length} nodes, ${totals.total} steps, ${pct(totals.total - totals.none, totals.total)} coverage)`);
}

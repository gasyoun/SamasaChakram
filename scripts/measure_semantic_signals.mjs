#!/usr/bin/env node
/**
 * Measure baseline distributions & simple surface signals for W1.2 nodes:
 * ask_bv_role, ask_dvandva_or_ubhaya, ask_same_case, check_avyayi.
 * Writes reports/DRUMAM_SEMANTIC_SIGNALS_15-12-2026.md.
 */
import fs from 'node:fs';
import vm from 'node:vm';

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

const targets = ['ask_bv_role', 'ask_dvandva_or_ubhaya', 'ask_same_case', 'check_avyayi'];
const stats = Object.fromEntries(targets.map((n) => [n, { yes: 0, no: 0 }]));

for (const word of Object.keys(ctx.CANONICAL_DB)) {
  const target = ctx.CANONICAL_DB[word].key;
  const path = shortestPath(word, target);
  if (!path) continue;
  for (const step of path) {
    if (stats[step.from] && (step.kind === 'yes' || step.kind === 'no')) {
      stats[step.from][step.kind]++;
    }
  }
}

const pct = (n, d) => (d ? ((n / d) * 100).toFixed(1) + '%' : '0.0%');

const lines = [
  '# Drumam Semantic Signal Baseline (W1.2)',
  '',
  '_Generated: 15-12-2026 from `docs/drumam/index.html` (`CANONICAL_DB`)_',
  '',
  '| Node | Total | Yes | No | Majority Class | Majority Baseline |',
  '|---|---:|---:|---:|---|---:|',
  ...targets.map((n) => {
    const s = stats[n];
    const tot = s.yes + s.no;
    const maj = s.yes >= s.no ? 'yes' : 'no';
    const majCount = Math.max(s.yes, s.no);
    return `| \`${n}\` | ${tot} | ${s.yes} | ${s.no} | \`${maj}\` | ${pct(majCount, tot)} |`;
  }),
  '',
];

const outPath = 'reports/DRUMAM_SEMANTIC_SIGNALS_15-12-2026.md';
fs.writeFileSync(outPath, lines.join('\n'), 'utf8');
console.log(`Wrote ${outPath}`);

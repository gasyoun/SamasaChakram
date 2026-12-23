#!/usr/bin/env node
/**
 * Generate per-node hint-coverage dashboard from docs/drumam/index.html (W1.4).
 * Writes reports/DRUMAM_HINT_COVERAGE_<DD-MM-YYYY>.md.
 *
 * Date stamp (H9109 / GTD ZSW):
 *   - `--date DD-MM-YYYY` sets the stamp explicitly.
 *   - Otherwise, generate mode derives it from the last git commit touching
 *     docs/drumam/index.html (falling back to today's UTC date).
 *   - `--check` validates the single reports/DRUMAM_HINT_COVERAGE_<date>.md
 *     file (filename stamp, header stamp, and table bytes vs the live page)
 *     so shallow CI clones and next-day squash merges never spuriously fail.
 */
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';

const REPORTS_DIR = 'reports';
const PAGE_PATH = 'docs/drumam/index.html';
const REPORT_RE = /^DRUMAM_HINT_COVERAGE_(\d{2}-\d{2}-\d{4})\.md$/;

function parseDateArg(argv) {
  const idx = argv.indexOf('--date');
  if (idx === -1) return null;
  const val = argv[idx + 1];
  if (!val || !/^\d{2}-\d{2}-\d{4}$/.test(val)) {
    console.error('hint-coverage: --date expects DD-MM-YYYY');
    process.exit(2);
  }
  return val;
}

function todayUtcStamp() {
  const d = new Date();
  const dd = String(d.getUTCDate()).padStart(2, '0');
  const mm = String(d.getUTCMonth() + 1).padStart(2, '0');
  const yyyy = String(d.getUTCFullYear());
  return `${dd}-${mm}-${yyyy}`;
}

function deriveGitStamp() {
  try {
    const out = execFileSync(
      'git',
      ['log', '-1', '--format=%ad', '--date=format:%d-%m-%Y', '--', PAGE_PATH],
      { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] },
    ).trim();
    if (/^\d{2}-\d{2}-\d{4}$/.test(out)) return out;
  } catch {
    // Fall back below when git history is unavailable.
  }
  return todayUtcStamp();
}

function findReportFiles() {
  if (!fs.existsSync(REPORTS_DIR)) return [];
  return fs
    .readdirSync(REPORTS_DIR)
    .filter((name) => REPORT_RE.test(name))
    .sort()
    .map((name) => ({ name, stamp: name.match(REPORT_RE)[1], filePath: path.posix.join(REPORTS_DIR, name) }));
}

const html = fs.readFileSync(PAGE_PATH, 'utf8');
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

function renderReport(stamp) {
  return [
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
  ].join('\n');
}

const explicitDate = parseDateArg(process.argv.slice(2));
const existingReports = findReportFiles();

// --check (retro 16-12-2026, candidate 3): parity gate wired into
// scripts/run_all_checks.py; a report describing a different page than the
// committed one fails instead of drifting silently.
if (process.argv.includes('--check')) {
  let target;
  if (explicitDate) {
    target = { stamp: explicitDate, filePath: path.posix.join(REPORTS_DIR, `DRUMAM_HINT_COVERAGE_${explicitDate}.md`) };
  } else if (existingReports.length === 1) {
    target = existingReports[0];
  } else if (existingReports.length === 0) {
    console.error(`hint-coverage gate: no reports/DRUMAM_HINT_COVERAGE_<DD-MM-YYYY>.md found - regenerate:`);
    console.error('  node scripts/hint_coverage_dashboard.mjs');
    process.exit(1);
  } else {
    console.error(`hint-coverage gate: expected 1 report, found ${existingReports.length}: ${existingReports.map((r) => r.name).join(', ')}`);
    process.exit(1);
  }
  const content = renderReport(target.stamp);
  const existing = fs.existsSync(target.filePath) ? fs.readFileSync(target.filePath, 'utf8') : null;
  if (existing !== content) {
    console.error(`hint-coverage gate: ${target.filePath} is out of date - regenerate:`);
    console.error('  node scripts/hint_coverage_dashboard.mjs');
    process.exit(1);
  }
  console.log(`hint-coverage gate: ${target.filePath} byte-current (${rows.length} nodes, ${totals.total} steps, ${pct(totals.total - totals.none, totals.total)} coverage)`);
} else {
  const stamp = explicitDate || deriveGitStamp();
  const outPath = path.posix.join(REPORTS_DIR, `DRUMAM_HINT_COVERAGE_${stamp}.md`);
  const content = renderReport(stamp);
  fs.writeFileSync(outPath, content, 'utf8');
  console.log(`Wrote ${outPath} (${rows.length} nodes, ${totals.total} steps, ${pct(totals.total - totals.none, totals.total)} coverage)`);
  const others = existingReports.filter((r) => r.filePath !== outPath);
  if (others.length) {
    console.warn(`Note: older report file(s) still present: ${others.map((r) => r.filePath).join(', ')}`);
  }
}

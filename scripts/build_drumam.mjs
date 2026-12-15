#!/usr/bin/env node
/**
 * Build docs/drumam/index.html from drumam/src/index.template.html + drumam/src/drumam.js.
 * Usage:
 *   node scripts/build_drumam.mjs          # write docs/drumam/index.html
 *   node scripts/build_drumam.mjs --check  # exit 1 if docs/drumam/index.html is out of date
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(__dirname, '..');

const templatePath = path.join(root, 'drumam/src/index.template.html');
const jsPath = path.join(root, 'drumam/src/drumam.js');
const outPath = path.join(root, 'docs/drumam/index.html');

const template = fs.readFileSync(templatePath, 'utf8');
const js = fs.readFileSync(jsPath, 'utf8');
const marker = '// __DRUMAM_JS__';

if (!template.includes(marker)) {
  console.error(`Missing ${marker} in ${templatePath}`);
  process.exit(1);
}

const built = template.replace(marker, () => js);

if (process.argv.includes('--check')) {
  const MAX_BYTES = 500_000;
  const current = fs.existsSync(outPath) ? fs.readFileSync(outPath, 'utf8') : '';
  if (current !== built) {
    console.error(`OUT OF DATE: ${outPath} does not match drumam/src/* (run: node scripts/build_drumam.mjs)`);
    process.exit(1);
  }
  if (built.length > MAX_BYTES) {
    console.error(`BLOAT: ${outPath} is ${built.length} bytes (limit ${MAX_BYTES})`);
    process.exit(1);
  }
  console.log(`OK: ${outPath} is up to date (${built.length} bytes, limit ${MAX_BYTES})`);
} else {
  fs.writeFileSync(outPath, built, 'utf8');
  console.log(`Built ${outPath} (${built.length} bytes)`);
}

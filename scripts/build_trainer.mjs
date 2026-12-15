#!/usr/bin/env node
/**
 * Build docs/drumam/samasa_trainer.html from drumam/src/samasa_trainer.template.html + drumam/src/trainer_data.js.
 * Usage:
 *   node scripts/build_trainer.mjs          # write docs/drumam/samasa_trainer.html
 *   node scripts/build_trainer.mjs --check  # exit 1 if docs/drumam/samasa_trainer.html is out of date
 *
 * Mirror of scripts/build_drumam.mjs (GTD row ZLH, retro 15-12-2026): the
 * trainer page used to be rebuilt by manual marker replacement, so
 * trainer_data.js <-> page drift was unguarded. The page on disk was
 * verified byte-equal to template.replace(marker, data) before this
 * builder landed, so --check is green on the pre-builder tree.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(__dirname, '..');

const templatePath = path.join(root, 'drumam/src/samasa_trainer.template.html');
const jsPath = path.join(root, 'drumam/src/trainer_data.js');
const outPath = path.join(root, 'docs/drumam/samasa_trainer.html');

const template = fs.readFileSync(templatePath, 'utf8');
const js = fs.readFileSync(jsPath, 'utf8');
const marker = '// __TRAINER_DATA__';

if (!template.includes(marker)) {
  console.error(`Missing ${marker} in ${templatePath}`);
  process.exit(1);
}

const built = template.replace(marker, () => js);

if (process.argv.includes('--check')) {
  const MAX_BYTES = 500_000;
  const current = fs.existsSync(outPath) ? fs.readFileSync(outPath, 'utf8') : '';
  if (current !== built) {
    console.error(`OUT OF DATE: ${outPath} does not match drumam/src/* (run: node scripts/build_trainer.mjs)`);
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

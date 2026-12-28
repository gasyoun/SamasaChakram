#!/usr/bin/env node
/**
 * Build both drumam pages (single builder since GTD ZLP, issue #165; the
 * duplicate scripts/build_trainer.mjs was retired — its target lives here
 * as TARGETS[1], same template/data/marker and byte-identical output):
 *   - docs/drumam/index.html          from index.template.html + drumam.js
 *                                     + attested_splits.js + mw_slot_mates.js
 *                                     + w12_mw_lexicon.js
 *   - docs/drumam/samasa_trainer.html from samasa_trainer.template.html
 *                                     + trainer_data.js
 * Usage:
 *   node scripts/build_drumam.mjs          # write both pages
 *   node scripts/build_drumam.mjs --check  # exit 1 if either page is out of date
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(__dirname, '..');

function compactM3Bank(bankPath) {
  const raw = JSON.parse(fs.readFileSync(bankPath, 'utf8'));
  // Publish only approved cards and labelled previews. All queues share this projection.
  const eligible = raw.tasks.filter(t =>
    t.review?.status === 'approved' || t.review?.status === 'mined_awaiting_review');
  const compactTasks = eligible.map((t) => ({
    id: t.id,
    split_role: t.split_role,
    taxonomy_key: t.taxonomy_key,
    compound_class: t.compound_class,
    surface_form: t.surface_form,
    lemma_iast: t.lemma_iast,
    devanagari: t.devanagari,
    citation: {
      source_pool: t.citation.source_pool,
      edition: t.citation.edition,
      locus: t.citation.locus,
      quote_scope: t.citation.quote_scope,
      url: t.citation.url,
      mw_url: t.citation.mw_url,
      pw_url: t.citation.pw_url,
      mw_l: t.citation.mw_l,
      pw_l: t.citation.pw_l,
      ru_translation_with_blank: t.citation.ru_translation_with_blank,
    },
    steps: t.steps,
    full_analysis: {
      brackets: t.full_analysis.brackets,
      vigraha_canonical: t.full_analysis.vigraha_canonical,
      vigraha_optional_pronoun: t.full_analysis.vigraha_optional_pronoun,
      translation_ru: t.full_analysis.translation_ru,
    },
    scientific_commentary: {
      pedagogical_note_ru: t.scientific_commentary.pedagogical_note_ru,
      panini_sutras: t.scientific_commentary.panini_sutras,
      alternatives: t.scientific_commentary.alternatives,
    },
    review: { status: t.review.status },
  }));
  return `const M3_CORE8_TASKS = ${JSON.stringify(compactTasks)};\nconst M3_ADVANCED_DEFERRED = ${JSON.stringify(raw.advanced_candidates || [])};`;
}

const TARGETS = [
  {
    templatePath: path.join(root, 'drumam/src/index.template.html'),
    jsPath: path.join(root, 'drumam/src/drumam.js'),
    outPath: path.join(root, 'docs/drumam/index.html'),
    marker: '// __DRUMAM_JS__',
    extras: [
      { marker: '// __ATTESTED_SPLITS__', path: path.join(root, 'drumam/src/attested_splits.js') },
      { marker: '// __MW_SLOT_MATES__', path: path.join(root, 'drumam/src/mw_slot_mates.js') },
      { marker: '// __W12_MW_LEXICON__', path: path.join(root, 'drumam/src/w12_mw_lexicon.js') },
    ],
  },
  {
    templatePath: path.join(root, 'drumam/src/samasa_trainer.template.html'),
    jsPath: path.join(root, 'drumam/src/trainer_data.js'),
    outPath: path.join(root, 'docs/drumam/samasa_trainer.html'),
    marker: '// __TRAINER_DATA__',
    extras: [
      { marker: '// __M3_CORE8_BANK__', path: path.join(root, 'drumam/src/m3_core8_bank.json'), transform: compactM3Bank },
    ],
  },
];

const isCheck = process.argv.includes('--check');
const MAX_BYTES = 500_000;

for (const { templatePath, jsPath, outPath, marker, extras = [] } of TARGETS) {
  const template = fs.readFileSync(templatePath, 'utf8');
  const js = fs.readFileSync(jsPath, 'utf8');

  if (!template.includes(marker)) {
    console.error(`Missing ${marker} in ${templatePath}`);
    process.exit(1);
  }

  let built = template.replace(marker, () => js);
  for (const extra of extras) {
    if (!template.includes(extra.marker)) {
      console.error(`Missing ${extra.marker} in ${templatePath}`);
      process.exit(1);
    }
    built = built.replace(extra.marker, () => extra.transform ? extra.transform(extra.path) : fs.readFileSync(extra.path, 'utf8'));
  }

  const byteLen = Buffer.byteLength(built, 'utf8');
  if (isCheck) {
    const current = fs.existsSync(outPath) ? fs.readFileSync(outPath, 'utf8') : '';
    if (current !== built) {
      console.error(`OUT OF DATE: ${outPath} does not match drumam/src/* (run: node scripts/build_drumam.mjs)`);
      process.exit(1);
    }
    if (byteLen > MAX_BYTES) {
      console.error(`BLOAT: ${outPath} is ${byteLen} UTF-8 bytes (limit ${MAX_BYTES})`);
      process.exit(1);
    }
    console.log(`OK: ${outPath} is up to date (${byteLen} UTF-8 bytes, limit ${MAX_BYTES})`);
  } else {
    fs.writeFileSync(outPath, built, 'utf8');
    console.log(`Built ${outPath} (${byteLen} UTF-8 bytes)`);
  }
}

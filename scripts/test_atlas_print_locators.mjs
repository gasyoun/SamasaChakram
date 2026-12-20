// node --test scripts/test_atlas_print_locators.mjs
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { test } from 'node:test';
import vm from 'node:vm';

class Element {
  constructor(tag) {
    this.tag = tag;
    this.children = [];
    this.dataset = {};
  }
  append(...children) { this.children.push(...children); }
}

function findLinks(element) {
  return [...(element.tag === 'a' ? [element] : []), ...element.children.flatMap(findLinks)];
}

const config = JSON.parse(await readFile(
  new URL('../samasacakra/atlas_comparisons.json', import.meta.url), 'utf8'));

for (const path of ['../samasacakra/samasacakra-wheel.html', '../docs/index.html']) {
  test(path + ': both source records carry exact print locators', async () => {
    const html = await readFile(new URL(path, import.meta.url), 'utf8');
    const pilot = html.match(/^const STUDENT_ATLAS = (.+);$/m);
    assert.ok(pilot, 'embedded atlas data');
    const { anchor, choices } = JSON.parse(pilot[1]);
    const start = html.indexOf('\nfunction atlasElement(');
    const end = html.indexOf('\nfunction mountAtlas(', start);
    assert.ok(start >= 0 && end > start, 'actual pair renderer');
    const pair = vm.runInNewContext(html.slice(start, end) + '\natlasPair',
      { document: { createElement: tag => new Element(tag) } });

    for (const [choice, choiceSpec] of choices.map((card, i) => [card, config.choices[i]])) {
      const links = findLinks(pair(anchor, choice));
      const lines = [config.anchor.source_line, choiceSpec.source_line];
      assert.equal(links.length, 2);
      for (const [i, link] of links.entries()) {
        assert.equal(link.textContent, 'Учебный пример: запись источника');
        assert.equal(link.href, 'https://github.com/gasyoun/SamasaChakram/blob/' +
          config.source_revision + '/teaching-pack/EXAMPLE_PACK.md#L' + lines[i]);
        assert.equal(link.dataset.printLocator,
          'EXAMPLE_PACK.md#L' + lines[i] + ', рев. ' + config.source_revision);
      }
      assert.notEqual(links[0].dataset.printLocator, links[1].dataset.printLocator);
    }
    const css = html.slice(html.indexOf('@media print {'), html.indexOf('/* --- embedded samāsa quiz'));
    assert.match(css, /a\[data-print-locator\]::after\s*\{[^}]*attr\(data-print-locator\)/);
  });
}

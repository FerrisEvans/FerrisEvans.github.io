import test from 'node:test';
import assert from 'node:assert/strict';
import { fromHtml } from 'hast-util-from-html';
import config from '../../astro.config.mjs';

const { processor, ...options } = config.markdown;
const renderer = await processor.createRenderer(options);
const elements = html => {
  const nodes = [];
  const visit = node => { if (node.type === 'element') nodes.push(node); for (const child of node.children ?? []) visit(child); };
  visit(fromHtml(html, { fragment: true }));
  return nodes;
};
const text = node => node.type === 'text' ? node.value : (node.children ?? []).map(text).join('');
const hasClass = (node, name) => node.properties.className?.includes(name);
const definition = (id, content) => `${content} {#${id}}`;

test('prose and formulas share document-order numbers with forward and repeated references', async () => {
  const result = await renderer.render([
    '先看 [@energy] 与 [@momentum]。',
    '**幂等性**的定义。 {#term}',
    '$$ {#energy}\nE=mc^2\n$$',
    '$$\np = mv\n$$\n{#momentum}',
    '$$资产 = 负债 + 股东权益$$ {#assets}',
    '参见 [@term]、[@energy]、[@momentum] 与 [@assets]。',
  ].join('\n\n'));
  const nodes = elements(result.code);
  assert.deepEqual(
    nodes.filter(node => hasClass(node, 'numbered-reference')).map(node => node.properties.id),
    ['xref-term', 'xref-energy', 'xref-momentum', 'xref-assets'],
  );
  assert.deepEqual(
    nodes.filter(node => hasClass(node, 'reference-number')).map(text),
    ['(1)', '(2)', '(3)', '(4)'],
  );
  const refs = nodes.filter(node => hasClass(node, 'cross-reference'));
  assert.deepEqual(
    refs.map(node => [node.properties.href, text(node)]),
    [
      ['#xref-energy', '(2)'],
      ['#xref-momentum', '(3)'],
      ['#xref-term', '(1)'],
      ['#xref-energy', '(2)'],
      ['#xref-momentum', '(3)'],
      ['#xref-assets', '(4)'],
    ],
  );
  assert(refs.every(node => node.properties.ariaLabel));
  assert.equal(result.metadata.frontmatter.hasMath, true);
  assert(nodes.some(node => hasClass(node, 'katex-display')));
  assert(!nodes.some(node => node.properties.dataFootnoteRef !== undefined), 'numbered references must not become footnotes');
  assert.doesNotMatch(result.code, /\{#|\[\@/);
});

test('reordering changes displayed numbers while stable label destinations survive, and counters reset per document', async () => {
  const block = definition('definition', '目标内容。');
  const outputs = await Promise.all([
    renderer.render(`${block}\n\n[@definition]`),
    renderer.render(`${definition('earlier', '新内容。')}\n\n${block}\n\n[@definition]`),
    renderer.render(`${block}\n\n[@definition]`),
  ]);
  assert.deepEqual(
    outputs.map(output => elements(output.code).filter(node => hasClass(node, 'cross-reference')).map(node => [node.properties.href, text(node)])),
    [[['#xref-definition', '(1)']], [['#xref-definition', '(2)']], [['#xref-definition', '(1)']]],
  );
});

test('invalid numbered targets and dangling references fail the build with actionable labels', async t => {
  t.mock.method(console, 'error', () => {});
  const cases = [
    ['[@missing]', /Unknown numbered reference: missing/],
    [`${definition('same', '一。')}\n\n${definition('same', '二。')}`, /Duplicate numbered label: same/],
    ['{#orphan}', /must follow text or a \$\$ math block/],
    ['{#}', /needs a label/],
    [definition('bad_id', '不合法。'), /needs a label/],
    ['段落 {#first} {#second}', /multiple \{#label\}/],
    ['$$\nE = mc^2\n$$ {#energy}', /opening "\$\$ \{#label\}" line or on the line immediately after "\$\$"/],
    ['$$ {#a} {#b}\nE = mc^2\n$$', /single \{#label\} attribute/],
    ['$$ {#a}\nE = mc^2\n$$\n{#b}', /already has a \{#label\}/],
    ['[@bad_id]', /Use \[@label\]/],
    ['[@]', /Use \[@label\]/],
    ['[^unused]:\n    Definition {#hidden}\n\n[@hidden]', /outside footnote definitions/],
    [`${definition('term', '定义。')}\n\n[See [@term]](https://example.com)`, /outside other links/],
    [`${definition('term', '定义。')}\n\n[See [@term]][external]\n\n[external]: https://example.com`, /outside other links/],
    [`## xref-term\n\n${definition('term', '定义。')}\n\n[@term]`, /destination xref-term must occur exactly once/],
    [`<span id="xref-term">旧锚点</span>\n\n${definition('term', '定义。')}\n\n[@term]`, /destination xref-term must occur exactly once/],
  ];
  for (const [markdown, error] of cases) await assert.rejects(renderer.render(markdown), error);
});

test('code examples, escaped tokens, @handle links, code groups, and footnotes coexist cleanly', async () => {
  const source = [
    '`[@not-a-reference]` 与 `Literal {#not-a-target}`',
    '```markdown\n定义。 {#not-a-target}\n\n参见 [@not-a-reference]。\n```',
    '转义文本 \\[@escaped] 与段落结尾 \\{#escaped}',
    '普通用户链接 [@ferris](https://github.com/FerrisEvans) 保持不变。',
    definition('real', '正文。'),
    '[@real]，补充说明。[^note]',
    '[^note]: 保留脚注。',
    '::: code-group\n\n```js [JS]\nconsole.log(1);\n```\n\n```python [Python]\nprint(1)\n```\n\n:::',
  ].join('\n\n');
  const result = await renderer.render(source);
  const nodes = elements(result.code);
  assert.equal(nodes.filter(node => hasClass(node, 'numbered-reference')).length, 1);
  assert(nodes.some(node => node.tagName === 'code' && text(node) === '[@not-a-reference]'));
  assert(result.code.includes('[@escaped]'));
  assert(result.code.includes('{#escaped}'));
  assert(nodes.some(node => node.tagName === 'a' && node.properties.href === 'https://github.com/FerrisEvans' && text(node) === '@ferris'));
  assert.equal(nodes.filter(node => hasClass(node, 'rehype-code-group')).length, 1);
  assert.equal(nodes.filter(node => node.properties.role === 'tab').length, 2);
  assert(nodes.some(node => node.properties.dataFootnoteRef !== undefined));
});

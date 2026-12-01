import { markdownLocale } from './markdown-locale.mjs';

const labelPattern = /^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$/;
const standaloneTargetPattern = /^\s*\{#([^}]*)\}\s*$/;
const trailingTargetPattern = /[ \t\r\n]*\{#([^}]*)\}\s*$/;
const referenceTokenPattern = /\[@([^\[\]\s]*)\]/g;
const skipReferenceTypes = new Set(['code', 'inlineCode', 'math', 'inlineMath', 'html', 'yaml']);

function validateLabel(id, node, file) {
  if (!id || !labelPattern.test(id)) {
    file.fail('A numbered target needs a label such as {#term-definition}: lowercase letters, digits and hyphens.', node);
  }
}

function unescapedTargetEnd(textNode, source) {
  const match = textNode.value.match(trailingTargetPattern);
  if (!match) return null;
  if (textNode.position?.start?.offset != null && textNode.position?.end?.offset != null) {
    const raw = source.slice(textNode.position.start.offset, textNode.position.end.offset);
    if (/\\\{#[^}]*\}\s*$/.test(raw)) return null;
  }
  return match;
}

function findUnescapedReferences(textNode, source) {
  const value = textNode.value;
  if (!value.includes('[@')) return [];
  const escapedOpenings = new Set();
  if (textNode.position?.start?.offset != null && textNode.position?.end?.offset != null) {
    const raw = source.slice(textNode.position.start.offset, textNode.position.end.offset);
    if (raw.includes('\\')) {
      let cookedIndex = 0;
      for (let i = 0; i < raw.length; i++) {
        if (raw[i] === '\\' && i + 1 < raw.length && /[!"#$%&'()*+,\-./:;<=>?@[\\\]^_`{|}~]/.test(raw[i + 1])) {
          if (raw[i + 1] === '[') escapedOpenings.add(cookedIndex);
          i++;
          cookedIndex++;
          continue;
        }
        cookedIndex++;
      }
    }
  }
  const matches = [];
  for (const match of value.matchAll(referenceTokenPattern)) {
    if (!escapedOpenings.has(match.index)) matches.push(match);
  }
  return matches;
}

/** Parse {#label} block targets and [@label] inline references with page-local numbering. */
export default function remarkCrossReferences() {
  return (tree, file) => {
    const english = markdownLocale(file) === 'en';
    const labels = new Map();
    const targets = [];
    const source = String(file.value ?? '');

    function registerLabel(id, node) {
      validateLabel(id, node, file);
      if (labels.has(id)) file.fail(`Duplicate numbered label: ${id}`, node);
      const number = labels.size + 1;
      const entry = { id, number, anchor: `xref-${id}` };
      labels.set(id, entry);
      return entry;
    }

    function collectTargets(parent, { inFootnote = false } = {}) {
      const children = parent.children;
      if (!Array.isArray(children)) return;

      for (let i = 0; i < children.length; i++) {
        const node = children[i];

        if (node.type === 'math') {
          if (/(?:^|\r?\n)[ \t]*\$\$[ \t]*\{#[^}]*\}/.test(node.value ?? '')) {
            file.fail('Put {#label} on the opening "$$ {#label}" line or on the line immediately after "$$".', node);
          }
          let mathLabel = null;
          if (node.meta && node.meta.includes('{#')) {
            const metaMatch = node.meta.trim().match(/^\{#([^}]*)\}$/);
            if (!metaMatch) file.fail('Math blocks only accept a single {#label} attribute.', node);
            if (inFootnote) file.fail('Put numbered targets in the article body, outside footnote definitions.', node);
            if (!node.value?.trim()) file.fail(`Numbered target ${metaMatch[1]} must contain text or a formula.`, node);
            mathLabel = registerLabel(metaMatch[1], node);
            node.meta = null;
          }

          const next = children[i + 1];
          if (
            next?.type === 'paragraph' &&
            next.children?.length === 1 &&
            next.children[0].type === 'text' &&
            node.position?.end?.line != null &&
            next.position?.start?.line === node.position.end.line + 1
          ) {
            const nextMatch = unescapedTargetEnd(next.children[0], source);
            if (nextMatch && standaloneTargetPattern.test(next.children[0].value)) {
              if (mathLabel) file.fail('Math block already has a {#label}.', next);
              if (inFootnote) file.fail('Put numbered targets in the article body, outside footnote definitions.', next);
              if (!node.value?.trim()) file.fail(`Numbered target ${nextMatch[1]} must contain text or a formula.`, node);
              mathLabel = registerLabel(nextMatch[1], next);
              children.splice(i + 1, 1);
            }
          }

          if (mathLabel) targets.push({ parent, node, entry: mathLabel });
          continue;
        }

        if (node.type === 'paragraph' && node.children?.length) {
          const last = node.children.at(-1);
          if (last.type === 'text') {
            const match = unescapedTargetEnd(last, source);
            if (match) {
              if (inFootnote) file.fail('Put numbered targets in the article body, outside footnote definitions.', node);
              const id = match[1];
              if (node.children.length === 1 && standaloneTargetPattern.test(last.value)) {
                validateLabel(id, node, file);
                file.fail(`Numbered target ${id} must follow text or a $$ math block.`, node);
              }
              validateLabel(id, node, file);
              const remaining = last.value.slice(0, match.index);
              if (remaining === '') node.children.pop();
              else node.children[node.children.length - 1] = { ...last, value: remaining, position: undefined };

              const newLast = node.children.at(-1);
              if (newLast?.type === 'text' && trailingTargetPattern.test(newLast.value)) {
                file.fail('Numbered targets cannot attach multiple {#label} attributes to one block.', node);
              }
              if (!node.children.length) {
                file.fail(`Numbered target ${id} must contain text or a formula.`, node);
              }
              const entry = registerLabel(id, node);
              targets.push({ parent, node, entry });
              continue;
            }
          }
        }

        if (skipReferenceTypes.has(node.type) || node.type === 'heading') continue;
        collectTargets(node, { inFootnote: inFootnote || node.type === 'footnoteDefinition' });
      }
    }

    collectTargets(tree);
    file.data.crossReferenceTargets = [...labels.values()].map((target) => target.anchor);

    function replaceReferences(parent, { inLink = false } = {}) {
      const children = parent.children;
      if (!Array.isArray(children)) return;

      for (let i = 0; i < children.length; i++) {
        const node = children[i];
        if (skipReferenceTypes.has(node.type)) continue;

        if (node.type === 'linkReference' && node.identifier?.startsWith('@')) {
          if (inLink) file.fail('Put [@label] outside other links; it creates its own numbered link.', node);
          const id = node.identifier.slice(1);
          if (!labelPattern.test(id)) {
            file.fail('Use [@label] with lowercase letters, digits and hyphens to refer to a numbered target.', node);
          }
          const target = labels.get(id);
          if (!target) file.fail(`Unknown numbered reference: ${id}. Add {#${id}} or correct the label.`, node);
          children[i] = {
            type: 'link',
            url: `#${target.anchor}`,
            data: {
              hProperties: {
                className: ['cross-reference'],
                ariaLabel: english ? `See reference ${target.number}` : `参见编号 ${target.number}`,
              },
            },
            children: [{ type: 'text', value: `(${target.number})` }],
          };
          continue;
        }

        if (node.type === 'text') {
          const matches = findUnescapedReferences(node, source);
          if (!matches.length) continue;
          if (inLink) file.fail('Put [@label] outside other links; it creates its own numbered link.', node);

          const replacement = [];
          let cursor = 0;
          for (const match of matches) {
            const id = match[1];
            if (!labelPattern.test(id)) {
              file.fail('Use [@label] with lowercase letters, digits and hyphens to refer to a numbered target.', node);
            }
            const target = labels.get(id);
            if (!target) file.fail(`Unknown numbered reference: ${id}. Add {#${id}} or correct the label.`, node);
            if (match.index > cursor) {
              replacement.push({ type: 'text', value: node.value.slice(cursor, match.index) });
            }
            replacement.push({
              type: 'link',
              url: `#${target.anchor}`,
              data: {
                hProperties: {
                  className: ['cross-reference'],
                  ariaLabel: english ? `See reference ${target.number}` : `参见编号 ${target.number}`,
                },
              },
              children: [{ type: 'text', value: `(${target.number})` }],
            });
            cursor = match.index + match[0].length;
          }
          if (cursor < node.value.length) {
            replacement.push({ type: 'text', value: node.value.slice(cursor) });
          }
          children.splice(i, 1, ...replacement);
          i += replacement.length - 1;
          continue;
        }

        replaceReferences(node, {
          inLink: inLink || node.type === 'link' || node.type === 'linkReference',
        });
      }
    }

    replaceReferences(tree);

    for (const { parent, node, entry } of targets) {
      const index = parent.children.indexOf(node);
      if (index === -1) continue;
      const { number, anchor } = entry;
      parent.children[index] = {
        type: 'blockquote',
        position: node.position,
        data: { hName: 'div', hProperties: { id: anchor, className: ['numbered-reference'], tabIndex: -1 } },
        children: [
          { type: 'blockquote', data: { hName: 'div', hProperties: { className: ['numbered-content'] } }, children: [node] },
          {
            type: 'paragraph',
            data: {
              hName: 'a',
              hProperties: {
                href: `#${anchor}`,
                className: ['reference-number'],
                ariaLabel: english ? `Permalink to reference ${number}` : `编号 ${number} 的永久链接`,
              },
            },
            children: [{ type: 'text', value: `(${number})` }],
          },
        ],
      };
    }
  };
}

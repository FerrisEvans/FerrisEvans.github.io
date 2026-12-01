const MARKER = /^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\][ \t]*/i;

function trimTrailingInlineSpace(nodes) {
  while (nodes.length > 0) {
    const last = nodes.at(-1);
    if (last.type !== 'text') break;
    const trimmed = last.value.replace(/[ \t]+$/, '');
    if (trimmed === '') {
      nodes.pop();
    } else {
      if (trimmed !== last.value) nodes[nodes.length - 1] = { ...last, value: trimmed };
      break;
    }
  }
  return nodes;
}

function hasVisibleContent(nodes) {
  return nodes.some((node) => node.type !== 'text' || node.value.trim() !== '');
}

function splitFirstLine(children) {
  const title = [];
  for (let i = 0; i < children.length; i++) {
    const child = children[i];
    if (child.type === 'text') {
      const breakMatch = child.value.match(/\r?\n/);
      if (breakMatch) {
        const before = child.value.slice(0, breakMatch.index);
        const after = child.value.slice(breakMatch.index + breakMatch[0].length);
        if (before) title.push({ ...child, value: before });
        const body = [
          ...(after ? [{ ...child, value: after }] : []),
          ...children.slice(i + 1),
        ];
        return { title, body };
      }
      title.push(child);
      continue;
    }
    if (child.type === 'element' && child.tagName === 'br') {
      const body = children.slice(i + 1);
      if (body[0]?.type === 'text') {
        const stripped = body[0].value.replace(/^\r?\n/, '');
        if (stripped === '') body.shift();
        else if (stripped !== body[0].value) body[0] = { ...body[0], value: stripped };
      }
      return { title, body };
    }
    title.push(child);
  }
  return { title, body: [] };
}

function transform(blockquote) {
  const firstElement = blockquote.children?.find((c) => c.type === 'element');
  if (!firstElement || firstElement.tagName !== 'p') return;
  const firstChild = firstElement.children?.[0];
  if (firstChild?.type !== 'text') return;
  const match = firstChild.value.match(MARKER);
  if (!match) return;

  const label = match[1].toUpperCase();
  const type = label.toLowerCase();
  const restFirstText = firstChild.value.slice(match[0].length);
  const remaining = [
    ...(restFirstText ? [{ ...firstChild, value: restFirstText }] : []),
    ...firstElement.children.slice(1),
  ];

  const { title, body } = splitFirstLine(remaining);
  trimTrailingInlineSpace(title);

  if (hasVisibleContent(body)) {
    firstElement.children = body;
  } else {
    const pIndex = blockquote.children.indexOf(firstElement);
    blockquote.children.splice(pIndex, 1);
    if (blockquote.children[pIndex]?.type === 'text' && blockquote.children[pIndex].value === '\n') {
      blockquote.children.splice(pIndex, 1);
    }
  }

  const resolvedTitle = hasVisibleContent(title)
    ? (title.length === 1 && title[0].type === 'text'
      ? title
      : [{ type: 'element', tagName: 'span', properties: {}, children: title }])
    : [{ type: 'text', value: label }];

  const cls = blockquote.properties.className ?? [];
  blockquote.properties.className = ['markdown-alert', `markdown-alert-${type}`, ...cls];
  blockquote.children.unshift({
    type: 'element',
    tagName: 'p',
    properties: { className: ['markdown-alert-title'] },
    children: resolvedTitle,
  });
}

function visit(node) {
  if (node.type === 'element' && node.tagName === 'blockquote') {
    transform(node);
  }
  for (const child of node.children ?? []) visit(child);
}

export default function rehypeGithubAlerts() {
  return (tree) => visit(tree);
}

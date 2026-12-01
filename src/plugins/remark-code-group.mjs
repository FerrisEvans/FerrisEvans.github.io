import remarkCodeGroupBase from 'rehype-code-group/remark';

const labelMetaPattern = /(?:^|\s)\[([^\]]+)\](?:\s|$)/;

function paragraphText(node) {
  return node.type === 'paragraph' && node.children?.length === 1 && node.children[0].type === 'text'
    ? node.children[0].value.trim()
    : undefined;
}

/** Support VitePress-style ::: code-group fences with optional [Label] metadata and language fallback. */
export default function remarkCodeGroup() {
  const baseTransform = remarkCodeGroupBase();

  return (tree, file) => {
    function prepare(parent) {
      const children = parent.children;
      if (!Array.isArray(children)) return;

      for (let i = 0; i < children.length; i++) {
        const child = children[i];
        const text = paragraphText(child);
        if (text !== '::: code-group' && text !== ':::code-group') {
          if (child.children) prepare(child);
          continue;
        }

        if (text === ':::code-group') {
          child.children = [{ type: 'text', value: '::: code-group' }];
        }

        let endIndex = i + 1;
        while (endIndex < children.length && paragraphText(children[endIndex]) !== ':::') {
          endIndex++;
        }
        if (endIndex >= children.length) {
          file.fail('Unclosed ::: code-group; add a closing ::: line.', child);
        }

        const blocks = children.slice(i + 1, endIndex);
        if (blocks.length === 0 || blocks.some((node) => node.type !== 'code')) {
          file.fail('::: code-group must contain one or more fenced code blocks.', child);
        }

        for (const block of blocks) {
          const meta = block.meta?.trim() ?? '';
          if (!labelMetaPattern.test(meta)) {
            const fallback = block.lang?.trim() || 'code';
            block.meta = meta ? `${meta} [${fallback}]` : `[${fallback}]`;
          }
        }

        i = endIndex;
      }
    }

    prepare(tree);
    baseTransform(tree, file);
  };
}

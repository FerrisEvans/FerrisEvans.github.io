---
title: Writing on This Site
description: Article publishing workflow and the Markdown syntax and site extensions supported by the rendering pipeline.
locale: en
---

This page summarizes how posts are organized, previewed, and published on this site, along with every Markdown feature and site extension supported by the rendering pipeline.

## Publishing workflow

### Files and frontmatter

Chinese and English articles live in `posts/zh/` and `posts/en/` and are paired by a shared `key` (for example, `key: my-note` produces `/zh/posts/my-note/` and `/en/posts/my-note/`). The article language is inferred automatically from its folder. Shared images belong in `posts/img/` and are referenced from either language with `../img/<filename>`.

```yaml
---
title: My new note
description: Summarize the article in one sentence.
date: 2026-11-04
category: writing
tags: [markdown]
key: my-note
draft: true
---
```

| Field | Required | Purpose |
| --- | --- | --- |
| `title` | Yes | Main page heading (rendered as the sole `h1`; start body headings at `##`) and list title |
| `date` | Yes | Display date and archive sort order; does not schedule publication |
| `category` | Yes | Category ID using lowercase letters, digits, and hyphens (for example, `travel-notes`) |
| `key` | Yes | Stable, case-sensitive route identifier shared by Chinese and English versions |
| `description` | No | List summary and meta description |
| `tags` | No | Tag array (may include Chinese); empty when omitted |
| `subcategory` | No | Subcategory ID following the same naming rule as `category` |
| `updatedDate` | No | Date of the latest substantive revision |
| `pin` | No | Home-page pin flag; defaults to `false` |
| `draft` | No | Draft flag; defaults to `false` |

### Drafts and deployment

Local preview requires Node.js 22.23.4 or later. Run commands from the project root:

1. Set `draft: true` in the frontmatter (a draft may start in a single language) and run `npm run dev`.
2. Open **Drafts** in the navigation bar to verify layout and interactive behavior.
3. Complete both Chinese and English files with the same `key`, then remove `draft: true` or set it to `false`.
4. Push or merge to `main` to deploy. Production builds exclude drafts and regenerate the home page, categories, tags, archives, RSS feed, sitemap, and full-text search index automatically; published articles must have non-draft versions in both languages or the build fails.

## Markdown syntax and site dialect

Markdown support is grouped into four portability layers so you can see what transfers cleanly to other platforms:

| Layer | Supported on this site | Portability |
| --- | --- | --- |
| CommonMark basics | Headings, emphasis, lists, quotes, thematic breaks, links, images, fenced code blocks | Broadly portable |
| Formal GFM extensions | Tables, task lists, strikethrough, bare autolinks | Requires GFM |
| Embedded HTML | `<kbd>`, `<sub>`, `<sup>`, `<details>` | Depends on allowed HTML tags |
| Site plugins and rendering enhancements | Footnotes, alerts, math and numbered cross-references, tabbed code groups, heading anchors and ToC | Requires matching plugins |

Every **Result** below is rendered live by the same pipeline used for articles.

### CommonMark basics

#### Text, lists, quotes, and links

Internal links may omit the language prefix (such as `/about/`); the build prepends the current locale automatically.

**Syntax**

```markdown
Choose **Save**, then call `save()`. This is *emphasis*; write a literal asterisk as \*.

1. Prepare the input.
2. Run the experiment.

- Record observations.
- Keep failure cases.

> This quotation demonstrates ordinary blockquote formatting.

Internal link example: [Back to About](/about/)
```

**Result**

Choose **Save**, then call `save()`. This is *emphasis*; write a literal asterisk as \*.

1. Prepare the input.
2. Run the experiment.

- Record observations.
- Keep failure cases.

> This quotation demonstrates ordinary blockquote formatting.

Internal link example: [Back to About](/about/)

#### Thematic breaks

Place three or more `-` (or `*` or `_`) on their own line with blank lines above and below so the line is not parsed as a setext heading underline.

**Syntax**

```markdown
First, record the experimental results.

---

Then discuss where those results apply.
```

**Result**

First, record the experimental results.

---

Then discuss where those results apply.

#### Images and flowcharts

A standalone image renders its `alt` text as a figure caption and enables click-to-zoom preview. Mermaid is not enabled; include flowcharts as ordinary images.

**Syntax**

```markdown
![RAG workflow connecting query rewriting, retrieval, and answer generation](../img/rag.jpeg)
```

**Result**

![RAG workflow connecting query rewriting, retrieval, and answer generation](../img/guide-rag.jpeg)

Diagram adapted from LangChain’s [RAG From Scratch tutorial](https://github.com/langchain-ai/rag-from-scratch/blob/main/rag_from_scratch_1_to_4.ipynb).

#### Fenced code blocks

Wrap code in triple backticks with a language identifier (use four backticks when the snippet itself contains triple backticks). Code blocks include light/dark syntax highlighting, line numbers, and a copy button that copies source lines without line numbers.

**Syntax**

````markdown
```python
def double(value):
    return value * 2
```
````

**Result**

```python
def double(value):
    return value * 2
```

### Formal GFM extensions

#### Tables and column alignment

Colons on the header separator row control left, center, and right alignment; escape literal pipes inside cells as `\|`. Wide tables are wrapped in a horizontally scrollable region—press <kbd>Tab</kbd> to focus the table, then scroll with the Left and Right arrow keys.

**Syntax**

```markdown
| Approach | Status | Time (ms) |
| :--- | :---: | ---: |
| Sequential read | Complete | 24 |
| Cached read | Complete | 8 |
| `A\|B` | Pending verification | Not measured |
```

**Result**

| Approach | Status | Time (ms) |
| :--- | :---: | ---: |
| Sequential read | Complete | 24 |
| Cached read | Complete | 8 |
| `A\|B` | Pending verification | Not measured |

#### Task lists, strikethrough, and bare links

Task list checkboxes are read-only and reflect the Markdown source. Descriptive links are generally preferred in prose, though bare URLs and email addresses are also linked automatically.

**Syntax**

```markdown
- [x] Create a minimal example.
- [ ] Add edge cases.

~~Old approach: recalculate every time.~~ New approach: reuse verified results.

Project URL: https://example.com | Contact: writer@example.com
```

**Result**

- [x] Create a minimal example.
- [ ] Add edge cases.

~~Old approach: recalculate every time.~~ New approach: reuse verified results.

Project URL: https://example.com | Contact: writer@example.com

### Embedded HTML

#### Keycaps, subscripts, and superscripts

`<kbd>` renders a visual keycap without binding keyboard shortcuts; `<sub>` and `<sup>` format chemical formulas, indices, and exponents.

**Syntax**

```html
Save: <kbd>Ctrl</kbd> + <kbd>S</kbd> (macOS: <kbd>⌘</kbd> + <kbd>S</kbd>).

The chemical formula for water is H<sub>2</sub>O; a square can be written as x<sup>2</sup>.
```

**Result**

Save: <kbd>Ctrl</kbd> + <kbd>S</kbd> (macOS: <kbd>⌘</kbd> + <kbd>S</kbd>).

The chemical formula for water is H<sub>2</sub>O; a square can be written as x<sup>2</sup>.

#### Disclosure blocks

Use native `<details>` and `<summary>` elements with blank lines around the inner Markdown body; expanding and collapsing works without JavaScript.

**Syntax**

```markdown
<details>
<summary>View the derivation</summary>

First confirm the **input conditions**, then derive the result.

- List the known quantities.
- Check the boundary conditions.

</details>
```

**Result**

<details>
<summary>View the derivation</summary>

First confirm the **input conditions**, then derive the result.

- List the known quantities.
- Check the boundary conditions.

</details>

### Site plugins and rendering enhancements

The features below rely on plugins in this site’s build pipeline outside standard GFM.

#### Footnotes

Powered by `remark-gfm`. Reference a note inline with `[^id]` and define `[^id]: ...` nearby or at the end of the file; notes are numbered automatically and collected at the bottom with return links.

**Syntax**

```markdown
Run a minimal example first, then add features gradually.[^small-example]

[^small-example]: A minimal example keeps only the nodes and code needed to reproduce the issue.
```

**Result**

Run a minimal example first, then add features gradually.[^small-example]

#### Alerts

Uses GitHub’s alert syntax with five supported types: `NOTE`, `TIP`, `IMPORTANT`, `WARNING`, and `CAUTION` (`INFO` and `ERROR` are not supported). Add text after `[!TYPE]` on the same line to set a custom title; when omitted, the uppercase type name is shown.

**Syntax**

```markdown
> [!NOTE]
> Additional information: this example uses the Godot 4 node lifecycle.

> [!TIP] Minimal runnable example
> Start with the smallest example that runs.

> [!IMPORTANT]
> First attach the script to a node in the scene.

> [!WARNING]
> Changing a shared resource affects every instance that uses it.

> [!CAUTION]
> Before deleting files, confirm that you have a backup.
```

**Result**

> [!NOTE]
> Additional information: this example uses the Godot 4 node lifecycle.

> [!TIP] Minimal runnable example
> Start with the smallest example that runs.

> [!IMPORTANT]
> First attach the script to a node in the scene.

> [!WARNING]
> Changing a shared resource affects every instance that uses it.

> [!CAUTION]
> Before deleting files, confirm that you have a backup.

#### Math and numbered cross-references

Math is rendered at build time with `remark-math` and KaTeX: wrap inline expressions in `$...$` and display equations in standalone `$$` fences. Styles load automatically when math is present, while `$` inside code blocks stays literal.

Definitions, claims, and equations share one `{#id}` + `[@id]` cross-reference system:

- **Mark a target**: append `{#id}` to the end of a paragraph or single-line formula, or put `{#id}` on the opening `$$ {#id}` fence (or on the line immediately after `$$`) for multiline equations. Identifiers start with a lowercase letter and may contain digits and hyphens (such as `idempotency` or `energy-law`).
- **Reference a target**: write `[@id]` anywhere in prose (mirroring footnote syntax `[^id]`). Targets stay in place with right-aligned `(1)`, `(2)` permalinks numbered in document order; duplicate or missing labels fail the build.

**Syntax**

```markdown
Average speed is written as $v = \frac{d}{t}$.

**Idempotency**: repeating an operation on the same object produces the same final state as performing it once. {#idempotency}

$$ {#energy}
E = mc^2
$$

Here, $E$ is energy, $m$ is mass, and $c$ is the speed of light in a vacuum. Later prose can refer back to the definition of idempotency [@idempotency] and the mass–energy equation [@energy].
```

**Result**

Average speed is written as $v = \frac{d}{t}$.

**Idempotency**: repeating an operation on the same object produces the same final state as performing it once. {#idempotency}

$$ {#energy}
E = mc^2
$$

Here, $E$ is energy, $m$ is mass, and $c$ is the speed of light in a vacuum. Later prose can refer back to the definition of idempotency [@idempotency] and the mass–energy equation [@energy].

#### Tabbed code groups

Powered by `rehype-code-group` for showing equivalent implementations side by side (do not split sequential steps across tabs). Wrap fenced blocks in `::: code-group` and add `[Label]` after each fence language; when `[Label]` is omitted, the fence language name is used.

Focus the tab bar to switch with the Left/Right arrow keys, <kbd>Home</kbd>, and <kbd>End</kbd>. The copy button copies only the active tab, and disabling JavaScript leaves all panels expanded in sequence.

**Syntax**

````markdown
::: code-group

```gdscript [GDScript]
extends Node

func _ready():
    print("Hello, Godot!")
```

```csharp [C#]
using Godot;

public partial class Hello : Node
{
    public override void _Ready()
    {
        GD.Print("Hello, Godot!");
    }
}
```

:::
````

**Result**

::: code-group

```gdscript [GDScript]
extends Node

func _ready():
    print("Hello, Godot!")
```

```csharp [C#]
using Godot;

public partial class Hello : Node
{
    public override void _Ready()
    {
        GD.Print("Hello, Godot!");
    }
}
```

:::

#### Heading anchors and table of contents

All headings receive automatic anchor IDs at build time (duplicate headings receive suffixes, so copy the resolved anchor URL when sharing), and `##` and `###` headings populate the desktop and mobile table of contents automatically.

**Syntax**

```markdown
[Jump to the anchor example](#anchor-example)

##### Anchor example

This is the link destination.
```

**Result**

[Jump to the anchor example](#anchor-example)

##### Anchor example

This is the link destination.

## References

- [CommonMark Specification](https://spec.commonmark.org/): core syntax for paragraphs, lists, blockquotes, links, images, and fenced code blocks.
- [GitHub Flavored Markdown (GFM) Spec](https://github.github.com/gfm/) and [remark-gfm](https://github.com/remarkjs/remark-gfm): tables, task lists, strikethrough, autolinks, and footnotes.
- [KaTeX Supported Functions](https://katex.org/docs/supported.html) and [remark-math](https://github.com/remarkjs/remark-math): supported LaTeX math notation.
- [rehype-code-group](https://github.com/ITZSHOAIB/rehype-code-group): accessible tabbed code groups.

[^small-example]: A minimal example keeps only the nodes and code needed to reproduce the issue.

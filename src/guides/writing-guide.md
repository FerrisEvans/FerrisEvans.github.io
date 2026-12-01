---
title: 本站写作指南
description: 博文发布流程，以及本站渲染管线支持的 Markdown 语法与扩展方言。
locale: zh
---

本页汇总本站博文的目录约定、草稿预览与发布流程，以及当前渲染管线实际支持的 Markdown 语法与扩展写法。

## 发布流程

### 文件路径与 Frontmatter

中英文文章分别存放在 `posts/zh/` 和 `posts/en/`，通过相同的 `key` 绑定双语版本（例如 `key: my-note` 会生成 `/zh/posts/my-note/` 与 `/en/posts/my-note/`），文章语言由所在目录自动推导。共用插图统一放在 `posts/img/`，正文中以 `../img/<文件名>` 引用。

```yaml
---
title: 我的新笔记
description: 用一句话概括文章主题。
date: 2026-11-04
category: writing
tags: [markdown]
key: my-note
draft: true
---
```

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `title` | 是 | 页面主标题（渲染为唯一的 `h1`，正文中请从 `##` 开始写）与列表标题 |
| `date` | 是 | 展示日期与归档排序依据，不触发定时发布 |
| `category` | 是 | 分类标识，使用小写英文字母、数字和连字符（如 `travel-notes`） |
| `key` | 是 | 中英文共享的稳定路由标识，区分大小写 |
| `description` | 否 | 列表摘要与页面元描述 |
| `tags` | 否 | 标签数组，可直接写中文；省略时为空 |
| `subcategory` | 否 | 子分类标识，命名规则同 `category` |
| `updatedDate` | 否 | 实质性修订日期 |
| `pin` | 否 | 首页置顶标记，默认 `false` |
| `draft` | 否 | 草稿标记，默认 `false` |

### 草稿预览与上线

本地预览需要 Node.js 22.23.4 及以上版本，在项目根目录执行：

1. 在 Frontmatter 中设置 `draft: true`（草稿阶段可先写单语版本），运行 `npm run dev`。
2. 在导航栏打开**草稿**页，检查排版与交互效果。
3. 补齐同 `key` 的中英文两份文件，删除 `draft: true` 或将其设为 `false`。
4. 推送或合并至 `main` 分支触发部署。生产构建会自动过滤草稿，并同步生成首页、分类、标签、归档、RSS、站点地图与全文检索索引；已发布文章必须同时具备中英文非草稿版本，否则构建会报错拦截。

## Markdown 语法与本站方言

本站渲染能力按可移植性分为四个层次，迁移文章到其他平台时可据此判断兼容范围：

| 层次 | 本站支持内容 | 跨平台可移植性 |
| --- | --- | --- |
| CommonMark 基础 | 标题、强调、列表、引用、分隔线、链接、图片、围栏代码块 | 通用性最好 |
| GFM 正式扩展 | 表格、任务列表、删除线、裸链接 | 需支持 GFM |
| 内嵌 HTML | `<kbd>`、`<sub>`、`<sup>`、`<details>` | 取决于目标平台允许的标签 |
| 本站插件与渲染增强 | 脚注、提示块、数学公式与编号引用、多标签代码组、标题锚点与目录 | 需对应渲染插件支持 |

以下所有“效果”均由本站同一套 Markdown 管线实时渲染生成。

### CommonMark 基础

#### 文本、列表、引用与链接

站内链接可直接写省略语言前缀的根路径（如 `/about/`），构建时会自动补全当前语言前缀。

**写法**

```markdown
选择 **保存**，再调用 `save()`。This is *emphasis*，星号本身写成 \*。

1. 准备输入。
2. 运行实验。

- 记录结果。
- 保留失败案例。

> 这是一段用于演示排版的普通引用。

站内链接示例：[返回关于作者](/about/)
```

**效果**

选择 **保存**，再调用 `save()`。This is *emphasis*，星号本身写成 \*。

1. 准备输入。
2. 运行实验。

- 记录结果。
- 保留失败案例。

> 这是一段用于演示排版的普通引用。

站内链接示例：[返回关于作者](/about/)

#### 分隔线

单独成行写三个及以上 `-`（或 `*`、`_`），前后各留空行，避免紧贴上文时被解析为二级标题。

**写法**

```markdown
先记录实验结果。

---

再讨论结果的适用范围。
```

**效果**

先记录实验结果。

---

再讨论结果的适用范围。

#### 图片与流程图

独立成段的图片会自动将 `alt` 文本渲染为底部图注，并支持点击放大预览。本站未启用 Mermaid，流程图同样以普通图片引入。

**写法**

```markdown
![RAG 流程：查询改写连接检索与答案生成](../img/rag.jpeg)
```

**效果**

![RAG 流程：查询改写连接检索与答案生成](./img/guide-rag.jpeg)

图示改绘自 LangChain 的 [RAG From Scratch 教程](https://github.com/langchain-ai/rag-from-scratch/blob/main/rag_from_scratch_1_to_4.ipynb)。

#### 围栏代码块

用三个反引号包围代码并注明语言（若代码内容本身包含三个反引号，外层改用四个反引号）。代码块自带明暗双主题高亮、行号与复制按钮，复制内容不含行号。

**写法**

````markdown
```python
def double(value):
    return value * 2
```
````

**效果**

```python
def double(value):
    return value * 2
```

### GFM 正式扩展

#### 表格与列对齐

表头分隔行用冒号控制左、中、右对齐，单元格内的字面竖线需转义为 `\|`。超宽表格会自动包裹为可横向滚动区域，支持 <kbd>Tab</kbd> 聚焦后用左右方向键滚动。

**写法**

```markdown
| 方案 | 状态 | 用时（ms） |
| :--- | :---: | ---: |
| 顺序读取 | 已完成 | 24 |
| 缓存读取 | 已完成 | 8 |
| `A\|B` | 待验证 | 未测量 |
```

**效果**

| 方案 | 状态 | 用时（ms） |
| :--- | :---: | ---: |
| 顺序读取 | 已完成 | 24 |
| 缓存读取 | 已完成 | 8 |
| `A\|B` | 待验证 | 未测量 |

#### 任务列表、删除线与裸链接

任务列表复选框为只读展示，状态由源码决定；正文中一般优先使用带描述文字的链接，裸 URL 与邮箱也会自动转为链接。

**写法**

```markdown
- [x] 创建最小示例。
- [ ] 添加边界条件。

~~旧方案：每次重新计算。~~ 新方案：复用已验证的结果。

项目地址：https://example.com ｜ 联系邮箱：writer@example.com
```

**效果**

- [x] 创建最小示例。
- [ ] 添加边界条件。

~~旧方案：每次重新计算。~~ 新方案：复用已验证的结果。

项目地址：https://example.com ｜ 联系邮箱：writer@example.com

### 内嵌 HTML

#### 键帽与上下标

`<kbd>` 仅渲染按键外观，不绑定页面快捷键；`<sub>` 与 `<sup>` 用于化学式、角标或幂次。

**写法**

```html
保存：<kbd>Ctrl</kbd> + <kbd>S</kbd>（macOS：<kbd>⌘</kbd> + <kbd>S</kbd>）。

水的化学式是 H<sub>2</sub>O；平方可写作 x<sup>2</sup>。
```

**效果**

保存：<kbd>Ctrl</kbd> + <kbd>S</kbd>（macOS：<kbd>⌘</kbd> + <kbd>S</kbd>）。

水的化学式是 H<sub>2</sub>O；平方可写作 x<sup>2</sup>。

#### 折叠面板

使用原生 `<details>` 与 `<summary>`，HTML 标签与内部 Markdown 正文之间需留空行；无需 JavaScript 即可展开收起。

**写法**

```markdown
<details>
<summary>查看推导思路</summary>

先确认**输入条件**，再推导结果。

- 写出已知量。
- 检查边界条件。

</details>
```

**效果**

<details>
<summary>查看推导思路</summary>

先确认**输入条件**，再推导结果。

- 写出已知量。
- 检查边界条件。

</details>

### 本站插件与渲染增强

以下特性依赖本站构建管线扩展，不属于标准 GFM 语法。

#### 脚注

由 `remark-gfm` 提供支持。正文中使用 `[^标识]`，在文末或就近位置给出 `[^标识]: 说明`；构建时自动按序编号并在文末汇总，提供双向跳转链接。

**写法**

```markdown
先运行最小示例，再逐步增加功能。[^small-example]

[^small-example]: 最小示例只保留重现问题所需的节点和代码。
```

**效果**

先运行最小示例，再逐步增加功能。[^small-example]

#### 提示块

采用 GitHub Alerts 语法，支持 `NOTE`、`TIP`、`IMPORTANT`、`WARNING`、`CAUTION` 五种类型（不支持 `INFO`、`ERROR`）。在 `[!TYPE]` 同行后可填写自定义标题；省略标题时默认显示对应的英文类型名。

**写法**

```markdown
> [!NOTE]
> 补充信息：示例使用 Godot 4 的节点生命周期。

> [!TIP] 最小可运行示例
> 先写一个能运行的最小示例。

> [!IMPORTANT]
> 重要前提：先将脚本挂到场景中的节点上。

> [!WARNING]
> 注意：修改共享资源会影响使用它的所有实例。

> [!CAUTION]
> 危险操作：删除文件前，请先确认已有备份。
```

**效果**

> [!NOTE]
> 补充信息：示例使用 Godot 4 的节点生命周期。

> [!TIP] 最小可运行示例
> 先写一个能运行的最小示例。

> [!IMPORTANT]
> 重要前提：先将脚本挂到场景中的节点上。

> [!WARNING]
> 注意：修改共享资源会影响使用它的所有实例。

> [!CAUTION]
> 危险操作：删除文件前，请先确认已有备份。

#### 数学公式与编号引用

数学公式由 `remark-math` 与 KaTeX 在构建期渲染：行内公式用 `$...$`，独立公式块用单独成行的 `$$` 包围；站点会自动检测公式并按需加载样式，代码块内的 `$` 保持原样。

需要为重要定义、结论或公式编号时，共享同一套 `{#标识}` + `[@标识]` 交叉引用语法：

- **标记目标**：普通段落或同行公式在段末添加 `{#标识}`；多行公式块写在起始行 `$$ {#标识}`（或紧跟在结束 `$$` 的下一行）。标识以小写字母开头，可含数字与连字符（如 `idempotency`、`energy-law`）。
- **正文引用**：在文中任意位置写 `[@标识]`（可与脚注 `[^标识]` 对照记忆）。目标会在右侧生成 `(1)`、`(2)` 永久链接，按全篇出现顺序自动编号；重复定义或引用缺失标识会在构建时报错。

**写法**

```markdown
平均速度记作 $v = \frac{d}{t}$。

**幂等性**：对同一对象重复执行某个操作，产生的最终状态与执行一次相同。 {#idempotency}

$$ {#energy}
E = mc^2
$$

其中，$E$ 表示能量，$m$ 表示质量，$c$ 表示真空中的光速。后文可随时回引幂等性定义 [@idempotency] 与质能方程 [@energy]。
```

**效果**

平均速度记作 $v = \frac{d}{t}$。

**幂等性**：对同一对象重复执行某个操作，产生的最终状态与执行一次相同。 {#idempotency}

$$ {#energy}
E = mc^2
$$

其中，$E$ 表示能量，$m$ 表示质量，$c$ 表示真空中的光速。后文可随时回引幂等性定义 [@idempotency] 与质能方程 [@energy]。

#### 多标签代码组

由 `rehype-code-group` 提供，用于并列展示同一任务的不同语言或工具实现（请勿把前后衔接的步骤拆进互斥标签）。用 `::: code-group` 包住多个围栏代码块，在语言名后用 `[标签]` 指定标签文字；省略 `[标签]` 时默认显示代码块语言名。

聚焦标签栏后可用左右方向键、<kbd>Home</kbd>、<kbd>End</kbd> 切换，复制按钮仅复制当前激活标签的代码；禁用 JavaScript 时所有代码块按顺序完整展开。

**写法**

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

**效果**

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

#### 标题锚点与目录

各级标题在构建时自动生成锚点（同名标题自动附加后缀，分享段落链接时请直接复制地址栏或锚点图标链接），其中 `##` 与 `###` 会自动汇总生成侧边与移动端目录。

**写法**

```markdown
[跳到锚点示例](#锚点示例)

##### 锚点示例

这里是链接跳转的目标位置。
```

**效果**

[跳到锚点示例](#锚点示例)

##### 锚点示例

这里是链接跳转的目标位置。

## 参考资料

- [CommonMark 规范](https://spec.commonmark.org/)：段落、列表、引用、链接、图片与围栏代码块基础语法。
- [GitHub Flavored Markdown (GFM) 规范](https://github.github.com/gfm/) 与 [remark-gfm](https://github.com/remarkjs/remark-gfm)：表格、任务列表、删除线、裸链接与脚注扩展。
- [KaTeX 支持函数列表](https://katex.org/docs/supported.html) 与 [remark-math](https://github.com/remarkjs/remark-math)：LaTeX 数学公式语法支持范围。
- [rehype-code-group](https://github.com/ITZSHOAIB/rehype-code-group)：无障碍多标签代码组实现。

[^small-example]: 最小示例只保留重现问题所需的节点和代码。

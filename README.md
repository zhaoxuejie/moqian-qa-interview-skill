# 陌阡 · 面试题解析写作

`interview-qa-writer` 是一个给面试者写技术面试题解析的技能。它不追求把知识点讲全，而是让读者看完能**用自己的话讲出来，扛得住两层追问**。

## 示例

![B+ 树结构：目录在上，数据在下](examples/mysql-b-plus-tree/assets/btree-structure.svg)

- [MySQL 为什么用 B+ 树（中级）](examples/mysql-b-plus-tree/MySQL为什么用B+树-中级.md)
- [HashMap 为什么扩容成 2 倍（参考范例）](references/example-hashmap.md)

## 产出长什么样

文档分两条线，不混在一起：

- **口述稿**：30 秒 + 2 分钟，直接说给面试官听的例文，短、能背、能独立成立。
- **讲解区**：讲明白机制、为什么、代价，配图和算账，篇幅由"讲清楚"决定，不受 2 分钟限制。

具体包括：

- **面试官考察点**：这题到底在考哪个取舍。
- **30 秒口述稿**：三句话，能背，能独立说出口。
- **2 分钟口述稿**：三段话，按"结论、机制、代价"组织，不罗列 API。
- **讲明白**：一句比方 + 机制图 + 算一笔账或做一个对比 + 代价。
- **图**：结构、机制、对比优先 SVG（陌阡品牌色）；流程、时序用 Mermaid。图放 `assets/`，图下写一句图注。
- **追问树**：两层追问，每个有一句话接法，还有答不上来时的降级说法。
- **答案边界**：什么条件下这个答案不成立。
- **脱稿自测**：三到四个问题，直接拿来练。

## 安装

DeepSeek Harness：

```powershell
git clone https://github.com/zhaoxuejie/moqian-qa-interview-skill.git "$env:USERPROFILE\.dsh\skills\interview-qa-writer"
```

Claude Code：

```bash
git clone https://github.com/zhaoxuejie/moqian-qa-interview-skill.git ~/.claude/skills/interview-qa-writer
```

装完新开一个会话生效。也可以直接下载仓库，把整个目录放进对应的 skills 目录。

其他 Agent：只要会加载 `SKILL.md` 就能用。把 `SKILL.md` 和 `references/`、`scripts/` 放在同一个技能目录下即可；目录名不必和 `interview-qa-writer` 一致。

## 使用

```text
写一篇「HashMap 为什么扩容成 2 倍」的面试题，中级
讲清楚 MySQL 为什么用 B+ 树，画一张图，通俗一点
要深挖时：讲讲 B+ 树的页分裂，加源码位置和 EXPLAIN 实验
整理 5 道 Java 并发高频题，每道一篇文档
```

一次写一道题。给一串题时，先写第一道确认风格，再批量。默认是"讲明白"的版本，源码和实验不会自动加。

## 目录结构

```text
moqian-qa-interview-skill/
├── README.md
├── LICENSE
├── SKILL.md                      # 主流程与硬约束
├── references/
│   ├── question-types.md         # 六类题型的骨架和翻车点
│   ├── style.md                  # 目标腔、禁词表、句式工具箱
│   ├── facts.md                  # 信源、版本锚点、数字与代码规范
│   ├── template.md               # 文档模板、图规范、字数预算
│   ├── brand.md                  # 陌阡品牌色、字体、SVG 规则
│   └── example-hashmap.md        # 参考范例
├── scripts/
│   └── check_doc.py              # 机械自检：章节、图注、禁词、口述稿长度
├── examples/
│   └── mysql-b-plus-tree/        # 示例成品（含两张 SVG）
└── .github/workflows/
    └── validate.yml              # 推送时自动跑自检
```

## 六个设计选择

**口述和讲解分开。** 30 秒/2 分钟是给面试官说的例文，必须短；机制、对比、算账放在讲解区，读者要能看懂，篇幅不受 2 分钟限制。

**先讲明白，再谈深度。** 默认只写"看懂 + 能讲"需要的东西：一张图、一段机制、几个追问。源码、实验、量化是选配，用户点名才加。

**图按品牌规范。** 结构、机制、对比优先 SVG，用陌阡的纸色、朱砂、藏青、驼色和宋体标题；流程图、时序图用 Mermaid。红色只做焦点。

**先分题型，再套骨架。** 原理题、对比题、设计题、排障题、项目题、手写题的答法完全不同。用一套模板套所有题，写出来必然像说明书。

**三层护栏改成三道闸。** 事实、解释、语气是验收标准，不是写作步骤。边写边查会把文档写成清单；写完逐闸过一遍，再删一遍。

**风格给正例，不只给禁词。** 禁词表只能挡住 AI 腔，挡不住"正确但难读"。技能里给了说明书腔、大白话、目标腔的三方对照，照着改比照着禁词改有效。

## 自检

```bash
python scripts/check_doc.py references/example-hashmap.md
python scripts/check_doc.py "examples/mysql-b-plus-tree/MySQL为什么用B+树-中级.md"
```

检查必需章节（含"讲明白"）、章节顺序、图（Mermaid 或 SVG）、SVG 文件是否存在、图注、AI 腔禁词、占位符、30 秒/2 分钟口述稿长度、版本锚点。讲解区不设字数上限。机械项通过后，还有人工三问：这答案有出处吗？读者能复述吗？删掉这句更像人话吗？

## License

[MIT](LICENSE)

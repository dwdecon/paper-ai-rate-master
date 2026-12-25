# econ-polish-ai-rate

经管英文论文的**润色与降 AI 率**工作流，做成了一个 [Claude Code](https://claude.com/claude-code) skill，里面的脚本也可以单独用。

改的是写法，不动意思：数字、显著性、结论强弱、引用都要和原版一致，译文要通顺可读，然后才谈 AI 率。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/ai-rate-fulltext-dark.svg">
  <img alt="正文 AI 率对比：原稿 99%，照搬引言写法 76%，按段落类型重写 24%，照清单改 16%，再改 15%，删重复 14%" src="docs/ai-rate-fulltext-light.svg">
</picture>

## 实测结果

来自一篇真实的经管实证论文，Pangram 4.2，共 36 次检测，约 1,230 额度。

| 部分 | 起点 | 最后采用的版本 | 词数 |
|---|---|---|---|
| 全文原稿（模型直接写并润色） | AI 99% | – | 10,630 |
| 摘要和引言 | AI 59% | **AI 11%** / 辅助 13% / 人写 76% | 2,279 |
| 第 2 节至附录 | AI 76% | **AI 14%** / 辅助 10% / 人写 76% | 11,885 |
| 政策一节（重写后单独送检） | 第一稿 AI 25% | **AI 4%** / 辅助 18% / 人写 78% | 1,177 |

过程并不顺，变差的几次也都留着。逐次数据见 [`docs/results.csv`](docs/results.csv)。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/ai-rate-intro-dark.svg">
  <img alt="摘要和引言 12 次检测的 AI 率依次为 59%、74%、47%、41%、31%、39%、24%、42%、30%、4%、11%、11%" src="docs/ai-rate-intro-light.svg">
</picture>

> **先看清楚这些数字能说明什么。** 只有一篇论文、一个检测器、一个版本，还没有第二篇验证。分数会波动，检测器也会更新，不保证你的论文能得到同样的结果。

## 我们学到的

| 有用 | 没用 |
|---|---|
| 段首先摆数据或文献发现，推理放后面，只推一步 | 先写一版干净的润色英文（99%） |
| 删掉与前文重复的内容 | 换翻译规则、换翻译软件（标红段几乎不动） |
| 政策建议先给依据，再写“谁做什么” | 短句、对仗、口语化（分数反而升高） |
| 按原文顺序整篇送检，照清单一次改完红段 | 把红段拼成小批反复试（花了 205 额度，推不出全文分数） |

一句话：**决定分数的是底稿怎么写，不是怎么翻。** 证据和把握程度见 [`references/evidence.md`](references/evidence.md)，各类段落的写法见 [`references/writing-recipe.md`](references/writing-recipe.md)。

## 流程

```
0 准备 → 1 删重复 → 2 按段落类型写中文 → 3 中→法→英 → 4 三道关 → 5 整篇送检 → 7 合并交付
                          ↑_______________ 6 照清单改红段（一般 2–3 轮）______________|
```

三道关是漂移关（数字、比较对象、“相对”“即使”这类限定词有没有丢）、通读关（每句读一遍就懂）和格式关（摘要词数等）。

## 安装

```bash
git clone https://github.com/dwdecon/econ-polish-ai-rate.git ~/.claude/skills/econ-polish-ai-rate
```

需要 Python 3.9 以上，不用装别的包。翻译要有 [DeepL API](https://www.deepl.com/pro-api) 密钥，检测要有 [Pangram](https://www.pangram.com) 账号。

密钥放在环境变量 `DEEPL_API_KEY`，或者存成 `~/.config/deepl/key`：

```bash
mkdir -p ~/.config/deepl && chmod 700 ~/.config/deepl
read -rs K && printf %s "$K" > ~/.config/deepl/key && chmod 600 ~/.config/deepl/key; unset K   # 粘贴密钥后回车，屏幕上不显示
```

## 使用

在 Claude Code 里直接说：

- “帮我把第 3 节润色一下，AI 率降到 15% 以内”
- “这段被标红了，为什么？怎么改？”
- “和原版对一下，语义有没有漂移”

脚本单独用：

| 脚本 | 做什么 | 联网 |
|---|---|---|
| `scripts/style_scan.py 稿.md` | 找句子偏短、太匀、难读的段落 | 否 |
| `scripts/zhfren.py` | 中→法→英翻译，锁定公式和引用，核对数字和术语 | DeepL |
| `scripts/check_drift.py 原版 新版` | 找丢掉或多出的数字、引用、限定词和句子 | 否 |
| `scripts/segmap.py 片段清单.txt 送检稿.txt` | 把 Pangram 的片段清单对回段落，按红词数排序 | 否 |
| `scripts/to_tex.py` | 译文转 LaTeX，没登记的引用会报错 | 否 |
| `scripts/check_tex.py 改前.tex 改后.tex` | 确认图表、公式、标签、引用没被改动 | 否 |

`zhfren.py` 和 `to_tex.py` 先要有一份项目设置：复制 `assets/project-template/`，填上论文背景、术语和引用键，放在你自己的论文文件夹里，不要提交到公开仓库。

## 隐私

- 本仓库不含论文原文、作者信息和密钥，例子都是虚构的。
- 翻译会把文稿发给 DeepL，检测会把文稿发给 Pangram。未发表的论文先看清所用套餐是否保留文本，送检前去掉作者信息。
- 翻译脚本只连 DeepL 的官方接口，其余脚本不联网。

## 使用前请读

- **分数低不等于合规。** 用了 AI 起草或机器翻译，投稿时仍要按期刊和学校的要求声明。明令禁止使用 AI 的场合，不要用它。
- 这里没有隐形字符、同形字或“humanizer”之类骗检测器的办法，也不接受这类贡献。
- 检测器会误判，也会漏判，单个分数不能证明一篇文章是谁写的。
- 最可靠的办法仍然是作者自己动笔写底稿。

本项目与 Anthropic、DeepL、Pangram 没有关联。

## English summary

A Claude Code skill and a set of standalone Python scripts for polishing English economics papers written from Chinese drafts. It rewrites by paragraph type, translates Chinese → French → English with DeepL, checks for semantic drift against the original, and maps Pangram results back to paragraphs. On one paper, the body text went from 76% to 14% AI, and the first full draft had scored 99%. This is a single case with one detector, not a guarantee. A low score does not replace AI-use disclosure.

## License

[MIT](LICENSE)

<img alt="一卷稿纸从左到右穿过三道拱门：左边满是标红，右边变成干净的文字" src="https://cdn.jsdelivr.net/gh/dwdecon/paper-ai-rate-master@2a18606/docs/img/hero.jpg">

# 论文降 AI 率大师 paper-ai-rate-master

在写论文时，大家都遇到过一个尴尬：把底稿交给大语言模型起草或润色一遍，看着语言非常流畅，但是往 AI 检测网站一测却弹出 99%。在最近的 AI + 科研写作实操中，我们遇到了同样的难题：在人工 + AI 的写作中，大模型的润色非常漂亮，但是放到 Pangram 4.2 里一测，AI 率 99%。看来把英文修漂亮，并不能把 AI 率降下来（Pangram 是一个 AI 文本检测网站，会算出一篇文章里 AI 写的、AI 辅助的和人写的各占多少，再把可疑片段标成红色）。

检测工具不少，为什么选 Pangram，没选 GPTZero 这些？主要看中三点：

- **判得准。** 芝加哥大学布斯商学院的两位研究者找来约 2,000 段人写的文字，再让大模型各写一份对应的，拿去横向测了四款检测器，[Pangram 成绩最好](https://www.chicagobooth.edu/review/do-ai-detectors-work-well-enough-trust)：把人写的误判成 AI 的比例几乎为 0；区分人写和 AI 写的得分从没低于 99.8%，GPTZero 在短文上是 96%。
- **期刊真的在用。** 美国癌症研究协会（AACR）用它[筛查过旗下 10 本期刊的投稿](https://www.infodocket.com/2025/09/11/report-ai-tool-detects-llm-generated-text-in-research-papers-and-peer-reviews/)，光摘要就查了 46,500 篇。
- **改起来有数。** 它把“AI 辅助”单独列一类，每个片段都标出词数和把握大小，该先改哪一段，看一眼就知道。

GPTZero 其实也不差，同一份评测里它漏掉的 AI 文本还略少一些；[Epoch AI 2026 年 7 月的测试](https://epoch.ai/data-insights/ai-detectors-false-negatives)中，两家对 495 段人写的文字都没有误判。你用惯了它，这套流程照样能跑。

为了既把稿子改通顺，又把标红的比例降下来，我们做了“论文降 AI 率大师”（`paper-ai-rate-master`），专门用于经管类英文论文的润色与降 AI 率。它打包成了 [Claude Code](https://claude.com/claude-code) 以及所有 agent 均可使用的 skill。

我们对于 AI 率降低的要求如下：意思准确排第一，通顺可读排第二，AI 率排第三。数字、显著性、结论强弱和引用，一概不许动。

先看最直观的结果：同一篇论文，全文 AI 率从 **99%** 降到了 **14%**。

<img alt="前后对比：左边原稿整页标红，AI 率 99%；右边使用 skill 迭代后只剩顶上一小段标红，AI 率 14%" src="https://cdn.jsdelivr.net/gh/dwdecon/paper-ai-rate-master@2a18606/docs/img/before-after.jpg">

## 网上常见的降 AI 率方法，为什么不管用

网上流传的降 AI 率办法不少，我们一开始也没忍住，照着试过几样。真拿公开评测的数据对照一下，结果其实挺泼冷水的：

| 常见做法 | 检测结果 | 出处 |
| --- | --- | --- |
| 换同义词 | 31,448 篇做过同义词替换的 AI 文本，Pangram 4 只漏掉 10 篇 | [Pangram 4 技术报告](https://pangram-public.s3.us-east-1.amazonaws.com/pdf/pangram_4_technical_report.pdf) 表 26 |
| 删掉 AI 高频词，再手改几句 | Pangram 的工程师拿一篇 AI 作文演示，删完高频词又换常用词，最后连整句都重写了，大半的词都换掉了，仍然被判为 AI | [Pangram 博客](https://www.pangram.com/blog/can-you-avoid-ai-detection-through-editing) |
| 来回翻译 | 英文 AI 文本翻译出去再翻译回来，487 篇里 99.8% 仍被判为 AI | [IdeaLens 论文](https://arxiv.org/pdf/2610.06778) 表 33 |
| 让大模型“去 AI 味” | 用 GitHub 上一份很流行的去 AI 味提示词改写 10,223 篇，只漏掉 0.43% | [Pangram 4 技术报告](https://pangram-public.s3.us-east-1.amazonaws.com/pdf/pangram_4_technical_report.pdf) 表 15 |
| 用降 AI 率工具 | 13 款商业改写工具处理过的文本，98.83% 仍能看出 AI 参与 | [Pangram 4 技术报告](https://pangram-public.s3.us-east-1.amazonaws.com/pdf/pangram_4_technical_report.pdf) 表 14 |
| 塞零宽字符、换形近字母 | 各 31,448 篇，零宽字符漏掉 0 篇，形近字母漏掉 8 篇 | [Pangram 4 技术报告](https://pangram-public.s3.us-east-1.amazonaws.com/pdf/pangram_4_technical_report.pdf) 表 26 |

原因不难理解。按 Pangram 自己的说法，它并不直接分析你用了哪些词，看的是整篇的结构、组织和语气。上面这些办法动的都是表面，段落怎么开头、论证怎样往下推，连带着前后句的接法，底子还是大模型原来那一套，单独用哪一招都很难把 AI 率降下来。

我们亲手试过的那几样，结果也差不多。换过翻译软件重翻，原来标红的段落测出来还是 100%；后来试着改成短句，顺带调得更对仗、更口语些，分数反而升高了。

顺便提一句，这些数字大多是 Pangram 自己公布的，测的是英文文本，换一个检测器结果可能会不同。

## 所以这个 skill 做了什么

既然这些捷径都走不通，就只能回到老办法。Pangram 那篇博客给出的唯一建议很朴素：自己构思，坐下来把想法从头写出来。道理没错，可对用中文思考、要交英文稿的人来说，中间还隔着翻译和一轮轮修改，这段路怎么走，很少有人讲。这个 skill 做的事，就是把这段路写成可以照着做的步骤。

- **改底稿的写法。** 按结果、理论、讨论、政策、模型说明等段落类型给出写法和例子，直接从中文底稿改起。我们那篇论文第 2 节至附录，照这个办法重写约六成段落后，AI 率从 76% 降到 24%，是整个过程里降得最多的一步。
- **守住原意。** 每一版都和冻结的原版逐句对读，再用脚本核对数字、引用以及“相对”“不显著”这类限定词。这事我们吃过亏，AI 率最低的 4% 那一版，回头对读就查出了 12 处意思走样。
- **知道该改哪里。** 脚本会把检测器的片段清单对回论文段落，按标红词数排好序。改稿时直接挑重点下手就行，不用满篇乱改。
- **失败也写进去了。** 36 次检测花了约 1,230 额度，哪些办法没用、哪类段落最难啃，包括改到什么时候该停手，都如实记在仓库里了，后来的人不用再花一遍钱。

这个 skill 替你省下的是走弯路的功夫，论文里的想法和数据还得是你自己的；用了 AI，投稿时也照样要声明。

## 从 36 次修改中提炼出的可复用 Skill

所有数据都来自一篇真实的经管实证论文。我们在 Pangram 4.2 上测了 36 次，花了约 1,230 额度，逐次记录在 [docs/results.csv](docs/results.csv) 里，改完变差的几次也都留着，没删记录。下表是各部分从最初到最后采用版的对照：

| 稿件部分 | 初始 AI 率 | 最终采用版 AI 率 | AI 辅助 / 人写 | 词数 |
| --- | --- | --- | --- | --- |
| 全文原稿（模型直写并润色） | 99% | — | — | 10,630 |
| 摘要与引言 | 59% | 11% | 13% / 76% | 2,279 |
| 第 2 节至附录 | 76% | 14% | 10% / 76% | 11,885 |
| 政策建议（单独送检） | 25% | 4% | 18% / 78% | 1,177 |

其中第 2 节至附录的变化最曲折。我们本来打算直接照搬引言的写法，结果测出来还是 76%；改为按段落类型重写约六成段落后降到 24%；接着照检测器的标红清单改一轮到 16%，又改一轮到 15%，最后删掉重复内容落到 14%。六个版本一条条排下来是这样，橙色越长，AI 率越高：

<img alt="正文 AI 率，六条稿纸上橙色荧光笔的长度就是 AI 率：原稿 99%，照搬引言写法 76%，按段落类型重写 24%，照清单改一轮 16%，再改一轮 15%，删掉重复内容 14%；虚线是 15% 的目标" src="https://cdn.jsdelivr.net/gh/dwdecon/paper-ai-rate-master@2a18606/docs/img/body.jpg">

<details>
<summary>展开看 AI、AI 辅助、人写各占多少</summary>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://cdn.jsdelivr.net/gh/dwdecon/paper-ai-rate-master@2a18606/docs/ai-rate-fulltext-dark.svg">
  <img alt="正文 AI 率对比：原稿 99%，照搬引言写法 76%，按段落类型重写 24%，照清单改 16%，再改 15%，删重复 14%" src="https://cdn.jsdelivr.net/gh/dwdecon/paper-ai-rate-master@2a18606/docs/ai-rate-fulltext-light.svg">
</picture>

</details>

## 摘要和引言走过的四步弯路

这套办法怎么试出来的，看摘要和引言这 12 次检测最清楚，前后走了四步：

<img alt="摘要和引言的四步：1 调翻译，59% 到 31%，有降但不够；2 零散改，24% 到 42% 来回反复；3 一起重写，4%，降下来了但意思走了样；4 改回原意，11%，采用这一版" src="https://cdn.jsdelivr.net/gh/dwdecon/paper-ai-rate-master@2a18606/docs/img/story.jpg">

第一步折腾翻译。改规则、先编辑中文底稿、先译成法文再译成英文，一轮轮试下来，AI 率从 59% 降到 31%，有降但还不够。

第二步挑被标红的段落零散修补，分数却在 24% 到 42% 之间来回反复。其中有两次我们特意改成短句、对仗和偏口语的写法，以为这样更像人话，送检后分数反而升高了。

第三步干脆把所有被标红的段落一起重写，改成顺着事实讲的长句，AI 率一下掉到 4%。正准备收工，回头拿原版逐句对读却揪出 12 处语义漂移——也就是改着改着意思变了——最严重的一处把“相对下降”写成了“下降”，等于把结论改歪了。

第四步只能老实把原意改回来，再补回摘要内容并压到 250 词，结果是 11%。我们采用的是 11% 这一版，没有用最低的 4%。这 12 次检测的逐次明细折在下面，有兴趣可以点开对照：

<details>
<summary>展开看 12 次检测的明细</summary>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://cdn.jsdelivr.net/gh/dwdecon/paper-ai-rate-master@2a18606/docs/ai-rate-intro-dark.svg">
  <img alt="摘要和引言 12 次检测，按四步分组。调翻译：59%、74%、47%、41%、31%；零散改：39%、24%、42%、30%；一起重写：4%；改回原意：11%、11%" src="https://cdn.jsdelivr.net/gh/dwdecon/paper-ai-rate-master@2a18606/docs/ai-rate-intro-light.svg">
</picture>

</details>

## 降 AI 率的几条规律，以及经验

几轮试下来我们才死心：翻译规则、切句方式和翻译软件都换过一遍，被标红的段落还是没救回来。真正起作用的，是改中文底稿的写法。

<img alt="左：换三次翻译，标红还在。右：重写底稿，标红留在旧稿上" src="https://cdn.jsdelivr.net/gh/dwdecon/paper-ai-rate-master@2a18606/docs/img/lesson.jpg">

就算改底稿，同一段反复死磕，收益也很快见底。正文第一轮改了 15 个大半被标红的段落，5 段基本不再标红；第二轮改 11 段，只救回 2 段；第三轮改 7 段，一段也没有。

另外，不同段落的难易程度差得很远。下表对比了第一次和第四次整篇检测里，各类段落中被标红的词所占的比例：

| 段落类型 | 第一次整篇检测 | 第四次整篇检测 |
| --- | --- | --- |
| 基准与稳健性 | 13% | 0% |
| 结论 | 8% | 0% |
| 机制与异质性 | 15% | 10% |
| 背景与典型事实 | 16% | 15% |
| 数据与模型 | 32% | 16% |
| 理论 | 29% | 17% |
| 讨论与政策 | 72% | 61% |

讨论和政策最难改，四次整篇检测里被标红的词一直占六到八成。措辞改不动时，我们动了结构：把只是复述结果的讨论小节删掉，里面的数字搬到政策建议里当依据；政策建议先后两稿单独送检，才从第一稿的 25% 降到了第二稿的 4%。

另外还有两个花钱买来的教训。一是别贪省事把被标红的段落拼成小批反复试——我们这么测花掉 205 额度，结果根本推不出全文的分数，最后还是得按原文顺序整篇送检。二是我们公开打过自己的脸：上一版说明里曾写过“段首先摆数据”很有效，后来逐段统计才发现，段首有没有数据、句子长短、连接词多少、数字密不密，都预测不了一段会不会被标红，于是把那条更正了。写稿时也别照着这些表面指标凑句子。

各项结论的证据和把握程度见 [references/evidence.md](references/evidence.md)，各类段落的写法和虚构例子见 [references/writing-recipe.md](references/writing-recipe.md)。

## 这套流程怎么跑

动笔前先别急着改词句，把准备工作做完：冻结原版文稿、统一全文术语，再问清楚是谁要求看这个分数、准备用什么工具检测。

<img alt="七步流程：1 删重复，2 写底稿，3 中→法→英，4 三道关，5 整篇送检，6 照清单改（回到第 2 步），7 合并交付" src="https://cdn.jsdelivr.net/gh/dwdecon/paper-ai-rate-master@2a18606/docs/img/flow.jpg">

之后按上面的七步循环跑：删重复，改写中文底稿，把中文先译成法文、再译成英文，过三道关，整篇送检，再照标红清单回到第二步继续改，一般两三轮就差不多了，最后合并交付。每一版送检前都要先过下面这三道关，免得像我们当初那样跑出个 4% 却把意思改歪了：

<img alt="三道关：漂移关，意思变了没有；通读关，读一遍能懂吗；格式关，字数超了没有" src="https://cdn.jsdelivr.net/gh/dwdecon/paper-ai-rate-master@2a18606/docs/img/gates.jpg">

## 安装与使用

运行环境只要 Python 3.9 以上，不用装别的包。

**翻译和检测用什么工具，你说了算**，平时用惯了哪个就用哪个。手上还没有的话，我们推荐 DeepL 加 Pangram：

- **翻译推荐 DeepL，图的是省事。** 公式和引用可以锁住不翻，术语表能让同一个词从头到尾只有一个译法，脚本也已经接好，一条命令就跑完。不过别指望它帮你降 AI 率：我们换过别的翻译软件，标红的段落照样是 100%。所以用惯了别家，不用特意换。
- **检测推荐 Pangram，图的是准，也好改。** 理由开头讲过了，另外仓库里的 36 次记录都是用它测的，拿你的结果来对照最方便。只有一种情况别听我们的：学校或期刊指定了检测工具，就用他们指定的那个，不同工具的分数不能互相换算。

这两家的入口都在这里，点进去就能注册：

| 服务 | 注册 | 密钥 | 费用（2026 年 12 月查的） |
| --- | --- | --- | --- |
| DeepL API（翻译） | [注册 Developer 套餐](https://www.deepl.com/en/signup?cta=checkout&is_api=true&productId=api-developer) | [复制 API 密钥](https://www.deepl.com/your-account/keys) | 免费，一次性送 100 万字符，够一篇论文走好几遍；用完看[付费套餐](https://www.deepl.com/en/pro#api) |
| Pangram（检测） | [注册账号](https://www.pangram.com/signup) | 网页送检不用密钥；想接程序再去[申请 API](https://www.pangram.com/solutions/api) | 免费版每天 20 额度，约 2,000 词，够测一次摘要加短引言；个人版每月 20 美元、30 万词，见[价格页](https://www.pangram.com/pricing) |

注册 DeepL 时有两个小坑。一是平时用网页翻译的账号不能直接拿来用，要先退出，[另外注册一个 API 账号](https://developers.deepl.com/docs/getting-started/quickstart)。二是“不拿你的文本做训练”这一条，套餐页只写在付费的 Growth 里，免费的 Developer 没写，论文还没发表的话，自己掂量一下。

想用自己的工具，直接跟 agent 说一声“翻译用某某，检测用某某”就行，它会这样接上：

| 环节 | 用推荐的工具 | 用自己的工具 |
| --- | --- | --- |
| 翻译 | `zhfren.py` 直接调 DeepL | `zhfren.py export` 导出待译稿，公式和引用先换成 `[[1]]` 这样的编号；贴进你的翻译软件，译文再用 `import` 导回来，编号、段数、数字对不上会提醒 |
| 检测 | 复制 Pangram 的 Details 清单，交给 `segmap.py` | 把被标出的句子整理成每行一条“AI、制表符、原句”，同样交给 `segmap.py`；只给总分的工具，就从讨论、政策、理论这几类最难的段落改起 |

先把仓库装好：

```bash
git clone https://github.com/dwdecon/paper-ai-rate-master.git ~/.claude/skills/paper-ai-rate-master
```

上面这条命令是给 Claude Code 装的。用别的 agent 时，把仓库克隆到它的 skill 目录，或者直接让它先读 `SKILL.md` 再干活，只要它能读文件、能跑 Python 就行。

用 DeepL 的话，密钥可以放在环境变量 `DEEPL_API_KEY`，或者存成文件 `~/.config/deepl/key`：

```bash
mkdir -p ~/.config/deepl && chmod 700 ~/.config/deepl
read -rs K && printf %s "$K" > ~/.config/deepl/key && chmod 600 ~/.config/deepl/key; unset K   # 粘贴密钥后回车，屏幕上不显示
```

装好之后，在 Claude Code 里直接说话就能用，比如：

- “帮我把第 3 节润色一下，AI 率降到 15% 以内”
- “这段被标红了，为什么？怎么改？”
- “和原版对一下，语义有没有漂移”

不想开 Claude Code 的话，仓库里的六个 Python 脚本也能单独用，各自做什么看下表：

| 脚本 | 做什么 | 联网 |
|---|---|---|
| `scripts/style_scan.py 稿.md` | 找句子偏短、太匀、难读的段落 | 否 |
| `scripts/zhfren.py` | 中→法→英翻译，锁定公式和引用，核对数字和术语；用别的翻译工具时负责导出和导回 | 只有用 DeepL 时 |
| `scripts/check_drift.py 原版 新版` | 找丢掉或多出的数字、引用、限定词和句子 | 否 |
| `scripts/segmap.py 片段清单.txt 送检稿.txt` | 把检测结果的片段清单对回段落，按标红的词数排序 | 否 |
| `scripts/to_tex.py` | 译文转 LaTeX，文献和图表引用没登记会报错 | 否 |
| `scripts/check_tex.py 改前.tex 改后.tex` | 确认图表、公式、标签、引用没被改动 | 否 |

不过运行 `zhfren.py` 和 `to_tex.py` 之前，得先有一份项目设置：复制 [assets/project-template/](assets/project-template/)，填上论文背景、术语和引用键，放在自己的论文文件夹里就行，不要提交到公开仓库。

## 隐私

这个仓库里没有论文原文、作者信息和密钥，文档里的例子都是虚构的。不过用到自己稿子上时要留心：翻译和检测都会把文稿发给对应的服务商。未发表的论文动手前，先看清你用的服务是否保留文本，送检前去掉作者信息。脚本层面，翻译脚本只在你选用 DeepL 时连它的官方接口，其余脚本都不联网。

## English summary

`paper-ai-rate-master` is a Claude Code skill and collection of standalone Python scripts for polishing English economics and management papers while prioritizing accuracy over AI detection scores. Bring your own translator and detector; DeepL and Pangram are recommended, not required. Across 36 Pangram 4.2 checks on one empirical paper, the initial model-written full manuscript scored 99% AI, and the main body (Section 2 through the appendix) dropped from 76% to 14% after revising the underlying drafts and removing repetition. All evidence comes from a single case and a single detector version, so similar results are not guaranteed. A low score never replaces required AI or machine-translation disclosures.

## License

[MIT](LICENSE)

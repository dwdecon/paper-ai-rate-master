# 校对与漂移清单

错误类型都是实际遇到的，例子已换成和原论文无关的内容，数字是虚构的。校对做三件事：换错词、改错义、把读不通的句子改通。前两件逐字做，第三件只动那一句。每处写进修改 .tsv（原因、原文、改后），原文要唯一；法语撇号用直的 `'` 还是弯的 `’`，以文件为准。

## 法语这一步（最常见的在前）
| 类型 | DeepL 会写成 | 应为 |
|---|---|---|
| 时态 | a augmenté de 12 %（复合过去时） | augmente de 12 %（结果用现在时） |
| “政策前”挂错地方 | supérieure d'un écart-type à celle observée avant la politique | la part … avant la politique est supérieure d'un écart-type |
| 定语挂错地方 | des 60 villes pilotes et des 9 villes témoins de l'Est | des 60 villes pilotes de l'Est et des 9 villes témoins |
| 主语换了 | Les usines de X, qui dépendent des exportations（主语成了工厂） | X, dont les usines dépendent des exportations |
| “重新找对照” | parmi celles du premier quartile（从中挑选） | aux villes du quartile supérieur（给它们找） |
| 语气过强 | ce qui s'explique par deux mécanismes；idéal | ce que deux mécanismes aident à expliquer；approprié |
| 漏“较” | villes à faible revenu | villes à plus faible revenu |
| 前四分位 | premier quartile（可读成最低） | quartile supérieur |
| 术语 | 同一个词前后译法不同 | 按术语表统一 |

## 英文这一步
| 类型 | DeepL 会写成 | 应为 |
|---|---|---|
| “每高一个标准差” | more than one standard deviation (above the mean) | one standard deviation higher |
| 凭空加条件 | even when receiving the same amount of credit | among the cities that receive credit |
| “平均”变“显著” | a significant increase in average X | an average increase in X |
| 误加因果 | …, as the coefficient… / leading to… | …, and the coefficient… |
| 从……拓展到 | extend the measure of capital and labor to | from capital and labor to |
| 产出 | production | output |
| 他人的发现 | we find | they find / the study finds |
| 上升到 / 上升了 | rises to 32% | rises by 32% |
| 一线城市 | top-tier cities | first-tier cities |
| 容易误读为统计显著 | is also significant | is also important |
| 文体 | this article, concludes the article | this paper, concludes the paper |
| 大小写、连字符 | Eastern cities, high income regions | eastern cities, high-income regions |
| 首次出现缺全称 | TFP | total factor productivity (TFP) |

### 正文各节另外常见的错译
| 中文 | DeepL 会写成 | 应为 |
|---|---|---|
| 中西部（中国） | le Midwest | le centre et l'ouest de la Chine / central and western China |
| 私人成本 | coûts du secteur privé | private costs |
| 收益（地方得到的） | profits | benefits |
| 事前趋势联合检验 | tendance a priori combinée、prior joint trend | joint pre-trend test |
| 前 10% 到 20% 的城市 | classées entre 10 % et 20 % | the top 10% to 20% of cities |
| 可以提高总收益 | helps increase | can enlarge（不要写强） |
| 没有各地同时下降之意 | did not fall everywhere at the same time | did not fall everywhere |
| 机制变量 | instrumental variable | mechanism variable（错了会改变论文方法） |
| 本地产出 | local production | local output |
| 由此提出（引出假说） | We draw the following conclusion、As a result: | We therefore propose: |
| 标准误聚类到 | aggregated at | clustered at |
| 有限样本修正 | limited sampling method | finite-sample correction |
| 随机重排处理时间 | shifting the approval dates | randomly reshuffle the treatment dates |
| 限定词（“本地就业”的“本地”） | additional jobs | additional local jobs |
| 商业结算 | commercial transactions / operations | commercial settlement |
| 约为……的 3 倍 | 3 times higher than | 3 times（“高 3 倍”是另一个数） |
| 甲组低 5%，乙组上升 19%（两个样本） | For each additional standard deviation …, while … increases by 19% | 换样本就另起一句，避免后一个数挂到“每高一个标准差”上 |

方法和结果段的中文底稿在公式前后要拆开：一段引一个式子，合并时才能对回 LaTeX。

## 读不通的句子（法语中转后最常见）
分数达标的稿子里照样有这种句子，检测器不管通不通顺，要靠通读关。

| 毛病 | 难读 | 改通 |
|---|---|---|
| **压成名词串（最伤可读性）** | firms with a one-standard-deviation higher pre-reform export revenue share | firms that, before the reform, earned a one-standard-deviation larger share of their revenue from exports |
| 主语和动词隔得太远 | 只有在读者会忘记主语时才算毛病 | 拆成两句，先说清分组，再说结果 |
| 插入语切断句子 | Does it—while raising the income of some cities—shift the cost to others? | Or does it raise the income of some cities while shifting the cost to others? |
| 介词短语连成串 | comparison firms for those in the largest group in terms of the number of employees in the export division | We take the largest exporters and match each of them to three similar firms. |
| 一句塞两件事 | Group A records a 30% increase, whereas group B sees only 2%, which is not significant; cities located near ports experience a greater increase. | 在分号处断开，后半句另起：Employment also grows more in cities near ports. |
| 名词当动词用 | experience an increase in the number of employees | hire more workers |
| 绕着说 | is not uniform on a geographical level | is uneven across regions |
| 指代不清 | …, which improves it. | 把 which 和 it 换成具体名词 |

**短不等于好懂。** 把从句压成连字符词或名词串，字数少了，读者却要自己拆。一个名词前面的修饰超过两层，就用 whose / that / before the policy 展开说。作者的实际反馈：展开的长句比压缩的短句好读。拿不准时保留原句，不要为了改而改。

改完对两件事：限定语（相对、政策前、平均）还在，和原版意思一样。

## 语义漂移清单（逐句对原版）
漂移多数不发生在数字上，而在限定语、比较对象和句子之间的关系上。每句问这十个问题：

1. **相对还是绝对？** “相对其他东部城市下降”写成了“东部下降”。双重差分的结果几乎都是相对的，这是最严重的一类。
2. **和谁比？** 相对政策前、相对其他城市、相对同省城市，三者不能互换。
3. **谁？** 第一批五个城市的结果写成了全部试点城市；“其余城市”丢了“其余”。
4. **即使还是已经？** “即使贷款没有增加，投资也可能上升”写成“贷款没有增加，但投资可能上升”，假设变成了事实。
5. **“可能”管到哪里？** 并列句里的确定结果被一起并进 may，或反过来。
6. **净变化还是增量？** “搬迁后净增 20%”写成“迁入地因此多出 20%”。测算、情景、观测也不能混。
7. **平均还是普遍？不显著还是没有？** 平均没有改善 ≠ 每个城市都没有改善；不显著要保留“统计上”。
8. **机制还是原因？** “有助于解释”写成“原因之一是”“由……造成”。
9. **多了因果没有？** 原文并列的两件事被 leading to、as、thus 连成因果。
10. **丢了什么？** 段首主旨句、段尾含义、列举中的一项、“主要原因是……”。

再看错词：审批收紧 ≠ 更难建设；研究条件 ≠ 研究框架；枢纽 ≠ 集群；相称的产出 ≠ 成比例的产出。

`check_drift.py` 能提示 1、3、4、6、8、9、10 的一部分，2、5 和错词基本查不出来，要靠读。

发现漂移后，中文底稿和英文**一起改**，再跑一次 verify。交付时向作者列出最要紧的几处，以及有意的取舍（删掉的内容、合并的段落），由作者决定要不要恢复。

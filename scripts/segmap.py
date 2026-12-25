#!/usr/bin/env python3
"""把检测结果的片段清单对回送检稿的段落。
用法: segmap.py 片段清单.txt 送检稿.txt [--min 15]
片段清单认两种写法，存成 UTF-8 文本：
  Pangram：结果页缩小到 50%，点 Details，Ctrl+A、Ctrl+C（从 “All Segments” 起）。
  其他工具：每行一条“判定<Tab>被标出的原文”，判定写 AI、辅助 或 人写；没列出来的文字算人写。
送检稿：段落之间空一行，必须是当次实际送检的那一份。
输出：三类词数占比（Pangram 应与网页一致；其他工具各有算法，以网页为准），以及按红词数从多到少排列的段落。"""
import argparse, re
from collections import defaultdict
a = argparse.ArgumentParser(); a.add_argument('seg'); a.add_argument('txt'); a.add_argument('--min', type=int, default=15); a = a.parse_args()
one = lambda t: re.sub(r'\s+', ' ', t).strip()
seg = open(a.seg, encoding='utf-8-sig').read().replace('\r', '')
paras = [one(p) for p in re.split(r'\n\s*\n', open(a.txt, encoding='utf-8-sig').read()) if p.strip()]
# 长文每个片段前有一行 “Part 1”，短文没有，两种都认
LAB = r'(?:Likely )?(?:AI-assisted|AI|[Hh]uman)'
S = re.findall(rf'(?:^|\n)({LAB})\n(low|medium|high)\n([\d,]+) words?\n(.+?)(?=\n\s*\n(?:Part \d+\n)?{LAB}\n(?:low|medium|high)\n|\s*\Z)', seg, re.S)
G = re.findall(r'^[ ]*(AI|辅助|混合|人写|ai-assisted|mixed|human)[ ]*\t(.+)$', seg, re.M | re.I)
if not S and not G: raise SystemExit('没有认出片段：Pangram 要复制 Details 栏（从 “All Segments” 开始）；其他工具每行写“AI<Tab>被标出的原文”')
flat, pos = '', []
for p in paras: pos.append(len(flat)); flat += p + ' '
at, st = 0, []
for lab, conf, n, head in S:
    i = flat.find(one(head)[:60], at)      # 清单里靠后的片段只给开头几十个字符
    if i < 0: print('未定位:', lab, one(head)[:60]); continue
    st.append((i, lab, conf)); at = i + 1
st.append((len(flat), '', ''))
iv = [(x, y, l, c) for (x, l, c), (y, _, _) in zip(st, st[1:])]
if not S:                                  # 通用清单：先定位，再把没列出来的部分补成人写
    hit, iv, end = [], [], 0
    for lab, t in G:
        t = one(t); i = flat.find(t, at); i = flat.find(t) if i < 0 else i
        if i < 0: print('未定位:', lab, t[:60]); continue
        hit.append((i, i + len(t), lab)); at = i + 1
    for x, y, l in sorted(hit) + [(len(flat), len(flat), '')]:
        x = max(x, end)
        if x > end: iv.append((end, x, '人写', '-'))
        if y > x: iv.append((x, y, l, '-'))
        end = max(end, y)
kind = lambda l: 'AI' if l.upper() in ('AI', 'LIKELY AI') else '辅助' if re.search('assist|mixed|辅助|混合', l, re.I) else '人写'
tot, per, red = defaultdict(int), [defaultdict(int) for _ in paras], [[] for _ in paras]
for x, y, l, c in iv:
    for k, s in enumerate(pos):
        e = pos[k+1] if k + 1 < len(pos) else len(flat); u, v = max(x, s), min(y, e)
        if u < v:
            w = len(flat[u:v].split()); per[k][kind(l)] += w; tot[kind(l)] += w
            if kind(l) != '人写': red[k].append(f'    {l}/{c} {w}词: {flat[u:v][:80]}')
T = sum(tot.values()); print('合计', T, '词  ' + '  '.join(f'{k} {tot[k]} ({tot[k]/T:.1%})' for k in ('AI', '辅助', '人写')))
for k in sorted(range(len(paras)), key=lambda k: -per[k]['AI']):
    if per[k]['AI'] + per[k]['辅助'] >= a.min:
        print(f"第{k+1}段 AI {per[k]['AI']} 辅助 {per[k]['辅助']} 人写 {per[k]['人写']}  {paras[k][:50]}"); print('\n'.join(red[k]))

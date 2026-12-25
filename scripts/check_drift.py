#!/usr/bin/env python3
"""语义漂移排查：python3 check_drift.py 原版 新版 [--titles 摘要 "1. 引言"]
原版、新版可以是 .md / .tex / .txt，同语言或一中一英都行。它比较每段的：数字、引用、决定结论强弱的“铰链词”，
同语言时还列出找不到对应的句子。它只给线索，不下结论：每条提示都要回到两份原文里读一遍。"""
import argparse, collections, math, re, sys
CJK = re.compile(r'[\u4e00-\u9fff]')
HINGE = {   # 类别: (中文, 英文, 漏掉或多出时通常意味着什么)
 '相对': (r'相对(?!扭曲)|相比|比较', r'\brelative(?:ly)?\b(?! distortion)|compared (?:with|to)|\bthan (?:in |that of )?other', '相对变化被写成绝对变化'),
 '平均': (r'平均', r'\bon average\b|\baverage\b|\bmean\b', '平均效应被写成普遍效应，或反过来'),
 '程度': (r'主要|大多|多数|部分|大部分', r'\b(?:mainly|primarily|largely|mostly|most|partly|some)\b', '“主要”被写成“全部”'),
 '不显著': (r'(?:不|没有|无|未见?|均无)显著', r'insignificant|\b(?:not|no|nor)\b[^.;,]{0,25}\bsignificant(?:ly)?', '不显著被写成没有影响或有影响'),
 '否定': (r'没有|并未|未能|未必|并不|不会', r"\b(?:not|no|nor|never|without|neither)\b|n[’']t\b", '肯定否定颠倒'),
 '让步': (r'即使|尽管|虽然|即便', r'\beven (?:if|though|when)\b|\balthough\b|\bthough\b|\bdespite\b', '“即使”被写成事实'),
 '因果': (r'导致|因此|因而|从而|所以|由于|因为|使得|原因', r'\b(?:lead(?:s|ing)? to|caus(?:e|es|ed|ing)|result(?:s|ing)? in|therefore|thus|because|due to|hence|reasons?)\b', '多加或丢掉因果'),
 '留余地': (r'可能|或许|有助于|可以', r'\b(?:may|might|could|can|helps?)\b', '解释被写成定论'),
 '范围': (r'第一批|第二批|只有|只|仅|一般|其余|前四分', r'\bfirst (?:\w+ )?batch|\bsecond batch|\bonly\b|\bordinary\b|\bother\b|\bquartile\b', '子样本结论被写成总体结论'),
 '核算口径': (r'净|隐含|账面|测算|情景', r'\b(?:net|embed(?:s|ded)|embod\w+|report(?:ed)?|scenario|simulat\w+)\b', '净变化写成增量，或测算写成观测')}
def load(f, titles):
    t = open(f, encoding='utf-8').read().replace('\r', '')
    if f.endswith('.tex'):
        t = re.sub(r'(?<!\\)%.*', '', t); body = []
        a = re.search(r'\\begin\{abstract\}(.*?)\\end\{abstract\}', t, re.S)
        for w in titles or []:
            if w in ('摘要', 'Abstract') and a: body.append(a.group(1)); continue
            m = re.search(r'\\section\{' + re.escape(re.sub(r'^[\d.]+ ', '', w)) + r'\}(.*?)(?=\\section\{|\\end\{document\}|\Z)', t, re.S)
            if not m: sys.exit(f'{f} 里找不到节：{w}')
            body.append(m.group(1))
        t = '\n\n'.join(body) if titles else t
        t = re.sub(r'\\label\{[^}]*\}', '', t); t = re.sub(r'\\(?:text|emph|textit|textbf|mathrm)\{([^}]*)\}', r'\1', t)
        t = t.replace('---', '—').replace('--', '–').replace('$', '').replace('\\%', '%').replace('\\;', ' ')
    elif titles and re.search(r'^#+ ', t, re.M):      # 没有标题的文件（例如只含译文）整篇读入
        out = []
        for w in titles:
            m = re.search(rf'^#+ {re.escape(w)}\s*$', t, re.M)
            if not m: sys.exit(f'{f} 里找不到标题：{w}')
            r = t[m.end():]; n = re.search(r'^(#{1,3} |---\s*$)', r, re.M); out.append(r[:n.start()] if n else r)
        t = '\n\n'.join(out)
    return [p.strip() for p in re.split(r'\n\s*\n', t) if len(p.strip()) > 40 and not re.match(r'\s*(#|\||!\[|```|\$\$|\\begin|\*\*关键词)', p)]
zh = lambda t: len(CJK.findall(t)) > len(t) * .2
def bare(t):      # 去掉引用、章节号、化学式下标，免得混进数字和分句
    t = re.sub(r'\\cite[tp]?\{[^}]*\}|[（(][^（()）]*\d{4}[a-z]?[)）]', '', t).replace('**', '').replace('$', '').replace('\\text', '')
    t = re.sub(r'(?:Sections?|Tables?|Figures?)[ ~](?:\\ref\{[^}]*\}|\d+(?:\.\d+)*)|第 ?\d+(?:\.\d+)* ?节', '', t)
    return re.sub(r'(?<=[A-Z}])_\{?[\dx.]+\}?', '', t)
WORD = {w: str(i) for i, w in enumerate('one two three four five six seven eight nine ten eleven twelve'.split(), 1) if i > 2}
WORD.update({w: str(i) for i, w in enumerate('January February March April May June July August September October November December'.split(), 1)})
def nums(t):
    t = re.sub(r'(?<=\d),(?=\d{3})', '', bare(t)); t = re.sub(r'\b(' + '|'.join(WORD) + r')\b', lambda m: WORD[m.group()], t)
    return set(re.findall(r'\d+(?:\.\d+)?', t))
def cites(t): return set(re.findall(r'(?:19|20)\d{2}[a-z]?(?=[)）；;])', t)) | {k.strip() for m in re.findall(r'\\cite[tp]?\{([^}]*)\}', t) for k in m.split(',')}
def grams(t):
    t = bare(t)
    if zh(t): t = re.sub(r'[^\u4e00-\u9fff0-9.]', '', t); return collections.Counter(t[i:i+2] for i in range(len(t) - 1))
    return collections.Counter(w[:6] for w in re.findall(r'[a-z0-9.]{3,}', t.lower()) if w not in ('the', 'and', 'that', 'with', 'for', 'are', 'this'))
def over(a, b): return sum((a & b).values()) / max(1, sum(a.values()))
def sents(t):
    t = bare(t); return [s.strip() for s in (re.findall(r'[^。？！；]+[。？！；]?', t) if zh(t) else re.split(r'(?<=[.?!;])\s+(?=[A-Zw“"\\])', t)) if len(s.strip()) > (12 if zh(t) else 30)]
def align(A, B):
    """段数不同时，把多的一方按顺序并成组，使数字、引用、用词和篇幅最吻合。返回 [(旧段号组, 新段号组)]"""
    if len(A) == len(B): return [([i], [i]) for i in range(len(A))]
    if len(A) < len(B): return [(i, j) for j, i in align(B, A)]
    same = zh(A[0]) == zh(B[0]); ta, tb = sum(map(len, A)), sum(map(len, B))
    def score(i, k, j):
        o = '\n'.join(A[i:k]); x, y = nums(o), nums(B[j]); r = (len(o) / ta) / (len(B[j]) / tb)
        return 2 * len(x & y) / max(1, len(x) + len(y)) + (3 * over(grams(o), grams(B[j])) + 3 * over(grams(B[j]), grams(o)) if same else 0) - (.3 if same else 1) * abs(math.log(r))
    m, n = len(A), len(B); best = {(0, 0): (0, None)}
    for j in range(n):
        for k in range(j + 1, m - (n - j - 1) + 1):
            c = [(best[(i, j)][0] + score(i, k, j), i) for i in range(j, k) if (i, j) in best]
            if c: best[(k, j + 1)] = max(c)
    out, k = [], m
    for j in range(n, 0, -1): i = best[(k, j)][1]; out.append((list(range(i, k)), [j - 1])); k = i
    return out[::-1]
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('old'); ap.add_argument('new'); ap.add_argument('--titles', nargs='+'); ap.add_argument('--titles-new', nargs='+', help='新版标题不同时用')
    ap.add_argument('--loose', type=float, default=.45, help='句子重合度低于它就列出（默认 0.45）'); a = ap.parse_args()
    A, B = load(a.old, a.titles), load(a.new, a.titles_new or a.titles); same = zh(A[0]) == zh(B[0]); hits = 0
    print(f'原版 {len(A)} 段，新版 {len(B)} 段，{"同语言" if same else "中英对照"}')
    allnew = nums(' '.join(B)); allold = nums(' '.join(A))
    for ia, jb in align(A, B):
        o, n = '\n'.join(A[i] for i in ia), '\n'.join(B[j] for j in jb); out = []
        lost, more = nums(o) - nums(n), nums(n) - nums(o)
        if lost: out.append(f'数字少了 {sorted(lost)}' + ('' if lost - allnew else '（在别的段落里还有）'))
        if more: out.append(f'数字多了 {sorted(more)}' + (f'，其中全文原来没有的 {sorted(more - allold)}，要逐个找到出处' if more - allold else ''))
        c = cites(o) ^ cites(n)
        if c and (o.count('\\cite') > 0) == (n.count('\\cite') > 0): out.append(f'引用不一致 {sorted(c)}')
        for k, (z, e, why) in HINGE.items():
            x, y = [len(re.findall(z if zh(t) else e, bare(t), re.I)) for t in (o, n)]
            if (same and x != y) or (not same and bool(x) != bool(y)): out.append(f'[{k}] {x} → {y}：留意{why}')
        if same:
            gn, go = grams(n), grams(o)
            out += [f'原句可能丢了或改了意思：{s}' for s in sents(o) if over(grams(s), gn) < a.loose]
            out += [f'新句原版里找不到依据：{s}' for s in sents(n) if over(grams(s), go) < a.loose]
        if out: hits += len(out); print(f'\n## 原第 {"、".join(str(i+1) for i in ia)} 段 → 新第 {"、".join(str(j+1) for j in jb)} 段'); print('\n'.join('- ' + x for x in out))
    print(f'\n共 {hits} 条线索。逐条回原文核对；没有线索的段落也要通读一遍，换了主语、比较对象这类错误它查不出来。')
if __name__ == '__main__': main()

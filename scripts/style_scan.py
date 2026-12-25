#!/usr/bin/env python3
"""写法体检：python3 style_scan.py 文件.md [更多文件]     中文、英文自动识别，按段落给出句长等指标。
参考值来自一篇论文 9 个版本的 Pangram 检测（见 references/evidence.md），样本小，只用来找“哪段最该改”，不能当成 AI 率。
另外列出可能难读的句子：通顺优先于句长，难读的长句要拆。"""
import re, statistics as st, sys
CJK = re.compile(r'[\u4e00-\u9fff]')
STOCK = r'\b(?:delve|landscape|multifaceted|notably|crucial(?:ly)?|comprehensive|furthermore|moreover|pivotal|groundbreaking|underscor\w+|shed(?:s)? light|pave(?:s)? the way|stark contrast|surge[sd]?|leverag\w+|play(?:s)? a (?:key|vital|crucial) role|it is worth noting)\b'
ZSTOCK = r'值得注意的是|不容忽视|至关重要|显而易见|综上所述|不仅.{1,20}而且|为.{1,12}提供了(?:新的)?(?:思路|视角|借鉴)|跃升|鲜明对比|深刻|赋能|抓手'
def strip(t):
    t = re.sub(r'\\cite[tp]?\{[^}]*\}|<[^>]+>|\*\*', '', t); return re.sub(r'[（(][^（()）]*\d{4}[a-z]?[)）]', '', t)
def scan(p):
    p = strip(p); zh = len(CJK.findall(p)) > len(p) * .2
    if zh:
        S = [s for s in re.split(r'[。？！；]', p) if len(s.strip()) > 3]; L = [len(s) for s in S]; W = len(p)
        short, long_, lo, hi = 25, 70, 45, 15
    else:
        S = [s for s in re.split(r'(?<=[.?!])\s+(?=[A-Z“"$\\])', p) if len(s.split()) > 2]; L = [len(s.split()) for s in S]; W = len(p.split())
        short, long_, lo, hi = 12, 35, 27, 30
    if not L: return None
    r = dict(n=W, sents=len(L), mean=st.mean(L), sd=st.pstdev(L), short=100 * sum(x <= short for x in L) / len(L), long=100 * sum(x >= long_ for x in L) / len(L),
             stock=re.findall(ZSTOCK if zh else STOCK, p, re.I), zh=zh)
    r['ing'] = 0 if zh else len(re.findall(r', (?:\w+ly )?\w+ing\b', p))
    r['flag'] = [m for c, m in ((r['mean'] < lo, '句子偏短'), (r['long'] < hi and len(L) >= 4, '缺长句'), (r['sd'] < (15 if zh else 8) and len(L) >= 4, '句长太匀'), (r['ing'] >= 3, '-ing 从句多'), (r['stock'], '套话')) if c]
    return r
def hard(p):
    """列出可能难读的句子。只给线索，是否真的绕口要读出来判断。"""
    p = strip(p); zh = len(CJK.findall(p)) > len(p) * .2; out = []
    if zh:
        for s in re.split(r'(?<=[。？！；])', p):
            w = []; c = re.split(r'[，、：；。]', s)
            if len(s) > 110: w.append(f'{len(s)} 字')
            if any(x.count('的') >= 4 for x in c): w.append('一个分句里“的”太多')
            if max(map(len, c)) > 45: w.append('分句太长，中间没有停顿')
            if w: out.append((w, s.strip()))
    else:
        for s in re.split(r'(?<=[.?!])\s+(?=[A-Z“"$\\])', p):
            w = []; n = len(s.split())
            if n > 50: w.append(f'{n} 词')
            if re.search(r'(?:\b(?:of|in|for|on|with|from|at|by)\b(?: [\w’\'-]+){1,3} ){4,}', s + ' '): w.append('介词短语连成串')
            q = re.sub(r'difference-in-differences|triple-differences|two-way fixed', 'x', s)
            m = re.search(r'\b\w+(?:-\w+)+ (?:(?!of\b|in\b|and\b|or\b|to\b|for\b|on\b|is\b|are\b|that\b|the\b|with\b|by\b)\w+ ){0,3}\w+(?:-\w+)+ \w+(?: \w+)?', q)
            if m: w.append(f'名词前修饰堆叠“{m.group()}”，展开说')
            if re.search(r'\w—[^—]{25,}—\w', s): w.append('破折号插入语把句子切断')
            if re.search(r'\b(?:cities|firms|regions|countries|provinces|studies|workers|households|those) (?:\w+ ){0,4}(?:whose|which|that|where)\b(?: [\w%’\'-]+){12,}? (?:exhibit|show|record|see|experience|have|are|is|increase|decrease|decline)\b', s, re.I): w.append('主语和动词离得太远')
            if w: out.append((w, s.strip()))
    return out
def main():
    if len(sys.argv) < 2: print(__doc__); return
    for f in sys.argv[1:]:
        ps = [p.strip() for p in re.split(r'\n\s*\n', open(f, encoding='utf-8').read().replace('\r', '')) if p.strip()]
        ps = [p for p in ps if not re.match(r'(#|\||!\[|```|---|\*\*关键词|\$\$)', p) and len(p) > 60]
        print(f'\n== {f}\n段  字/词  句数  均长  离散  短句%  长句%  -ing  提示')
        for i, r in enumerate(map(scan, ps), 1):
            if r: print(f"{i:<3} {r['n']:<6} {r['sents']:<4} {r['mean']:5.0f} {r['sd']:5.0f} {r['short']:6.0f} {r['long']:6.0f} {r['ing']:5} {'；'.join(r['flag'])} {r['stock'] or ''}")
        for i, p in enumerate(ps, 1):
            for w, s in hard(p): print(f'  难读？第 {i} 段（{"；".join(w)}）：{s}')
        a = scan(' '.join(ps)); ref = '参考 达标版：均长 49–51 字，≥70 字占 22–26%；未达标版：41–43 字，11–14%' if a['zh'] else '参考 达标版：均长 28–29 词，≥35 词占 33–38%；未达标版：25–28 词，25–32%'
        print(f"全文 均长 {a['mean']:.0f}，长句 {a['long']:.0f}%，短句 {a['short']:.0f}%，-ing {1000*a['ing']/a['n']:.1f}‰ | {ref}")
if __name__ == '__main__': main()

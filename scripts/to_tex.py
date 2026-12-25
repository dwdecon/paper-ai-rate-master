#!/usr/bin/env python3
"""把校对好的英文 .md 转成 LaTeX 段落：python3 to_tex.py --proj DIR 英文.md [输出.tex]
config.json 里要有 cites（"Zhang et al., 2023": "bib键"）、sections（"5.2": "sec:标签"）和
refs（"Table 3": "tab:标签"、"Figure 2": "fig:标签"、"Eq. 1": "eq:标签"、"Appendix B": "app:标签"）。
有没登记的引用、章节、图表或残留的非 ASCII 字符时直接报错，不会悄悄漏掉。只转换，不改论文文件。"""
import json, os, re, sys
MONTH = 'January February March April May June July August September October November December'.split()
AUTH = re.compile(r"[^\W\d_][^\d;()]*, \d{4}[a-z]?$")          # “作者, 年份”；(2010–2019)、(in 2021) 这类不是文献
KIND = {'Table': 'Table', 'Figure': 'Figure', 'Fig.': 'Figure', 'Eq.': 'Eq.', 'Equation': 'Eq.', 'Appendix': 'Appendix'}
NUM = r'(?:[A-Z]\.?\d+(?:\.\d+)?|\d+|[A-Z](?![A-Za-z]))'; ITEM = r'\(?' + NUM + r'(?:[a-z](?![a-z]))?\)?'
def conv(s, C, S, R):
    miss = []
    def par(m):               # 括号里可以全是文献，也可以混着表号或说明：(Table 3; Zhang et al., 2023)
        k = [x.strip() for x in m.group(1).split(';')]; lit = [x for x in k if AUTH.match(x)]
        if not lit: return m.group(0)
        bad = [x for x in lit if x not in C]; miss.extend(bad)
        if bad: return m.group(0)
        if len(lit) == len(k): return '\\citep{' + ','.join(C[x] for x in k) + '}'
        out = []
        for x in k:
            if x not in lit: out.append(x)
            elif out and out[-1].startswith('\\citealp{'): out[-1] = out[-1][:-1] + ',' + C[x] + '}'
            else: out.append('\\citealp{' + C[x] + '}')
        return '(' + '; '.join(out) + ')'
    def txt(m):
        k = f'{m.group(1)}, {m.group(2)}'
        if m.group(1) in MONTH: return m.group(0)
        if k not in C: miss.append(k); return m.group(0)
        return '\\citet{' + C[k] + '}'
    s = re.sub(r'((?:[A-Z][\w’\'-]+)(?: et al\.| (?:&|and) [A-Z][\w-]+)?) \((\d{4}[a-z]?)\)', txt, s)
    s = re.sub(r'\(([^()]*)\)', par, s)
    s = re.sub(r'(?<!\\)([%&#])', r'\\\1', s)
    s = re.sub(r'(\d+(?:\.\d+)?) ([kMGT]?[gt])CO₂/kWh', r'$\1\\;\\text{\2CO}_2/\\text{kWh}$', s)
    s = re.sub(r'(\d+(?:\.\d+)?) ± (\d+(?:\.\d+)?)', r'$\1 \\pm \2$', s)
    for a, b in (('NO₂', '$\\text{NO}_2$'), ('CO₂', '$\\text{CO}_2$'), ('SO₂', '$\\text{SO}_2$'), ('NOₓ', '$\\text{NO}_x$'), ('PM₂.₅', '$\\text{PM}_{2.5}$'),
                 ('“', '``'), ('”', "''"), ('‘', '`'), ('’', "'"), ('—', '---'), ('–', '--'), ('×', '$\\times$'), ('−', '$-$')): s = s.replace(a, b)
    s = re.sub(r'\bp-value', '$p$-value', s)
    def sec(m):
        if m.group(1) not in S: miss.append('Section ' + m.group(1)); return m.group(0)
        return 'Section~\\ref{' + S[m.group(1)] + '}'
    s = re.sub(r'Section (\d+(?:\.\d+)*)', sec, s)
    def ref(m):               # Table 3 / Tables 14–16 / Figures 1a and 2 / Eq. (1) / Appendix B，编号逐个换成标签
        w = m.group(1); kind = KIND[w[:-2] + '.' if w.endswith('s.') else w.rstrip('s')]; eq = kind == 'Eq.'
        def one(n):
            num, sub = (n.group(1), n.group(2) or '')
            if f'{kind} {num}{sub}' in R: num, sub = num + sub, ''
            if f'{kind} {num}' not in R: miss.append(f'{kind} {num}'); return n.group(0)
            return ('\\eqref{' if eq else '\\ref{') + R[f'{kind} {num}'] + '}' + sub
        return w + '~' + re.sub(r'\(?(' + NUM + r')([a-z](?![a-z]))?\)?' if eq else '(' + NUM + r')([a-z](?![a-z]))?', one, m.group(2))
    s = re.sub(r'\b(Tables?|Figures?|Figs?\.|Eqs?\.|Equations?|Appendix) (' + ITEM + r'(?:(?:, and |, | and |--)' + ITEM + ')*)', ref, s)
    miss += [f'非 ASCII 字符 {c!r}' for c in sorted(set(re.findall(r'[^\x00-\x7f]', s)))]
    return s, miss
def main():
    a = sys.argv[1:]
    if '--proj' not in a: print(__doc__); return
    i = a.index('--proj'); cfg = json.load(open(os.path.join(a[i+1], 'config.json'), encoding='utf-8')); del a[i:i+2]
    ps = open(a[0], encoding='utf-8').read().strip().split('\n\n'); out = []; miss = []
    for p in ps: t, m = conv(p, cfg.get('cites', {}), cfg.get('sections', {}), cfg.get('refs', {})); out.append(t); miss += m
    if miss: sys.exit('先补齐 config.json 或改正原文，未输出：\n' + '\n'.join(dict.fromkeys(miss)))
    t = '\n\n'.join(out) + '\n'
    if len(a) > 1: open(a[1], 'w', encoding='utf-8').write(t); print('输出', a[1], len(out), '段，引用', len(set(k for m in re.findall(r'\\cite[tp]\{([^}]*)\}', t) for k in m.split(','))), '篇')
    else: print(t)
if __name__ == '__main__': main()

#!/usr/bin/env python3
"""合并改写后的文字之后，核对 LaTeX 里不该动的东西：python3 check_tex.py 改前.tex 改后.tex
逐字节比较图、表、公式环境，再比较标题、标签、交叉引用、文献引用和宏包等导言区内容。
只列差别，不判断对错：有意的改动（合并章节、删重复段落时一起去掉的引用）看过即可，其余都要查。退出码 1 表示有差别。"""
import collections, re, sys
ENV = r'(?:table|sidewaystable|longtable|tabularx?|tabulary|tblr|figure|equation|align|gather|multline|tikzpicture)\*?'
def load(f):
    b = open(f, 'rb').read(); crlf = b.count(b'\r\n'); lf = b.count(b'\n') - crlf
    return b.decode('utf-8').replace('\r\n', '\n'), ('CRLF' if crlf > lf else 'LF') + ('（混用）' if crlf and lf else '')
def envs(t):      # 只取最外层，里面嵌套的 tabular 随外层一起比较
    out, at = [], 0
    while True:
        m = re.search(r'\\begin\{(' + ENV + r')\}', t[at:])
        if not m: return out
        i = at + m.start(); n = re.escape(m.group(1)); d = 0
        for k in re.finditer(rf'\\(begin|end)\{{{n}\}}', t[i:]):
            d += 1 if k.group(1) == 'begin' else -1
            if d == 0: at = i + k.end(); break
        else: sys.exit(f'环境没有闭合：{m.group(1)}，第 {t[:i].count(chr(10)) + 1} 行')
        out.append(t[i:at])
def name(e):
    l = re.search(r'\\label\{([^}]*)\}', e); return re.match(r'\\begin\{([^}]*)\}', e).group(1) + ' ' + (l.group(1) if l else e[:60].replace('\n', ' '))
def items(t):
    t = re.sub(r'(?<!\\)%.*', '', t); C = collections.Counter
    keys = lambda c: C(k.strip() for m in re.findall(rf'\\{c}\*?(?:\[[^\]]*\])*\{{([^}}]*)\}}', t) for k in m.split(','))
    return {'标题': C(re.findall(r'\\(?:sub)*section\*?\{.*\}', t)), '标签': keys('label'), '交叉引用': keys('(?:eq|page|auto|c|C)?ref'),
            '文献引用': keys(r'(?:no)?cite[a-zA-Z]*'), '导言区': C(l for l in t.split('\\begin{document}')[0].split('\n') if l.strip())}
def main():
    if len(sys.argv) != 3: print(__doc__); return
    (a, ea), (b, eb) = map(load, sys.argv[1:]); bad = 0
    if ea != eb: bad += 1; print(f'换行符变了：{ea} → {eb}')
    A, B = envs(a), envs(b); lost, more = collections.Counter(A) - collections.Counter(B), collections.Counter(B) - collections.Counter(A)
    print(f'图表公式环境 {len(A)} → {len(B)}，逐字节相同 {len(A) - sum(lost.values())} 个' + ('，顺序也相同' if A == B else ''))
    for e in lost: bad += 1; print('  改前有、改后没有或被改动：', name(e))
    for e in more: bad += 1; print('  改后多出或被改动：', name(e))
    if A != B and not lost and not more: bad += 1; print('  内容相同，但先后顺序变了')
    x, y = items(a), items(b)
    for k in x:
        d, u = x[k] - y[k], y[k] - x[k]
        gone = [i for i in d if i not in y[k]]
        if not d and not u: print(f'{k}：{sum(x[k].values())} 处，全部相同'); continue
        bad += 1; print(f'{k}：{sum(x[k].values())} → {sum(y[k].values())} 处')
        for i, n in d.items(): print(f'  少 {n} 处：{i}' + ('（全文已不再出现）' if i in gone else ''))
        for i, n in u.items(): print(f'  多 {n} 处：{i}')
    dead = set(y['交叉引用']) - set(y['标签'])
    if dead: bad += 1; print('指向不存在标签的引用：', sorted(dead))
    print('没有差别' if not bad else '以上差别逐条确认；确认后再编译看版面'); sys.exit(bool(bad))
if __name__ == '__main__': main()

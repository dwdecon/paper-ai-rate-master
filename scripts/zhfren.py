#!/usr/bin/env python3
"""中文 -> 法语 -> 英文，面向经管论文。只用标准库。fr / en / direct 走 DeepL；用别的翻译工具走 export / import，不联网。

  python3 zhfren.py --proj DIR check  稿.md 标题...            预处理预览，不联网
  python3 zhfren.py --proj DIR fr     稿.md 前缀 标题...       得到 前缀_法语.xml
  python3 zhfren.py --proj DIR en     稿.md 前缀 标题...       读 前缀_法语_校对.xml，得到 前缀_英文.xml
  python3 zhfren.py --proj DIR direct 稿.md 前缀 标题...       直接中译英（对照用），得到 前缀_英文.xml
  python3 zhfren.py --proj DIR verify 稿.md 英文.md 标题...    校对后的英文对中文：数字、单位、引用、术语、残留中文
  python3 zhfren.py --proj DIR export 来源 待译.txt 标题...          换别的翻译工具：公式和引用换成 [[编号]]，译文里原样保留
  python3 zhfren.py --proj DIR import 来源 译文.txt 输出.xml 标题...  译文导回，编号、段数对不上就不写文件；数字、单位、术语有出入会列出来
                                                              来源是 稿.md，或上一步的 .xml（不用写标题）
  python3 zhfren.py fix 输入.xml 修改.tsv 输出.xml|.md         套用校对（每行：原因<Tab>原文<Tab>改后），并写 校对记录
可加 --only 4,5 只处理这几段（跨节连续编号，从 1 起）。

DIR 里要有 config.json 和 glossary.tsv（见 assets/project-template）。
DeepL 密钥（用别的工具不需要）：环境变量 DEEPL_API_KEY，或 ~/.config/deepl/key。不要放进论文文件夹。"""
import collections, concurrent.futures as cf, hashlib, html, json, os, re, sys, urllib.error, urllib.request
import time, random

OWN = 'econpolish-'   # 本流水线建的术语表前缀，别人的术语表不碰。沿用旧名，改了就认不出账号里已有的那份
CJK = re.compile(r'[\u4e00-\u9fff]')
CFG, TERMS = {}, []

# ---------- 翻译规则：贴近原文的规则实测优于“拆短句”“写平实”的规则 ----------
RULES = {
 'FR': ['Translate closely, following the information order of the source wherever French grammar allows.',
        'Keep the sentence boundaries of the source.',
        'Write in the register of an empirical economics journal article in French.',
        'Use the present tense for findings and the past tense for policy events.',
        'Keep the strength of every claim as in the source, including qualifiers such as 主要 ("principalement"), 相对 ("relatif"), 平均而言 ("en moyenne"), and 不显著 ("non significatif").',
        'Keep every number, unit, and comparison group. Write "points de pourcentage" only where the source says 个百分点.',
        'Translate a verb with a conjugated verb. Do not turn actions into noun phrases or chains of participles.'],
 'FR-EN': ['Translate closely, following the information order of the source wherever English grammar allows.',
        'Keep the sentence boundaries of the source.',
        'Use the simple present for findings and the past tense for policy events.',
        'Keep the strength of every claim as in the source, including every qualifier.',
        'Keep every number, unit, and comparison group. Write "percentage points" only where the source says "points de pourcentage".',
        'Translate a verb with a finite verb. Do not turn actions into noun phrases or chains of -ing clauses.',
        'Repeat the same English term each time a technical term recurs.'],
 'ZH-EN': ['Translate closely, following the information order of the source wherever English grammar allows.',
        'Keep the sentence boundaries of the source.',
        'Use the simple present for findings and the past tense for policy events.',
        'Keep the strength of every claim as in the source, including qualifiers such as 主要 ("mainly"), 相对 ("relative"), 平均而言 ("on average"), and 不显著 ("not significant").',
        'Keep every number, unit, and comparison group. A % sign in the source stays "%". Write "percentage points" only where the source says 个百分点.',
        'Repeat the same English term each time a technical term recurs.']}
assert all(len(r) <= 10 and all(len(x) <= 300 for x in r) for r in RULES.values()), 'DeepL 限制：每组最多 10 条，每条 300 字符'

# ---------- 项目设置 ----------
def load(d):
    CFG.update(json.load(open(os.path.join(d, 'config.json'), encoding='utf-8')))
    for l in open(os.path.join(d, 'glossary.tsv'), encoding='utf-8'):
        l = l.rstrip('\r\n')
        if l.strip() and l[0] != '#':
            c = l.split('\t'); assert len(c) == 3, '术语表每行三列：中文<Tab>法语<Tab>英文 -> ' + l
            TERMS.append(tuple(x.strip() for x in c))

# ---------- DeepL ----------
def key(): return (os.environ.get('DEEPL_API_KEY') or open(os.path.expanduser('~/.config/deepl/key')).read()).strip()
def api(method, path, body=None):
    k = key(); host = 'https://api-free.deepl.com' if k.endswith(':fx') else 'https://api.deepl.com'
    for n in range(7):        # 免费版限流很紧：遇到 429/503 等一会儿再试
        req = urllib.request.Request(host + path, method=method, data=None if body is None else json.dumps(body).encode(),
            headers={'Authorization': 'DeepL-Auth-Key ' + k, 'Content-Type': 'application/json', 'User-Agent': 'translation-script/1.0'})
        try:
            with urllib.request.urlopen(req, timeout=60) as r: return json.loads(r.read() or b'null')
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or n == 6: sys.exit(f'DeepL {e.code}: {e.read().decode()[:400]}')
        time.sleep(min(12, 1.5 * 2 ** n) * (.7 + .6 * random.random()))

def glossary_id():
    """有的套餐只允许 1 个术语表，所以把中英、中法、法英三套词典放进同一个。"""
    if not TERMS: return None
    dicts = []
    for a, b, i, j in (('zh', 'en', 0, 2), ('zh', 'fr', 0, 1), ('fr', 'en', 1, 2)):
        e = {t[i]: t[j] for t in TERMS if t[i] and t[j]}
        if e: dicts.append({'source_lang': a, 'target_lang': b, 'entries': '\n'.join(f'{x}\t{y}' for x, y in e.items()), 'entries_format': 'tsv'})
    name = OWN + hashlib.sha1(json.dumps(dicts).encode()).hexdigest()[:10]
    old = api('GET', '/v3/glossaries')['glossaries']
    for g in old:
        if g['name'] == name: return g['glossary_id']
    for g in old:
        if g['name'].startswith(OWN): api('DELETE', '/v3/glossaries/' + g['glossary_id'])   # 只清理本流水线的旧版
    return api('POST', '/v3/glossaries', {'name': name, 'dictionaries': dicts})['glossary_id']

# ---------- 预处理：锁定公式和引用 ----------
def plain_math(t):
    t = t.strip('$')
    for a, b in ((r'\text{CO}_2', 'CO₂'), (r'\text{NO}_2', 'NO₂'), (r'\text{NO}_x', 'NOₓ'), (r'\text{kgCO}_2', 'kgCO₂'), (r'\text{SO}_2', 'SO₂'),
                 (r'\text{PM}_{2.5}', 'PM₂.₅'), (r'\pm', '±'), (r'\times', '×'), (r'\;', ' '), (r'\,', ' '), (r'\%', '%')): t = t.replace(a, b)
    return re.sub(r'\\text\{([^}]*)\}', r'\1', t)
ITEM = r'[^；（）]*?[A-Za-z.\u4e00-\u9fff][,，] ?\d{4}[a-z]?'
def protect(p):
    p = html.escape(p.replace('**', '').strip(), quote=False)
    def cite(m):
        s = m.group(1)
        for a, b in CFG.get('names', {}).items(): s = s.replace(a, html.escape(b, quote=False))
        return '<c>(' + s.replace('，', ', ').replace('；', '; ').replace('  ', ' ') + ')</c>'
    p = re.sub(rf'（({ITEM}(?:；{ITEM})*)）', cite, p)
    p = re.sub(r'([A-Z][A-Za-z-]+(?: et al\.| &amp; [A-Z][a-z]+)?)（(\d{4})）', r'<c>\1 (\2)</c>', p)
    return re.sub(r'\$[^$]+\$', lambda m: '<m>' + plain_math(m.group()) + '</m>', p)
def section(md, title):
    m = re.search(rf'^(#+) {re.escape(title)}\s*$', md, re.M)
    if not m: sys.exit('找不到标题：' + title)
    rest = md[m.end():]; n = re.search(r'^(#{1,3} |---\s*$)', rest, re.M); body = rest[:n.start()] if n else rest
    return [x.strip() for x in re.split(r'\n\s*\n', body) if x.strip() and not re.match(r'\s*(\||!\[|\$\$|```|<|\*\*关键词|\*注)', x)]
def abbreviate(ps):
    """同一节内，全称首次出现后统一换成简称。config: abbrev=[{first, later, use}]"""
    for ab in CFG.get('abbrev', []):
        out, seen = [], False
        for p in ps:
            if seen: p = p.replace(ab['later'], f" {ab['use']} ")
            elif ab['first'] in p:
                i = p.index(ab['first']) + len(ab['first']); seen = True; p = p[:i] + p[i:].replace(ab['later'], f" {ab['use']} ")
            out.append(p)
        ps = out
    return ps
def source(path, titles, only=None):
    md = open(path, encoding='utf-8').read().replace('\r', '')
    ps = [protect(x) for t in titles for x in abbreviate(section(md, t))]
    return [ps[i - 1] for i in only] if only else ps
def pieces(p, size=230):          # 按句切小块，避免长段漏译
    out = ['']
    for s in re.findall(r'[^。？！；]*[。？！；]|[^。？！；]+$', p):
        if out[-1] and len(out[-1]) + len(s) > size and not out[-1].endswith('；'): out.append('')
        out[-1] += s
    return out
def pieces_fr(p, size=690):
    out = ['']
    for x in re.findall(r'.*?(?:(?<!al)(?<!No)(?<!n°)(?<!cf)[.?!](?=\s)|$)\s*', p):   # “al.”“No.”后面不是句末，切开会弄断标签
        if out[-1] and len(out[-1]) + len(x) > size: out.append('')
        out[-1] += x
    return [o for o in out if o.strip()]
def clean(t): return html.unescape(re.sub(r'</?[mc]>', '', t)).replace('  ', ' ').strip()

# ---------- 核对 ----------
NUM = 'one two three four five six seven eight nine ten eleven twelve'.split()
MON = 'January February March April May June July August September October November December'.split()
FRX = dict(zip('deux trois quatre cinq six sept huit neuf dix onze douze'.split(), NUM[1:]))
FRX.update(zip('janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split(), MON))
def fr2en(t):                     # 法语数字写法换成英文写法，只供核对
    t = re.sub(r'(?<=\d),(?=\d)', '.', t); t = re.sub(r'points? de pourcentage', 'percentage points', re.sub(r'[\u00a0\u202f ]+%', '%', t))
    for a, b in FRX.items(): t = re.sub(rf'\b{a}\b', b, t)
    return t
def nums(t):
    t = re.sub(r'第[一二三四五六七八九十]+|四分之一|一半', '', re.sub(r'<c>.*?</c>', '', t)); t = re.sub(r'(?<=\d),(?=\d{3})', '', t)
    c = collections.Counter(re.findall(r'\d+(?:\.\d+)?', t))
    for ws in (NUM, MON):
        for i, w in enumerate(ws, 1): c[f'~{i}'] += len(re.findall(rf'\b{w}\b', t))
    return c
def num_diff(a, b):
    a, b = nums(a), nums(b); sp = {k[1:]: v for k, v in b.items() if k[0] == '~'}
    a = {k: v for k, v in a.items() if k[0] != '~'}; b = {k: v for k, v in b.items() if k[0] != '~'}
    return ({k: v - b.get(k, 0) for k, v in a.items() if v > b.get(k, 0) + sp.get(k, 0)}, {k: v - a.get(k, 0) for k, v in b.items() if v > a.get(k, 0)})
def units(t):
    t = t.replace('-percentage-point', ' percentage points')
    return (sorted(re.findall(r'(\d+(?:\.\d+)?) ?(?:个百分点|percentage points?)', t)), sorted(re.findall(r'(\d+(?:\.\d+)?) ?(?:%|percent\b)', t)))
def stem(s): return re.sub(r'(ies|y|s)\b', '', re.sub(r'[^a-z ]', ' ', s.lower())).split()
def check(src, out, tagged=True):
    k = []; lost, more = num_diff(src, out if tagged else re.sub(r'\([^()]*\d{4}[a-z]?\)|\b[A-Z][\w-]+(?: et al\.| & [A-Z]\w+)? \(\d{4}\)', '', out))
    if lost or more: k.append(f'数字：漏 {lost}，多 {more}')
    if units(src) != units(out): k.append(f'单位（% 与百分点）：{units(src)} / {units(out)}')
    for t, lab in (('c', '引用'), ('m', '公式')):
        x = sorted(re.findall(rf'<{t}>(.*?)</{t}>', src))
        if tagged:
            y = sorted(re.findall(rf'<{t}>(.*?)</{t}>', out))
            if x != y: k.append(f'{lab}：{x} / {y}')
        else:
            miss = [clean(c) for c in x if clean(c) not in out]
            if miss: k.append(f'{lab}缺失：{miss}')
    if CJK.search(clean(out)): k.append('残留中文')
    return k
def terms(src, en):
    left, words, miss = src, ' ' + ' '.join(stem(clean(en))) + ' ', []
    for zh, _, e in sorted(TERMS, key=lambda r: -len(r[0])):
        if zh in left:
            left = left.replace(zh, '□')
            if e and ' ' + ' '.join(stem(e)) + ' ' not in words: miss.append(f'{zh}→{e}')
    return miss

# ---------- 翻译 ----------
def translate(step, path, pre, titles, only):
    zh = source(path, titles, only); gid = glossary_id()
    if step == 'en':
        src = open(pre + '_法语_校对.xml', encoding='utf-8').read().strip().split('\n\n')
        assert len(src) == len(zh), f'法语 {len(src)} 段，中文 {len(zh)} 段，对不上'
        s, t, rules, ctx, cut = 'FR', 'EN-US', RULES['FR-EN'], CFG.get('context_fr', ''), pieces_fr
    else: src, s, t, rules, ctx, cut = zh, 'ZH', 'FR' if step == 'fr' else 'EN-US', RULES['FR' if step == 'fr' else 'ZH-EN'], CFG.get('context_zh', ''), pieces
    def ask(q, near):
        b = {'text': [q], 'source_lang': s, 'target_lang': t, 'context': ctx + ' ' + near, 'custom_instructions': rules, 'model_type': 'quality_optimized',
             'tag_handling': 'xml', 'tag_handling_version': 'v2', 'ignore_tags': ['m', 'c']}
        if gid: b['glossary_id'] = gid
        return api('POST', '/v2/translate', b)['translations'][0]['text'].strip()
    n = lambda x, lang: fr2en(x) if lang == 'FR' else x
    def one(j):
        i, q = j; near = ' '.join(clean(x) for x in src[max(0, i-1):i+2]); bad = lambda a, b: check(n(a, s), n(b, t)); e = ask(q, near)
        if bad(q, e):             # 漏引用、数字或单位出错：逐句重译，变好才采用
            e2 = ' '.join(ask(x, near) for x in cut(q, 1))
            if len(bad(q, e2)) < len(bad(q, e)): e = e2
        return e
    jobs = [(i, q) for i, p in enumerate(src) for q in cut(p)]
    with cf.ThreadPoolExecutor(4) as ex: res = list(ex.map(one, jobs))
    out = [' '.join(e for (k, _), e in zip(jobs, res) if k == i) for i in range(len(src))]
    out = [re.sub(r'(?<=[a-zà-ÿ0-9)%>][.?!])(?=[A-ZÀ-Ý“"<«])', ' ', e) for e in out]
    f = pre + ('_法语.xml' if step == 'fr' else '_英文.xml'); open(f, 'w', encoding='utf-8').write('\n\n'.join(out) + '\n')
    print('输出', f, '| 英文词数' if t != 'FR' else '| 词数', sum(len(clean(e).split()) for e in out))
    for i, (z, e) in enumerate(zip(zh, out), 1):
        k = check(z, n(e, t)) + (['术语未命中 ' + '、'.join(terms(z, e))] if t != 'FR' and terms(z, e) else [])
        if k: print(f'第 {i} 段', k)
    print('\n' + '\n\n'.join(map(clean, out)))

# ---------- 换别的翻译工具：导出待译稿，导回译文 ----------
HOLE = re.compile(r'[\[【［]\s*[\[【［]\s*(\d+)\s*[\]】］]\s*[\]】］]')      # 有的工具会加空格或换成全角括号，都认
def paras(t): return [x.strip() for x in re.split(r'\n\s*\n', t.replace('\r', '')) if x.strip()]
def locked(path, titles, only):
    if path.endswith('.xml'): ps = paras(open(path, encoding='utf-8').read()); ps = [ps[i - 1] for i in only] if only else ps
    else: ps = source(path, titles, only)
    keep = []
    def hole(m): keep.append(m.group()); return f'[[{len(keep)}]]'
    return ps, [html.unescape(re.sub(r'<([mc])>.*?</\1>', hole, p)) for p in ps], keep
def is_fr(t):
    w = collections.Counter(re.findall(r'[a-zà-ÿ]+', clean(t).lower()))
    return sum(w[x] for x in ('le', 'la', 'les', 'des', 'du', 'et', 'est')) > sum(w[x] for x in ('the', 'of', 'and', 'is', 'to'))
def export(path, out, titles, only):
    ps, txt, keep = locked(path, titles, only); assert ps, '没有取到段落：来源是 .md 时要写标题'
    open(out, 'w', encoding='utf-8').write('\n\n'.join(txt) + '\n')
    print('输出', out, '| 段数', len(ps), '字符数', sum(map(len, txt)), '| 锁住公式和引用', len(keep), '处。翻译时段落之间留空行，[[编号]] 原样保留')
def bring_back(path, got, out, titles, only):
    ps, txt, keep = locked(path, titles, only); new = paras(open(got, encoding='utf-8-sig').read())
    if len(new) != len(ps): sys.exit(f'没有写出文件。来源 {len(ps)} 段，译文 {len(new)} 段，对不上')
    want, have = ([collections.Counter(map(int, HOLE.findall(p))) for p in x] for x in (txt, new))
    bad = [f'第 {i} 段：少了 {sorted((a - b).elements())}，多了 {sorted((b - a).elements())}' for i, (a, b) in enumerate(zip(want, have), 1) if a != b]
    if bad: sys.exit('没有写出文件。公式和引用的编号对不上：\n' + '\n'.join(bad))
    res = [HOLE.sub(lambda m: keep[int(m.group(1)) - 1], html.escape(t, quote=False)) for t in new]
    open(out, 'w', encoding='utf-8').write('\n\n'.join(res) + '\n'); print('输出', out, '| 词数', sum(len(clean(e).split()) for e in res))
    n = lambda x: fr2en(x) if not CJK.search(clean(x)) and is_fr(x) else x
    for i, (z, e) in enumerate(zip(ps, res), 1):
        k = check(n(z), n(e)); m = [] if is_fr(e) else terms(z, e)
        if m: k.append('术语未命中 ' + '、'.join(m))
        if k: print(f'第 {i} 段', k)

def fix(inp, tsv, outp):
    t = open(inp, encoding='utf-8').read(); rec = '# 校对记录\n\n| 原因 | 原译 | 校对后 |\n|---|---|---|\n'; bad = []
    rows = [l.rstrip('\r\n').split('\t') for l in open(tsv, encoding='utf-8') if l.strip() and l[0] != '#']
    for r in rows:
        assert len(r) == 3, f'每行三列：{r}'
        if t.count(r[1]) != 1: bad.append((t.count(r[1]), r[1])); continue
        t = t.replace(r[1], r[2]); rec += '| ' + ' | '.join(r) + ' |\n'
    if bad: sys.exit('没有写出文件。以下原文不是恰好出现一次（撇号 \' 和 ’ 不同也会找不到）：\n' + '\n'.join(map(str, bad)))
    open(outp, 'w', encoding='utf-8').write(t if outp.endswith('.xml') else clean(t) + '\n')
    open(os.path.splitext(outp)[0] + '_校对记录.md', 'w', encoding='utf-8').write(rec); print('已改', len(rows), '处 ->', outp)

def main():
    a = sys.argv[1:]; only = None
    if not a or a[0] in ('-h', '--help'): print(__doc__); return
    if a[0] == 'fix': return fix(*a[1:4])
    if '--only' in a: i = a.index('--only'); only = [int(x) for x in a[i+1].split(',')]; del a[i:i+2]
    assert '--proj' in a, '缺 --proj 项目设置目录'
    i = a.index('--proj'); load(a[i+1]); del a[i:i+2]; cmd, path, *r = a
    if cmd == 'check': ps = source(path, r, only); print('\n\n'.join(ps)); print('\n段数', len(ps), '字符数', sum(map(len, ps)))
    elif cmd == 'export': export(path, r[0], r[1:], only)
    elif cmd == 'import': bring_back(path, r[0], r[1], r[2:], only)
    elif cmd in ('fr', 'en', 'direct'): translate(cmd, path, r[0], r[1:], only)
    elif cmd == 'verify':
        zh = source(path, r[1:], only); en = open(r[0], encoding='utf-8').read().strip().split('\n\n'); bad = 0
        if len(zh) != len(en): sys.exit(f'中文 {len(zh)} 段，英文 {len(en)} 段，对不上')
        for i, (z, e) in enumerate(zip(zh, en), 1):
            k = check(z, e, tagged=False); m = terms(z, e); bad += bool(k)
            if k or m: print(f'第 {i} 段', k, '术语未命中 ' + '、'.join(m) if m else '')
        print('段数', len(en), '总词数', sum(len(e.split()) for e in en), '第 1 段（通常是摘要）', len(en[0].split()), '词 | 数字/单位/引用', '有问题' if bad else '全部通过')
    else: sys.exit(__doc__)
if __name__ == '__main__': main()

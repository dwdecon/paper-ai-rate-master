#!/usr/bin/env python3
"""由 results.csv 画 README 里的对比图（浅色、深色各一张 SVG）：python3 docs/make_charts.py

README 的图片走 jsDelivr 镜像，并固定在某个提交上。换图以后先推送，再把 README 里 @ 后面的提交号改成新的。"""
import csv, html, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROWS = {int(r['次数']): r for r in csv.DictReader(open(os.path.join(HERE, 'results.csv'), encoding='utf-8'))}
THEME = {'light': dict(bg='#ffffff', ink='#1f2328', sub='#59636e', line='#d1d9e0', AI='#f47230', AI辅助='#00b894', 人写='#257de0', on={'AI': '#191919', 'AI辅助': '#191919', '人写': '#ffffff'}),
         'dark': dict(bg='#0d1117', ink='#f0f6fc', sub='#9198a1', line='#3d444d', AI='#e76624', AI辅助='#00a888', 人写='#338ced', on={'AI': '#191919', 'AI辅助': '#191919', '人写': '#191919'})}
FONT = "-apple-system,'Segoe UI','PingFang SC','Microsoft YaHei','Noto Sans CJK SC','Noto Sans SC',sans-serif"
W, X0, BW, H, STEP = 860, 372, 460, 22, 40; KEYS = ('AI', 'AI辅助', '人写')
def draw(name, title, sub, rows, foot):
    for mode, c in THEME.items():
        top = 128; ys = []; y = top                      # rows 里的字符串是分组标题
        for r in rows: ys.append(y); y += 34 if isinstance(r, str) else STEP
        bottom = y; height = bottom + 26 + 18 * len(foot); o = []
        t = lambda x, y, s, size=13, fill='ink', anchor='start', w=400: o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{c.get(fill, fill)}" text-anchor="{anchor}" font-weight="{w}">{html.escape(s)}</text>')
        t(20, 34, title, 18, w=600); t(20, 57, sub, 13, 'sub')
        x = X0
        for k in KEYS: o.append(f'<rect x="{x}" y="76" width="12" height="12" rx="3" fill="{c[k]}"/>'); t(x + 18, 87, {'AI': 'AI', 'AI辅助': 'AI 辅助', '人写': '人写'}[k], 13, 'sub'); x += 18 + (34 if k == 'AI' else 70)
        t(X0 - 14, 87, 'AI 率', 13, 'sub', 'end')
        gx = X0 + BW * .15
        for y, row in zip(ys, rows):
            if isinstance(row, str):
                if y > top: o.append(f'<line x1="20" y1="{y-7}" x2="{X0+BW}" y2="{y-7}" stroke="{c["line"]}"/>')
                t(20, y + 17, row, 14, w=600); continue
            n, lab = row; r = ROWS[n]; v = [float(r[k]) if r[k] else None for k in KEYS]
            t(20, y + 15.5, lab); t(X0 - 14, y + 16, r['AI'] + '%', 15, anchor='end', w=600)
            known = [q for q in v if q is not None]; scale = 100 / sum(known) if None not in v else 1; x = X0
            segs = [(k, q * scale) for k, q in zip(KEYS, v) if q]
            for j, (k, q) in enumerate(segs):
                w = BW * q / 100; ww = w - (2 if j < len(segs) - 1 else 0); last = j == len(segs) - 1
                if last: o.append(f'<path d="M{x:.1f} {y}h{ww-4:.1f}a4 4 0 0 1 4 4v{H-8}a4 4 0 0 1 -4 4h-{ww-4:.1f}z" fill="{c[k]}"/>')
                else: o.append(f'<rect x="{x:.1f}" y="{y}" width="{max(ww, 1):.1f}" height="{H}" fill="{c[k]}"/>')
                if ww >= 34 and k != 'AI': t(x + ww - 8, y + 15.5, r[k] + '%', 12, c['on'][k], 'end', 600)
                x += w
        o.append(f'<line x1="{gx:.1f}" y1="{top-12}" x2="{gx:.1f}" y2="{bottom-STEP+H+8}" stroke="{c["ink"]}" stroke-width="1.5" stroke-dasharray="3 3"/>'); t(gx, top - 17, '目标 15%', 12, 'sub', 'middle')
        for i, f in enumerate(foot): t(20, bottom + 18 + 18 * i, f, 12, 'sub')
        alt = html.escape(title + '：' + '；'.join(f'{l} AI {ROWS[n]["AI"]}%' for n, l in (q for q in rows if not isinstance(q, str))))
        open(os.path.join(HERE, f'{name}-{mode}.svg'), 'w', encoding='utf-8').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}" role="img" aria-label="{alt}" font-family="{FONT}"><rect width="{W}" height="{height}" fill="{c["bg"]}"/>' + ''.join(o) + '</svg>\n')
draw('ai-rate-fulltext', '正文 AI 率：99% → 14%', '同一篇经管英文论文，Pangram 4.2，每行是一次整篇检测', [
    (1, '原稿：模型直接写并润色'), (17, '照搬引言的写法'), (31, '按段落类型重写约六成段落'), (32, '照标红清单改 21 段'), (33, '再改 11 段'), (34, '7 段删掉重复内容')],
    ['第 1 行含摘要和引言，当时只记录了 AI 一项；其余各行为第 2 节至附录，约 1–1.2 万词。', '分数本身有 1–2 个点的波动，15% 和 14% 不必当成有差别。'])
draw('ai-rate-intro', '摘要和引言：12 次检测都做了什么', '按先后顺序，约 2,000 词，每行是一次检测', [
    '第 1 步　调翻译：59% → 31%', (2, '中文直接译成英文，带一套翻译规则'), (3, '去掉翻译规则'), (4, '翻译前先编辑中文底稿'), (6, '翻译规则改成“贴近原文”'), (8, '先译成法文，再译成英文'),
    '第 2 步　零散改红段：在 24%–42% 之间来回', (9, '红段改成短句和对仗'), (10, '红段改用动词，写具体内容'), (11, '又改了 4 处，口语短句变多'), (12, '退回写具体内容那版，删掉重复'),
    '第 3 步　一起重写：4%', (13, '所有红段一起改成顺着事实讲的长句'),
    '第 4 步　改回原意：11%', (15, '把走样的意思改回来'), (16, '补回摘要内容，压到 250 词（采用）')],
    ['没有采用最低的 4%：那一版有几处意思和原文不一样。'])

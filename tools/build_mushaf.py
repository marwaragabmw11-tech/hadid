"""Madinah mushaf pages (King Fahd Complex QCF V2 page fonts) for the surah video.

Writes mushaf/p<NNN>.json and mushaf/p<NNN>.woff for each page, mushaf/index.json (first page of each ayah)
and mushaf/bsml.woff (surah names and basmala). Sources, cloned from GitHub:
  QPC  = mustafa0x/qpc-fonts         mushaf-v2.txt (glyphs of each ayah, and its page) and mushaf-v2/QCF2<NNN>.ttf
  QCF4 = MohamadHajjRabee/quran-qcf4 pages/NNN.json (which lines hold a surah header, the basmala or text,
                                      and roughly how many words each text line holds)
Run:  QPC=<dir> QCF4=<dir> python3 tools/build_mushaf.py [pages…]     (no pages = all 604)

How the lines are found: in these fonts every full line of a page has nearly the same width (the glyphs carry
the justification), so the glyphs of a page are split into its text lines by dynamic programming on width,
helped by the word counts of the same lines in quran-qcf4. Pause marks (zero-width glyphs) stay with their word.

Page JSON: {"p":106,"j":6,"l":[{"h":5} | {"b":5} | {"w":[["5:1",1,"<glyphs>"], …, ["5:1",0,"<end marker>"]], "c":1?}]}
  word index 1… within the ayah, 0 = ayah-end marker, -1 = ۞ before the ayah; "c":1 = short line, centred.
"""
import json, os, sys
from fontTools.ttLib import TTFont
from fontTools import subset

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
QPC, QCF4 = os.environ.get('QPC', '../ext/qpc'), os.environ.get('QCF4', '../ext/qcf4')
OUT = os.path.join(ROOT, 'mushaf')
T = 38950          # width of a full line, in font units
LINES = [l for l in open(os.path.join(QPC, 'mushaf-v2.txt'), encoding='utf-8').read().split('\n') if l]
COUNTS = [7, 286, 200, 176, 120, 165, 206, 75, 129, 109, 123, 111, 43, 52, 99, 128, 111, 110, 98, 135, 112, 78, 118, 64,
          77, 227, 93, 88, 69, 60, 34, 30, 73, 54, 45, 83, 182, 88, 75, 85, 54, 53, 89, 59, 37, 35, 38, 29, 18, 45, 60, 49,
          62, 55, 78, 96, 29, 22, 24, 13, 14, 11, 11, 18, 12, 12, 30, 52, 52, 44, 28, 28, 20, 56, 40, 31, 50, 40, 46, 42,
          29, 19, 36, 25, 22, 17, 19, 26, 30, 20, 15, 21, 11, 8, 8, 19, 5, 8, 8, 11, 11, 8, 3, 9, 5, 4, 7, 3, 6, 3, 5, 4,
          5, 6]
KEYS = [(s, a) for s in range(1, 115) for a in range(1, COUNTS[s - 1] + 1)]
GLYPHS = {k: l.split(',', 1)[1] for k, l in zip(KEYS, LINES)}
# the page of each ayah, from quran-qcf4 (mushaf-v2.txt has a few wrong pages and some missing ayat)
PAGE_OF, _seen, V4N = {}, set(), {}
for _p in range(1, 605):
    for _L in json.load(open(os.path.join(QCF4, 'pages', '%03d.json' % _p), encoding='utf-8'))['lines']:
        for _w in _L['words']:
            if _w.get('verse_key'):
                k = tuple(map(int, _w['verse_key'].split(':')))
                if k not in _seen: _seen.add(k); PAGE_OF.setdefault(_p, []).append(k)
                if _w['type'] in ('word', 'end'): V4N[k] = V4N.get(k, 0) + 1


def page_glyphs(p, cm):
    """(key, glyphs) of each ayah on page p. The glyph codes of a page font run in reading order, so an ayah
    whose glyphs are missing or wrong in mushaf-v2.txt gets the unused codes between its neighbours."""
    keys = PAGE_OF[p]
    ok = {k: GLYPHS[k] for k in keys if GLYPHS[k] != 'None' and all(c == ' ' or ord(c) in cm for c in GLYPHS[k])}
    used = {ord(c) for g in ok.values() for c in g if c != ' '}
    free = sorted(c for c in cm if c >= 0xFC41 and c not in used)
    out = []
    for i, k in enumerate(keys):
        if k in ok: out.append((k, ok[k])); continue
        lo = max([ord(c) for kk in keys[:i] if kk in ok for c in ok[kk] if c != ' '] or [0])
        hi = min([ord(c) for kk in keys[i + 1:] if kk in ok for c in ok[kk] if c != ' '] or [0x10FFFF])
        got = [c for c in free if lo < c < hi]
        j = i                                   # earlier ayat of the same run of missing ones take their share first
        while j > 0 and keys[j - 1] not in ok: j -= 1
        for kk in keys[j:i]: got = got[V4N[kk]:]
        nxt = i + 1
        if nxt < len(keys) and keys[nxt] not in ok: got = got[:V4N[k]]
        print(' [rebuilt %d:%d on p%d from %d codes]' % (k[0], k[1], p, len(got)), end='')
        out.append((k, ' '.join(chr(c) for c in got)))
    return out


_bs = TTFont(os.path.join(QPC, 'mushaf-v2', 'QCF2BSML.ttf')).getBestCmap()
SURAH_GLYPH = [c for c in sorted(_bs) if c >= 0x5D and c not in (0xA0, 0xAD)][:114]   # name of surah n = SURAH_GLYPH[n-1]


def units(p, font):
    """the page's glyphs as units [key, word index, glyphs, width]; a pause mark joins the word before it"""
    cm, hm = font.getBestCmap(), font['hmtx'].metrics
    out = []
    for (su, a), g in page_glyphs(p, cm):
        key, n, first = '%d:%d' % (su, a), 0, True
        toks = [x for x in g.split(' ') if x]
        for i, tok in enumerate(toks):
            w = sum(hm[cm[ord(c)]][0] for c in tok)
            if not first and w == 0:                       # pause mark
                out[-1][2] += ' ' + tok; continue
            last = i == len(toks) - 1
            if first and not last and w < 1400 and len(toks) > 2 and font_is_quarter(font, tok):
                out.append([key, -1, tok, w]); continue
            first = False
            if last: out.append([key, 0, tok, w])
            else: n += 1; out.append([key, n, tok, w])
    return reconcile(p, out, cm, hm, font)


TWO_WORDS = {'13:37': 8}   # بعدما is written joined in the mushaf; the text has بعد ما


def reconcile(p, us, cm, hm, font):
    """make each ayah's word units match quran-qcf4: its quarter mark, its word count, its end marker"""
    from collections import Counter
    q = json.load(open(os.path.join(QCF4, 'pages', '%03d.json' % p), encoding='utf-8'))
    qw, qq = Counter(), set()
    for L in q['lines']:
        for w in L['words']:
            if w['type'] == 'word': qw[w['verse_key']] += 1
            elif w['type'] == 'quarter': qq.add(w['verse_key'])
    used = {ord(c) for u in us for c in u[2] if c != ' '}
    out, i = [], 0
    while i < len(us):
        j = i
        while j < len(us) and us[j][0] == us[i][0]: j += 1
        G = [list(u) for u in us[i:j]]; key = G[0][0]; i = j
        if key in qq and G[0][1] != -1 and len(G) > 1: G[0][1] = -1
        if key not in qq and G[0][1] == -1: G[0][1] = 1
        # the end marker missing from the text: the last unit is a word, the marker is the next free code
        if G[-1][1] == 0 and sum(1 for u in G if u[1] != -1) == qw[key]:
            c = ord(G[-1][2][-1]) + 1
            if c in cm and c not in used:
                G[-1][1] = 1; G.append([key, 0, chr(c), hm[cm[c]][0]]); used.add(c)
                print(' [end marker %s added on p%d]' % (key, p), end='')
        # a pause mark wide enough to look like a word: join the narrowest extra units to the word before them
        while sum(1 for u in G if u[1] >= 1) > qw[key]:
            ws = [k for k, u in enumerate(G) if u[1] >= 1 and k > 0 and G[k - 1][1] >= 1 and is_mark(font, u[2])]
            if not ws: break
            k = min(ws, key=lambda k: G[k][3])
            print(' [%s: joined a unit of width %d on p%d]' % (key, G[k][3], p), end='')
            G[k - 1][2] += ' ' + G[k][2]; G[k - 1][3] += G[k][3]; del G[k]
        n = 0
        for u in G:
            if u[1] >= 1:
                n += 1; u[1] = n
                if TWO_WORDS.get(key) == n: n += 1     # one glyph for two words: the next word index is skipped
        if n != qw[key]: print(' [%s: %d words, quran-qcf4 has %d, p%d]' % (key, n, qw[key], p), end='')
        out += G
    return out


def is_mark(font, tok):
    """a pause mark: a small glyph drawn above the line"""
    from fontTools.pens.boundsPen import BoundsPen
    gs, cm = font.getGlyphSet(), font.getBestCmap()
    if len(tok) != 1: return False
    bp = BoundsPen(gs); gs[cm[ord(tok)]].draw(bp); b = bp.bounds
    return bool(b) and b[1] > 300 and b[3] - b[1] < 1300


def font_is_quarter(font, tok):
    from fontTools.pens.boundsPen import BoundsPen
    gs, cm = font.getGlyphSet(), font.getBestCmap()
    bp = BoundsPen(gs); gs[cm[ord(tok)]].draw(bp); b = bp.bounds
    return bool(b) and b[1] > 0 and b[3] - b[1] < 1100


def split(us, plan, forced, T):
    """plan: (expected word count, free) per text line; forced: known start unit of each line or None"""
    n, L = len(us), len(plan)
    pre = [0]
    for u in us: pre.append(pre[-1] + u[3])
    INF = float('inf')
    best = [[INF] * (n + 1) for _ in range(L + 1)]; back = [[0] * (n + 1) for _ in range(L + 1)]
    best[0][0] = 0
    for j in range(1, L + 1):
        cnt, free = plan[j - 1]
        for b in range(j, n + 1):
            for a in range(j - 1, b):
                if best[j - 1][a] == INF: continue
                if forced[j - 1] is not None and a != forced[j - 1]: continue
                if j == L and b != n: continue
                w = pre[b] - pre[a]
                d = (w - T) / 1000.0
                c = (max(0, d) ** 2 if free else d * d) + 0.6 * (b - a - cnt) ** 2
                if best[j - 1][a] + c < best[j][b]: best[j][b] = best[j - 1][a] + c; back[j][b] = a
    rows, b = [], n
    for j in range(L, 0, -1):
        a = back[j][b]; rows.append(us[a:b]); b = a
    return rows[::-1], best[L][n]


def woff(src, dst, chars=None):
    f = TTFont(src)
    if chars:
        opt = subset.Options(); opt.flavor = 'woff'; opt.layout_features = ['*']; opt.notdef_outline = True
        s = subset.Subsetter(opt); s.populate(unicodes=chars); s.subset(f)
    f.flavor = 'woff'; f.save(dst)


def page(p, idx):
    d = json.load(open(os.path.join(QCF4, 'pages', '%03d.json' % p), encoding='utf-8'))
    font = TTFont(os.path.join(QPC, 'mushaf-v2', 'QCF2%03d.ttf' % p))
    us = units(p, font)
    kinds = []
    for L in d['lines']:
        t = L['words'][0]['type']
        kinds.append(('h', L['words'][0].get('sura')) if t == 'surah_header' else ('b', L['words'][0].get('sura')) if t == 'bismillah'
                     else ('w', sum(1 for w in L['words'] if w['type'] in ('word', 'end', 'quarter'))))
    nxt = json.load(open(os.path.join(QCF4, 'pages', '%03d.json' % (p + 1)), encoding='utf-8')) if p < 604 else None
    surah_ends = p == 604 or (nxt and nxt['lines'][0]['words'][0]['type'] == 'surah_header')
    plan = []
    for i, (k, v) in enumerate(kinds):
        if k != 'w': continue
        after = kinds[i + 1][0] if i + 1 < len(kinds) else None
        free = p <= 2 or after == 'h' or (after is None and surah_ends)
        plan.append((v, free))
    # where an ayah has as many units here as words in quran-qcf4, that file tells exactly where its lines break
    have = {}
    for u in us: have[u[0]] = have.get(u[0], 0) + (1 if u[1] >= 0 else 0)
    v4n = {}
    for L in d['lines']:
        for w in L['words']:
            if w['type'] in ('word', 'end'): v4n[w['verse_key']] = v4n.get(w['verse_key'], 0) + 1
    forced = []
    for L in d['lines']:
        t = L['words'][0]['type']
        if t in ('surah_header', 'bismillah'): continue
        w = next(x for x in L['words'] if x.get('verse_key'))
        k = w['verse_key']; pos = None
        if have.get(k) == v4n.get(k):
            for i, u in enumerate(us):
                if u[0] != k: continue
                if (w['type'] == 'quarter' and u[1] == -1) or (w['type'] == 'end' and u[1] == 0) or (w['type'] == 'word' and u[1] == w['position']):
                    pos = i; break
        forced.append(pos)
    forced[0] = 0
    full = sum(1 for c, f in plan if not f)
    T = sum(u[3] for u in us) / max(1, len(plan))
    for _ in range(3):
        rows, cost = split(us, plan, forced, T)
        fw = [sum(u[3] for u in r) for r, (c, f) in zip(rows, plan) if not f]
        if fw: T = sum(fw) / len(fw)
    lines, r = [], iter(rows)
    for k, v in kinds:
        if k == 'h': lines.append({'h': v, 'g': chr(SURAH_GLYPH[v - 1])})
        elif k == 'b': lines.append({'b': v})
        else:
            row = next(r)
            L = {'w': [u[:3] for u in row]}
            if p <= 2 or sum(u[3] for u in row) < T * .8: L['c'] = 1
            lines.append(L)
    for row in rows:
        for u in row:
            idx.setdefault(u[0], p)  # first page the ayah appears on
    widths = [sum(u[3] for u in row) for row in rows]
    json.dump({'p': p, 'j': 1 if p < 22 else min(30, (p - 2) // 20 + 1), 'l': lines},
              open(os.path.join(OUT, 'p%03d.json' % p), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    woff(os.path.join(QPC, 'mushaf-v2', 'QCF2%03d.ttf' % p), os.path.join(OUT, 'p%03d.woff' % p))
    # check against quran-qcf4: the first ayah of each line
    v4first = [next((w['verse_key'] for w in L['words'] if w.get('verse_key')), None) for L in d['lines'] if L['words'][0]['type'] not in ('surah_header', 'bismillah')]
    mine = [next((u[0] for u in row if u[1] >= 0), row[0][0]) for row in rows]
    diff = sum(1 for a, b in zip(v4first, mine) if a != b)
    return cost, diff, widths, sum(1 for x in forced if x is None)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    pages = list(map(int, sys.argv[1:])) or list(range(1, 605))
    idx_path = os.path.join(OUT, 'index.json')
    idx = json.load(open(idx_path, encoding='utf-8')) if os.path.exists(idx_path) else {}
    report = []
    for p in pages:
        cost, diff, widths, free = page(p, idx)
        if diff or cost > 8: report.append((p, round(cost, 1), diff, free))
        print(p, end=' ', flush=True)
    print()
    json.dump(dict(sorted(idx.items(), key=lambda kv: tuple(map(int, kv[0].split(':'))))), open(idx_path, 'w', encoding='utf-8'), separators=(',', ':'))
    woff(os.path.join(QPC, 'mushaf-v2', 'QCF2BSML.ttf'), os.path.join(OUT, 'bsml.woff'), list(range(0x21, 0x24)) + [0x5C] + SURAH_GLYPH)
    print('pages to look at (cost, lines whose first ayah differs from quran-qcf4):', report)

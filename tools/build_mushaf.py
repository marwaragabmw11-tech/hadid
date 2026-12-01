"""Madinah mushaf pages (King Fahd Complex QCF V2 page fonts) for the surah video.

Writes mushaf/p<NNN>.json and mushaf/p<NNN>.woff for each page, and mushaf/bsml.woff
(surah names and basmala). Sources, cloned from GitHub:
  QPC  = mustafa0x/qpc-fonts      (mushaf-v2.txt: glyphs per ayah; mushaf-v2/QCF2<NNN>.ttf)
  QCF4 = MohamadHajjRabee/quran-qcf4 (pages/NNN.json: which words sit on which line)
Run:  QPC=<dir> QCF4=<dir> python3 tools/build_mushaf.py 106 107 108 109
Page JSON: {"p":106,"l":[{"h":5} | {"b":5} | {"w":[["5:1",1,"<glyphs>"], ..., ["5:1",0,"<end glyph>"]]}]}
  a word's glyphs include the pause marks that follow it; position 0 is the ayah-end marker.
"""
import json, os, sys
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.pens.boundsPen import BoundsPen

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
QPC, QCF4 = os.environ.get('QPC', '../ext/qpc'), os.environ.get('QCF4', '../ext/qcf4')
OUT = os.path.join(ROOT, 'mushaf')
COUNTS = [7, 286, 200, 176, 120, 165, 206, 75, 129, 109, 123, 111, 43, 52, 99, 128, 111, 110, 98, 135, 112, 78, 118, 64,
          77, 227, 93, 88, 69, 60, 34, 30, 73, 54, 45, 83, 182, 88, 75, 85, 54, 53, 89, 59, 37, 35, 38, 29, 18, 45, 60, 49,
          62, 55, 78, 96, 29, 22, 24, 13, 14, 11, 11, 18, 12, 12, 30, 52, 52, 44, 28, 28, 20, 56, 40, 31, 50, 40, 46, 42,
          29, 19, 36, 25, 22, 17, 19, 26, 30, 20, 15, 21, 11, 8, 8, 19, 5, 8, 8, 11, 11, 8, 3, 9, 5, 4, 7, 3, 6, 3, 5, 4,
          5, 6]
LINES = open(os.path.join(QPC, 'mushaf-v2.txt'), encoding='utf-8').read().split('\n')


def groups(su, a, font):
    """glyphs of one ayah, grouped per word: [word + its pause marks, ..., end marker]"""
    pg, g = LINES[sum(COUNTS[:su - 1]) + a - 1].split(',', 1)
    cm, gs = font.getBestCmap(), font.getGlyphSet()
    out, quarter = [], None
    for tok in [x for x in g.split(' ') if x]:
        bp = BoundsPen(gs); gs[cm[ord(tok[0])]].draw(bp); b = bp.bounds
        if not out and quarter is None and b and b[3] - b[1] < 1100 and b[1] > 0: quarter = tok   # ۞ before the ayah
        elif out and b and b[1] > 1500: out[-1] += ' ' + tok   # glyph floating above the line = pause mark
        else: out.append(tok)
    return int(pg), quarter, out


def woff(src, dst, chars=None):
    f = TTFont(src)
    if chars:
        opt = subset.Options(); opt.flavor = 'woff'; opt.layout_features = ['*']; opt.notdef_outline = True
        s = subset.Subsetter(opt); s.populate(unicodes=chars); s.subset(f)
    f.flavor = 'woff'; f.save(dst)


def page(p):
    d = json.load(open(os.path.join(QCF4, 'pages', '%03d.json' % p), encoding='utf-8'))
    font = TTFont(os.path.join(QPC, 'mushaf-v2', 'QCF2%03d.ttf' % p))
    cache, lines = {}, []
    for L in d['lines']:
        ws = L['words']
        if ws[0]['type'] == 'surah_header': lines.append({'h': ws[0]['sura']}); continue
        if ws[0]['type'] == 'bismillah': lines.append({'b': ws[0]['sura']}); continue
        row = []
        for w in ws:
            if w['type'] not in ('word', 'end', 'quarter'): continue
            su, a = map(int, w['verse_key'].split(':'))
            if (su, a) not in cache:
                pg, qg, g = groups(su, a, font)
                assert pg == p, (su, a, pg, p)
                cache[(su, a)] = g; cache[('q', su, a)] = qg
            g = cache[(su, a)]
            if w['type'] == 'quarter':
                assert cache[('q', su, a)], (su, a); row.append([w['verse_key'], -1, cache[('q', su, a)]]); continue
            assert w['type'] != 'end' or w['position'] == len(g), (su, a, w['position'], len(g))
            row.append([w['verse_key'], 0 if w['type'] == 'end' else w['position'], g[w['position'] - 1]])
        lines.append({'w': row})
    for k, g in cache.items():
        su, a = k[0], k[-1]   # every word of the ayah is on the page
        if su == 'q': continue
        n = sum(1 for L in lines for x in L.get('w', []) if x[0] == '%d:%d' % (su, a) and x[1] >= 0)
        assert n == len(g), (su, a, n, len(g))
    q = [w['verse_key'] for L in d['lines'] for w in L['words'] if w['type'] == 'quarter']
    juz = 1 if p < 22 else min(30, (p - 2) // 20 + 1)
    idx_path = os.path.join(OUT, 'index.json')
    idx = json.load(open(idx_path, encoding='utf-8')) if os.path.exists(idx_path) else {}
    for L in lines:
        for w in L.get('w', []):
            if w[1] == 1 or (w[1] == -1): idx.setdefault(w[0], p)
    json.dump(dict(sorted(idx.items(), key=lambda kv: tuple(map(int, kv[0].split(':'))))), open(idx_path, 'w', encoding='utf-8'), separators=(',', ':'))
    json.dump({'p': p, 'j': juz, 'l': lines, 'q': q}, open(os.path.join(OUT, 'p%03d.json' % p), 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    woff(os.path.join(QPC, 'mushaf-v2', 'QCF2%03d.ttf' % p), os.path.join(OUT, 'p%03d.woff' % p))
    print(p, len(lines), 'lines', os.path.getsize(os.path.join(OUT, 'p%03d.woff' % p)) // 1024, 'KB')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for p in map(int, sys.argv[1:]): page(p)
    # basmala (0x21-0x23, drawn as '#"!' left to right) and surah names: "سورة" 0x5C, then the 114 names from 0x5D
    woff(os.path.join(QPC, 'mushaf-v2', 'QCF2BSML.ttf'), os.path.join(OUT, 'bsml.woff'), list(range(0x21, 0x24)) + list(range(0x5C, 0x5C + 200)))
    print('bsml', os.path.getsize(os.path.join(OUT, 'bsml.woff')) // 1024, 'KB')

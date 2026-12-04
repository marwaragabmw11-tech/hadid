"""معاني الكلمات لصفحات المصحف: mushaf/m/<سورة>.json

لكل آية: [[رقم أول كلمة, عدد الكلمات, اللفظ, المعنى], ...]
رقم الكلمة يُعدّ في نص الآية بلا علامات الوقف، وهو عدّ كلمات صفحات المصحف نفسه.
المعاني من مشاهد كتب المكتبة (مأخوذة من التفسير الميسر).
"""
import re, json, glob, os
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {'index.html', 'tajweed.html', 'juz1.html'}
HAR = re.compile('[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]')
MARK = re.compile('^[\u06D6-\u06DC]$')


def norm(t):
    t = HAR.sub('', t)
    for a, b in [('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ٱ', 'ا'), ('ى', 'ي'), ('ة', 'ه'), ('ؤ', 'و'), ('ئ', 'ي'), ('ء', ''), ('ۥ', ''), ('ۦ', '')]:
        t = t.replace(a, b)
    return t


def toks(t):
    return [w for w in t.split() if not MARK.match(w)]


AY, GL = {}, []
for f in sorted(glob.glob(os.path.join(H, '*.html'))):
    if os.path.basename(f) in SKIP: continue
    h = open(f, encoding='utf-8').read()
    m = re.search(r'const AYAT=(\[.*?\]);\s*\n', h, re.S)
    if not m: continue
    ay = json.loads(m.group(1))
    if not ay or not isinstance(ay[0], list): continue
    for s, a, t in ay: AY.setdefault((s, a), t)
    for chunk in re.split(r'\n\{(?=(?:rub:\d+,)?s:\d+,from:)', h)[1:]:
        mm = re.match(r'(?:rub:\d+,)?s:(\d+),from:(\d+),to:(\d+)', chunk)
        w = re.search(r"words:(\[\[.*?\]\])\}", chunk, re.S)
        if not (mm and w): continue
        for a, b in re.findall(r"\['((?:[^'\\]|\\.)*)','((?:[^'\\]|\\.)*)'\]", w.group(1)):
            GL.append((int(mm[1]), int(mm[2]), int(mm[3]), a, b))

def widx(T):
    """رقم كلمة المصحف لكل كلمة من النص الإملائي: «يا» و«ها» تُكتبان في المصحف موصولتين بما بعدهما"""
    m, n, i = [], 0, 0
    while i < len(T):
        n += 1; m.append(n)
        if norm(T[i]) in ('يا', 'ها', 'ويا') and i + 1 < len(T): m.append(n); i += 2
        else: i += 1
    return m


def wm(t, x, fuzzy):
    if t == x: return True
    if not fuzzy: return False
    return (t.endswith(x) and len(t) - len(x) <= 3) or (x.endswith(t) and len(x) - len(t) <= 3 and len(t) >= 3)


def find(T, q, fuzzy):
    for i in range(len(T)):
        if all(i + j < len(T) and wm(T[i + j], q[j], fuzzy) for j in range(len(q))): return i, len(q)
        if len(q) > 1 and wm(T[i], q[0], fuzzy):  # «… » بين أول اللفظ وآخره
            for n in range(2, 13):
                if i + n - 1 < len(T) and wm(T[i + n - 1], q[-1], fuzzy): return i, n
    return None


out, miss, seen = {}, [], set()
for s, fr, to, w, mean in GL:
    q = [norm(x) for x in toks(w.replace('…', ' … ')) if x != '…']
    hit = None
    for fuzzy in (False, True):
        for a in range(fr, to + 1):
            t = AY.get((s, a))
            if not t: continue
            r = find([norm(x) for x in toks(t)], q, fuzzy)
            if r: hit = (a, r); break
        if hit: break
    if not hit: miss.append((s, fr, w)); continue
    a, (i, n) = hit
    M = widx(toks(AY[(s, a)]))
    k = (s, a, M[i])
    if k not in seen:
        seen.add(k); out.setdefault(s, {}).setdefault(str(a), []).append([M[i], M[i + n - 1] - M[i] + 1, w, mean])

print(len(GL), 'معنى من الكتب،', sum(len(v) for d in out.values() for v in d.values()), 'في', len(out), 'سورة؛ لم يوجد:', len(miss))
# معاني كتب غريب القرآن (السراج، كلمات القرآن، التبيان) بعد فحصها في tools/import_sources.py
# كل معنى: [رقم أول كلمة, عدد الكلمات, اللفظ, المعنى, المصدر] والمصدر ٠ = كتب المكتبة (الميسر)
for d in out.values():
    for a in d:
        for e in d[a]: e.append(0)
G = json.load(open(os.path.join(H, 'tools', 'data', 'gharib.json'), encoding='utf-8'))
for key, rows in G['v'].items():
    s, a = map(int, key.split(':'))
    for st, ln, b, w, mean in rows:
        out.setdefault(s, {}).setdefault(str(a), []).append([st, ln, w, mean, b])
for f in glob.glob(os.path.join(H, 'mushaf', 'm', '*.json')): os.remove(f)
for s, d in out.items():
    for a in d: d[a].sort(key=lambda e: (e[0], e[4], -e[1]))
    d = dict(sorted(d.items(), key=lambda x: int(x[0])))
    json.dump(d, open(os.path.join(H, 'mushaf', 'm', '%d.json' % s), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('المجموع:', sum(len(v) for d in out.values() for v in d.values()), 'معنى في', len(out), 'سورة')
for x in miss[:20]: print('  ', x)

# نص كل آية مربوطًا بكلمات صفحات المصحف، للتسميع بالصوت: mushaf/t/<سورة>.json
# لكل آية: [[رقم كلمة المصحف, الكلمة], ...]
os.makedirs(os.path.join(H, 'mushaf', 't'), exist_ok=True)
TX = {}
for (s, a), t in AY.items():
    T = toks(t); M = widx(T)
    TX.setdefault(s, {})[str(a)] = [[M[i], T[i]] for i in range(len(T))]
for s, d in TX.items():
    json.dump(d, open(os.path.join(H, 'mushaf', 't', '%d.json' % s), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('نصوص التسميع:', len(TX), 'سورة')

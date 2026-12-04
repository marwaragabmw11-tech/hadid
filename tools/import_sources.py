"""استيراد مصادر خارجية لمصحف المدينة (يُشغَّل مرة عند تحديث المصادر):

  python3 tools/import_sources.py <akg418_quraan> <asbab-sahih-dataset> <quran-api>

١) غريب القرآن (quranpedia.net عبر akg418/quraan): السراج في بيان غريب القرآن للخضيري → tools/data/gharib.json
   (المصادر مقصورة على ما يعتمده أهل السنة والجماعة؛ انظر SRC)
   كل معنى يُربط بكلمات صفحة المصحف ويُفحص: هل اللفظ موجود فعلًا في الآية في هذا الموضع؟
   وما لا يُعثر عليه أو يبدو تالفًا يُسقط ويُكتب في tools/data/gharib-report.txt
٢) أسباب النزول → mushaf/asbab/<سورة>/<آية>.json وفهرسها mushaf/asbab/index.json
   صحيح أسباب النزول (إبراهيم العلي)، المحرر في أسباب نزول القرآن (خالد المزيني) — وكلاهما يحقق الروايات
٣) ترجمات معاني القرآن → mushaf/tr/<لغة>/<سورة>.json
"""
import json, os, re, sys, glob, html as H
from collections import defaultdict, Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AKG, SAHIH, QAPI = sys.argv[1:4]
D = lambda *p: os.path.join(ROOT, *p)

# ---------- كلمات المصحف ----------
W = defaultdict(dict)  # "s:a" -> {رقم الكلمة: نص الخط}
for f in sorted(glob.glob(D('mushaf', 'p*.json'))):
    for l in json.load(open(f))['l']:
        for w in l.get('w', []):
            if w[1] > 0: W[w[0]][w[1]] = 1
V = {(v['s'], v['a']): v for v in json.load(open(os.path.join(AKG, 'backend/app/data/verses.json')))}
MARK = re.compile('^[ۖ-ۜ۞۩]$')
HAR = re.compile('[ؐ-ًؚ-ٰٟۖ-ۭـ]')


def fold(w):
    w = HAR.sub('', w)
    w = re.sub('[أإآٱ]', 'ا', w).replace('ى', 'ي').replace('ة', 'ه').replace('ؤ', 'و').replace('ئ', 'ي').replace('ء', '')
    return re.sub(r'[^ء-ي]', '', w)


def tokmap(v):
    """لكل كلمة في نص الآية (u/i): [أول رقم في المصحف, عدد كلمات المصحف]"""
    out, m = [], 0
    for t in v['u']:
        parts = [p for p in t.split() if not MARK.match(p)]
        real = [p for p in parts if len(fold(p)) >= 2 or not out]  # «دَآئِرَ ةٌ» خطأ تقسيم: كلمة واحدة
        n = len(real) if parts else 0
        out.append([m + 1, n]); m += n + (1 if '۩' in t else 0)
    return out


def lev(a, b):
    prev = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        cur = [i]
        for j in range(1, len(b) + 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] != b[j - 1])))
        prev = cur
    return prev[-1]


def dist(t, w):
    if t == w: return 0
    d = lev(t, w)
    for p in 'وفبلك':
        if w.startswith(p): d = min(d, lev(t, w[1:]) + .5)
        if t.startswith(p): d = min(d, lev(t[1:], w) + .5)
    return min(d, lev(t.replace('ا', '').replace('و', ''), w.replace('ا', '').replace('و', '')) + .5)


def ok_at(q, F, p):
    if p < 0 or p + len(q) > len(F): return False
    tot = sum(dist(q[i], F[p + i]) for i in range(len(q)))
    return tot <= max(1, .3 * sum(map(len, q)) / 2)


def variants(q):
    """«يا ويلنا» و«أوآباؤنا» و«إل ياسين» تُكتب في المصحف كلمة واحدة أحيانًا"""
    yield q
    if len(q) > 1 and q[0] in ('يا', 'ها', 'ويا'): yield [q[0] + q[1]] + q[2:]
    if len(q) > 1: yield [''.join(q)]


def locate(q, F, hint):
    if ok_at(q, F, hint): return hint
    best = None
    for p in range(0, len(F) - len(q) + 1):
        if ok_at(q, F, p):
            if best is None or abs(p - hint) < abs(best - hint): best = p
    return best


def clean(t):
    t = re.sub(r'\s+', ' ', t).strip()
    t = re.sub(r'\s+([.،:؛,])', r'\1', t)
    t = re.sub(r'([.؛])(?=[^\s.\d\])»)])', r'\1 ', t)
    t = re.sub(r'\[\s*\]|\(\s*\)', '', t)
    return t.strip(' -–')


M = json.load(open(os.path.join(AKG, 'backend/app/data/meanings.json')))
# المصادر مقصورة على ما يعتمده أهل السنة والجماعة عقيدةً وروايةً: «السراج» للخضيري (على منهج السلف في الصفات).
# أما «كلمات القرآن» لمخلوف و«التبيان» لابن الهائم ففيهما تأويل لبعض الصفات، فلا يُعتمدان هنا (وإبقاؤهما ممكن بإضافتهما إلى SRC)؛
# و«تذكرة الأريب» (ابن الجوزي) مستبعد أيضًا لرداءة نسخته الرقمية
SRC = {0: 1}   # رقم الكتاب في المصدر ← رقمه عندنا (٠ = كتب المكتبة)
BOOKS = ['السراج في بيان غريب القرآن (محمد الخضيري)', 'كلمات القرآن: تفسير وبيان (حسنين مخلوف)',
         'التبيان في تفسير غريب القرآن (ابن الهائم)']
# أخطاء وُجدت بالمراجعة في نسخة «كلمات القرآن» الرقمية: معاني سورة الكهف ١١–١٨ و٩٦–١٠٥ منزاحة كلمةً
# (معنى كل كلمة مكتوب عند التي بعدها)، ومعنيا «تحصنًا» و«الله نور السماوات» متبادلان في النور ٣٣ و٣٥.
# هنا تُعاد كل كلمة إلى معناها كما في الكتاب. None = يُحذف.
FIX = {('18:11', 'فضربنا علي اذانهم'): 'أنمناهم إنامة ثقيلة',
       ('18:12', 'بعثناهم'): 'أيقظناهم من نومهم', ('18:12', 'امدا'): 'مدة وعدد سنين أو غاية',
       ('18:14', 'ربطنا'): 'شددنا وقوينا بالصبر', ('18:14', 'شططا'): 'قولًا مفرطًا في البعد عن الحق',
       ('18:16', 'مرفقا'): 'ما تنتفعون به في عيشكم', ('18:17', 'تزاور'): 'تميل وتعدل',
       ('18:17', 'تقرضهم'): 'تعدل عنهم وتبتعد', ('18:17', 'فجوه منه'): 'متسع من الكهف',
       ('18:18', 'بالوصيد'): 'بفناء الكهف أو عتبة بابه', ('18:18', 'رعبا'): None,
       ('18:96', 'الصدفين'): 'جانبي الجبلين', ('18:96', 'قطرا'): 'نحاسًا مذابًا',
       ('18:97', 'يظهروه'): 'يعلوا على ظهره لارتفاعه', ('18:97', 'نقبا'): 'خرقًا وثقبًا لصلابته وثخانته',
       ('18:98', 'جعله دكا'): 'مدكوكًا مسوًّى بالأرض', ('18:99', 'يموج'): 'يختلط ويضطرب',
       ('18:99', 'نفخ في الصور'): 'نفخة البعث', ('18:101', 'غطا'): 'غشاء غليظ وستر كثيف',
       ('18:102', 'نزلا'): 'منزلًا أو شيئًا يتمتعون به', ('18:105', 'وزنا'): 'مقدارًا واعتبارًا لحبوط أعمالهم',
       ('24:33', 'تحصنا'): 'تعففًا وتصونًا عنه', ('24:35', 'الله نور السموات'): 'منوّرهما أو هادي أهلهما أو موجدهما'}
# آيات الصفات: يُعتمد فيها «السراج» والتفسير الميسر (على منهج السلف: إثبات بلا تكييف ولا تمثيل)،
# ويُترك من الكتابين الآخرين ما صرف الصفة عن ظاهرها
SIFAT = {('2:15', 3, 'الله يستهزي بهم'), ('3:28', 1, 'يحذركم الله نفسه'), ('3:54', 3, 'ومكر الله والله خير الماكرين'),
         ('8:30', 1, 'يمكر الله'), ('18:109', 1, 'لكلمات ربي'), ('31:27', 1, 'كلمات الله'), ('39:67', 1, 'قبضته'),
         ('39:67', 1, 'مطويات بيمينه'), ('56:85', 1, 'نحن اقرب اليه'), ('57:3', 1, 'الباطن'), ('67:1', 1, 'بيده الملك'),
         ('68:42', 1, 'يكشف عن ساق'), ('68:42', 3, 'يوم يكشف عن ساق')}


# الهمزة الساقطة في النسخة الرقمية من «السراج» (يَاخُذُ ← يَأْخُذُ): كلمات راجعتُها واحدة واحدة
HAMZA = set('لتاكيد ياتي ياخذ ياتهم يامر ياكل تانيب ياتونه ياجوج تاخير نانس ياتون لناتينه لتامن يات تاكل يانف ياتمون '
            'تاتي تاثيم تاخذهم تاخذ ناخذ ليانس يامنه تاثيرا تاكيد ياخذكم ياخذهم لياخذون وتاخذ لناخذنه'.split())


def hamza(t):
    def fix(m):
        w = m.group(0); b = re.sub('[\u064B-\u065F\u0670]', '', w)
        if b not in HAMZA: return w
        i = w.index('ا', 1 if not w.startswith(('ل', 'و')) else 2)
        return w[:i] + 'أْ' + w[i + 1:]
    return re.sub(r'[\u0621-\u064A\u064B-\u065F\u0670]+', fix, t)


def tidy(t):
    t = t.replace('ـ', '').replace('\xa0', ' ')
    t = re.sub(r'\[\s*زه\s*\]', '', t)
    t = re.sub(r'(^|\s)و\s+(?=[\u0621-\u064A])', r'\1و', t)   # «و أوجدنا» ← «وأوجدنا»
    t = re.sub(r'\s*\.\s*\.+', '.', t)
    return clean(t).strip(' :.،')


rep, kept, drop, FIXED, relo, seen = [], defaultdict(list), Counter(), set(), Counter(), set()
moved = Counter()
for key, rows in M['v'].items():
    s, a = map(int, key.split(':')); v = V[(s, a)]
    F = [fold(x) for x in (v.get('i') or v['u'])]; TM = tokmap(v)
    for pos, n, b, word, mean in rows:
        if b not in SRC: continue
        mean, word = tidy(H.unescape(mean)), tidy(H.unescape(word))
        fw = ' '.join(fold(x) for x in word.split())
        if b == 1 and (key, fw) in FIX:
            mean = FIX[(key, fw)]; FIXED.add((key, fw))
            if mean is None: drop['تصحيح انزياح'] += 1; continue
        q = [x for x in (fold(t) for t in word.replace('…', ' ').split()) if x]
        why = None
        if (key, b, fw) in SIFAT:
            why = 'آية صفات: صرفٌ عن الظاهر'
        elif not q or len(fold(mean)) < 2: why = 'فارغ'
        elif re.search('[A-Za-z]', mean): why = 'حروف لاتينية'
        elif fold(mean) == fold(word): why = 'المعنى هو اللفظ نفسه'
        if why: drop[why] += 1; rep.append(f'{key}\t{BOOKS[SRC[b]-1]}\t{word}\t{mean}\t← {why}'); continue
        def place(q):
            TM2 = None
            p = locate(q, F, pos - 1); tgt = key
            if s >= 78:
                # في جزء عمّ سورٌ كاملة في النسخة الرقمية منقولة إلى سورة قبلها أو بعدها بالرقم نفسه للآية
                # (معاني الفجر مكتوبة تحت الغاشية، والليل تحت البلد…): يُختار الموضع الذي يطابق اللفظ أتمّ مطابقة
                def score(k2, pp):
                    F2 = [fold(x) for x in (V[k2].get('i') or V[k2]['u'])]
                    return sum(dist(q[i], F2[pp + i]) for i in range(len(q)))
                cands = [((s, a), p)] if p is not None else []
                for d in (1, -1, 2, -2, 3, -3):
                    k2 = (s + d, a)
                    if k2 in V:
                        pp = locate(q, [fold(x) for x in (V[k2].get('i') or V[k2]['u'])], pos - 1)
                        if pp is not None: cands.append((k2, pp))
                if cands:
                    best = min(cands, key=lambda c: (score(*c), c[0] != (s, a)))
                    if best[0] != (s, a) and (p is None or score(*best) < score((s, a), p)):
                        tgt = '%d:%d' % best[0]; p = best[1]; TM2 = tokmap(V[best[0]]); relo[SRC[b]] += 1
            if p is None and (len(q) > 1 or len(q[0]) >= 4):
                # في النسخة الرقمية معانٍ كُتبت تحت آية مجاورة: تُنقل إلى آيتها إن وُجد لفظها في آية واحدة قريبة فقط
                near = [(s, a + d) for d in sorted(range(-10, 11), key=abs) if d and (s, a + d) in V] + \
                       [(s + d, a) for d in (1, -1) if (s + d, a) in V]
                hits = [(k2, locate(q, [fold(x) for x in (V[k2].get('i') or V[k2]['u'])], 0)) for k2 in near]
                hits = [h for h in hits if h[1] is not None]
                if len(hits) == 1:
                    tgt = '%d:%d' % hits[0][0]; p = hits[0][1]; TM2 = tokmap(V[hits[0][0]]); relo[SRC[b]] += 1
            return p, tgt, TM2
        for qv in variants(q):
            p, tgt, TM2 = place(qv)
            if p is not None: q = qv; break
        if p is None:
            drop['لم يُعثر على اللفظ في الآية'] += 1
            rep.append(f'{key}\t{BOOKS[SRC[b]-1]}\t{word}\t{mean}\t← لم يُعثر على اللفظ في الآية'); continue
        T = TM if tgt == key else TM2
        if p != pos - 1 and tgt == key: moved[SRC[b]] += 1
        st = T[p][0]; en = T[p + len(q) - 1]; ln = en[0] + max(en[1], 1) - st
        sig = (tgt, b, st, fold(mean))
        if sig in seen: drop['مكرر'] += 1; continue
        seen.add(sig)
        # اللفظ يُكتب كما في نص الآية (بالإملاء المشكول)، والمعنى تُصحَّح همزته
        vv = V[tuple(map(int, tgt.split(':')))]; I = vv.get('i') or vv['u']
        word = ' '.join(I[p:p + len(q)])
        if fold(word).replace(' ', '').startswith(('وكاين', 'كاين', 'فكاين')):  # «كأيّن» كم الخبرية لا الاستفهامية
            mean = mean.replace('؟', '')
        kept[tgt].append([st, ln, SRC[b], word, hamza(mean)])
assert 1 not in SRC or FIXED == set(FIX), set(FIX) - FIXED  # تصحيحات «كلمات القرآن» إن أُعيد
for k in kept: kept[k].sort()
json.dump({'books': BOOKS, 'source': 'quranpedia.net (via github.com/akg418/quraan)', 'v': kept},
          open(D('tools', 'data', 'gharib.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
open(D('tools', 'data', 'gharib-report.txt'), 'w').write('\n'.join(rep) + '\n')
print('غريب القرآن:', sum(map(len, kept.values())), 'معنى محفوظ؛ أُسقط', dict(drop), '؛ صُحّح موضعه', dict(moved), '؛ نُقل إلى آيته', dict(relo))
print('  لكل كتاب:', Counter(e[2] for r in kept.values() for e in r))

# ---------- أسباب النزول ----------
def cleanhtml(t):
    t = t.replace('\r', '')
    t = re.sub(r'<span class="tafsir-q">(.*?)</span>', r'⟪\1⟫', t, flags=re.S)
    t = re.sub(r'<br\s*/?>', '\n', t)
    t = re.sub(r'</?(strong|b)>', '¦', t)
    t = re.sub(r'<[^>]+>', '', t)
    t = H.unescape(t)
    t = re.sub(r'[ \t]+', ' ', t); t = re.sub(r'\n\s*\n+', '\n', t)
    return t.strip()

AS = defaultdict(lambda: defaultdict(list))  # s -> a -> [[مصدر, نص]]
# ١) الصحيح
n1 = 0
for f in sorted(glob.glob(os.path.join(SAHIH, 'data/structured/json/*.json'))):
    for e in json.load(open(f)):
        txt = '\n\n'.join(x.strip() for x in e['occasions'] if x.strip())
        if not txt: continue
        ays = e['ayahs']; rng = f'{ays[0]}' + (f'–{ays[-1]}' if len(ays) > 1 else '')
        for a in ays:
            AS[e['surah']][a].append([0, txt, rng]); n1 += 1
A = json.load(open(os.path.join(AKG, 'backend/app/data/asbab.json')))
tx = [cleanhtml(t) for t in A['texts']]
n2 = Counter()
for key, rows in A['v'].items():
    s, a = map(int, key.split(':'))
    byb = defaultdict(list)
    for b, i in rows: byb[b].append(tx[i])
    for b in (1,):  # المحرر فقط؛ والواحدي يسوق الروايات بأسانيدها دون تمييز صحيحها من ضعيفها فلا يُعتمد وحده
        if b in byb:
            AS[s][a].append([1 if b == 1 else 2, '\n'.join(byb[b]), '']); n2[b] += 1
import shutil
shutil.rmtree(D('mushaf', 'asbab'), ignore_errors=True); os.makedirs(D('mushaf', 'asbab'))
# خلاصة «المحرر» قد تنفي السببية: «ليس سببًا لنزول الآية»، «لم تنزل بسبب…»، «لا يوجد سبب صحيح صريح»
NEG = re.compile(r'ليس(ت)?\s+(هو\s+|هي\s+)?(ب?سبب|سببًا|سببا|سبباً)|لا\s+(يصح|يثبت)|لم\s+(يصح|يثبت)|نزلت\s+ابتداء'
                 r'|لم\s+تنزل\s+(ب|على)\s*(سبب|هذا|قصة|هذه)|لا\s+يوجد\s+سبب|ليس\s+لها\s+سبب|لا\s+أعلم\s+سبب')
IDX, NIDX, bad = {}, {}, []
for s, d in AS.items():
    for a, v in sorted(d.items()):
        rows, seen = [], set()
        for x in sorted(v, key=lambda x: x[0]):
            if x[1] in seen: continue
            # «المحرر»: كل دراسة تبدأ بالآية وتنتهي بـ«النتيجة»؛ وما خرج عن ذلك (كمقدمة الكتاب) يُترك
            if x[0] == 1 and ('النتيجة' not in x[1] or len(x[1]) > 40000): bad.append((s, a, len(x[1]))); continue
            if x[0] == 1:  # ما بعد «النتيجة» من فواصل وعنوان السورة التالية وخاتمة الكتاب ليس من الدراسة
                i = x[1].index('النتيجة'); t = x[1]
                m = re.search(r'(\s*\*\s*){3,}|\n\s*(سُ?ورَ?ةُ?\s|الخاتمة|بِسْمِ اللَّهِ)', t[i:])
                x = [x[0], (t[:i + m.start()] if m else t).rstrip(' \n*'), x[2]]
                nat = x[1][i:].split('\n')
                x.append(1 if NEG.search((nat[1] if len(nat) > 1 else nat[0])[:220]) else 0)
            seen.add(x[1]); rows.append(x)
        if not rows: continue
        os.makedirs(D('mushaf', 'asbab', str(s)), exist_ok=True)
        json.dump(rows, open(D('mushaf', 'asbab', str(s), f'{a}.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
        # الفهرس: آيات ثبت لها سبب، وآيات دُرس ما رُوي فيها فلم يثبت (تُعرض دون علامة «سبب نزول»)
        if any(r[0] == 0 or (r[0] == 1 and not r[3]) for r in rows): IDX.setdefault(str(s), []).append(a)
        else: NIDX.setdefault(str(s), []).append(a)
json.dump({'y': IDX, 'n': NIDX}, open(D('mushaf', 'asbab', 'index.json'), 'w'), separators=(',', ':'))
print('  ثبت لها سبب:', sum(map(len, IDX.values())), '؛ دُرس ما رُوي فيها فلم يثبت:', sum(map(len, NIDX.values())))
print('  تُرك من المحرر ما ليس دراسة آية:', bad)
print('أسباب النزول:', len(IDX), 'سورة،', sum(map(len, IDX.values())), 'آية؛ الصحيح', n1, '، المحرر', n2[1])

# ---------- الترجمات ----------
TR = [('en', 'eng-ummmuhammad'), ('fr', 'fra-muhammadhameedu'), ('de', 'deu-frankbubenheima'), ('es', 'spa-islamicfoundati'),
      ('tr', 'tur-shabanbritch'), ('ur', 'urd-muhammadjunagar'), ('id', 'ind-kingfahdcomplex'), ('ms', 'msa-abdullahmuhamma'),
      ('ru', 'rus-abuadel'), ('bn', 'ben-abubakrzakaria')]
BN = '০১২৩৪৫৬৭৮৯'
def trclean(code, t):
    t = re.sub(r'\s*\[\s*[\d০-৯]+\s*\]', '', t)            # حواشٍ [12]
    if code == 'bn': t = re.sub(r'^[০-৯]+\.\s*', '', t)
    if code == 'id': t = re.sub(r'(?<=[^\s\d(\[])\d{1,4}[a-c]?(?=[\s.,;:!?)\]"\'\u201d\u2019]|$)', '', t)  # حواشٍ ملتصقة: arasy1454
    return re.sub(r'\s+', ' ', t).strip()
for code, ed in TR:
    q = json.load(open(os.path.join(QAPI, 'editions', ed + '.min.json')))['quran']
    by = defaultdict(dict)
    for x in q: by[x['chapter']][x['verse']] = trclean(code, x['text'])
    os.makedirs(D('mushaf', 'tr', code), exist_ok=True)
    for s, d in by.items():
        json.dump([d[a] for a in range(1, len(d) + 1)], open(D('mushaf', 'tr', code, f'{s}.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print('الترجمات:', len(TR), 'لغات')

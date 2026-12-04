#!/usr/bin/env python3
"""يحدّث قائمة ملفات العمل بدون إنترنت داخل sw.js.
شغّليه بعد إضافة أي ملف جديد إلى المكتبة:  python3 tools/build_offline.py
"""
import hashlib, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {'.git', 'tools', '.github', 'tj'}  # tj/: تُحفظ السورة عند أول فحص لها
SKIP_FILES = {'sw.js', 'README.md', 'version.json'}
EXT = {'.html', '.js', '.json', '.css', '.png', '.svg', '.webmanifest', '.woff2', '.woff'}
def scan():
  files = {}
  for d, dirs, fs in os.walk(ROOT):
    dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS)
    for f in sorted(fs):
        rel = os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, '/')
        if f in SKIP_FILES or os.path.splitext(f)[1] not in EXT:
            continue
        if rel.startswith('mushaf/') and rel not in ('mushaf/index.json', 'mushaf/bsml.woff', 'mushaf/asbab/index.json'):
            continue   # ٦٠٤ صفحة (نحو ٩٠ ميغابايت): تُحفظ الصفحة عند فتحها، أو مع «تنزيل تلاوة هذه الصفحة»
        with open(os.path.join(d, f), 'rb') as fh:
            files[rel] = hashlib.sha1(fh.read()).hexdigest()[:10]
  return files

# رقم البناء: بصمة كل الملفات عدا offline.js، يُكتب في offline.js وفي version.json
# فتعرف الصفحة المفتوحة أنها قديمة إذا اختلف رقمها عن رقم الخادم
files = scan()
build = hashlib.sha1(json.dumps({k: v for k, v in files.items() if k != 'offline.js'}, sort_keys=True).encode()).hexdigest()[:10]
op = os.path.join(ROOT, 'offline.js')
osrc = open(op, encoding='utf-8').read()
osrc = re.sub(r"const BUILD='[0-9a-f]*';", "const BUILD='%s';" % build, osrc)
open(op, 'w', encoding='utf-8').write(osrc)
open(os.path.join(ROOT, 'version.json'), 'w').write(json.dumps({'build': build}))
files = scan()
# الصفحة الرئيسية والملفات المشتركة أولًا
first = ['index.html', 'offline.js', 'kitab-plus.js', 'tajweed-engine.js', 'anim/lib.js', 'manifest.webmanifest']
order = [f for f in first if f in files] + [f for f in files if f not in first]
listing = ',\n'.join(f'  {json.dumps(f, ensure_ascii=False)}:{json.dumps(files[f])}' for f in order)
sw = os.path.join(ROOT, 'sw.js')
src = open(sw, encoding='utf-8').read()
src = re.sub(r'/\*FILES\*/\{[\s\S]*?\}/\*END\*/', '/*FILES*/{\n' + listing + '\n}/*END*/', src)
open(sw, 'w', encoding='utf-8').write(src)
print(len(files), 'ملفًا في قائمة العمل بدون إنترنت؛ البناء', build)

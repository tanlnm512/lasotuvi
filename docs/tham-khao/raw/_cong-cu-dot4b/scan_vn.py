#!/usr/bin/env python3
# ĐỢT 4b — quét chuỗi TIẾNG VIỆT (không dấu + có dấu) trong các bản thảo raw .txt đã tải (CHỈ ĐỌC).
# Chạy: python3 -I -B scan_vn.py [--ctx N] [--max M] [--dirs d1,d2,...] "<chuỗi 1>" "<chuỗi 2>" ...
#   So khớp KHÔNG phân biệt hoa/thường, đã bỏ dấu tiếng Việt (NFD) và chuẩn hoá khoảng trắng.
import sys, os, re, unicodedata

ROOT = '/Users/tanle/Projects/tu-binh/docs/tham-khao/raw/'
args = sys.argv[1:]
ctx, dirs, mx = 70, ['than-sat-vn', 'than-sat-dot3', 'tu-vi-dot3', 'tu-vi-giao-trinh', 'nguon-dot4', 'nguon-dot4b'], 60
pats = []
i = 0
while i < len(args):
    a = args[i]
    if a == '--ctx':
        ctx = int(args[i + 1]); i += 2; continue
    if a == '--max':
        mx = int(args[i + 1]); i += 2; continue
    if a == '--dirs':
        dirs = args[i + 1].split(','); i += 2; continue
    pats.append(a); i += 1


def nodiacritics(s):
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'\s+', ' ', s).lower()


files = []
for d in dirs:
    base = ROOT + d
    if not os.path.isdir(base):
        continue
    for root_, _, names in os.walk(base):
        if '/_wayback' in root_ or root_.endswith('_wayback'):
            continue
        for n in sorted(names):
            if n.endswith('.txt') and not n.startswith('_'):
                files.append(os.path.join(root_, n))

cache = {}
def text(p):
    if p not in cache:
        raw = open(p, 'rb').read()
        try:
            cache[p] = raw.decode('utf-8')
        except UnicodeDecodeError:
            cache[p] = raw.decode('gb18030', errors='replace')
    return cache[p]

for pat in pats:
    alts = [nodiacritics(x) for x in pat.split('|')]
    rx = re.compile('|'.join(re.escape(x) for x in alts))
    hits = []
    for p in files:
        t = text(p)
        nt = nodiacritics(t)
        for m in rx.finditer(nt):
            s = nt[max(0, m.start() - ctx): m.end() + ctx].replace('\n', ' ⏎ ')
            hits.append((os.path.relpath(p, ROOT), m.group(0), s))
    print('=' * 110)
    print(f'CHUỖI: {pat} → {len(hits)} lần trong {len(set(h[0] for h in hits))}/{len(files)} file .txt')
    per = {}
    for h in hits: per[h[0]] = per.get(h[0], 0) + 1
    for rel, c in sorted(per.items()):
        print(f'    {c:3d}  {rel}')
    for rel, g, s in hits[:mx]:
        print(f'  {rel} [{g}] …{s}…')
    if len(hits) > mx:
        print(f'  … còn {len(hits) - mx} hit nữa')

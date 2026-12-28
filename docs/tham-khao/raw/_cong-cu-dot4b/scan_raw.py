#!/usr/bin/env python3
# ĐỢT 4b — quét chuỗi Hán (viết tắt + phồn thể) trong các bản thảo raw đã tải (CHỈ ĐỌC).
# Chỉ quét file .txt (wiki.txt / render.txt / .txt trích từ html); bỏ qua .json/.html (trùng nội dung).
# Chạy: python3 -I -B scan_raw.py [--ctx N] [--max M] [--dirs d1,d2,...] [--all-ext] "<chuỗi 1>" "<chuỗi 2>" ...
#   Trong chuỗi: "/" = HOẶC giữa các biến thể; "==abc" = chỉ in file:dòng KHÔNG ngữ cảnh (đếm).
#   --dirs: thư mục con của docs/tham-khao/raw (mặc định: than-sat-co-thu,than-sat-co-thu-web,than-sat-dot3,tu-vi-co-thu)
import sys, os, re

ROOT = '/Users/tanle/Projects/tu-binh/docs/tham-khao/raw/'
args = sys.argv[1:]
ctx, dirs, mx, all_ext = 60, ['than-sat-co-thu', 'than-sat-co-thu-web', 'than-sat-dot3', 'tu-vi-co-thu'], 60, False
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
    if a == '--all-ext':
        all_ext = True; i += 1; continue
    pats.append(a); i += 1

files = []
for d in dirs:
    base = ROOT + d
    if not os.path.isdir(base):
        print('KHÔNG CÓ THƯ MỤC', d); continue
    for n in sorted(os.listdir(base)):
        p = os.path.join(base, n)
        if os.path.isfile(p) and not n.startswith('_') and not n.startswith('.'):
            if all_ext or n.endswith('.txt'):
                files.append((d + '/' + n, p))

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
    count_only = pat.startswith('==')
    if count_only: pat = pat[2:]
    rx = re.compile('|'.join(re.escape(x) for x in pat.split('/')))
    tot = 0; hits = []
    for rel, p in files:
        t = text(p)
        for m in rx.finditer(t):
            tot += 1
            ln = t.count('\n', 0, m.start()) + 1
            s = t[max(0, m.start() - ctx): m.end() + ctx].replace('\n', '⏎')
            hits.append((rel, ln, m.group(0), s))
    print('=' * 110)
    print(f'CHUỖI: {pat}  → {tot} lần trong {len(set(h[0] for h in hits))}/{len(files)} file .txt')
    per = {}
    for h in hits: per[h[0]] = per.get(h[0], 0) + 1
    for rel, c in sorted(per.items()):
        print(f'    {c:4d}  {rel}')
    if not count_only:
        for rel, ln, g, s in hits[:mx]:
            print(f'  {rel}:{ln} [{g}] …{s}…')
        if len(hits) > mx:
            print(f'  … còn {len(hits) - mx} hit nữa')

#!/usr/bin/env python3
# ĐỢT 3 (thần sát / thân cung / thai tức): quét chuỗi Hán trong các file raw đã tải về (CHỈ ĐỌC).
# Chạy: python3 -I -B ts3_scan.py [--ctx N] [--max M] <thư_mục_hoặc_file> ... -- <chuỗi cần tìm> ...
# In ra: file, số lần, và tối đa M dòng khớp (số dòng 1-based + ngữ cảnh ±N ký tự). Không ghi file nào.
import sys, os, re

args = sys.argv[1:]
ctx, mx = 40, 6
files, terms = [], []
i = 0
while i < len(args):
    a = args[i]
    if a == '--ctx':
        ctx = int(args[i + 1]); i += 2; continue
    if a == '--max':
        mx = int(args[i + 1]); i += 2; continue
    if a == '--':
        terms = args[i + 1:]; break
    files.append(a); i += 1

paths = []
for f in files:
    if os.path.isdir(f):
        for root, _, names in os.walk(f):
            for n in sorted(names):
                if n.endswith(('.txt',)):
                    paths.append(os.path.join(root, n))
    elif os.path.isfile(f):
        paths.append(f)

for term in terms:
    print('=' * 100)
    print('CHUỖI:', term)
    tot = 0
    for p in paths:
        try:
            t = open(p, encoding='utf-8').read()
        except Exception as e:
            continue
        ms = list(re.finditer(re.escape(term), t))
        if not ms:
            continue
        tot += len(ms)
        lines = {}
        for m in ms:
            ln = t.count('\n', 0, m.start()) + 1
            lines.setdefault(ln, 0)
            lines[ln] += 1
        print(f'  {os.path.basename(p)}  ·  {len(ms)} lần · dòng {sorted(lines)}')
        for ln in sorted(lines)[:mx]:
            ls = t.split('\n')[ln - 1]
            for m in re.finditer(re.escape(term), ls):
                s, e = max(0, m.start() - ctx), min(len(ls), m.end() + ctx)
                print(f'      L{ln}: …{ls[s:e]}…')
    print(f'  TỔNG: {tot} lần')

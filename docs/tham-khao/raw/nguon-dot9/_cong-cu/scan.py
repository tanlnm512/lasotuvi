#!/usr/bin/env python3
# Đợt 9 — quét chuỗi trong các file .txt đã tải (CHỈ ĐỌC). In: dòng · nội dung (cắt theo --max).
# Chạy: python3 -I -B scan.py [--max 260] [--ctx 0] <file.txt> "<chuỗi1>" ["<chuỗi2>" …]
# Chuỗi phân cách bởi "|" = HOẶC. Không chạy từ thư mục chứa dữ liệu; luôn truyền đường dẫn.
import os
import re
import sys

a = sys.argv[1:]
mx, ctx = 260, 0
while a and a[0].startswith('--'):
    if a[0] == '--max':
        mx = int(a[1]); a = a[2:]
    elif a[0] == '--ctx':
        ctx = int(a[1]); a = a[2:]
    else:
        break
path, pats = a[0], a[1:]
L = open(path, encoding='utf-8', errors='replace').read().split('\n')
rx = re.compile('|'.join(re.escape(x) for p in pats for x in p.split('|')))
hit = [i for i, l in enumerate(L) if rx.search(l)]
print(f'{os.path.basename(path)}: {len(L)} dòng · {len(hit)} dòng khớp')
shown = set()
for i in hit:
    for j in range(max(0, i - ctx), min(len(L), i + ctx + 1)):
        if j in shown:
            continue
        shown.add(j)
        s = L[j]
        m = rx.search(s)
        if m and mx and len(s) > mx:
            k = m.start()
            tu = max(0, k - mx // 3)
            s = ('…' if tu else '') + s[tu:tu + mx] + ('…' if tu + mx < len(L[j]) else '')
        print(f'{j + 1}: {s}')

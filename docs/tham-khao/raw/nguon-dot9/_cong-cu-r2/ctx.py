#!/usr/bin/env python3
"""In cửa sổ ngữ cảnh quanh các từ khóa trong file raw. Chỉ ĐỌC dữ liệu. Dùng: python3 -I ctx.py <root> <regex> [cửa_sổ=120] [glob1 glob2 ...]"""
import re, sys, glob, os
root = sys.argv[1]; pat = re.compile(sys.argv[2]); win = int(sys.argv[3]) if len(sys.argv) > 3 else 120
globs = sys.argv[4:] or ['**/*.txt']
for g in globs:
    for f in sorted(glob.glob(os.path.join(root, g), recursive=True)):
        if os.path.basename(f).startswith('_') or not os.path.isfile(f):
            continue
        try:
            txt = open(f, encoding='utf-8', errors='replace').read()
        except Exception as e:
            continue
        lines = txt.split('\n')
        for i, l in enumerate(lines, 1):
            for m in pat.finditer(l):
                a = max(0, m.start() - win); b = min(len(l), m.end() + win)
                print(f'{os.path.relpath(f, root)}:{i}: …{l[a:b]}…')

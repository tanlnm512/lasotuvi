#!/usr/bin/env python3
"""In các dòng ghép liền (bỏ xuống dòng) quanh từ khóa: tìm trên TOÀN file đã bỏ \n, rồi in kèm khoảng dòng gốc.
Dùng: python3 -I lines.py <file> <regex> [truoc=200] [sau=400] [toi_da=20]"""
import re, sys
f = sys.argv[1]; pat = re.compile(sys.argv[2])
tr = int(sys.argv[3]) if len(sys.argv) > 3 else 200; sa = int(sys.argv[4]) if len(sys.argv) > 4 else 400
mx = int(sys.argv[5]) if len(sys.argv) > 5 else 20
txt = open(f, encoding='utf-8', errors='replace').read()
# bản nối dòng: mỗi ký tự xuống dòng được thay bằng '⏎' để biết ranh giới, và lập bản đồ offset -> số dòng
flat = []; offs = []; ln = 1
for ch in txt:
    if ch == '\n':
        flat.append('⏎'); offs.append(ln); ln += 1
    else:
        flat.append(ch); offs.append(ln)
s = ''.join(flat)
n = 0
for m in pat.finditer(s):
    a = max(0, m.start() - tr); b = min(len(s), m.end() + sa)
    print(f'--- dòng {offs[m.start()]}→{offs[m.end()-1]} ---')
    print(s[a:b].replace('⏎', ''))
    n += 1
    if n >= mx: break

#!/usr/bin/env python3
"""Tìm các chỗ 2 regex xuất hiện gần nhau (trong bán kính N ký tự) trên văn bản đã bỏ xuống dòng. In kèm số dòng.
Dùng: python3 -I near.py <root> <glob> <regex1> <regex2> [ban_kinh=80] [toi_da=15] [cua_so=350]"""
import re, sys, glob, os
root, g, r1, r2 = sys.argv[1], sys.argv[2], re.compile(sys.argv[3]), re.compile(sys.argv[4])
R = int(sys.argv[5]) if len(sys.argv) > 5 else 80
mx = int(sys.argv[6]) if len(sys.argv) > 6 else 15
W = int(sys.argv[7]) if len(sys.argv) > 7 else 350
for f in sorted(glob.glob(os.path.join(root, g), recursive=True)):
    if os.path.basename(f).startswith('_') or not os.path.isfile(f): continue
    txt = open(f, encoding='utf-8', errors='replace').read()
    flat=[]; offs=[]; ln=1
    for ch in txt:
        if ch=='\n': flat.append('⏎'); offs.append(ln); ln+=1
        else: flat.append(ch); offs.append(ln)
    s=''.join(flat); n=0; last=-10**9
    for m in r1.finditer(s):
        k = None
        for m2 in r2.finditer(s, max(0, m.start()-R), min(len(s), m.end()+R)):
            k = m2; break
        if not k or m.start()-last < W: continue
        a=max(0,min(m.start(),k.start())-W//2); b=min(len(s), max(m.end(),k.end())+W)
        print(f'{os.path.relpath(f, root)}: dòng {offs[m.start()]}: …{s[a:b].replace("⏎","")}…')
        last=m.start(); n+=1
        if n>=mx: break

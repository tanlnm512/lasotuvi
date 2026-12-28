#!/usr/bin/env python3
# [đợt 6 — công cụ kiểm của phiên chính, đã dùng để kiểm 550 bản dịch] Kiểm 吉→cát / 凶→hung theo DÒNG (mỗi dòng Hán chứa 吉/凶 phải có cát/hung ở nhóm dòng Việt tương ứng).
# (đường dẫn cứng theo máy lập bảng; chạy với python3 -I)
"""Kiểm 吉→cát / 凶→hung theo DÒNG: mỗi dòng Hán chứa 吉/凶 phải có "cát"/"hung" ở nhóm dòng Việt tương ứng
(khi số dòng Việt là bội số của số dòng Hán), hoặc ở dòng Việt cùng số (khi bằng nhau). In các vi phạm."""
import json, re, sys
F = '/Users/tanle/Projects/tu-binh/docs/tham-khao/tu-vi-luan-co-thu-dot6.json'
r = json.load(open(F, encoding='utf-8'))
n_kiem = n_vi = 0
for x in r['doan']:
    ha = [s for s in x['trich'].split('\n') if s.strip()]
    vt = [s for s in x['dich'].split('\n') if s.strip()]
    ha_kf = [s for s in ha if '吉' in s or '凶' in s]
    if not ha_kf: continue
    if len(vt) % len(ha) or not len(vt): 
        print('KHÔNG ĐỐI CHIẾU ĐƯỢC', x['id'], len(ha), len(vt)); continue
    t = len(vt) // len(ha)
    if t > 8: 
        print('TỈ LỆ LỚN', x['id'], len(ha), len(vt)); continue
    for i, h in enumerate(ha):
        if not ('吉' in h or '凶' in h): continue
        n_kiem += 1
        nhom = ' ‖ '.join(vt[i * t:(i + 1) * t])
        if not re.search(r"cát|hung", nhom, re.I):
            n_vi += 1
            print('VI PHẠM', x['id'], '\n   H:', h[:100], '\n   V:', nhom[:200])
print(f'dòng Hán chứa 吉/凶 đã đối chiếu: {n_kiem} · vi phạm: {n_vi}')

#!/usr/bin/env python3
"""Đợt 9 (A-2) — CẮT MÁY phần CHƯA DÙNG của 《紫微斗數》續道藏本 → file nghiên cứu để dịch theo lô.

Sách (raw/tu-vi-co-thu/zi-wei-dou-shu.wiki.txt, pageid 254072 revid 11135824, 3111 dòng · 26.572 chữ Hán) đã dùng:
  · dòng 75–185 — data đợt 8 (luan-giai-dot8-dao.json: 論小兒時刻應例 / 命星時刻度數總論 / 定時刻例);
  · dòng 191–334 — lá số 十八飛星 của đợt 9 (data/tu-vi/thap-bat-phi-tinh.json).
Phần còn lại (~23,5k chữ) cắt thành đoạn: mỗi CÂU thơ/口訣 một đoạn, mỗi ĐOẠN văn xuôi một đoạn. Mỗi đoạn có id, dòng,
trich (nguyên văn sau khi ghép các dòng liên tiếp của cùng câu); dich để TRỐNG — flash dịch theo lô, phiên chính đọc lại,
sau đó generator gộp dich vào file nghiên cứu → data.

Chạy:  python3 -I packages/engine/scripts/tu-vi-dot9-cat-con-lai.py
"""
import hashlib
import json
import os
import re

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
F_RAW = os.path.join(GOC, 'docs', 'tham-khao', 'raw', 'tu-vi-co-thu', 'zi-wei-dou-shu.wiki.txt')
F_RA = os.path.join(GOC, 'docs', 'tham-khao', 'tu-vi-dot9-sach2-con-lai.json')
REVID = '11135824'
URL = 'https://zh.wikisource.org/wiki/紫微斗數'

# các đoạn (mục, dòng đầu, dòng cuối, tiền tố id, nhóm) — KHÔNG đụng 75–185 (đợt 8) và 191–334 (đợt 9 十八飛星)
CAC_MUC = [
    ('論次序', 11, 60, 'a', 'D.thamKhao'),              # phー phần mở đầu: thứ tự luận
    ('推論生歲掌法', 61, 72, 'b', 'D.thamKhao'),         # 掌法 theo tuổi
    ('精粹限歌斷', 335, 350, 'c', 'D.han'),              # 歌 của hạn (mở đầu)
    ('限數斷歌', 351, 1470, 'd', 'D.han'),               # 歌 số hạn (thân chính)
    ('○運限定論', 1471, 1482, 'e', 'D.han'),
    ('太乙金井局陰陽玄妙論', 1483, 1498, 'f', 'D.thamKhao'),   # bảng hình, sách không giải thích — chỉ tham khảo
    ('骨肉三局賦', 1499, 3111, 'g', 'D.han'),            # phần thân chính sau cùng
]


def sha256(duong):
    return hashlib.sha256(open(duong, 'rb').read()).hexdigest()   # băm NỘI DUNG file bản thảo (đợt 9 sửa: trước đây băm nhầm chuỗi đường dẫn)


dong = open(F_RAW, encoding='utf-8').read().split('\n')
doan = []
for ten_muc, dau, cuoi, tien_to, nhom in CAC_MUC:
    i = dau
    while i <= cuoi:
        t = dong[i - 1].strip()
        if not t:
            i += 1
            continue
        # ghép các dòng liên tiếp của MỘT câu: dòng tiếp theo không kết thúc câu (không có 。！？… và không là tiêu đề ngắn)
        trich = t
        dong_dung = [i]
        j = i + 1
        while j <= cuoi:
            t2 = dong[j - 1].strip()
            if not t2:
                break
            if re.search(r'[。！？]$', trich) or (len(trich) < 25 and not trich.endswith('，')):
                break
            trich += t2
            dong_dung.append(j)
            j += 1
        if re.fullmatch(r'[〇○\d]+', trich) or len(trich) < 2:
            i = j
            continue
        doan.append({
            'id': f'dz9_{tien_to}_{len(doan) + 1:03d}',
            'nhom': nhom,
            'raw': 'raw/tu-vi-co-thu/zi-wei-dou-shu.wiki.txt',
            'sha256': sha256(F_RAW),
            'nguonTrich': f'《紫微斗數》續道藏本 — {URL}, revid {REVID} (bản thảo: raw/tu-vi-co-thu/zi-wei-dou-shu.wiki.txt)',
            'tenMuc': ten_muc,
            'dong': dong_dung[0],
            'dòng': dong_dung,
            'trich': trich,
            'dich': '',
        })
        i = j

# kiểm: mọi trich nằm nguyên văn trong bản thảo (nối các dòng của chính nó), không trúng phần đã dùng
for x in doan:
    gh = re.sub(r'\s+', '', ''.join(dong[k - 1] for k in x['dòng']))
    assert re.sub(r'\s+', '', x['trich']) == gh, (x['id'], x['trich'][:30])
    assert all(75 <= k and not (191 <= k <= 334) or k < 75 or k > 334 for k in x['dòng']), x['id']
assert doan[0]['dòng'][0] == 11 and doan[-1]['dòng'][-1] <= 3111
so_han = sum(len(re.findall(r'[\u3400-\u9fff]', x['trich'])) for x in doan)
data = {
    'ngayLap': '2026-12-28',
    'ghiChu': 'Đợt 9 A-2 — phần CÒN LẠI của 《紫微斗數》續道藏本 chưa vào data (đã dùng: dòng 75–185 đợt 8; dòng 191–334 lá số 十八飛星 đợt 9). '
              'Cắt máy: mỗi câu/đoạn một bản ghi; dich TRỐNG — flash dịch theo lô, phiên chính đọc đối chiếu từng câu, rồi mới gộp vào data. '
              '太乙金井局 (dòng 1483–1498) là bảng hình không có văn giải thích — nhóm D.thamKhao, engine không tính.',
    'nguon': {'dz': {'ten': '《紫微斗數》續道藏本', 'url': URL, 'revid': REVID, 'raw': 'raw/tu-vi-co-thu/zi-wei-dou-shu.wiki.txt', 'sha256': sha256(F_RAW)}},
    'theoNhom': {m[0]: {'dòng': [m[1], m[2]], 'nhom': m[4]} for m in CAC_MUC},
    'doan': doan,
}
json.dump(data, open(F_RA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f"ghi {os.path.relpath(F_RA, GOC)}: {len(doan)} đoạn · {so_han} chữ Hán · " + ', '.join(f"{m[0]} {sum(1 for x in doan if x['tenMuc'] == m[0])}" for m in CAC_MUC))

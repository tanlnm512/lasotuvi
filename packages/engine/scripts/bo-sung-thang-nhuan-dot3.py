#!/usr/bin/env python3
"""THÁNG NHUẬN — CÁCH THỨ 3 + nguồn chữ cho 2 cách đã có (đợt rà soát nguồn, 27/12/2026).

Trước đợt này `thang-nhuan.json` có 2 chế độ lấy từ iztro (fixLeap=false / true) và ghi "giáo trình không nêu quy ước". Nghiên cứu đợt 3
(`dau-quan-luu-thang.json → thangNhuan`) đã tìm được nguồn chữ cho cả hai cách VÀ một cách thứ ba mà engine chưa có:
  - lichngaytot.com (24/10/2022): tháng nhuận "vẫn coi là 1 tháng"            → chế độ "theo-so-thang" (đã có);
  - 《紫微斗数精成》 (国学典籍网 ab.newdu.com): 斗君流月 thì chia đôi tháng nhuận → chế độ "nua-thang" (đã có);
  - 《紫微斗数精成》: khi TẠO MỆNH BÀN, sinh tháng nhuận tính làm THÁNG SAU   → chế độ "thang-sau" (MỚI — iztro không có).
Script này cắt nguyên văn 3 câu từ bản thảo đã tải trong docs/tham-khao/raw/tu-vi-dot3/, kiểm lại chúng nằm trong các chuỗi `trich`
đã ghi ở dau-quan-luu-thang.json, rồi mới ghi:
  (1) thang-nhuan.json: thêm cheDo["thang-sau"]; bổ sung dẫn nguồn cho cheDo["theo-so-thang"] và cheDo["nua-thang"];
  (2) dau-quan-luu-thang.json → thangNhuan.cacCach: thêm cách thứ ba (để CLI/API liệt kê đủ 3 cách).
Chạy lại được (idempotent): python3 -I packages/engine/scripts/bo-sung-thang-nhuan-dot3.py
"""
import hashlib
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
RAW = os.path.join(ROOT, 'docs', 'tham-khao', 'raw', 'tu-vi-dot3')
F_DQ = os.path.join(ROOT, 'packages', 'engine', 'data', 'tu-vi', 'dau-quan-luu-thang.json')
F_TN = os.path.join(ROOT, 'packages', 'engine', 'data', 'tu-vi', 'thang-nhuan.json')
NGAY = '27/12/2026'


def noi(s):
    return re.sub(r'\s+', '', s)


def cat_nguyen_van(tap_tin, dau, cuoi):
    """Cắt từ bản thảo đoạn NGUYÊN VĂN từ cụm `dau` tới hết cụm `cuoi` (so sau khi bỏ khoảng trắng). Trả (trích, dòng, sha256)."""
    van = open(os.path.join(RAW, tap_tin), encoding='utf-8').read()
    v_n = noi(van)
    dau, cuoi = noi(dau), noi(cuoi)
    if v_n.count(dau) != 1:
        sys.exit(f'LỖI: cụm mở đầu "{dau}" xuất hiện {v_n.count(dau)} lần trong {tap_tin}')
    i = v_n.index(dau)
    j = v_n.index(cuoi, i) + len(cuoi)
    m = re.search(r'\s*'.join(re.escape(c) for c in v_n[i:j]), van)  # định vị lại trong bản gốc để lấy số dòng và giữ nguyên khoảng trắng
    if not m:
        sys.exit(f'LỖI: không định vị lại trích dẫn trong {tap_tin}')
    trich = ' '.join(m.group(0).split())  # nguyên văn, chỉ gộp khoảng trắng liền nhau
    dong = van[:m.start()].count('\n') + 1
    sha = hashlib.sha256(open(os.path.join(RAW, tap_tin), 'rb').read()).hexdigest()
    return trich, dong, sha


JCC = 'ab.newdu.com/ziwei-pai-pan-fang-fa-s199617.txt'
LNT = 'lichngaytot.com/cac-buoc-lap-la-so-tu-vi.txt'
URL_JCC = 'http://ab.newdu.com/book/s199617.html'
URL_LNT = 'https://lichngaytot.com/tu-vi/cac-buoc-lap-la-so-tu-vi-304-217457.html'

t_menh, d_menh, sha_jcc = cat_nguyen_van(JCC, '在排命盘时', '其余类推。')
t_dau_quan, d_dq, _ = cat_nguyen_van(JCC, '②在推算斗君流月时', '则归下个月来推查吉凶。')
t_mot_thang, d_lnt, sha_lnt = cat_nguyen_van(LNT, 'Nếu tháng nhuận (tức 1 năm', 'không phân biệt tháng trước hay tháng sau.')
if not t_menh.startswith('在排命盘时，凡遇闰月出生的，作下一个月来推排，例如闰一月出生作二月来推排命盘'):
    sys.exit(f'LỖI: câu 精成 không như mong đợi: {t_menh[:40]}')

# ── kiểm lại với các chuỗi `trich` đã ghi ở bước nghiên cứu ──
dq = json.load(open(F_DQ, encoding='utf-8'))
cac_cach = dq['thangNhuan']['cacCach']
if noi(t_menh) not in noi(cac_cach[0]['trich']) or noi(t_dau_quan) not in noi(cac_cach[0]['trich']):
    sys.exit('LỖI: câu 精成 không nằm trong dau-quan-luu-thang.json → thangNhuan.cacCach[0].trich')
if noi(t_mot_thang) not in noi(cac_cach[1]['trich']):
    sys.exit('LỖI: câu lichngaytot không nằm trong dau-quan-luu-thang.json → thangNhuan.cacCach[1].trich')


def dan(ten, url, tap_tin, dong, sha, trich):
    return (f'{ten} ({url}; bản lưu: docs/tham-khao/raw/tu-vi-dot3/{tap_tin}, dòng {dong}; sha256 {sha[:12]}…; truy cập {NGAY}). Trích: 「{trich}」')


NGUON_MENH = dan('《紫微斗数精成》第02章 排盘方法步骤 ⑥ xử lý tháng nhuận (国学典籍网) — câu cho MỆNH BÀN', URL_JCC, JCC, d_menh, sha_jcc, t_menh)
NGUON_DQ = dan('《紫微斗数精成》第02章 排盘方法步骤 ⑥ xử lý tháng nhuận (国学典籍网) — câu cho 斗君流月', URL_JCC, JCC, d_dq, sha_jcc, t_dau_quan)
NGUON_LNT = dan('lichngaytot.com — "Hướng dẫn các bước lập lá số tử vi" (24/10/2022)', URL_LNT, LNT, d_lnt, sha_lnt, t_mot_thang)

# ══════════════ (1) thang-nhuan.json ══════════════
tn = json.load(open(F_TN, encoding='utf-8'))
che_do = tn['cheDo']
DAU_THEM = ' [Nguồn chữ — đợt rà soát 27/12/2026:]'


def bo_sung(s, them):
    """Nối `them` vào cuối `s`, thay phần đã nối lần chạy trước (idempotent)."""
    return s.split(DAU_THEM)[0].rstrip() + DAU_THEM + ' ' + them


che_do['theo-so-thang']['nguon'] = bo_sung(che_do['theo-so-thang']['nguon'], NGUON_LNT)
che_do['nua-thang']['nguon'] = bo_sung(che_do['nua-thang']['nguon'], NGUON_DQ)
che_do['thang-sau'] = {
    'ten': 'Tháng nhuận tính làm tháng sau',
    'moTa': 'Người sinh tháng nhuận tháng n được tính như sinh tháng n + 1, bất kể ngày (tháng nhuận 12 → tháng 1). Cách này của 《紫微斗数精成》 nói riêng cho MỆNH BÀN.',
    'nguon': NGUON_MENH + ' iztro 2.7.1 không có cách này (iztro chỉ có fixLeap = false/true).',
    'iztro': None,
    'ghiChu': ('Thêm 27/12/2026 khi rà soát nguồn. Cùng trang 《紫微斗数精成》 với 斗君流月 thì CHIA ĐÔI tháng nhuận (= chế độ "nua-thang") — '
               'tức cùng một sách dùng hai cách khác nhau cho mệnh bàn và cho lưu tháng; engine cho phép chọn từng cách, không tự kết hợp.'),
}
tn['boSungDot3'] = ('27/12/2026: thêm chế độ "thang-sau" và dẫn nguồn chữ cho 2 chế độ đã có (xem cheDo[*].nguon). Chế độ mặc định không đổi ("theo-so-thang"). '
                    'Danh sách 3 cách kèm thí dụ: dau-quan-luu-thang.json → thangNhuan.')
open(F_TN, 'w', encoding='utf-8').write(json.dumps(tn, ensure_ascii=False, indent=2) + '\n')

# ══════════════ (2) dau-quan-luu-thang.json → thangNhuan.cacCach ══════════════
CACH_BA = {
    'ten': 'Tháng nhuận tính làm tháng sau (riêng cho MỆNH BÀN)',
    'moTa': '《紫微斗数精成》: khi TẠO MỆNH BÀN, người sinh tháng nhuận được tính làm tháng sau («闰一月出生作二月来推排命盘»).',
    'nguon': NGUON_MENH,
    'trich': t_menh,
    'cheDoEngine': 'thang-sau',
}
for idx, c in enumerate(cac_cach):
    if c.get('cheDoEngine') == 'thang-sau':
        cac_cach[idx] = CACH_BA  # lần chạy lại: ghi lại y nguyên
        break
else:
    cac_cach.append(CACH_BA)
dq['thangNhuan']['ghiChu'] = ('Ba cách khác nhau — engine mặc định "theo số tháng" (khớp iztro fixLeap=false; nguồn: lichngaytot.com), tùy chọn "nửa tháng" '
                              '(khớp iztro fixLeap=true; nguồn: 《紫微斗数精成》 cho 斗君流月) và tùy chọn "thang-sau" (《紫微斗数精成》 cho mệnh bàn; iztro không có); '
                              'xem thang-nhuan.json.')
open(F_DQ, 'w', encoding='utf-8').write(json.dumps(dq, ensure_ascii=False, indent=2) + '\n')

print(f'Đã ghi cheDo["thang-sau"] + nguồn cho 2 chế độ: {os.path.relpath(F_TN, ROOT)}; cách thứ ba vào {os.path.relpath(F_DQ, ROOT)} → thangNhuan.cacCach')
print(f'  精成 mệnh bàn  dòng {d_menh}: {t_menh[:34]}…')
print(f'  精成 斗君流月  dòng {d_dq}: {t_dau_quan[:30]}…')
print(f'  lichngaytot    dòng {d_lnt}: {t_mot_thang[:40]}…')

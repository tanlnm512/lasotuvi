#!/usr/bin/env python3
"""Đợt 12 (W1) — MÁY HÓA LUẬN HẠN 卷三 theo ĐẠI HẠN: bảng ánh xạ data/tu-vi/luan-han-quan-3-danh-gia.json.

Nguồn: bản thảo 《紫微斗數全書》卷三 đã lưu đợt 9 (docs/tham-khao/raw/nguon-dot9/zh.wikisource.org/
zi-wei-dou-shu-quan-shu-juan-3.wiki.txt, revid 2268626) — ĐỌC NGUYÊN VĂN dòng 130–142 (所忌诀) và
143–295 (行限宫歌 + 论太岁小限…十二宫中吉凶) để ánh xạ từng đoạn của data/tu-vi/luan-han-quan-3.json (đợt 11):
  · Chương 论立命行限宫歌 (74 đoạn): đề câu nói theo CHI cung (「子年太岁并小限到子宫…」) — chỉ ánh xạ
    những đoạn nêu tường minh cung hành hạn TRONG CHÍNH ĐOẠN (mẫu 到X宫 / 在X宫守… / 在X守命 / 在X, X = chi);
    đoạn còn lại → boQua kèm lý do, KHÔNG gán mù, KHÔNG suy thêm điều kiện khác.
  · Chương 论大小限星辰过十二宫遇十二支所忌诀 (9 đoạn): cungHien theo chi sinh nêu ở đề câu (vd 「人生子命」
    → 子宫); chiNeu = chi KIÊNG duy nhất bản thảo nêu tường minh ở chú (vd 「及忌寅年冲」 → 寅); nêu nhiều chi
    hoặc thơ–chú mâu thuẫn → bỏ chiNeu, ghi lý do trong ghiChuBoQuo.
7 đoạn của 4 chương văn xuôi còn lại (论大限十年祸福何如…) KHÔNG thuộc bảng — giữ tham khảo như đợt 11.
Mỗi dòng ánh xạ kèm `chung` — chữ nguyên văn làm bằng chứng, assert khớp data + dòng raw khi chạy.

Chạy:  python3 -I packages/engine/scripts/bo-sung-luan-han-danh-gia.py
"""
import hashlib
import json
import os
import re

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
F_RAW = os.path.join(GOC, 'docs', 'tham-khao', 'raw', 'nguon-dot9', 'zh.wikisource.org', 'zi-wei-dou-shu-quan-shu-juan-3.wiki.txt')
F_DOAN = os.path.join(GOC, 'packages', 'engine', 'data', 'tu-vi', 'luan-han-quan-3.json')
F_RA = os.path.join(GOC, 'packages', 'engine', 'data', 'tu-vi', 'luan-han-quan-3-danh-gia.json')
REVID = '2268626'
PAGEID = '342318'
URL = 'https://zh.wikisource.org/wiki/紫微斗數全書/卷三'
RAW_KHOI = 'raw/nguon-dot9/zh.wikisource.org/zi-wei-dou-shu-quan-shu-juan-3.wiki.txt'
TEN_KY = '论大小限星辰过十二宫遇十二支所忌诀'   # dòng 130–142 (9 đoạn)
TEN_CA = '论立命行限宫歌'                       # dòng 143–295 (74 đoạn)


def sha256(duong):
    return hashlib.sha256(open(duong, 'rb').read()).hexdigest()


def nen(s):
    return re.sub(r'\s+', '', s)


CHI = '子丑寅卯辰巳午未申酉戌亥'

# ghiChu cố định cho dòng 行限宫歌 có chữ 生人 trong thân câu — câu nêu điều kiện can/chi năm sinh,
# không phải kết luận áp cho mọi người (module chỉ ghép theo cung hành hạn, điều kiện đọc ở thân câu)
GHI_CHU_SINH_NHAN = 'câu nêu điều kiện can/chi năm sinh (đọc thân câu trước khi kết luận) — không phải kết luận áp cho mọi người'

# ─── 论立命行限宫歌: 32 đoạn nêu tường minh cung hành hạn (id → cungHien, chữ nguyên văn làm bằng chứng) ───
# 24 nhan đề/body mẫu 「到X宫」「在X宫守…」; 010 「在丑守命」; 018 「在寅」; 030 「在辰」; 058 「酉宫守命」.
CUNG_CA = {
    'lh_cung-ca_003': ('子宫', '到子宫入庙化吉'),
    'lh_cung-ca_004': ('子宫', '在子宫守岁限'),
    'lh_cung-ca_005': ('子宫', '到子宫不入庙化凶'),
    'lh_cung-ca_006': ('子宫', '在子宫守命及岁限'),
    'lh_cung-ca_009': ('丑宫', '到丑宫入庙化吉'),
    'lh_cung-ca_010': ('丑宫', '在丑守命'),
    'lh_cung-ca_011': ('丑宫', '到丑宫不入庙化凶'),
    'lh_cung-ca_012': ('丑宫', '在丑宫守命'),
    'lh_cung-ca_015': ('寅宫', '到寅宫入庙化吉'),
    'lh_cung-ca_017': ('寅宫', '到寅宫不入庙化凶'),
    'lh_cung-ca_018': ('寅宫', '破军在寅'),
    'lh_cung-ca_021': ('卯宫', '到卯宫入庙化吉'),
    'lh_cung-ca_023': ('卯宫', '到卯宫不入庙化凶'),
    'lh_cung-ca_027': ('辰宫', '到辰宫入庙化吉'),
    'lh_cung-ca_028': ('辰宫', '在辰宫守命限'),
    'lh_cung-ca_029': ('辰宫', '到辰宫不入庙化凶'),
    'lh_cung-ca_030': ('辰宫', '武曲在辰'),
    'lh_cung-ca_033': ('巳宫', '到巳宫入庙化吉'),
    'lh_cung-ca_035': ('巳宫', '到巳宫不入庙化凶'),
    'lh_cung-ca_039': ('午宫', '到午宫入庙化吉'),
    'lh_cung-ca_041': ('午宫', '到午宫不入庙化凶'),
    'lh_cung-ca_045': ('未宫', '到未宫入庙化吉'),
    'lh_cung-ca_047': ('未宫', '到未宫不入庙化凶'),
    'lh_cung-ca_051': ('申宫', '到申宫入庙化吉'),
    'lh_cung-ca_053': ('申宫', '到申宫不入庙化凶'),
    'lh_cung-ca_057': ('酉宫', '到酉宫入庙化吉'),
    'lh_cung-ca_058': ('酉宫', '酉宫守命'),
    'lh_cung-ca_059': ('酉宫', '到酉宫不入庙化凶'),
    'lh_cung-ca_063': ('戌宫', '到戌宫入庙化吉'),
    'lh_cung-ca_065': ('戌宫', '到戌宫不入庙化凶'),
    'lh_cung-ca_069': ('亥宫', '到亥宫入庙化吉'),
    'lh_cung-ca_071': ('亥宫', '到亥宫不入庙化凶'),
}

# ─── 所忌诀: 4 đoạn ánh xạ được — (cungHien, chiNeu, bằng chứng đề, bằng chứng chiNeu, ghiChu row) ───
# chiNeu = chi KIÊNG duy nhất nêu ở chú; không duy nhất / thơ–chú mâu thuẫn → None + lý do ghiChuBoQuo.
NHI_CUNG_KY = {
    'lh_nhi-cung-ky_001': ('子宫', None, '人生子命', None,
        'vàng thơ kiêng hai chi 寅申 (Dần, Thân) và chú kiêng thêm 子午相冲 — không suy được MỘT chi kiêng duy nhất, không chọn thay bản thảo'),
    'lh_nhi-cung-ky_005': ('申宫', '寅', '申人铃火', '及忌寅年冲',
        'cungHien theo đề câu 「申人铃火灾殃重」 (người sinh năm Thân); chiNeu lấy từ chú 「及忌寅年冲」 — vàng thơ kiêng chính là sao Hỏa-Linh'),
    'lh_nhi-cung-ky_006': ('未宫', None, '未遇猪鸡', None,
        'vàng thơ nêu 猪鸡 (Hợi, Dậu) mà chú nêu 酉戌 (Dậu, Tuất) — thơ và chú mâu thuẫn, không suy được MỘT chi kiêng duy nhất, không chọn thay bản thảo'),
    'lh_nhi-cung-ky_008': ('酉宫', '卯', '酉人陀刃', '忌行卯宫限',
        'cungHien theo đề câu 「酉人陀刃亦非亲」 (người sinh năm Dậu); chiNeu lấy từ chú 「忌行卯宫限，及卯年岁君相冲」 — vàng thơ kiêng chính là sao Đà-La/Kình Dương'),
}

# ─── boQua: 47 đoạn không suy được cung (hoặc 诀 không suy được cặp cung/chi duy nhất) — id → lý do ───
BO_QUA = {
    # 2 đoạn đầu chương 行限宫歌
    'lh_cung-ca_001': 'Thơ 论立命宫歌 luận NGŨ HÀNH Mệnh gặp hướng bát quái (坎/离/艮宫/兑/震巽) — một đoạn gồm nhiều hướng khác nhau và ghi theo QUẾ, không phải đề 「hành hạn đến X cung」 theo chi; ánh xạ theo chi là suy đoán.',
    'lh_cung-ca_002': 'Đề mục chung 「论太岁小限星辰庙陷遇十二宫中吉凶」 — nêu cả MƯỜI HAI cung, không nêu một cung hành hạn riêng.',
    # 12 nhan đề 「X年太岁所值吉凶星」 — chỉ nêu NĂM chi, không ghi cung hành hạn
    'lh_cung-ca_007': 'Đề chỉ nêu NĂM chi (「子年太岁所值吉凶星」 — 太岁 của năm), không ghi cung hành hạn 「到X宫/在X宫」; không suy thêm theo hợp đồng.',
    'lh_cung-ca_013': 'Đề chỉ nêu NĂM chi (「丑年太岁所值吉凶星」 — 太岁 của năm), không ghi cung hành hạn 「到X宫/在X宫」; không suy thêm theo hợp đồng.',
    'lh_cung-ca_019': 'Đề chỉ nêu NĂM chi (「寅年太岁所值吉凶星」 — 太岁 của năm), không ghi cung hành hạn 「到X宫/在X宫」; không suy thêm theo hợp đồng.',
    'lh_cung-ca_025': 'Đề chỉ nêu NĂM chi (「卯年太岁所值吉凶星」 — 太岁 của năm), không ghi cung hành hạn 「到X宫/在X宫」; không suy thêm theo hợp đồng.',
    'lh_cung-ca_031': 'Đề chỉ nêu NĂM chi (「辰年太岁所值吉凶星」 — 太岁 của năm), không ghi cung hành hạn 「到X宫/在X宫」; không suy thêm theo hợp đồng.',
    'lh_cung-ca_037': 'Đề chỉ nêu NĂM chi (「巳年太岁所值吉凶星」 — 太岁 của năm), không ghi cung hành hạn 「到X宫/在X宫」; không suy thêm theo hợp đồng.',
    'lh_cung-ca_043': 'Đề chỉ nêu NĂM chi (「午年太岁所值吉凶星」 — 太岁 của năm), không ghi cung hành hạn 「到X宫/在X宫」; không suy thêm theo hợp đồng.',
    'lh_cung-ca_049': 'Đề chỉ nêu NĂM chi (「未年太岁所值吉凶星」 — 太岁 của năm), không ghi cung hành hạn 「到X宫/在X宫」; không suy thêm theo hợp đồng.',
    'lh_cung-ca_055': 'Đề chỉ nêu NĂM chi (「申年太岁所值吉凶星」 — 太岁 của năm), không ghi cung hành hạn 「到X宫/在X宫」; không suy thêm theo hợp đồng.',
    'lh_cung-ca_061': 'Đề chỉ nêu NĂM chi (「酉年太岁所值吉凶星」 — 太岁 của năm), không ghi cung hành hạn 「到X宫/在X宫」; không suy thêm theo hợp đồng.',
    'lh_cung-ca_067': 'Đề chỉ nêu NĂM chi (「戌年太岁所值吉凶星」 — 太岁 của năm), không ghi cung hành hạn 「到X宫/在X宫」; không suy thêm theo hợp đồng.',
    'lh_cung-ca_073': 'Đề chỉ nêu NĂM chi (「亥年太岁所值吉凶星」 — 太岁 của năm), không ghi cung hành hạn 「到X宫/在X宫」; không suy thêm theo hợp đồng.',
    # 28 đoạn liệt kê sao — chính đoạn không nêu cung chi nào (cung chỉ có ở nhan đề chương liền trước)
    'lh_cung-ca_008': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_007 「子年太岁所值吉凶星」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_014': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_013 「丑年太岁所值吉凶星」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_016': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_015 「寅年太岁并小限到寅宫入庙化吉」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_020': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_019 「寅年太岁所值吉凶星」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_022': 'Đoạn ghi 「紫微天机太阳天相天府天同武曲在命」 — 在命 (tại cung Mệnh) mà KHÔNG ghi chi cung nào; không suy được chi tường minh theo đề câu.',
    'lh_cung-ca_024': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_023 「卯年太岁并小限到卯宫不入庙化凶」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_026': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_025 「卯年太岁所值吉凶星」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_032': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_031 「辰年太岁所值吉凶星」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_034': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_033 「巳年太岁并小限到巳宫入庙化吉」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_036': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_035 「巳年太岁并小限到巳宫不入庙化凶」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_038': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_037 「巳年太岁所值吉凶星」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_040': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_039 「午年太岁并小限到午宫入庙化吉」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_042': 'Đoạn ghi 「贪狼在丙午」 — 丙午 là CAN-CHI (Bính Ngọ), không phải dạng cung tường minh 「到X宫/在X宫/在X守命」 của các câu cùng chương; không đoán.',
    'lh_cung-ca_044': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_043 「午年太岁所值吉凶星」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_046': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_045 「未年太岁并小限到未宫入庙化吉」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_048': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_047 「未年太岁并小限到未宫不入庙化凶」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_050': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_049 「未年太岁所值吉凶星」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_052': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_051 「申年太岁并小限到申宫入庙化吉」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_054': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_053 「申年太岁并小限到申宫不入庙化凶」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_056': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_055 「申年太岁所值吉凶星」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_060': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_059 「酉年太岁并小限到酉宫不入庙化凶」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_062': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_061 「酉年太岁所值吉凶星」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_064': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_063 「戌年太岁并小限到戌宫入庙化吉」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_066': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_065 「戌年太岁并小限到戌宫不入庙化凶」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_068': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_067 「戌年太岁所值吉凶星」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_070': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_069 「亥年太岁并小限到亥宫入庙化吉」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_072': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_071 「亥年太岁并小限到亥宫不入庙化凶」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    'lh_cung-ca_074': 'Đoạn liệt kê sao của năm (nội dung nhan đề lh_cung-ca_073 「亥年太岁所值吉凶星」), trong chính đoạn không nêu cung chi nào — không suy theo hợp đồng.',
    # 5 đoạn 诀 nêu nhiều chi (sinh/kiêng) — không suy được một cặp cung/chi duy nhất
    'lh_nhi-cung-ky_002': 'Vàng thơ nêu HAI chi sinh (「丑午生人」 — Sửu, Ngọ) và chi kiêng cũng là hai chi ấy (丑午) — không suy được MỘT cung và MỘT chi duy nhất để ánh xạ.',
    'lh_nhi-cung-ky_003': 'Vàng thơ nêu HAI chi sinh (「寅卯之人」 — Dần, Mão) kiêng HAI chi (巳亥), chú còn kiêng 卯酉寅申相冲 — không một cặp cung/chi duy nhất.',
    'lh_nhi-cung-ky_004': '「龙蛇」 là HAI chi sinh ghi bằng tên con giáp (Thìn, Tỵ), mỗi chi kiêng chính chi mình, người Thìn chú kiêng thêm 戌 (地网) — không một cặp cung/chi duy nhất.',
    'lh_nhi-cung-ky_007': 'Vàng thơ nêu HAI chi sinh (「戌亥」 — Tuất, Hợi) kiêng chủ yếu sao 羊陀; chú kiêng thêm 戍宫 (地网) và 辰宫 (天罗) cho người sinh Tuất — hai cung kiêng, không một cặp duy nhất.',
    'lh_nhi-cung-ky_009': 'Vàng thơ nêu BA chi sinh (「猪犬」 = Hợi, Tuất bằng tên con giáp, và 「辰戍」), kiêng 蛇 (Tỵ bằng tên con giáp) và 网罗 — chi không tường minh theo chữ Hán và không một cặp cung/chi duy nhất.',
}

# ─── số dòng chương ghi trong hợp đồng — lệch một chữ cũng chặn ───
dong = open(F_RAW, encoding='utf-8').read().split('\n')
assert dong[129] == f'==={TEN_KY}===', dong[129]
assert dong[142] == f'==={TEN_CA}===', dong[142]
assert dong[294] == '===论诸星同垣各司所宜分别富贵贫贱夭寿===', dong[294]

# ─── nạp data đoạn đợt 11 + kiểm chuHan là chuỗi con nối đúng dòng raw ───
du_lieu_doan = json.load(open(F_DOAN, encoding='utf-8'))
doan = du_lieu_doan['doan']
assert len(doan) == 90 and du_lieu_doan['methodFlag'] == 'DICH-THAM-KHAO'
theo_id = {}
for x in doan:
    noi = nen(''.join(dong[k - 1] for k in x['dong']))
    assert noi and nen(x['chuHan']) in noi, (x['id'], 'chuHan lệch dòng raw')
    theo_id[x['id']] = x

id_2_chuong = {x['id'] for x in doan if x['chuong'] in (TEN_KY, TEN_CA)}
assert len(id_2_chuong) == 83

# ─── kiểm bảng ánh xạ: bằng chứng `chung` nằm trong chuHan; chi của cungHien trùng chi trong bằng chứng ───
danh_gia = {}
for ten_bang, chuong, co_chi_neu in ((CUNG_CA, TEN_CA, False), (NHI_CUNG_KY, TEN_KY, True)):
    for id_doan, gia_tri in ten_bang.items():
        cung, chung = (gia_tri[0], gia_tri[1]) if ten_bang is CUNG_CA else (gia_tri[0], gia_tri[2])
        assert id_doan in id_2_chuong and theo_id[id_doan]['chuong'] == chuong, id_doan
        assert re.fullmatch(rf'[{CHI}]宫', cung), (id_doan, cung)
        nc = nen(theo_id[id_doan]['chuHan'])
        assert nen(chung) in nc, (id_doan, chung)
        m = re.search(rf'[{CHI}]', chung)
        assert m and m.group() == cung[0], (id_doan, 'chi trong bằng chứng lệch cungHien')
        hang = {'idDoan': id_doan, 'cungHien': cung, 'vaiTro': 'daiHan', 'chung': chung}
        if co_chi_neu:
            chi_neu, chung_chi, ghi_chu = gia_tri[1], gia_tri[3], gia_tri[4]
            if chi_neu is not None:
                assert re.fullmatch(rf'[{CHI}]', chi_neu) and chi_neu in nc, (id_doan, chi_neu)
                assert chung_chi and nen(chung_chi) in nc, (id_doan, chung_chi)
                hang['chiNeu'] = chi_neu
                assert ghi_chu, id_doan
                hang['ghiChu'] = ghi_chu
            else:
                assert ghi_chu, id_doan  # bỏ chiNeu thì PHẢI có lý do ghiChuBoQuo
        else:
            # 行限宫歌: đoạn có chữ 生人 trong thân câu → ghiChu nhắc điều kiện can/chi năm sinh (không suy gì thêm)
            if '生人' in nc:
                hang['ghiChu'] = GHI_CHU_SINH_NHAN
        danh_gia[id_doan] = hang

# ─── kiểm ghiChu 生人: đúng 8 đoạn 行限宫歌 có 生人, và CHÍNH những đoạn ấy mới có ghiChu ───
co_sinh_nhan = [i for i, x in danh_gia.items() if x['idDoan'].startswith('lh_cung-ca') and '生人' in nen(theo_id[i]['chuHan'])]
assert len(co_sinh_nhan) == 8, co_sinh_nhan
for i, x in danh_gia.items():
    if x['idDoan'].startswith('lh_cung-ca'):
        assert (x.get('ghiChu') == GHI_CHU_SINH_NHAN) is ('生人' in nen(theo_id[i]['chuHan'])), i
    elif x.get('chiNeu') is not None:
        assert x.get('ghiChu'), i          # 诀 có chiNeu → ghiChu nguồn chú
    else:
        assert 'ghiChu' not in x, i        # 诀 bỏ chiNeu → lý do nằm ở ghiChuBoQuo

assert len(danh_gia) == 36 and sum(1 for x in danh_gia.values() if x['idDoan'].startswith('lh_cung-ca')) == 32
assert sum(1 for x in danh_gia.values() if x['idDoan'].startswith('lh_nhi-cung-ky')) == 4

# ─── kiểm PHỦ ĐẦN: mọi đoạn cung-ca KHÔNG ánh xạ không chứa mẫu cung tường minh (chặn gán mù / bỏ sót) ───
for x in doan:
    if x['chuong'] != TEN_CA or x['id'] in danh_gia:
        continue
    nc = nen(x['chuHan'])
    assert not re.search(rf'[到在][{CHI}]宫', nc), (x['id'], 'chứa 到X宫/在X宫 mà không ánh xạ')
    assert not re.search(rf'在[{CHI}]守命', nc), (x['id'], 'chứa 在X守命 mà không ánh xạ')

# ─── kiểm boQua + phủ kín 83 đoạn của 2 chương ───
assert len(BO_QUA) == 47
for id_doan, ly_do in BO_QUA.items():
    assert id_doan in id_2_chuong and id_doan not in danh_gia, id_doan
    assert len(ly_do) >= 30, (id_doan, 'lý do quá cụt')
assert set(danh_gia) | set(BO_QUA) == id_2_chuong and not (set(danh_gia) & set(BO_QUA))

ghi_chu_bo_quo = [
    {'idDoan': id_doan, 'lyDo': BO_QUA_LY_DO_KE}
    for id_doan, BO_QUA_LY_DO_KE in (
        (x['idDoan'], NHI_CUNG_KY[x['idDoan']][4]) for x in danh_gia.values()
        if x['idDoan'].startswith('lh_nhi-cung-ky') and 'chiNeu' not in x
    )
]
assert [x['idDoan'] for x in ghi_chu_bo_quo] == ['lh_nhi-cung-ky_001', 'lh_nhi-cung-ky_006']

# ─── ghi data đúng thứ tự đoạn (đợt 11) ───
data = {
    'ngayLap': '2026-12-29',
    'methodFlag': 'MAP-TU-BAN-THAO',
    'ghiChu': 'Đợt 12 W1 — bảng ánh xạ ĐẠI HẠN cho 2 chương có cấu trúc mỗi câu gắn một cung của '
              'data/tu-vi/luan-han-quan-3.json (论立命行限宫歌 74 đoạn · 论大小限星辰过十二宫遇十二支所忌诀 9 đoạn), '
              'đọc NGUYÊN VĂN dòng 130–295 bản thảo đã lưu đợt 9 (generator scripts/bo-sung-luan-han-danh-gia.py). '
              '36 đoạn ánh xạ (mỗi dòng kèm `chung` — chữ nguyên văn làm bằng chứng) / 47 boQua có lý do; '
              'dùng bởi src/tu-vi/luan-han-quan-3-danh-gia.ts qua luanHanDaiHan(lsv): 行限宫歌 ghép theo cung hành hạn '
              '(8 đoạn có 生人 kèm ghiChu điều kiện can/chi năm sinh), 所忌诀 ghép theo chi NĂM SINH của lá. '
              '7 đoạn của 4 chương văn xuôi '
              'còn lại giữ tham khảo như đợt 11, không thuộc bảng.',
    'quyUoc': [
        'Bảng chỉ máy hóa 2 chương có cấu trúc mỗi câu gắn một cung; 7 đoạn của 4 chương văn xuôi còn lại '
        '(论大限十年祸福何如 / 论二限太岁吉凶 / 论行限分南北斗 / 论流年太岁吉凶星杀) giữ vai trò THAM KHẢO như đợt 11.',
        'cungHien ánh xạ theo ĐỀ CÂU NGUYÊN VĂN (dòng 130–295): 行限宫歌 nói theo CHI cung (đề 「子年太岁并小限到子宫…」 '
        '→ "子宫"), KHÔNG phải tên 12 cung 命宫/兄弟宫 — ánh xạ theo đúng thứ tự đề câu ghi trong bản thảo (子,丑,寅,…,亥).',
        'Chỉ ánh xạ đoạn nêu tường minh cung hành hạn trong CHÍNH ĐOẠN: mẫu 「到X宫」, 「在X宫…守命/守命限/守岁限」, '
        '「在X守命」, 「在X」 (X = chi, sao trực cung) — trường `chung` ghi đúng chữ nguyên văn làm bằng chứng. '
        'KHÔNG suy thêm điều kiện khác, KHÔNG gán mù.',
        'Đoạn không nêu cung tường minh → boQua (id + lý do): 2 đoạn đầu chương 行限宫歌 (thơ ngũ hành–bát quái; đề mục '
        'chung 「遇十二宫」), 12 nhan đề 「X年太岁所值吉凶星」 (chỉ nêu NĂM chi) và 28 đoạn liệt kê sao không nêu cung '
        'trong chính đoạn.',
        'chiNeu (chỉ chương 所忌诀) = chi KIÊNG duy nhất bản thảo nêu tường minh ở chú (vd 「及忌寅年冲」 → "寅"); nêu '
        'nhiều chi (寅申, 酉戌…) hoặc thơ–chú mâu thuẫn (đoạn 006: thơ 猪鸡 vs chú 酉戌) → bỏ chiNeu, ghi lý do trong '
        'ghiChuBoQuo. Chương 行限宫歌 không đặt chiNeu (đề đã nêu chi trùng cungHien).',
        'vaiTro = "daiHan": HAI ngữ nghĩa theo chương — (1) 行限宫歌: cungHien là cung hành hạn, engine ghép khi đại hạn '
        'của lá đi đúng chi ấy (đại hạn ở Dần → các đoạn 「到寅宫」); (2) 所忌诀: cungHien là CHI NĂM SINH nêu ở đề câu '
        '(「人生子命」 = người sinh Tý), engine chỉ ghép cho lá đúng chi năm sinh và cảnh báo khi đại hạn đi vào chiNeu '
        '(chiNeu thiếu → ghép mọi đại hạn). 5 đoạn 诀 nêu nhiều chi sinh/kiêng (丑午, 寅卯, 龙蛇, 戌亥, 猪犬+辰戍) vào boQua '
        'vì không suy được một cặp cung/chi duy nhất.',
        'Mỗi đoạn 行限宫歌 có chữ 生人 trong thân câu (8 đoạn) kèm ghiChu cố định nhắc điều kiện can/chi năm sinh — '
        'engine chỉ ghép theo cung hành hạn, điều kiện can/chi sinh đọc ở thân câu, không trình bày như kết luận '
        'áp cho mọi người.',
    ],
    'source': 'Luận hạn 《紫微斗數全書》卷三 — ánh xạ ĐẠI HẠN: ' + URL + ', revid ' + REVID +
              ' (bản thảo: ' + RAW_KHOI + ' dòng 130–295; đoạn: packages/engine/data/tu-vi/luan-han-quan-3.json; '
              'generator scripts/bo-sung-luan-han-danh-gia.py — đợt 12, 29/12/2026).',
    'nguon': {
        'banThao': {'ten': '《紫微斗數全書》卷三', 'url': URL, 'pageid': PAGEID, 'revid': REVID,
                    'raw': RAW_KHOI, 'sha256': sha256(F_RAW),
                    'dòng': {TEN_KY: [130, 143], TEN_CA: [143, 295]}},
        'doan': {'file': 'packages/engine/data/tu-vi/luan-han-quan-3.json', 'sha256': sha256(F_DOAN)},
    },
    'danhGia': [danh_gia[x['id']] for x in doan if x['id'] in danh_gia],
    'ghiChuBoQuo': ghi_chu_bo_quo,
    'boQua': [{'idDoan': x['id'], 'lyDo': BO_QUA[x['id']]} for x in doan if x['id'] in BO_QUA],
}
assert [x['idDoan'] for x in data['danhGia']] == [x['id'] for x in doan if x['id'] in danh_gia]
assert [x['idDoan'] for x in data['boQua']] == [x['id'] for x in doan if x['id'] in BO_QUA]

json.dump(data, open(F_RA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(F_RA, 'a', encoding='utf-8').write('\n')

theo_cung = {}
for x in data['danhGia']:
    theo_cung[x['cungHien']] = theo_cung.get(x['cungHien'], 0) + 1
print(f"ghi {os.path.relpath(F_RA, GOC)}: 36 dòng ánh xạ ({len(CUNG_CA)} 行限宫歌 + {len(NHI_CUNG_KY)} 所忌诀) "
      f"· {len(BO_QUA)} boQua · phủ kín {len(id_2_chuong)} đoạn của 2 chương")
print(' · '.join(f"{c} {n}" for c, n in theo_cung.items()))

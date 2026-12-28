#!/usr/bin/env python3
"""Đợt 9 — NGŨ HÀNH CỦA TỪNG SAO theo chính sách (cắt máy), dùng cho các câu cần "đất (Trường Sinh / Bại / Mộ / Tuyệt) của ngũ hành sao"
và "sao hành X sinh hành nạp âm" (杀临绝地会羊陀 · 生逢败地 · 绝处逢生 — 《紫微斗數全書》 卷三; chú 《紫微斗数捷览》).

Nguồn (bản thảo đã lưu trong docs/tham-khao/raw/):
  · 《紫微斗数捷览》 (shixingji.club, bản điểm hiệu 心一堂 của 明刊本 — raw/nguon-dot9/shixingji.club/ziweidoushujielan.txt) bài "诸星属五行"
    dòng 839–965 (mỗi sao một câu, cách 6 dòng): 14 chính tinh + 左右 + 文曲 + 文昌 + 禄存 + 羊刃 + 陀罗 + 火铃 + 劫空.
  · 《紫微斗數全書》 卷一 (zh.wikisource) mục 問…所主若何 (答曰：X屬Y) + 歌曰 (X原屬Y); 卷二 mục 论诸星分属南北斗化吉凶并分属五行 — bài thơ 正曜 đầu quyển (X属Y).
Cắt MÁY từ bản thảo (mỗi dòng đọc đúng số dòng, kèm assert) → in data/tu-vi/ngu-hanh-sao.json. KHÔNG bao giờ sửa tay file data.
Khi các nguồn khác nhau (巨门 / 天相 / 天同 / 贪狼 / 七杀) thì ghi đủ mọi hành vào `cacHanh` và liệt kê ở `bienThe` — engine dùng `cacHanh`
(đọc rộng: hành nào sách nào chép cũng tính) và in rõ hành khớp trong dòng đánh giá.

Chạy:  python3 -I packages/engine/scripts/tu-vi-ngu-hanh-sao.py
"""
import hashlib
import json
import os
import re

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
RAW = os.path.join(GOC, 'docs', 'tham-khao', 'raw')
F_JL = os.path.join(RAW, 'nguon-dot9', 'shixingji.club', 'ziweidoushujielan.txt')
F_QS1 = os.path.join(RAW, 'tu-vi-co-thu', 'zi-wei-dou-shu-quan-shu-juan-1.wiki.txt')
F_QS2 = os.path.join(RAW, 'tu-vi-co-thu', 'zi-wei-dou-shu-quan-shu-juan-2.wiki.txt')
F_RA = os.path.join(GOC, 'packages', 'engine', 'data', 'tu-vi', 'ngu-hanh-sao.json')

HANH_VIET = {'木': 'Mộc', '火': 'Hỏa', '土': 'Thổ', '水': 'Thủy', '金': 'Kim'}
CHU_HANH = '[' + ''.join(HANH_VIET) + ']'
# khoá Hán của sách → khoá anhXaSao của engine (data đợt 6); sách viết 右 (không ghi 辅/弼), 廉真 = 廉贞, 火铃 / 劫空 gộp hai sao
ANH_XA = {'右': '右弼', '廉真': '廉贞', '火铃': ['火星', '铃星'], '劫空': ['地劫', '天空']}
CAC_KHOA = ['紫微', '天机', '太阳', '武曲', '天同', '廉贞', '天府', '太阴', '贪狼', '巨门', '天相', '天梁', '七杀', '破军', '左辅', '右弼', '文曲', '文昌',
            '禄存', '擎羊', '陀罗', '火星', '铃星', '地劫', '天空']


def sha256(duong):
    return hashlib.sha256(open(duong, 'rb').read()).hexdigest()


def dong(duong, so):
    """Dòng 1-based của bản thảo (bỏ ký tự khoảng trắng toàn chiều ở hai đầu)."""
    return open(duong, encoding='utf-8').read().split('\n')[so - 1].strip().lstrip('\u3000').strip()


ANH_XA_SAO = json.load(open(os.path.join(GOC, 'packages', 'engine', 'data', 'tu-vi', 'luan-giai.json'), encoding='utf-8'))['anhXaSao']   # khoá Hán → [tên engine] của data đợt 6


def ten_cua(khoa):
    """Tên engine của khoá Hán trong câu sách (một khoá gộp → nhiều sao)."""
    ds = ANH_XA.get(khoa, [khoa])
    return [ANH_XA_SAO[k][0] for k in (ds if isinstance(ds, list) else [ds])]


def hanh_sau(chuoi, khoa):
    """Hành viết ngay sau `<khoa>[星|原]属` trong chuỗi đã assert (水、金 / 水金 → hai hành)."""
    m = re.search(re.escape(khoa) + r'(?:星|原)?[属屬]((?:' + CHU_HANH + r'|、)+)', chuoi)
    assert m, (khoa, chuoi)
    return [HANH_VIET[c] for c in m.group(1) if c in HANH_VIET]


ngu_hanh = {}            # tên engine → {hành: [nguồn]} (thứ tự chèn giữ nguyên)
nguyen_van = []


def ghi(khoa, hanh, nguon):
    for ten in ten_cua(khoa):
        for h in hanh:
            ngu_hanh.setdefault(ten, {}).setdefault(h, []).append(nguon)


# ─── 《紫微斗数捷览》 bài 诸星属五行 (dòng 839–965) ───
JL = ['紫微', '天机', '太阳', '武曲', '天同', '廉贞', '天府', '太阴', '贪狼', '巨门', '天相', '天梁', '七杀', '破军', None, '文曲', '文昌', '禄存',
      '羊刃', '陀罗', '火铃', '劫空']          # None = câu "左属土星右水星"; 羊刃 = 擎羊 (khóa anhXaSao)
nguyen_van.append('《紫微斗数捷览》 诸星属五行 (dòng 839–965)')
for lech, khoa in enumerate(JL):
    so = 839 + 6 * lech
    d = dong(F_JL, so)
    if khoa is None:                                # 左属土星右水星: chữ 属 chỉ viết một lần
        assert d.startswith('左属土星右水星，'), d
        ghi('左辅', hanh_sau(d, '左'), f'捷览 {so}')
        ghi('右弼', ['Thủy'], f'捷览 {so}')
    else:
        assert re.match(re.escape(khoa) + r'属' + CHU_HANH, d), d          # sao 属 hành (化X星 / X贵星 / 耗败星 — chữ theo sau tuỳ câu)
        ghi('擎羊' if khoa == '羊刃' else khoa, hanh_sau(d, khoa), f'捷览 {so}')
    nguyen_van.append(f'{so}: ' + d.split('，')[0])
assert 839 + 6 * (len(JL) - 1) == 965

# ─── 《紫微斗数捷览》 các chỗ khác nói lại ngũ hành (đối chiếu thêm; 天相 dòng 3603 chép khác dòng 899) ───
JL_KHAC = [(2121, '廉贞属火，七杀属金，', ['廉贞', '七杀']), (3603, '天相原属木，', ['天相']), (3813, '左辅原属土，右弼水为根。', ['左辅'])]
for so, dau, cac_khoa in JL_KHAC:
    assert dong(F_JL, so).startswith(dau), so
    for khoa in cac_khoa:
        ghi(khoa, hanh_sau(dau, khoa), f'捷览 {so}')
    if so == 3813:                                   # 右弼水为根: chữ 属 chỉ viết một lần
        assert '右弼水为根' in dau
        ghi('右弼', ['Thủy'], f'捷览 {so}')
    nguyen_van.append(f'{so}: ' + dau.rstrip('，。'))

# ─── 《紫微斗數全書》 卷一: 問…所主若何 (答曰) + 歌曰 — (dòng, đầu câu nguyên văn, khoá engine, tên sao viết trong câu) ───
QS1 = [(217, '答曰：紫微屬土，', '紫微', '紫微'), (239, '紫微原屬土，', '紫微', '紫微'), (251, '答曰：天機屬木，', '天机', '天機'), (266, '答曰：太陽星屬火，', '太阳', '太陽星'),
       (271, '太陽原屬火，', '太阳', '太陽'), (281, '希夷先生曰：武曲屬金，', '武曲', '武曲'), (285, '答曰：天同星屬水，', '天同', '天同星'), (290, '答曰：廉貞屬火，', '廉贞', '廉貞'),
       (297, '答曰：天府屬土，', '天府', '天府'), (316, '答曰：巨門屬水、金。', '巨门', '巨門'), (321, '答曰：天相屬水，', '天相', '天相'), (326, '天相原屬水，', '天相', '天相'),
       (331, '答曰：天梁屬土，', '天梁', '天梁'), (336, '天梁原屬土，', '天梁', '天梁'), (352, '答曰：破軍屬水，', '破军', '破軍')]
nguyen_van.append('《紫微斗數全書》 卷一 問…所主若何 / 歌曰')
for so, dau, khoa, khoa_cau in QS1:
    assert dong(F_QS1, so).startswith(dau), (so, khoa)
    ghi(khoa, hanh_sau(dau, khoa_cau), f'全書卷一 {so}')
    nguyen_van.append(f'{so}: ' + dau.rstrip('，。'))

# ─── 《紫微斗數全書》 卷二: bài thơ 正曜 论诸星分属南北斗化吉凶并分属五行 (dòng 228–249) ───
QS2 = ['紫微', '天机', '禄存', '太阳', '天同', '廉真', '武曲', '天府', '太阴', '贪狼', '巨门', '天相', '天梁', '七杀', '破军', '文昌', '文曲']
nguyen_van.append('《紫微斗數全書》 卷二 论诸星分属南北斗化吉凶并分属五行 (dòng 228–249)')
for lech, khoa in enumerate(QS2):
    so = 230 + lech
    d = dong(F_QS2, so)
    assert re.match(re.escape(khoa) + r'属' + CHU_HANH + r'+[南北中]', d), (so, d)
    ghi(khoa, hanh_sau(d, khoa), f'全書卷二 {so}')
    nguyen_van.append(f'{so}: ' + d[:re.search(r'属' + CHU_HANH + r'+', d).end()])
assert dong(F_QS2, 228) == '论诸星分属南北斗化吉凶并分属五行' and dong(F_QS2, 229) == '<poem>', 'tiêu đề mục 五行 của 卷二'
assert dong(F_QS2, 247).startswith('辅弼二星') and dong(F_QS2, 248) == '</poem>' and dong(F_QS2, 249).startswith('以上自紫微至辅弼'), 'bài thơ phải đủ 18 sao'
nguyen_van.append('247: ' + dong(F_QS2, 247) + '\n249: ' + dong(F_QS2, 249))

ten_engine = {ANH_XA_SAO[k][0] for k in CAC_KHOA}
assert set(ngu_hanh) == ten_engine, sorted(set(ngu_hanh) ^ ten_engine)
for ten, theo_hanh in ngu_hanh.items():
    assert theo_hanh and all(ns for ns in theo_hanh.values()), ten

# sao mà các nguồn chép KHÁC nhau → ghi biến thể (engine vẫn dùng đủ mọi hành; dòng đánh giá in rõ hành khớp)
bien_the = [f"{ten}: " + '；'.join(f"({h}) {', '.join(ns)}" for h, ns in theo_hanh.items())
            + ' — engine tính cả mọi hành, dòng đánh giá in hành khớp.' for ten, theo_hanh in ngu_hanh.items() if len(theo_hanh) > 1]
assert len(bien_the) == 5, bien_the            # 巨门 · 天相 · 天同 · 贪狼 · 七杀

data = {
    'source': 'Ngũ hành của từng sao — 《紫微斗数捷览》 bài 诸星属五行 (https://shixingji.club/public/ziweidoushujielan, bản điểm hiệu 心一堂 của 明刊本; bản lưu raw/nguon-dot9/shixingji.club/ziweidoushujielan.txt, dòng 839–965; '
              'đối chiếu thêm dòng 2121, 3603, 3813) + 《紫微斗數全書》 卷一 (https://zh.wikisource.org/wiki/紫微斗數全書/卷一 revid 13706661; raw/tu-vi-co-thu/zi-wei-dou-shu-quan-shu-juan-1.wiki.txt) '
              'mục 問…所主若何 / 歌曰 và 卷二 (https://zh.wikisource.org/wiki/紫微斗數全書/卷二 revid 1963110; raw/tu-vi-co-thu/zi-wei-dou-shu-quan-shu-juan-2.wiki.txt) mục 论诸星分属南北斗化吉凶并分属五行 (dòng 228–249). Đợt 9, 28/12/2026.',
    'methodFlag': 'CUT-MAY-FROM-RAW',
    'khoQuyet': 'Mỗi câu của bài thơ / mỗi câu 答曰 ghi "sao 属 hành": cắt đúng các ký tự đứng sau 属 (金木水火土) làm ngũ hành của sao. 左属土星右水星 → 左辅 Thổ, 右弼 Thủy; '
                '火铃 = 火星 + 铃星; 劫空 = 地劫 + 天空 (Địa Không). Khi sách chép hai hành (水金 · 水木 · 火金 · 水、金) hoặc sách khác chép khác thì GHI ĐỦ vào cacHanh.',
    'nguon': {
        'jielan': {'ten': '《紫微斗数捷览》 诸星属五行', 'raw': 'raw/nguon-dot9/shixingji.club/ziweidoushujielan.txt', 'url': 'https://shixingji.club/public/ziweidoushujielan',
                   'dòng': [839 + 6 * i for i in range(len(JL))] + [x[0] for x in JL_KHAC], 'sha256': sha256(F_JL)},
        'quanShu1': {'ten': '《紫微斗數全書》 卷一 問…所主若何 / 歌曰', 'raw': 'raw/tu-vi-co-thu/zi-wei-dou-shu-quan-shu-juan-1.wiki.txt', 'url': 'https://zh.wikisource.org/wiki/紫微斗數全書/卷一',
                     'revid': '13706661', 'dòng': [x[0] for x in QS1], 'sha256': sha256(F_QS1)},
        'quanShu2': {'ten': '《紫微斗數全書》 卷二 论诸星分属南北斗化吉凶并分属五行', 'raw': 'raw/tu-vi-co-thu/zi-wei-dou-shu-quan-shu-juan-2.wiki.txt', 'url': 'https://zh.wikisource.org/wiki/紫微斗數全書/卷二',
                     'revid': '1963110', 'dòng': [228, 229, *range(230, 250)], 'sha256': sha256(F_QS2)},
    },
    'theoSao': {ten: {'cacHanh': list(theo_hanh), 'nguon': theo_hanh} for ten, theo_hanh in ngu_hanh.items()},
    'bangNguyenVan': '\n'.join(nguyen_van),
    'bienThe': bien_the,
}
json.dump(data, open(F_RA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(F_RA, 'a', encoding='utf-8').write('\n')
print(f"ghi {os.path.relpath(F_RA, GOC)}: {len(ngu_hanh)} sao · {sum(len(v['cacHanh']) for v in data['theoSao'].values())} dòng ngũ hành · {len(bien_the)} sao có biến thể")
for x in bien_the:
    print('  biến thể:', x.split(' — ')[0])

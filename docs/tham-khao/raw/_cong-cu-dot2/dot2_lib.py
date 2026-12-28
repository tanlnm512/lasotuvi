#!/usr/bin/env python3
# Thư viện dùng chung cho build_dot2.py: hằng số tên, chuẩn hóa chính tả, đọc raw, cắt trích dẫn, parse bảng.
import re, json, os

ROOT = '/Users/tanle/Projects/tu-binh/docs/tham-khao/'
RAW = ROOT + 'raw/'
GT = RAW + 'tu-vi-giao-trinh/'
CT = RAW + 'raw-tu-vi-co-thu'.replace('raw-', '')  # = raw/tu-vi-co-thu/
NGAY = '2026-12-27'

BR = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi']
ST = ['Giáp', 'Ất', 'Bính', 'Đinh', 'Mậu', 'Kỷ', 'Canh', 'Tân', 'Nhâm', 'Quý']
BR_HAN = dict(zip('子丑寅卯辰巳午未申酉戌亥', BR)); BR_HAN['戍'] = 'Tuất'; BR_HAN['醜'] = 'Sửu'
ST_HAN = dict(zip('甲乙丙丁戊己庚辛壬癸', ST))
ANIMAL_HAN = {'犬': 'Tuất', '狗': 'Tuất', '蛇': 'Tỵ', '龍': 'Thìn', '龙': 'Thìn', '虎': 'Dần', '羊': 'Mùi', '兔': 'Mão', '豬': 'Hợi', '猪': 'Hợi', '馬': 'Ngọ', '马': 'Ngọ', '牛': 'Sửu', '猴': 'Thân', '雞': 'Dậu', '鸡': 'Dậu', '鼠': 'Tý'}
ANIMAL_SV = {'khuyển': 'Tuất', 'xà': 'Tỵ', 'long': 'Thìn', 'hổ': 'Dần', 'dương': 'Mùi', 'thố': 'Mão', 'trư': 'Hợi', 'mã': 'Ngọ', 'kê': 'Dậu', 'hầu': 'Thân', 'thử': 'Tý', 'ngưu': 'Sửu'}
NUM_HAN = {'十一': 11, '十二': 12, '正': 1, '一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9, '十': 10, '冬': 11, '臘': 12, '腊': 12}
NUM_SV = {'nhất': 1, 'nhị': 2, 'tam': 3, 'tứ': 4, 'ngũ': 5, 'lục': 6, 'thất': 7, 'bát': 8, 'cửu': 9, 'thập': 10, 'đông': 11, 'lạp': 12}
STAR_HAN = {'貪狼': 'Tham Lang', '贪狼': 'Tham Lang', '巨門': 'Cự Môn', '巨门': 'Cự Môn', '祿存': 'Lộc Tồn', '禄存': 'Lộc Tồn', '存祿': 'Lộc Tồn', '存禄': 'Lộc Tồn', '文曲': 'Văn Khúc',
            '廉貞': 'Liêm Trinh', '廉贞': 'Liêm Trinh', '廉真': 'Liêm Trinh', '武曲': 'Vũ Khúc', '破軍': 'Phá Quân', '破军': 'Phá Quân', '火星': 'Hỏa Tinh', '鈴星': 'Linh Tinh', '铃星': 'Linh Tinh',
            '鈴火': 'Linh Hỏa', '玲火': 'Hỏa Linh', '火玲': 'Hỏa Linh', '天相': 'Thiên Tướng', '天梁': 'Thiên Lương', '天同': 'Thiên Đồng', '文昌': 'Văn Xương', '天機': 'Thiên Cơ', '天机': 'Thiên Cơ',
            '將星': 'Tướng Tinh', '将星': 'Tướng Tinh', '攀鞍': 'Bàn An', '歲驛': 'Tuế Dịch', '岁驿': 'Tuế Dịch', '息神': 'Tức Thần', '華蓋': 'Hoa Cái (vòng Tướng Tinh)', '华盖': 'Hoa Cái (vòng Tướng Tinh)',
            '劫煞': 'Kiếp Sát (vòng Tướng Tinh)', '劫殺': 'Kiếp Sát (vòng Tướng Tinh)', '劫杀': 'Kiếp Sát (vòng Tướng Tinh)', '災煞': 'Tai Sát', '灾煞': 'Tai Sát', '天煞': 'Thiên Sát', '指背': 'Chỉ Bối',
            '咸池': 'Hàm Trì (vòng Tướng Tinh)', '月煞': 'Nguyệt Sát', '亡神': 'Vong Thần', '天巫': 'Thiên Vu', '天月': 'Thiên Nguyệt', '陰煞': 'Âm Sát', '阴煞': 'Âm Sát', '蜚廉': 'Phi Liêm', '飛廉': 'Phi Liêm',
            '飞廉': 'Phi Liêm', '天德': 'Thiên Đức', '月德': 'Nguyệt Đức', '解神': 'Niên Giải', '年解': 'Niên Giải'}
# chính tả tiếng Việt gặp trong các trang -> chuẩn engine
VI_FIX = {'Tí': 'Tý', 'Tị': 'Tỵ', 'Mẹo': 'Mão', 'Tuât': 'Tuất', 'tuất': 'Tuất', 'Dàn': 'Dần', 'Dân': 'Dần', 'sửu': 'Sửu', 'TỊ': 'Tỵ', 'TÝ': 'Tý', 'Hỉ': 'Hỷ', 'HỈ': 'Hỷ', 'Kỉ': 'Kỷ', 'Kỉ': 'Kỷ', 'Dồng': 'Đồng', 'Dẫn': 'Dần'}
SV_MONTH = {'giêng': 1, 'một': 1, 'hai': 2, 'ba': 3, 'bốn': 4, 'năm': 5, 'sáu': 6, 'bảy': 7, 'tám': 8, 'chín': 9, 'mười': 10, 'mười một': 11, 'mười hai': 12, 'chạp': 12, 'mười một': 11}


CANON_NAMES = BR + ST + ['Tham Lang', 'Cự Môn', 'Lộc Tồn', 'Văn Khúc', 'Liêm Trinh', 'Vũ Khúc', 'Phá Quân', 'Hỏa Tinh', 'Linh Tinh', 'Thiên Tướng', 'Thiên Lương', 'Thiên Đồng', 'Văn Xương', 'Thiên Cơ',
                   'Hỏa Linh', 'Linh Hỏa', 'Hồng Loan', 'Thiên Hỷ', 'Niên Giải', 'Giải Thần', 'Thiên Đức', 'Nguyệt Đức', 'Phi Liêm', 'Thiên Vu', 'Thiên Nguyệt', 'Âm Sát', 'Tướng Tinh', 'Bàn An', 'Phan An',
                   'Tuế Dịch', 'Tức Thần', 'Hoa Cái', 'Kiếp Sát', 'Tai Sát', 'Thiên Sát', 'Địa Sát', 'Chỉ Bối', 'Hàm Trì', 'Nguyệt Sát', 'Vong Thần', 'Đại Sát']
_ALIAS = {}
for n in CANON_NAMES: _ALIAS[n.lower()] = n
for k, v in VI_FIX.items(): _ALIAS[k.lower()] = v
_ALIAS.update({'tý': 'Tý', 'tị': 'Tỵ', 'mẹo': 'Mão', 'tuât': 'Tuất', 'dàn': 'Dần', 'dân': 'Dần', 'sửu': 'Sửu', 'hỉ': 'Thiên Hỷ', 'thiên hỉ': 'Thiên Hỷ'})
_ALIAS['tử vi'] = 'Tử Vi'; _ALIAS['thái dương'] = 'Thái Dương'; _ALIAS['thái âm'] = 'Thái Âm'; _ALIAS['thiên phủ'] = 'Thiên Phủ'; _ALIAS['thất sát'] = 'Thất Sát'


def vi(s):
    """Chuẩn hóa một token tiếng Việt (chi/can/sao) về chính tả engine, không phân biệt hoa/thường."""
    s = s.strip().strip('*').strip(' .,;、，。:').strip()
    return _ALIAS.get(s.lower(), s)


def norm_vi_text(s):
    out = s
    for k, v in sorted(VI_FIX.items(), key=lambda kv: -len(kv[0])):
        out = re.sub(r'(?<![A-Za-zÀ-ỹ])' + re.escape(k) + r'(?![A-Za-zÀ-ỹ])', v, out)
    return out


def read(p):
    path = p if p.startswith('/') else (ROOT + p if p.startswith('raw/') else RAW + p)
    return open(path, encoding='utf-8').read()


def cut(text, a, b, include_b=True):
    """Trích đoạn nguyên văn từ file raw: bắt đầu tại chuỗi a, kết thúc tại chuỗi b (tìm sau a). Trả về chuỗi con NGUYÊN VĂN."""
    ia = text.find(a)
    assert ia >= 0, f'không thấy anchor đầu: {a[:60]!r}'
    ib = text.find(b, ia + len(a))
    assert ib >= 0, f'không thấy anchor cuối: {b[:60]!r}'
    s = text[ia: ib + len(b)] if include_b else text[ia:ib]
    assert s in text
    return s


def line_of(text, pattern, nth=0):
    """Dòng đầu tiên khớp regex (nguyên văn)."""
    ms = [m for m in re.finditer(pattern, text, re.M)]
    assert len(ms) > nth, f'không thấy dòng: {pattern!r}'
    return ms[nth].group(0)


def table_after(text, anchor, nth_table=0):
    """Trả về (trich_nguyên_văn, rows) của bảng [TABLE]...[/TABLE] thứ nth_table tính từ vị trí anchor."""
    i = text.find(anchor); assert i >= 0, anchor
    ms = [m for m in re.finditer(r'\[TABLE\]\n(.*?)\n\[/TABLE\]', text[i:], re.S)]
    m = ms[nth_table]
    block = m.group(0)
    rows = []
    for ln in m.group(1).split('\n'):
        ln = ln.strip()
        if not ln.startswith('|'): continue
        cells = [re.sub(r'\s*⏎\s*', ' ', c).strip() for c in ln.strip('|').split('|')]
        rows.append(cells)
    return block, rows


def so_sanh(a, b):
    """So từng ô của 2 dict {khóa: giá trị}; trả về (khớp, tổng, lệch[list])."""
    k = sum(1 for key in a if b.get(key) == a[key]); n = len(a)
    lech = [{'khoa': key, 'nguon': a[key], 'iztro': b.get(key)} for key in a if b.get(key) != a[key]]
    return k, n, lech


def fmt(k, n):
    return f'{k}/{n} ô khớp'


def by_group(seq4):
    """Năm Tý, Sửu, Dần, Mão → seq4[0..3]; lặp theo nhóm tam hợp (năm thứ j → seq4[j % 4]) — dùng cho câu "lần lượt từng năm từ Tý đến Hợi sẽ nhảy qua các vị trí W X Y Z"."""
    return {BR[j]: seq4[j % 4] for j in range(12)}


def by_step(start, direction, check=None):
    """Năm Tý tại `start`, mỗi năm đi một cung theo chiều thuận/nghịch (năm thứ j → start ± j). check = {chi: cung} để kiểm tra điểm cuối."""
    d = 1 if direction == 'thuận' else -1
    out = {BR[j]: BR[(BR.index(start) + d * j) % 12] for j in range(12)}
    if check:
        for c, p in check.items(): assert out[c] == p, (c, out[c], p)
    return out


SEP = '\u2063\u2063\u2063'   # dấu nối các đoạn trích (để tách thành nhiều mục nguon, mỗi mục MỘT chuỗi con liên tục của file raw)


def nguon(loai, url, ten, raw, trich, ghiChu=''):
    """Tạo 1 hoặc NHIỀU mục nguồn. Nếu trich gồm nhiều đoạn nối bằng SEP, mỗi đoạn thành một mục riêng (ten + " (đoạn i/n)") để mỗi `trich` là MỘT chuỗi con liên tục của file raw."""
    segs = trich.split(SEP) if isinstance(trich, str) else list(trich)
    segs = [x for x in segs if x]
    n = len(segs)
    out = []
    for i, sg in enumerate(segs):
        d = {'loai': loai, 'url': url, 'ten': ten + (f' (đoạn {i + 1}/{n})' if n > 1 else ''), 'truyCap': NGAY, 'raw': raw, 'trich': sg}
        if ghiChu: d['ghiChu'] = ghiChu
        out.append(d)
    return out if n > 1 else out[0]


def flat_nguon(lst):
    out = []
    for x in lst:
        if isinstance(x, list): out.extend(x)
        else: out.append(x)
    return out

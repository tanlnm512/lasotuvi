#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# CÔNG CỤ PHÂN TÍCH ĐỢT 4 — dựng docs/tham-khao/tu-binh-tu-vi-nguon-dot4.json (27/12/2026)
# Python 3 chuẩn, không thư viện ngoài. CHỈ ĐỌC file raw đã tải (raw/ và raw/nguon-dot4/), không ghi vào raw.
# MỌI `trich` được cắt bằng CHƯƠNG TRÌNH (hàm cut/ln/between) từ file raw và được assert là chuỗi con NGUYÊN VĂN trước khi ghi.
# MỌI bảng được GIẢI MÃ bằng regex + bảng ánh xạ chữ Hán→tên engine từ chính chuỗi trích (không gõ tay từng ô).
# ẢNH/PDF: trich = null, nội dung mô tả ở `moTa`, đánh dấu nguonTrich "ảnh — đọc bằng mắt, có thể sai".
# Chạy: python3 -I -B build_dot4.py  → ghi <tempdir>/tu-binh-dot4/tu-binh-tu-vi-nguon-dot4.json rồi in đường dẫn
#        (dùng cmp với file đã ghi trong docs/tham-khao/ trước khi chép đè — xem _README.txt).
import sys, os, re, json, hashlib, unicodedata, importlib.util, tempfile, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.normpath(os.path.join(HERE, '..'))      # docs/tham-khao/raw
REL = 'raw/'
D4 = 'nguon-dot4/'

# ----------------------------------------------------------------- tiện ích chung (đọc raw, cắt trích)
_cache = {}
def T(rel):
    if rel not in _cache:
        _cache[rel] = open(os.path.join(RAW, rel), encoding='utf-8').read()
    return _cache[rel]
def SHA(rel):
    return hashlib.sha256(open(os.path.join(RAW, rel), 'rb').read()).hexdigest()
def line1(t, idx):
    return t.count('\n', 0, idx) + 1
def L(t, n):
    return t.split('\n')[n - 1]
def _dl(t, s):
    ia = t.index(s); return str(line1(t, ia)) if '\n' not in s else f'{line1(t, ia)}–{line1(t, ia + len(s) - 1)}'
def cut(t, a, b):
    """chuỗi con NGUYÊN VĂN từ đầu a đến hết b (a xuất hiện đúng 1 lần; b là lần đầu sau a)"""
    assert t.count(a) == 1, f'mốc đầu {a[:40]!r}: {t.count(a)} lần'
    ia = t.index(a); ib = t.find(b, ia); assert ib >= 0, f'mốc cuối {b[:40]!r} không thấy sau mốc đầu'
    s = t[ia:ib + len(b)]; return s, _dl(t, s)
def between(t, a, b):
    ia = t.index(a); ib = t.find(b, ia); assert ib >= 0, b[:40]
    s = t[ia:ib + len(b)]; return s, _dl(t, s)
def ln(t, n):
    s = L(t, n); assert s; return s, str(n)
def one(t, s):
    assert t.count(s) == 1, f'{s[:60]!r}: {t.count(s)} lần'; return s, _dl(t, s)
def N(rel, trich, dong, loai, ten, url, ngayTai, revid=None, **kw):
    t = T(rel); assert trich and trich in t, f'trich KHÔNG là chuỗi con của {rel}: {trich[:60]!r}'
    d = {'loai': loai, 'ten': ten, 'url': url, 'raw': REL + rel, 'sha256': SHA(rel), 'dong': dong, 'ngayTai': ngayTai, 'revid': revid, 'trich': trich}
    d.update(kw); return d
def IMG(rel, ten, url, ngayTai, **kw):
    d = {'loai': 'ảnh', 'ten': ten, 'url': url, 'raw': REL + rel, 'sha256': SHA(rel), 'dong': None, 'ngayTai': ngayTai, 'revid': None, 'trich': None,
         'nguonTrich': 'ảnh — đọc bằng mắt, có thể sai'}
    d.update(kw); return d
def RAWENTRY(rel, loai, ten, url, ngayTai, **kw):
    """mục nguồn KHÔNG có trich là chuỗi con nguyên văn (bảng HTML đã bỏ thẻ/khoảng trắng) — verify_dot4.py kiểm riêng theo nguonTrich"""
    d = {'loai': loai, 'ten': ten, 'url': url, 'raw': REL + rel, 'sha256': SHA(rel), 'dong': None, 'ngayTai': ngayTai, 'revid': None, 'trich': None}
    d.update(kw); return d
VN_ANIMAL = {'Dê': 'Mùi', 'Rồng': 'Thìn', 'Rắn': 'Tỵ', 'Hổ': 'Dần', 'Thỏ': 'Mão', 'Gà': 'Dậu', 'Lợn': 'Hợi', 'Chó': 'Tuất', 'Ngựa': 'Ngọ'}

# ----------------------------------------------------------------- bảng ánh xạ chữ Hán → tên engine
CAN_HAN = {'甲': 'Giáp', '乙': 'Ất', '丙': 'Bính', '丁': 'Đinh', '戊': 'Mậu', '己': 'Kỷ', '庚': 'Canh', '辛': 'Tân', '壬': 'Nhâm', '癸': 'Quý'}
CHI_HAN = {'子': 'Tý', '丑': 'Sửu', '寅': 'Dần', '卯': 'Mão', '夘': 'Mão', '辰': 'Thìn', '巳': 'Tỵ', '午': 'Ngọ', '未': 'Mùi', '申': 'Thân',
           '酉': 'Dậu', '戌': 'Tuất', '戍': 'Tuất', '亥': 'Hợi', '醜': 'Sửu'}
ANIMAL = {'羊': 'Mùi', '雞': 'Dậu', '鷄': 'Dậu', '鸡': 'Dậu', '猴': 'Thân', '蛇': 'Tỵ', '鼠': 'Tý', '䑕': 'Tý', '豬': 'Hợi', '猪': 'Hợi',
          '兔': 'Mão', '馬': 'Ngọ', '马': 'Ngọ', '犬': 'Tuất', '虎': 'Dần', '龍': 'Thìn', '龙': 'Thìn', '牛': 'Sửu'}
CANS = list(CAN_HAN.values())
CHIS = [CHI_HAN[k] for k in ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥']]
CHI_IDX = {c: i for i, c in enumerate(CHIS)}
CAN_RE = r'[甲乙丙丁戊己庚辛壬癸]'; CHI_RE = r'[子丑寅卯辰巳午未申酉戌亥]'
def hv(s):
    return CAN_HAN.get(s) or CHI_HAN.get(s) or ANIMAL.get(s)
def decode_pairs(t, pat):
    out = {}
    for m in re.finditer(pat, t):
        k, v = hv(m.group(1)), hv(m.group(2)); assert k and v, m.group(0)
        out[k] = v
    return out
def decode_stem_animals(verse, aliases=None):
    """'甲喜羊雞乙龍猴…' → {can: [con vật theo thứ tự]}. Con vật đứng sau nhiều can (庚壬馬) được gán cho cả các can đó.
    Ký tự chi chỉ được tính là con vật khi ĐÙNG LIỀN sau một can/con vật (寅頭 → Dần); chữ chi đứng một mình (官未休) bỏ qua.
    aliases: thay chữ trước khi đọc (dị bản 巳↔己). Dấu câu/ngữ khác bị bỏ qua."""
    if aliases: verse = ''.join(aliases.get(c, c) for c in verse)
    TOK = re.compile(CAN_RE + '|[羊雞鷄鸡猴蛇鼠䑕豬猪兔馬马犬虎龍龙牛' + CHI_RE[1:])
    out, stems, animals, prev_end = {}, [], [], -2
    def flush():
        for s in stems: out.setdefault(s, []).extend(animals)
    for m in TOK.finditer(verse):
        tk = m.group(0); adjacent = (m.start() == prev_end)
        if tk in CAN_HAN:
            if animals: flush(); stems, animals = [], []
            stems.append(tk)
        elif tk in CHI_HAN and not adjacent:
            prev_end = m.end(); continue
        else:
            assert stems, verse
            v = ANIMAL.get(tk) or CHI_HAN.get(tk)
            if v not in animals: animals.append(v)
        prev_end = m.end()
    if stems: flush()
    return {CAN_HAN[k]: v for k, v in out.items()}
def cmp(expected, actual):
    keys = [k for k in expected if k in actual]
    lech = {k: {'nguonDau': expected[k], 'nguonThuHai': actual[k]} for k in keys if expected[k] != actual[k]}
    return {'soOCellSoSanh': len(keys), 'khop': len(keys) - len(lech), 'lech': lech, 'omang': [k for k in expected if k not in actual]}
VN_CAN = {'giáp': 'Giáp', 'ất': 'Ất', 'bính': 'Bính', 'đinh': 'Đinh', 'mậu': 'Mậu', 'kỷ': 'Kỷ', 'canh': 'Canh', 'tân': 'Tân', 'nhâm': 'Nhâm', 'quý': 'Quý'}
VN_CHI = {'tý': 'Tý', 'tí': 'Tý', 'sửu': 'Sửu', 'dần': 'Dần', 'mão': 'Mão', 'thìn': 'Thìn', 'tỵ': 'Tỵ', 'tị': 'Tỵ', 'ngọ': 'Ngọ', 'mùi': 'Mùi',
          'thân': 'Thân', 'dậu': 'Dậu', 'tuất': 'Tuất', 'hợi': 'Hợi', 'hơi': 'Hợi'}
VRE = r'(Giáp|Ất|Bính|Đinh|Mậu|Kỷ|Canh|Tân|Nhâm|Quý)'; ZRE = r'(Tý|Sửu|Dần|Mão|Thìn|Tỵ|Ngọ|Mùi|Thân|Dậu|Tuất|Hợi)'
PZ = r'([甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥])'
first = lambda d: {k: v[0] for k, v in d.items()}
last = lambda d: {k: v[-1] for k, v in d.items()}

# ----------------------------------------------------------------- bảng NGUỒN ĐẦU (bảng đã nạp, theo brief nguon-dot4.md)
A1_DAU = {'Giáp': 'Dậu', 'Ất': 'Thân', 'Bính': 'Tý', 'Đinh': 'Hợi', 'Mậu': 'Mão', 'Kỷ': 'Dần', 'Canh': 'Ngọ', 'Tân': 'Tỵ', 'Nhâm': 'Ngọ', 'Quý': 'Tỵ'}
A2_DAU = {'Tý': 'Dậu', 'Sửu': 'Ngọ', 'Dần': 'Mùi', 'Mão': 'Thân', 'Thìn': 'Hợi', 'Tỵ': 'Tuất', 'Ngọ': 'Sửu', 'Mùi': 'Dần', 'Thân': 'Mão', 'Dậu': 'Tý', 'Tuất': 'Tỵ', 'Hợi': 'Thìn'}
A3A_DAU = {'Dần': 'Bính', 'Ngọ': 'Bính', 'Tuất': 'Bính', 'Tỵ': 'Canh', 'Dậu': 'Canh', 'Sửu': 'Canh', 'Thân': 'Nhâm', 'Tý': 'Nhâm', 'Thìn': 'Nhâm', 'Hợi': 'Giáp', 'Mão': 'Giáp', 'Mùi': 'Giáp'}
A3B_DAU = {'Dần': 'Dần', 'Ngọ': 'Dần', 'Tuất': 'Dần', 'Tỵ': 'Tỵ', 'Dậu': 'Tỵ', 'Sửu': 'Tỵ', 'Thân': 'Thân', 'Tý': 'Thân', 'Thìn': 'Thân', 'Hợi': 'Hợi', 'Mão': 'Hợi', 'Mùi': 'Hợi'}
A4_DAU = {'Giáp Tý': ['Thìn', 'Tuất'], 'Giáp Ngọ': ['Tuất', 'Thìn'], 'Giáp Dần': ['Ngọ', 'Thân'], 'Giáp Thân': ['Tý', 'Dần'], 'Giáp Thìn': ['Thân', 'Ngọ'], 'Giáp Tuất': ['Dần', 'Tý']}
A5_DAU = {str(i): c for i, c in enumerate(['Tuất', 'Tỵ', 'Ngọ', 'Mùi', 'Dần', 'Mão', 'Thìn', 'Hợi', 'Tý', 'Sửu', 'Thân', 'Dậu'], 1)}
C1_DAU = {'Giáp': 'Tỵ', 'Ất': 'Ngọ', 'Bính': 'Thân', 'Đinh': 'Dậu', 'Mậu': 'Thân', 'Kỷ': 'Dậu', 'Canh': 'Hợi', 'Tân': 'Tý', 'Nhâm': 'Dậu', 'Quý': 'Mão'}
C2_Q = {'Giáp': 'Mùi', 'Ất': 'Thìn', 'Bính': 'Tỵ', 'Đinh': 'Dần', 'Mậu': 'Mão', 'Kỷ': 'Dậu', 'Canh': 'Hợi', 'Tân': 'Dậu', 'Nhâm': 'Tuất', 'Quý': 'Ngọ'}
C2_P = {'Giáp': 'Dậu', 'Ất': 'Thân', 'Bính': 'Tý', 'Đinh': 'Hợi', 'Mậu': 'Mão', 'Kỷ': 'Dần', 'Canh': 'Ngọ', 'Tân': 'Tỵ', 'Nhâm': 'Ngọ', 'Quý': 'Tỵ'}
C2_T = {'Giáp': 'Tỵ', 'Ất': 'Ngọ', 'Bính': 'Tý', 'Đinh': 'Tỵ', 'Mậu': 'Ngọ', 'Kỷ': 'Thân', 'Canh': 'Dần', 'Tân': 'Ngọ', 'Nhâm': 'Dậu', 'Quý': 'Hợi'}

# ----------------------------------------------------------------- file raw tái dùng từ đợt 1–3: (đường dẫn, giờ tải, revid, url, tên)
OLD = {
 'nguhanh': ('than-sat-co-thu-web/02-ngu-hanh-tinh-ky.wiki.txt', '2026-12-27 10:48 +0700 (đợt 2)', 10494296, 'https://zh.wikisource.org/wiki/五行精紀', '五行精紀'),
 'tamminh3': ('than-sat-co-thu/01-tam-minh-thong-hoi-quan-3.wiki.txt', '2026-12-27 (đợt 1)', 2184219, 'https://zh.wikisource.org/wiki/三命通會/卷三', '三命通會/卷三'),
 'q601': ('than-sat-co-thu-web/03-do-thu-trung-nghe-thuat-dien-q601.render.txt', '2026-12-27 11:10 +0700 (đợt 2)', 1942564, 'https://zh.wikisource.org/wiki/欽定古今圖書集成/博物彙編/藝術典/第601卷', '欽定古今圖書集成/博物彙編/藝術典/第601卷 (bản dựng action=parse)'),
 'thanphong': ('than-sat-co-thu-web/01-than-phong-thong-khao.wiki.txt', '2026-12-27 10:48 +0700 (đợt 2)', 1378606, 'https://zh.wikisource.org/wiki/神峰通考', '神峰通考'),
 'tinhmngc2': ('than-sat-dot3/09-tinh-minh-trac-nguyen-skqs-c2.wiki.txt', '2026-12-27 (đợt 3)', 631311, 'https://zh.wikisource.org/wiki/星命溯源_(四庫全書本)/卷2', '星命溯源 (四庫全書本)/卷2'),
 'phatgiao': ('than-sat-dot3/phatgiao-quan-sat.txt', '2026-12-27 19:54 +0700 (đợt 3)', None, 'https://phatgiao.org.vn/tu-dien-phat-hoc-online/quan-sat-k5072.html', 'Tự điển Phật học online — mục Quan Sát'),
 'sohubody': ('than-sat-dot3/sohu-thai-nguyen-menh-cung-than-cung.txt', '2026-12-27 19:58 +0700 (đợt 3)', None, 'https://m.sohu.com/n/486811510', 'sohu.com (m.sohu.com) — 「八字胎元、命宫、身宫查法及作用」'),
 'fushcha': ('than-sat-dot3/fushantang-tu-tru-cha-pien.txt', '2026-12-27 19:59 +0700 (đợt 3)', None, 'http://www.fushantang.com/1012/j0096.html', '福山堂 四柱雜篇'),
 '163khi': ('than-sat-dot3/163-khi-tuc-khi-bien-khi-thong.txt', '2026-12-27 19:59 +0700 (đợt 3)', None, 'https://www.163.com/dy/article/GOJKUD3Q0541LSJX.html', '网易 起息法'),
 'abnewdu': ('tu-vi-dot3/ab.newdu.com/ziwei-pai-pan-fang-fa-s199617.txt', '2026-12-27 20:29 +0700 (đợt 3)', None, 'http://ab.newdu.com/book/s199617.html', '国学典籍网 ab.newdu.com — 紫微斗数精成 第02章 紫微斗数排盘方法步骤'),
 'ncc': ('tu-vi-giao-trinh/ncc.com.tw/gv-15-an-tinh-quyet.txt', '2026-12-27 10:46 +0700 (đợt 2)', None, 'https://www.ncc.com.tw/fate/paleo/gv/gv_15.htm', 'ncc.com.tw 紫微教學 安星訣'),
 'fush3084': ('tu-vi-giao-trinh/fushantang.com/1012c-j3084-an-tinh-quyet.txt', '2026-12-27 10:46 +0700 (đợt 2)', None, 'http://www.fushantang.com/1012/1012c/j3084.html', '福山堂 安星訣'),
 'thangpham': ('tu-vi-dot3/thangpham.free.fr/an-la-so-tu-vi.txt', '2026-12-27 20:20 +0700 (đợt 3)', None, 'http://thangpham.free.fr/Html/TuVi/AnLaSoTuVi.htm', 'thangpham.free.fr — Cách an lá số Tử Vi (2006)'),
 'bai10': ('tu-vi-giao-trinh/tuvisaigon.vn/tu-hoc-tu-vi-dau-bai-10-cac-sao-hang-can.txt', '2026-12-27 00:11 +0700 (đợt 1)', None, 'https://tuvisaigon.vn/tu-hoc-tu-vi-dau-bai-10-cac-sao-hang-can.html', 'Minh Tuệ — Bài 10 (bảng chỉ còn trong ảnh đã chết)'),
 'ancan': ('tu-vi-dot3/hocvienlyso.org/an-cac-bo-luu-phi-tinh.txt', '2026-12-27 20:10 +0700 (đợt 3)', None, 'https://hocvienlyso.org/an-cac-bo-luu-phi-tinh.html', 'hocvienlyso.org — An Các Bộ Lưu Phi Tinh'),
 'ptmtonghop': ('than-sat-vn/ptm-tong-hop-than-sat-trach-nhat.txt', '2026-12-27 10:54 +0700 (đợt 2)', None, 'https://www.phongthuytuongminh.com/vi/tong-hop-than-sat-trach-nhat-thuong-dung.html', 'Phong Thủy Tường Minh — Tổng hợp thần sát trạch nhật thường dùng'),
 'zk52': ('than-sat-dot3/thayungkhiem-52-than-sat-tu-tru.txt', '2026-12-27 20:04 +0700 (đợt 3)', None, 'https://thayungkhiem.vn/cac-than-sat-tu-tru', 'thayungkhiem.vn — các thần sát tứ trụ (52 sát)'),
 'zxhtml': ('nguon-dot4/zhuxingsheng.com/zhuxingsheng-than-sat-tra-phap.html', '2026-12-27 19:59 +0700 (đợt 3; bản chép nguyên byte vào raw/nguon-dot4 để quét lại)', None, 'https://www.zhuxingsheng.com/tools/mingli/shensha-chafa.html', '传习子平 zhuxingsheng.com — 神煞查法总表与起法口诀 (HTML)'),
 'lishirenwu': ('nguon-dot4/lishirenwu.com/lishirenwu-tam-minh-thong-hoi-31279.html', '2026-12-27 19:59 +0700 (đợt 3; bản chép nguyên byte vào raw/nguon-dot4 để quét lại)', None, 'https://www.lishirenwu.com/guji/sanmingtonghui/31279.html', '历史人物网 lishirenwu.com — 三命通会 总论诸神煞 (HTML)'),
}
def NG(key, trich, dong, loai, ten, **kw):
    rel, ngay, revid, url, ten0 = OLD[key]
    return N(rel, trich, dong, loai, ten or ten0, url, ngay, revid=revid, **kw)

# giờ tải file đợt 4 lấy từ _fetch-log.txt của thư mục site
def ngayTai(domain_dir, fname):
    p = os.path.join(RAW, D4, domain_dir, '_fetch-log.txt')
    if not os.path.exists(p): return ''
    for row in open(p, encoding='utf-8'):
        if fname in row:
            m = re.search(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}(?::\d{2})? \+\d{4})', row)
            if m: return m.group(1)
    return ''
def NG4(domain_dir, base, trich, dong, loai, ten, url, revid=None, ext='.txt', **kw):
    return N(D4 + domain_dir + '/' + base + ext, trich, dong, loai, ten, url, ngayTai(domain_dir, base), revid=revid, **kw)
def grp3(s, tail):
    """'寅午戌月丙日时…' → 12 ô (mỗi nhóm 3 chi → cùng một giá trị)"""
    out = {}
    for m in re.finditer('(' + CHI_RE + r'{3})' + tail, s):
        for c in m.group(1): out[hv(c)] = hv(m.group(2))
    return out

# ================================================================= A1 — THIÊN QUAN 天官貴 theo CAN NĂM
def muc_a1():
    nguon, trich = [], []
    s0, d0 = cut(T(OLD['nguhanh'][0]), '甲戀金雞乙愛猴', '辛癸逢蛇官未休。')
    nguon.append(NG('nguhanh', s0, d0, 'cổ thư Wikisource (NGUỒN ĐẦU — đợt 2)', '五行精紀 【陰官貴】一名天官貴 —口诀')); trich.append(s0)
    b_dau = decode_stem_animals(s0); assert len(b_dau) == 10
    rel = D4 + 'suanzhun.net/wuxingjingji-zhushi-c13.txt'; t = T(rel); url = 'https://www.suanzhun.net/book/2728.html'
    s1, d1 = cut(t, '阴官贵一名天官贵', '辛癸逢蛇官未休。')
    s2, d2 = one(t, '从年干看，甲见酉，乙见申，丁见亥，丙见子，己见寅，戊见卯，庚见午，壬见午，辛见巳，癸见巳。')
    s3, d3 = one(t, '“天官贵”用于命局，年干看他柱；也可用于流年，从年干看流年柱。')
    b_sz = decode_pairs(s2, r'(' + CAN_RE + r')见(' + CHI_RE + ')'); assert len(b_sz) == 10
    nguon += [N(rel, s1, d1, 'trang web tiếng Trung hiện đại (bản chú thích cổ thư)', '算准网《五行精纪注释》卷十三 论释吉贵神例（一）— 原文口诀', url, ngayTai('suanzhun.net', 'wuxingjingji'), trichDoan='1/3'),
              N(rel, s2, d2, 'trang web tiếng Trung hiện đại (bản chú thích cổ thư)', '算准网《五行精纪注释》卷十三 — 【注释】bảng giải mã; neo = 年干 (can NĂM)', url, ngayTai('suanzhun.net', 'wuxingjingji'), trichDoan='2/3'),
              N(rel, s3, d3, 'trang web tiếng Trung hiện đại (bản chú thích cổ thư)', '算准网《五行精纪注释》卷十三 — 【说明】 dùng cho TỨ TRỤ: 年干看他柱', url, ngayTai('suanzhun.net', 'wuxingjingji'), trichDoan='3/3')]
    trich += [s1, s2, s3]
    rel = D4 + 'sohu.com/tianfu-guiren-744931192.txt'; t = T(rel); url = 'https://www.sohu.com/a/744931192_100084723'
    s4, d4 = cut(t, '天福贵人歌', '癸人见巳。')
    b_sh = decode_pairs(s4, r'(' + CAN_RE + r')人见(?:己)?(' + CHI_RE + ')'); assert len(b_sh) == 10
    s5, d5 = between(t, '以《三车一览》所载真实案例为证：', '正谓官印带贵。')
    m1 = re.search(r'寇莱公准：' + PZ + '、' + PZ + '、' + PZ + '、' + PZ + '。', s5); m2 = re.search(r'叶龙图三省：' + PZ + '、' + PZ + '、' + PZ + '、' + PZ + '。', s5)
    assert m1 and m2
    ex = {}
    for m, name in ((m1, '寇莱公准'), (m2, '叶龙图三省')):
        chis = [hv(g[1]) for g in m.groups()]; can_nam, can_ngay = hv(m.group(1)[0]), hv(m.group(3)[0])
        ex[name] = {'tuTru': [hv(g[0]) + ' ' + hv(g[1]) for g in m.groups()], 'canNam': can_nam, 'chiTheoBang_cuaCanNam': b_sh[can_nam], 'chiDoCoTrong4Tru_canNam': b_sh[can_nam] in chis,
                    'canNgay': can_ngay, 'chiTheoBang_cuaCanNgay': b_sh[can_ngay], 'chiDoCoTrong4Tru_canNgay': b_sh[can_ngay] in chis}
    nguon += [N(rel, s4, d4, 'trang web tiếng Trung hiện đại', '搜狐 琴鹤堂国学《再论八字神煞：天福贵人》(2023-12-18) — 口诀 + bảng; neo = 「以年干或日干取正官禄位」', url, ngayTai('sohu.com', 'tianfu-guiren'), trichDoan='1/2'),
              N(rel, s5, d5, 'trang web tiếng Trung hiện đại', '搜狐 琴鹤堂国学 — 2 thí dụ (dẫn 《三车一览》)', url, ngayTai('sohu.com', 'tianfu-guiren'), trichDoan='2/2')]
    trich += [s4, s5]
    rel = D4 + 'zh.wikisource.org/do-thu-trung-nghe-thuat-dien-q557.txt'; t = T(rel)
    s6, d6 = cut(t, '《天福貴人》〈占身命遇之一生福祿綿綿〉', '辛癸逢蛇福自優。'); b557 = decode_stem_animals(s6); assert len(b557) == 10
    nguon.append(N(rel, s6, d6, 'cổ thư Wikisource (bản dựng action=parse, đợt 4)', '欽定古今圖書集成/博物彙編/藝術典/第557卷 《天福貴人》', 'https://zh.wikisource.org/wiki/欽定古今圖書集成/博物彙編/藝術典/第557卷', ngayTai('zh.wikisource.org', 'q557.render'), revid=1942520)); trich.append(s6)
    rel = D4 + 'zh.wikisource.org/su-lin-quang-ky-tuc-tap-c11.wiki.txt'; t = T(rel)
    s7, d7 = cut(t, '甲愛金雞乙愛猴', '南方午位定優游'); b_sl = decode_stem_animals(s7.split('惟有六壬')[0], aliases={'巳': '己'}); assert len(b_sl) == 9, b_sl
    m = re.search(r'六壬.*?(' + CHI_RE + ')位', s7); b_sl['Nhâm'] = [hv(m.group(1))]; assert len(b_sl) == 10 and b_sl['Kỷ'] == ['Dần'], b_sl
    nguon.append(N(rel, s7, d7, 'cổ thư Wikisource (wikitext, đợt 4)', '事林廣記/續集/卷11 官星貴', 'https://zh.wikisource.org/wiki/事林廣記/續集/卷11', ngayTai('zh.wikisource.org', 'su-lin-quang-ky'), revid=2610442,
                   bangGiaiMa={'conVatTheoCan': b_sl})); trich.append(s7)
    rel = D4 + 'zh.wikisource.org/tinh-hoc-dai-thanh-skqs-c01.wiki.txt'; t = T(rel)
    s8, d8 = cut(t, '甲愛金鷄乙愛猴', '辛祿在酉是也'); b_txd = decode_stem_animals(s8.split('此為六甲')[0], aliases={'巳': '己'}); assert len(b_txd) == 10 and b_txd['Kỷ'] == ['Dần'], b_txd
    nguon.append(N(rel, s8, d8, 'cổ thư Wikisource (wikitext, đợt 4)', '星學大成 (四庫全書本)/卷01 論官星貴人歌', 'https://zh.wikisource.org/wiki/星學大成_(四庫全書本)/卷01', ngayTai('zh.wikisource.org', 'tinh-hoc-dai-thanh-skqs-c01'), revid=626726,
                   bangGiaiMa={'conVatTheoCan': b_txd})); trich.append(s8)
    rel = D4 + '163.com/tianfu-tianguan-tianchu-guiren.txt'; t = T(rel)
    s9, d9 = cut(t, '天官贵人歌诀如下：', '以时支见者最佳。'); b163 = decode_pairs(s9, r'(' + CAN_RE + r')见(' + CHI_RE + ')'); assert len(b163) == 10
    nguon.append(N(rel, s9, d9, 'trang web tiếng Trung hiện đại — NGUỒN LỆCH (trùng tên, khác bảng)', '网易订阅《怎样去判断命理上的“天福、天官、天厨贵人”？》(2019-11-19) — 天官贵人 theo 《渊海子平》; neo = 生日 (can NGÀY)', 'https://www.163.com/dy/article/EUBVD2LH0521TA3B.html', ngayTai('163.com', 'tianfu-tianguan-tianchu'))); trich.append(s9)
    rel = D4 + 'thayungkhiem.vn/than-sat-thien-quan-quy-nhan.txt'; t = T(rel)
    s10, d10 = one(t, '"Giáp nhân kiến Mùi Ất kiến Thìn, Bính Tỵ Đinh Dần Mậu Mão tầm. Kỷ Dậu Canh Hợi Tân Thân vị, Nhâm Tuất Quý Ngọ định chân quân.')
    s11, d11 = one(t, 'Mốc tra: Can ngày là chính, can năm là phụ')
    b_tuk = {m.group(1): m.group(2) for m in re.finditer(VRE + r' (?:nhân kiến |kiến )?' + ZRE, s10)}; assert len(b_tuk) == 10, b_tuk
    nguon += [N(rel, s10, d10, 'trang web tiếng Việt hiện đại — NGUỒN LỆCH (trùng tên, khác bảng)', 'thayungkhiem.vn《Thiên Quan Quý Nhân Trong Tứ Trụ》— khẩu quyết', 'https://thayungkhiem.vn/than-sat-thien-quan-quy-nhan', ngayTai('thayungkhiem.vn', 'than-sat-thien-quan'), trichDoan='1/2'),
              N(rel, s11, d11, 'trang web tiếng Việt hiện đại — NGUỒN LỆCH', 'thayungkhiem.vn — dòng tóm tắt 「Mốc tra」', 'https://thayungkhiem.vn/than-sat-thien-quan-quy-nhan', ngayTai('thayungkhiem.vn', 'than-sat-thien-quan'), trichDoan='2/2')]
    trich += [s10, s11]
    rel = D4 + 'fushantang.com/1012c-j3010-lun-mingli-shensha.big5.txt'; t = T(rel); url = 'http://www.fushantang.com/1012/1012c/j3010.html'
    s12, d12 = cut(t, '神煞查法對照表-以年幹為主', '16 歲幹合 己 庚 辛 壬 癸 甲 乙 丙 丁 戊')
    s13, d13 = cut(t, '| 年干／神煞 | 甲 | 乙 | 丙 | 丁 | 戊 | 己 | 庚 | 辛 | 壬 | 癸 |', '| 天官貴人 | 未 | 辰 | 巳 | 酉 | 戌 | 卯 | 亥 | 申 | 寅 | 午 |')
    r_f = {n: [hv(x) for x in re.findall(CHI_RE + '|醜', L(t, k).split(' ', 2)[2])] for n, k in (('天福', 1956), ('天官', 1957))}
    b_f_tq = dict(zip(CANS, r_f['天官'])); b_f_tf = dict(zip(CANS, r_f['天福'])); b_f_tq2 = dict(zip(CANS, [hv(x) for x in re.findall(CHI_RE, s13.split('\n')[-1])]))
    assert all(len(v) == 10 for v in (b_f_tq, b_f_tf, b_f_tq2))
    nguon += [N(rel, s12, d12, 'trang web tiếng Trung hiện đại (bảng đối chiếu; giải mã Big5 bằng extract_as.py)', '福山堂 論命理神煞 — 神煞查法對照表 以年幹為主 (dòng 12 天福, 13 天官 「見於時支最佳」)', url, ngayTai('fushantang.com', '1012c-j3010'), bangGiaiMa={'天官 (dòng 13)': b_f_tq, '天福 (dòng 12)': b_f_tf}),
              N(rel, s13, d13, 'trang web tiếng Trung hiện đại — NGUỒN LỆCH (bảng thứ hai trong trang)', '福山堂 論命理神煞 — bảng 年干／神煞, dòng 天官貴人', url, ngayTai('fushantang.com', '1012c-j3010'), bangGiaiMa={'天官貴人': b_f_tq2})]
    trich += [s12, s13]
    bang = {
      'NGUON_DAU_nguHanhTinhKy_giaiMaTuTho': {'bang': first(b_dau), 'soVoiNguonDau': cmp(A1_DAU, first(b_dau))},
      'suanzhun_从年干看': {'bang': b_sz, 'neo': 'can NĂM (「从年干看」; 「用于命局，年干看他柱」)', 'soVoiNguonDau': cmp(A1_DAU, b_sz)},
      'sohu_qinHeTang_甲人见X': {'bang': b_sh, 'neo': '「以年干或日干取正官禄位」 (can năm HOẶC can ngày)', 'soVoiNguonDau': cmp(A1_DAU, b_sh)},
      'coThu_tuShuJiCheng_q557_天福貴人': {'bang': first(b557), 'ghiChu': 'con vật đầu của mỗi can', 'soVoiNguonDau': cmp(A1_DAU, first(b557))},
      'coThu_shiLinGuangJi_c11_官星貴': {'bang': first(b_sl), 'ghiChu': 'con vật đầu của mỗi can; nguyên văn viết 「巳寅頭」 (dị bản của 「己寅頭」 như bản 五行精紀/q553) — giải mã đọc 巳 là can Kỷ theo các bản khác; ô Nhâm lấy từ câu 「惟有六壬…南方午位」', 'soVoiNguonDau': cmp(A1_DAU, first(b_sl))},
      'coThu_xingXueDaCheng_c01_官星貴人歌': {'bang': first(b_txd), 'ghiChu': 'cũng viết 「巳寅頭」 — giải mã đọc 巳 là can Kỷ theo các bản khác; câu kèm 「如甲以辛為官辛祿在酉是也」', 'soVoiNguonDau': cmp(A1_DAU, first(b_txd))},
      'LECH_163_天官贵人_theo渊海子平': {'bang': b163, 'neo': '「以生日对应其他地支」 (can NGÀY)', 'soVoiNguonDau': cmp(A1_DAU, b163)},
      'LECH_thayungkhiem_天官QuýNhân': {'bang': b_tuk, 'neo': '「Can ngày là chính, can năm là phụ」', 'soVoiNguonDau': cmp(A1_DAU, b_tuk)},
      'LECH_fushantang_bang2_天官貴人': {'bang': b_f_tq2, 'soVoiNguonDau': cmp(A1_DAU, b_f_tq2)},
      'fushantang_bang1_dòng12_天福': {'bang': b_f_tf, 'ghiChu': 'trùng bảng nguồn đầu', 'soVoiNguonDau': cmp(A1_DAU, b_f_tf)},
      'fushantang_bang1_dòng13_天官': {'bang': b_f_tq, 'ghiChu': 'TRÙNG bảng Thiên Quan Tử Vi (mục C2), KHÔNG trùng bảng A1', 'soVoiNguonDau': cmp(A1_DAU, b_f_tq)},
    }
    return {'ten': 'Thiên Quan 天官貴 theo CAN NĂM (tứ trụ)', 'trangThai': 'có nguồn thứ hai — khớp', 'trich': trich, 'nguon': nguon, 'bang': bang,
            'soVoiNguonDau': {'suanzhun.net 《五行精纪注释》c13 (从年干看)': cmp(A1_DAU, b_sz), 'sohu 琴鹤堂国学 (年干或日干)': cmp(A1_DAU, b_sh),
                              '圖書集成 q557 天福貴人': cmp(A1_DAU, first(b557)), '事林廣記 續集 c11 官星貴': cmp(A1_DAU, first(b_sl)), '星學大成 c01 官星貴人歌': cmp(A1_DAU, first(b_txd)),
                              'LỆCH: 163.com (渊海子平, can ngày)': cmp(A1_DAU, b163), 'LỆCH: thayungkhiem.vn (can ngày)': cmp(A1_DAU, b_tuk), 'LỆCH: fushantang 天官貴人 bảng 2': cmp(A1_DAU, b_f_tq2),
                              'fushantang 天福 dòng 12': cmp(A1_DAU, b_f_tf), 'fushantang 天官 dòng 13 (= bảng Tử Vi)': cmp(A1_DAU, b_f_tq)},
            'thiDuKiemDuoc': {'sohu_三车一览_2thiDu': ex, 'ghiChu': 'Kiểm bằng chương trình: chi Thiên Quan theo bảng của chính nguồn, cho can NĂM và can NGÀY, có nằm trong 4 trụ không. Nguồn nói rõ cho lá 叶龙图: 「此甲人以辛为官星，辛金旺于酉，又是天福贵人」.'},
            'ghiChu': 'Bảng đã nạp = họ口诀 「甲恋金鸡乙爱猴」. Nguồn thứ hai HIỆN ĐẠI nêu đúng bảng và nói rõ neo: suanzhun.net (bản chú thích 五行精纪: 「从年干看」 + 「用于命局，年干看他柱」) và sohu 琴鹤堂国学 (「以年干或日干取正官禄位」, 2 thí dụ tứ trụ) — 10/10. Ba cổ thư cùng họ口诀 (q557 gọi 天福貴人; 事林廣記/星學大成 gọi 官星貴) cũng 10/10. LƯU Ý TRÙNG TÊN: 「天官贵人」 theo 渊海子平 (163.com; thayungkhiem.vn; fushantang bảng 2) là BẢNG KHÁC (Giáp→Mùi, Ất→Thìn, …; neo can ngày) — 0–1/10 ô khớp; fushantang bảng 以年幹為主 còn một dòng 天官 = bảng Thiên Quan Tử Vi (mục C2). suanzhun.net là bản CHÚ THÍCH cùng đoạn 五行精紀 (khác trang, cùng gốc văn bản); sohu/琴鹤堂 dẫn 《三车一览》 (dòng chữ khác). Bảng trạch nhật theo THÁNG (ptm, lichngaytot) không quét lại theo brief.'}

# ================================================================= A2 — QUỶ MÔN QUAN
def muc_a2():
    nguon, trich = [], []
    s0, d0 = ln(T(OLD['phatgiao'][0]), 58); assert s0.startswith('(16) Quỷ Môn Quan')
    b_dau = {m.group(1): m.group(2) for m in re.finditer(r'năm ' + ZRE + r' gặp giờ ' + ZRE, s0)}; assert len(b_dau) == 12
    nguon.append(NG('phatgiao', s0, d0, 'trang web tiếng Việt (NGUỒN ĐẦU — đợt 3)', 'Tự điển Phật học online — mục Quan Sát (NGUỒN ĐẦU, 12 cặp)')); trich.append(s0)
    s0b, d0b = cut(T(OLD['nguhanh'][0]), '【鬼门关】', '六月无霜也道寒。')
    nguon.append(NG('nguhanh', s0b, d0b, 'cổ thư Wikisource (đợt 2)', '五行精紀 【鬼门关】 (口诀 cổ, 6 cặp)')); trich.append(s0b)
    rel = D4 + 'sina.cn/xiaoer-guansha-guimenguan-5131527010124317.txt'; t = T(rel)
    s1, d1 = ln(t, 22); assert s1.startswith('子年逢酉时；'), s1[:30]; b_sina = decode_pairs(s1, r'(' + CHI_RE + r')[年生][逢达](' + CHI_RE + r')时'); assert len(b_sina) == 12, b_sina
    nguon.append(N(rel, s1, d1, 'trang web tiếng Trung hiện đại', '新浪新闻《小儿关煞之“鬼门关”化解》(tác giả 壹道的道) — 12 cặp 年支→时支', 'https://www.sina.cn/news/detail/5131527010124317.html', ngayTai('sina.cn', 'xiaoer-guansha-guimenguan'))); trich.append(s1)
    rel = D4 + 'suanzhun.net/xingpinghuihai-c5-xiaoer-guansha-lei-1590.txt'; t = T(rel)
    s2, d2 = cut(t, '鬼门关\n子嫌酉上午嫌丑', '六月炎天也道寒。')
    b_sph = decode_pairs(s2, r'(' + CHI_RE + r')嫌(' + CHI_RE + r')[上，]')
    m = re.search(r'(' + CHI_RE + r')(' + CHI_RE + r')(' + CHI_RE + r')(' + CHI_RE + r')不须安', s2); b_sph[hv(m.group(1))] = hv(m.group(2)); b_sph[hv(m.group(3))] = hv(m.group(4))
    b_sph.update(decode_pairs(s2, r'(' + CHI_RE + r')怕(' + CHI_RE + r')宫')); b_sph.update(decode_pairs(s2, r'(' + CHI_RE + r')怕(' + CHI_RE + r')，')); assert len(b_sph) == 6, b_sph
    nguon.append(N(rel, s2, d2, 'trang web tiếng Trung hiện đại (chữ cổ thư 星平会海 trên 算准网)', '算准网 星平会海 卷五 小儿关煞类 — 鬼门关 (口诀 6 cặp)', 'https://www.suanzhun.net/book/1590.html', ngayTai('suanzhun.net', 'xingpinghuihai'))); trich.append(s2)
    rel = D4 + 'sjxfs168.com/xiaoer-guansha-leibie-194.txt'; t = T(rel)
    s3, d3 = cut(t, '子丑寅生人、酉午未时真。', '逢之不可远行。'); b_sjx = {}
    for m in re.finditer(r'(' + CHI_RE + r'{3})生人、(?:莫犯)?(' + CHI_RE + r'{3})', s3):
        for a, b in zip(m.group(1), m.group(2)): b_sjx[hv(a)] = hv(b)
    assert len(b_sjx) == 12, b_sjx
    nguon.append(N(rel, s3, d3, 'trang web tiếng Trung hiện đại — NGUỒN LỆCH (4 ô)', '送吉祥国学文化传播《各种小儿关煞类别》— 鬼门关 (口诀 12 cặp)', 'http://www.sjxfs168.com/news_show.aspx?id=194', ngayTai('sjxfs168.com', 'xiaoer-guansha-leibie'))); trich.append(s3)
    rel = D4 + 'lyso.vn/dinh-tieu-nhi-quan-sat-dang-tinh-quyet-t81674.txt'; t = T(rel); url = 'https://lyso.vn/xem-tu-vi/dinh-tieu-nhi-quan-sat-dang-tinh-quyet-t81674.html'
    s4, d4 = cut(t, 'Tý sinh phạ Dậu, Ngọ hiềm Sửu,', 'Định nhiên hào khấp quỷ môn quan.')
    s5, d5 = one(t, '(Sinh năm Tý sợ phạm giờ Dậu, năm Ngọ thì ngại giờ Sửu,')
    b_ly = {a: b.replace('Tị', 'Tỵ') for a, b in re.findall(r'(Tý|Sửu|Dần|Mão|Thìn|Tỵ|Tị|Ngọ|Mùi|Thân|Dậu|Tuất|Hợi) (?:sinh phạ|phạ|hiềm) (Tý|Sửu|Dần|Mão|Thìn|Tỵ|Tị|Ngọ|Mùi|Thân|Dậu|Tuất|Hợi)(?: cung)?', s4)}
    for a, b in re.findall(r'(Dần|Thân) (Mùi|Mão)[, ]', s4): b_ly[a] = b
    assert len(b_ly) == 6, b_ly
    nguon += [N(rel, s4, d4, 'trang web tiếng Việt (bản dịch口诀 cổ thư)', 'lyso.vn《Định tiểu nhi Quan Sát đẳng tinh quyết》— Quỷ Môn quan (6 cặp)', url, ngayTai('lyso.vn', 'dinh-tieu-nhi'), trichDoan='1/2'),
              N(rel, s5, d5, 'trang web tiếng Việt (bản dịch口诀 cổ thư)', 'lyso.vn — câu dịch nghĩa: 「Sinh năm X sợ phạm giờ Y」 (neo = năm → giờ)', url, ngayTai('lyso.vn', 'dinh-tieu-nhi'), trichDoan='2/2')]
    trich += [s4, s5]
    rel = D4 + 'sohu.com/xiaoer-guansha-727429038.txt'; s6, d6 = ln(T(rel), 75)
    nguon.append(N(rel, s6, d6, 'trang web tiếng Trung hiện đại (chỉ nhắc tên, không có bảng)', '搜狐《不可不知的小儿关煞》(2023-10-11) — mục 21 鬼门关', 'https://www.sohu.com/a/727429038_120714427', ngayTai('sohu.com', 'xiaoer-guansha-727429038'))); trich.append(s6)
    bang = {'NGUON_DAU_phatgiao': {'bang': b_dau, 'soVoiNguonDau': cmp(A2_DAU, b_dau)},
            'sina_年支→时支': {'bang': b_sina, 'neo': 'chi NĂM → chi GIỜ (「X年逢Y时」)', 'soVoiNguonDau': cmp(A2_DAU, b_sina)},
            'suanzhun_星平会海_c5': {'bang': b_sph, 'ghiChu': '口诀 chỉ nêu 6 cặp (Tý, Ngọ, Dần, Thân, Hợi, Tuất)', 'soVoiNguonDau': cmp(A2_DAU, b_sph)},
            'LECH_sjxfs168': {'bang': b_sjx, 'soVoiNguonDau': cmp(A2_DAU, b_sjx)},
            'lyso.vn_dichTho': {'bang': b_ly, 'ghiChu': '口诀 chỉ nêu 6 cặp (Tý, Ngọ, Dần, Thân, Hợi, Tuất)', 'soVoiNguonDau': cmp(A2_DAU, b_ly)}}
    return {'ten': 'Quỷ Môn Quan 鬼门关 — 12 chi NĂM → chi GIỜ', 'trangThai': 'có nguồn thứ hai — khớp', 'trich': trich, 'nguon': nguon, 'bang': bang,
            'soVoiNguonDau': {'sina.cn (12 cặp, đủ)': cmp(A2_DAU, b_sina), 'suanzhun.net 星平会海 c5 (6 cặp nêu)': cmp(A2_DAU, b_sph), 'lyso.vn (6 cặp nêu)': cmp(A2_DAU, b_ly), 'LỆCH sjxfs168.com (12 cặp)': cmp(A2_DAU, b_sjx)},
            'ghiChu': 'Nguồn thứ hai khớp 12/12: sina.cn (neo rõ: 子年逢酉时…亥年逢辰时; nguyên văn có lỗi chữ 「未生达寅时」 = 未年逢寅时). Hai口诀 cổ (星平会海 c5; bản dịch lyso.vn) nêu đúng 6/6 cặp như 五行精紀. NGUỒN LỆCH: sjxfs168.com viết 「卯辰巳生人、申戌亥为刑 / 酉戌亥生人、子辰巳难乎」 → Thìn→Tuất, Tỵ→Hợi, Tuất→Thìn, Hợi→Tỵ (đổi chỗ 2 cặp so với phatgiao/sina); ghi hết, không chọn thay. Bảng trạch nhật theo THÁNG (ptm, lichngaytot) không quét lại theo brief.'}

# ================================================================= A3 — TÂN ĐỨC SÁT + TÂN VIỆT SÁT (loại 1)
def muc_a3():
    nguon, trich = [], []
    t = T(OLD['nguhanh'][0]); sa, da = cut(t, '【旌德】', '亥卯未月甲日时'); sb, db = cut(t, '【旌钺】', '亥卯未人亥时')
    nguon += [NG('nguhanh', sa, da, 'cổ thư Wikisource (NGUỒN ĐẦU — đợt 2)', '五行精紀 【旌德】 (NGUỒN ĐẦU Tân Đức Sát loại 1)'), NG('nguhanh', sb, db, 'cổ thư Wikisource (NGUỒN ĐẦU — đợt 2)', '五行精紀 【旌钺】 (NGUỒN ĐẦU Tân Việt Sát loại 1)')]; trich += [sa, sb]
    b_duc_dau = grp3(sa, r'月(' + CAN_RE + r')日时'); b_viet_dau = grp3(sb, r'人(' + CHI_RE + r')时'); assert len(b_duc_dau) == 12 and len(b_viet_dau) == 12
    rel = D4 + 'sohu.com/jingyue-jingde-sha-647495527.txt'; t = T(rel); url = 'https://www.sohu.com/a/647495527_100084723'
    s1, d1 = cut(t, '时柱喜见年命三合长生', '非富即贵。'); s2, d2 = cut(t, '旌德煞共有两种求法：', '亦谓之旌德煞。')
    b_viet = grp3(s1, r'人(' + CHI_RE + r')时'); b_duc = grp3(s2, r'月(?:见)?(' + CAN_RE + r')日时')
    note = []; m_x = re.search(r'(' + CAN_RE + CHI_RE + CHI_RE + r')人(' + CHI_RE + r')时', s1); assert m_x
    note.append(f'nguyên văn viết 「{m_x.group(0)}」 (chữ đầu là CAN 甲, không phải chi 申 → đọc là 申子辰; ghi nguyên văn)')
    for c in (m_x.group(1)[1], m_x.group(1)[2]): b_viet[hv(c)] = hv(m_x.group(2))
    b_viet['Thân'] = hv(m_x.group(2)); assert len(b_viet) == 12 and len(b_duc) == 12, (b_viet, b_duc)
    s3, d3 = one(t, '申月见年日时三处壬为旌德煞')
    s4, d4 = between(t, '以《子平真诠（耕寸集）》所载真实案例为证：', '合庚杀留辛官。')
    ex = []
    for m in re.finditer(r'([^\n：]+)：' + PZ + '、' + PZ + '、' + PZ + '、' + PZ + '。', s4):
        g = m.groups(); pil = [hv(x[0]) + ' ' + hv(x[1]) for x in g[1:]]; chi_nam, chi_thang, chi_gio = hv(g[1][1]), hv(g[2][1]), hv(g[4][1]); cans = [hv(x[0]) for x in g[1:]]
        ex.append({'ten': m.group(1).strip(), 'tuTru': pil,
                   'tanVietLoai1': {'quyTac': f'{chi_nam}人 → {b_viet[chi_nam]}时', 'truGio': chi_gio, 'phan': b_viet[chi_nam] == chi_gio},
                   'tanDucLoai1': {'quyTac': f'{chi_thang}月 → {b_duc[chi_thang]}日时', 'canCacTru_nam_thang_ngay_gio': cans, 'soChoGap_namNgayGio': sum(1 for c in (cans[0], cans[2], cans[3]) if c == b_duc[chi_thang])}})
    assert len(ex) == 3, len(ex)
    nguon += [N(rel, s1, d1, 'trang web tiếng Trung hiện đại', '搜狐 琴鹤堂国学《八字神煞：旌钺煞、旌德煞详解》(2023-02-28) — 旌钺煞查法; neo = 年命 (chi NĂM) → 时', url, ngayTai('sohu.com', 'jingyue-jingde'), trichDoan='1/4'),
              N(rel, s2, d2, 'trang web tiếng Trung hiện đại', '搜狐 琴鹤堂国学 — 旌德煞 「其一，月德贵人即是旌德」; neo = THÁNG → can ngày/giờ', url, ngayTai('sohu.com', 'jingyue-jingde'), trichDoan='2/4'),
              N(rel, s3, d3, 'trang web tiếng Trung hiện đại', '搜狐 琴鹤堂国学 — câu thí dụ 旌德 (马参政)', url, ngayTai('sohu.com', 'jingyue-jingde'), trichDoan='3/4'),
              N(rel, s4, d4, 'trang web tiếng Trung hiện đại', '搜狐 琴鹤堂国学 — 3 thí dụ (dẫn 《子平真诠（耕寸集）》)', url, ngayTai('sohu.com', 'jingyue-jingde'), trichDoan='4/4')]
    trich += [s1, s2, s3, s4]
    rel = D4 + 'fushantang.com/1012c-j3010-lun-mingli-shensha.big5.txt'; t = T(rel); url = 'http://www.fushantang.com/1012/1012c/j3010.html'
    s5, d5 = cut(t, '神煞查法對照表-以月支為主', '01 天德 丁 申 壬 辛 亥 甲 癸 寅 丙 乙 巳 庚 對日時')
    s6, d6 = cut(t, '17 旌德煞 丙/辛', '旌鉞2 癸酉 癸酉 癸酉 癸卯 癸卯 癸卯 戊子 戊子 戊子 戊午 戊午 戊午')
    months = ['Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi', 'Tý', 'Sửu']
    r17 = s6.split('\n')[0].split()[2:]; r18 = s6.split('\n')[1].split()[2:14]; assert len(r17) == 12 and len(r18) == 12
    b_df = {m: CAN_HAN[v.split('/')[0]] for m, v in zip(months, r17)}; b_df2 = {m: CAN_HAN[v.split('/')[1]] for m, v in zip(months, r17)}
    b_vf = {m: CHI_HAN[v] for m, v in zip(months, r18)}
    nguon += [N(rel, s5, d5, 'trang web tiếng Trung hiện đại (bảng đối chiếu; giải mã Big5 bằng extract_as.py)', '福山堂 論命理神煞 — 神煞查法對照表 以月支為主 (tiêu đề cột: 正月寅 … 十二月醜)', url, ngayTai('fushantang.com', '1012c-j3010')),
              N(rel, s6, d6, 'trang web tiếng Trung hiện đại (bảng đối chiếu; giải mã Big5 bằng extract_as.py)', '福山堂 — dòng 17 旌德煞, 18 旌鉞1 對時, 19 旌鉞2 — cột theo THÁNG', url, ngayTai('fushantang.com', '1012c-j3010'),
                         bangGiaiMa={'旌德煞 (can thứ nhất trong cặp)': b_df, '旌德煞 (can thứ hai trong cặp)': b_df2, '旌鉞1 對時': b_vf})]
    trich += [s5, s6]
    rel = D4 + 'kaigold.vn/than-sat-cua-tu-tru.txt'; t = T(rel); s7, d7 = ln(t, 129); b_kg = {}
    for grps, can in re.findall(r'Sinh các tháng ([^;]+?) thấy (\w+)', s7):
        for c in re.split(r',\s*', grps): b_kg[VN_CHI[c.strip().lower()]] = VN_CAN[can.lower()]
    assert len(b_kg) == 12, b_kg
    nguon.append(N(rel, s7, d7, 'trang web tiếng Việt hiện đại (gọi là Nguyệt đức quý nhân)', 'kaigold.vn《Thần Sát Của Tứ Trụ》— mục Nguyệt đức quý nhân (bảng tháng → can, trùng bảng Tân Đức Sát loại 1)', 'https://kaigold.vn/than-sat-cua-tu-tru/', ngayTai('kaigold.vn', 'than-sat-cua-tu-tru'), bangGiaiMa=b_kg,
                   ghiChu='nguyên văn viết 「tí」= Tý, 「hơi」= Hợi, 「tị」= Tỵ (lỗi gõ của trang; giữ nguyên trong trich)')); trich.append(s7)
    rel = D4 + 'zh.wikisource.org/do-thu-trung-nghe-thuat-dien-q557.txt'; t = T(rel)
    s8, d8 = cut(t, '《月德貴人》〈從寅上起丙甲壬庚逐月順行週而復始', '巳酉丑月庚。'); b_557 = grp3(s8, r'月(' + CAN_RE + r')'); assert len(b_557) == 12
    nguon.append(N(rel, s8, d8, 'cổ thư Wikisource (bản dựng action=parse, đợt 4)', '欽定古今圖書集成 第557卷 《月德貴人》 (bảng trùng Tân Đức Sát loại 1)', 'https://zh.wikisource.org/wiki/欽定古今圖書集成/博物彙編/藝術典/第557卷', ngayTai('zh.wikisource.org', 'q557.render'), revid=1942520)); trich.append(s8)
    return {'ten': 'Tân Đức Sát 旌德煞 (tháng → can ngày/giờ) và Tân Việt Sát loại 1 旌鉞煞 (chi năm → chi giờ)',
            'trangThai': 'có nguồn thứ hai — khớp (Tân Đức Sát); có nguồn thứ hai — khớp bảng nhưng một nguồn LỆCH MỐ NEO (Tân Việt Sát)',
            'trich': trich, 'nguon': nguon,
            'tanDucSat': {'bang': {'NGUON_DAU_nguHanhTinhKy': {'bang': b_duc_dau, 'soVoiNguonDau': cmp(A3A_DAU, b_duc_dau)},
                                   'sohu_其一_月德貴人即是旌德': {'bang': b_duc, 'neo': 'THÁNG (nhóm tam hợp) → can NGÀY/GIỜ', 'soVoiNguonDau': cmp(A3A_DAU, b_duc)},
                                   'fushantang_dòng17_can1': {'bang': b_df, 'neo': 'THÁNG → can (bảng 以月支為主)', 'soVoiNguonDau': cmp(A3A_DAU, b_df)},
                                   'fushantang_dòng17_can2': {'bang': b_df2, 'ghiChu': 'loại 2 (寅午戌见辛 …)', 'soVoiNguonDau': cmp(A3A_DAU, b_df2)},
                                   'kaigold_NguyệtĐức': {'bang': b_kg, 'soVoiNguonDau': cmp(A3A_DAU, b_kg)},
                                   'coThu_q557_月德貴人': {'bang': b_557, 'soVoiNguonDau': cmp(A3A_DAU, b_557)}},
                          'soVoiNguonDau': {'sohu 琴鹤堂 其一': cmp(A3A_DAU, b_duc), 'fushantang dòng 17 (can 1)': cmp(A3A_DAU, b_df), 'kaigold (Nguyệt Đức)': cmp(A3A_DAU, b_kg), '圖書集成 q557 月德貴人': cmp(A3A_DAU, b_557)},
                          'ghiChu': 'Nguồn hiện đại nêu đúng口诀: sohu 琴鹤堂 (「其一，月德贵人即是旌德」), 福山堂 (bảng theo tháng, gộp hai loại 丙/辛 …), kaigold (gọi là Nguyệt Đức) — 12/12. Bảng Tân Đức Sát loại 1 TRÙNG khít 月德貴人 (q557; 星學大成 c01 論月德貴人) — ghi nhận để nhóm engine kiểm trùng với sát Nguyệt Đức.'},
            'tanVietSat': {'bang': {'NGUON_DAU_nguHanhTinhKy': {'bang': b_viet_dau, 'soVoiNguonDau': cmp(A3B_DAU, b_viet_dau)},
                                    'sohu_旌鉞煞查法': {'bang': b_viet, 'neo': 'chi NĂM (「年命三合」, 「寅午戌人寅时」) → chi GIỜ', 'soVoiNguonDau': cmp(A3B_DAU, b_viet)},
                                    'fushantang_dòng18_旌鉞1': {'bang': b_vf, 'neo': 'THÁNG (bảng 以月支為主) → giờ (對時)', 'soVoiNguonDau': cmp(A3B_DAU, b_vf)}},
                           'soVoiNguonDau': {'sohu 琴鹤堂 (neo chi năm)': cmp(A3B_DAU, b_viet), 'fushantang 旌鉞1 (neo THÁNG)': cmp(A3B_DAU, b_vf)},
                           'ghiChu': note + ['Bảng 12 ô khớp ở cả hai nguồn nhưng MỐ NEO KHÁC NHAU: 五行精紀 + 琴鹤堂 = 「寅午戌人寅时」 (chi NĂM, 「时柱喜见年命三合长生」); 福山堂 đặt 旌鉞1 vào bảng 「以月支為主」 (chi THÁNG → giờ). Ghi hết, không chọn thay.']},
            'thiDuKiemDuoc': {'sohu_子平真诠_3thiDu': ex, 'ghiChu': 'Kiểm bằng chương trình theo bảng của chính nguồn. Nguồn viết: 宣参国 「卯人见亥时为旌钺煞」; 马参政 「寅人见寅时为旌钺煞，申月见年日时三处壬为旌德煞」; 无名氏 「亥人见亥时为旌钺煞」.'}}

# ================================================================= A4 — KIẾM PHONG SÁT theo TUẦN
def decode_tuan(s):
    out = {}
    for m in re.finditer(r'(' + CAN_RE + r')(' + CHI_RE + r')旬(?:人)?[劍剑](' + CHI_RE + r')[鋒锋](' + CHI_RE + r')', s.replace('\n', '')):
        out[hv(m.group(1)) + ' ' + hv(m.group(2))] = [hv(m.group(3)), hv(m.group(4))]
    return out
def muc_a4():
    nguon, trich = [], []
    s1, d1 = cut(T(OLD['tamminh3'][0]), '剑锋煞。甲子旬剑辰锋戌', '第四宫露，损田宅。'); b1 = decode_tuan(s1)
    s2, d2 = cut(T(OLD['q601'][0]), '《劍鋒殺》：', '宮損田宅。'); b2 = decode_tuan(s2); assert len(b1) == 6 and len(b2) == 6
    nguon += [NG('tamminh3', s1, d1, 'cổ thư Wikisource (NGUỒN ĐẦU — đợt 1)', '三命通會/卷三 剑锋煞 (NGUỒN ĐẦU)'), NG('q601', s2, d2, 'cổ thư Wikisource bản dựng (NGUỒN ĐẦU — đợt 2)', '欽定古今圖書集成 第601卷 《劍鋒殺》 (NGUỒN ĐẦU; viết 「甲子旬人」)')]; trich += [s1, s2]
    rel = D4 + 'zh.wikisource.org/tinh-hoc-dai-thanh-skqs-c20.wiki.txt'; t = T(rel); url = 'https://zh.wikisource.org/wiki/星學大成_(四庫全書本)/卷20'
    s3, d3 = cut(t, '劍鋒同宫乙未人劍亥鋒夘', '在妻損妻臨子害子'); s4, d4 = cut(t, '○經云劍鋒之煞細推詳', '此星吉星名福煞')
    nguon += [N(rel, s3, d3, 'cổ thư Wikisource (wikitext, đợt 4) — đoạn KHÁC về 劍鋒', '星學大成 (四庫全書本)/卷20 — 劍鋒同宫 (bản OCR nhiều chữ nghi là lỗi; KHÔNG phải bảng theo tuần)', url, ngayTai('zh.wikisource.org', 'tinh-hoc-dai-thanh-skqs-c20'), revid=784396),
              N(rel, s4, d4, 'cổ thư Wikisource (wikitext, đợt 4)', '星學大成 c20 — 經云劍鋒之煞細推詳 (bài thơ kèm, gọi là 福煞)', url, ngayTai('zh.wikisource.org', 'tinh-hoc-dai-thanh-skqs-c20'), revid=784396)]; trich += [s3, s4]
    rel = D4 + 'fushantang.com/1012c-j3010-lun-mingli-shensha.big5.txt'; s5, d5 = ln(T(rel), 531)
    nguon.append(N(rel, s5, d5, 'trang web tiếng Trung hiện đại (chỉ nhắc tên)', '福山堂 論命理神煞 — câu nhắc 劍鋒 (không có bảng)', 'http://www.fushantang.com/1012/1012c/j3010.html', ngayTai('fushantang.com', '1012c-j3010'))); trich.append(s5)
    return {'ten': 'Kiếm Phong Sát 劍鋒煞 theo TUẦN', 'trangThai': 'không tìm thấy', 'trich': trich, 'nguon': nguon,
            'bang': {'NGUON_DAU_tamMinhThongHoi_c3': {'bang': b1, 'soVoiNguonDau': cmp(A4_DAU, b1)}, 'NGUON_DAU_tuShuJiCheng_q601': {'bang': b2, 'soVoiNguonDau': cmp(A4_DAU, b2)}},
            'soVoiNguonDau': {'ghiChu': 'không có nguồn thứ hai (bảng theo tuần) để so'},
            'daThu': ['WebSearch tiếng Trung 「剑锋煞 甲子旬 甲午旬 甲寅旬 日柱 OR 年柱 OR 日干 OR 年干 旬空 查法」 → chỉ 三命通会 卷三 và các bản sao cùng văn bản (zdic.net, lishirenwu, Scribd 「八字中159个少见神煞」).',
                      'WebSearch tiếng Trung 「剑锋煞 "年柱" OR "日柱" "所在旬" OR "旬中"」 → chỉ 三命通会/lishirenwu/Scribd; các bảng thần sát速查 (fortunecloud, zhuxingsheng) không có bảng theo tuần.',
                      'WebSearch tiếng Việt 「"Kiếm Phong Sát" thần sát tứ trụ "Giáp Tý" "tuần" …」 → không có trang chữ Việt nào nêu bảng theo tuần.',
                      'zh.wikisource API search (ws_search.py): 「甲子旬劍辰鋒戌」「劍鋒煞」「剑锋煞」 → chỉ 三命通會/卷三, 圖書集成 第601卷 (đã có) và 第595卷 (là 納音 劍鋒金, không phải thần sát); 「劒鋒」 0 hit.',
                      'Quét chuỗi 「劍鋒煞/剑锋煞/劒鋒/流星火」 trong 協紀辨方書 q04/q05, 星學大成 q04–q08, 星命總括, 括律呂, 四時金, than-sat-co-thu-web (đợt 2) và các trang đợt 4 (zhuxingsheng, 福山堂 論命理神煞) → chỉ 圖書集成 q601 có bảng (đã có).',
                      'Câu hỏi 「旬 của trụ nào」: WebSearch chỉ trả về nhận xét chung về 四大空亡 (「古法以年柱为…现代多用日柱」) — KHÔNG nguồn nào nói rõ cho 劍鋒煞; bằng chứng gián tiếp duy nhất vẫn là chữ 「人」 trong bản 圖書集成 (「甲子旬人」).',
                      'blog.csdn.net snans/125460519 (八字神煞速查及详解) → HTTP 521 (không thử lại); zhuanlan.zhihu.com → đợt 3 trả 403 (không thử lại).'],
            'ghiChu': 'Đã tải thêm 星學大成 (四庫全書本)/卷20: đoạn 「劍鋒同宫乙未人劍亥鋒夘巳酉人劍鋒俱丑乙亥人劍卯鋒亥巳丑人劍巳鋒酉乙卯人劍未鋒亥巳已人劍酉鋒巳此煞在命專主權柄…」 — khác hẳn bảng theo tuần, nhiều chữ nghi là lỗi OCR (夘/卯, 巳/已), KHÔNG đọc được thành bảng 6 tuần; chỉ ghi nhận.'}

# ================================================================= A5 — LƯU TINH HỎA SÁT
def muc_a5():
    s1, d1 = cut(T(OLD['tinhmngc2'][0]), '又加流星火煞', '順數十二月至巳上為止}}')
    nums = {'正': 1, '一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9, '十': 10, '十一': 11, '十二': 12}
    b = {str(nums[n]): hv(c) for n, c in re.findall(r'([正一二三四五六七八九十]+)(' + CHI_RE + '|夘)', s1)}; assert len(b) == 12, b
    return {'ten': 'Lưu Tinh Hỏa Sát 流星火煞 (tháng → chi)', 'trangThai': 'không tìm thấy', 'trich': [s1],
            'nguon': [NG('tinhmngc2', s1, d1, 'cổ thư Wikisource (NGUỒN ĐẦU — đợt 3)', '星命溯源 (四庫全書本)/卷2 — chú nhỏ {{SK notes|一家大煞…}} (NGUỒN ĐẦU)')],
            'bang': {'NGUON_DAU_xingMingSuYuan_c2': {'bang': b, 'soVoiNguonDau': cmp(A5_DAU, b)}},
            'soVoiNguonDau': {'ghiChu': 'không có nguồn thứ hai để so'},
            'daThu': ['WebSearch 「"流星火煞" OR "流星火殺" 星命溯源 OR 果老星宗 OR 星學大成 "正戌二巳三午四未五寅"」 → chỉ 星命溯源 (四庫全書本)/全覽 (bản đã có) và 2 bản sao cùng văn bản (cittamatrin.com notes; Scribd 子部 25301–25400) — không tải vì cùng một văn bản.',
                      'WebSearch 「"流星火煞" 正月戌 二月巳 … 十二酉 星命 神煞 表」 → không trang nào nêu bảng; chỉ gợi ý 張果星宗 (đã tải đợt 3: dòng 1171 chỉ viết 「又加流星等杀」, không có chú bảng), 圖書集成 第567卷 (chưa tải), 大六壬神煞对照表 (Scribd, không tải được).',
                      'zh.wikisource API search 「流星火煞」「流星火殺」「一家大煞」 → duy nhất 星命溯源 c2.',
                      'Quét chuỗi 「流星火」 trong 協紀辨方書 q04/q05, 星學大成 q04–q08 (đợt 3) + 星學大成 c01/c20, 圖書集成 q557/q595 (đợt 4) → 0 hit; 張果星宗 (đợt 3) chỉ có 「流星」 chung chung.'],
            'ghiChu': 'Bảng 12 tháng → chi chỉ có ở chú nhỏ của 星命溯源 c2 (「一家大煞正戌二巳三午四未五寅六夘七辰八亥九子十丑十一申十二酉順行」). 張果星宗 kể cùng thí dụ nhưng bỏ chú.'}

# ================================================================= B1 — THAI TỨC (胎息 = hợp của trụ ngày)
def muc_b1():
    nguon, trich = [], []
    t0 = T(OLD['fushcha'][0]); s0b, d0b = ln(t0, 57); s0, d0 = ln(t0, 59); t1 = T(OLD['163khi'][0]); s1, d1 = ln(t1, 369)
    assert '推息元法' in s0b and '丙申' in s0 and '起息' in s1 and '己丑' in s1
    nguon += [NG('fushcha', s0b, d0b, 'trang web (NGUỒN ĐẦU — đợt 3)', '福山堂 四柱雜篇 推息元法 (tiêu đề)'), NG('fushcha', s0, d0, 'trang web (NGUỒN ĐẦU — đợt 3)', '福山堂 四柱雜篇 推息元法 (ví dụ 辛巳日 → 丙申)'),
              NG('163khi', s1, d1, 'trang web (NGUỒN ĐẦU — đợt 3)', '网易 起息法 (ví dụ 甲子日 → 己丑)')]; trich += [s0b, s0, s1]
    t = T(OLD['thanphong'][0]); sc, dc = ln(t, 2331); sh, dh = ln(t, 2333)
    hop_can = {CAN_HAN[a]: CAN_HAN[b] for a, b in re.findall(r'(' + CAN_RE + r')与(' + CAN_RE + r')合', sc)}
    hop_chi = {CHI_HAN[a]: CHI_HAN[b] for a, b in re.findall(r'(' + CHI_RE + r')与(' + CHI_RE + r')合', sh)}
    assert len(hop_can) == 5 and len(hop_chi) == 6
    hop_can = {**hop_can, **{v: k for k, v in hop_can.items()}}; hop_chi = {**hop_chi, **{v: k for k, v in hop_chi.items()}}
    jiazi = [CANS[i % 10] + ' ' + CHIS[i % 12] for i in range(60)]
    expected = {d: hop_can[d.split()[0]] + ' ' + hop_chi[d.split()[1]] for d in jiazi}
    nguon += [NG('thanphong', sc, dc, 'cổ thư Wikisource (đợt 2)', '神峰通考 — 天干合 (luật để lập bảng 60 ngày)'), NG('thanphong', sh, dh, 'cổ thư Wikisource (đợt 2)', '神峰通考 — 地支合 (luật để lập bảng 60 ngày)')]; trich += [sc, sh]
    url_a = 'https://lichngaytot.com/12-con-giap/thai-nguyen-va-thai-tuc-276-154377.html'; url_b = 'https://lichngaytot.com/12-con-giap/bang-doi-chieu-thai-tuc-276-153922.html'
    rel = D4 + 'lichngaytot.com/thai-nguyen-va-thai-tuc-276-154377.txt'; t = T(rel)
    s2, d2 = cut(t, 'Thai tức, còn gọi là thai nguyên. Lấy can chi của trụ ngày làm chuẩn', 'Kỷ Sửu là thai tức.')
    m = re.search(r'Ví dụ: Sinh ngày ' + VRE + r' ' + ZRE, s2); vd_vn = m.group(1) + ' ' + m.group(2)
    spec = importlib.util.spec_from_file_location('extract_dot4', os.path.join(HERE, 'extract.py')); ex = importlib.util.module_from_spec(spec); spec.loader.exec_module(ex)
    hrel = D4 + 'lichngaytot.com/bang-doi-chieu-thai-tuc-276-153922.html'
    html = open(os.path.join(RAW, hrel), 'rb').read().decode('utf-8', 'replace'); tb = ex.TreeBuilder(); tb.feed(html); tb.close()
    tbl = [n for n in tb.root.iter() if isinstance(n, ex.Node) and n.tag == 'table'][0]
    rows = [n for n in tbl.iter() if isinstance(n, ex.Node) and n.tag == 'tr']; rr = ex.Renderer('')
    cell = [c for c in rows[1].children if isinstance(c, ex.Node) and c.tag in ('td', 'th')][0]
    flat = re.sub(r'[\s⏎]+', '', ex.norm(''.join(rr.cell_text(cell))))
    pairs = re.findall(VRE + ZRE + VRE + ZRE, flat); b_lnt = {a + ' ' + b: c + ' ' + d for a, b, c, d in pairs}; assert len(b_lnt) == 60, len(b_lnt)
    assert {k.split(' ')[1] for k in b_lnt} == set(CHIS) and set(b_lnt) == set(jiazi), 'bảng 60 ngày không khớp lục thập hoa giáp'
    s2b, d2b = cut(T(D4 + 'lichngaytot.com/bang-doi-chieu-thai-tuc-276-153922.txt'), 'Thai tức, còn gọi là thai nguyên.', 'là thai tứ')
    nguon += [N(rel, s2, d2, 'trang web tiếng Việt hiện đại', 'Lịch ngày TỐT《Thai nguyên và thai tức》(2010-03-22) — phép lấy + ví dụ Giáp Tý → Kỷ Sửu', url_a, ngayTai('lichngaytot.com', 'thai-nguyen-va-thai-tuc')),
              N(D4 + 'lichngaytot.com/bang-doi-chieu-thai-tuc-276-153922.txt', s2b, d2b, 'trang web tiếng Việt hiện đại', 'Lịch ngày TỐT《Bảng đối chiếu thai tức theo Tử Bình》— dòng chữ của trang', url_b, ngayTai('lichngaytot.com', 'bang-doi-chieu-thai-tuc')),
              RAWENTRY(hrel, 'trang web tiếng Việt hiện đại (bảng 60 ngày trong HTML)', 'Lịch ngày TỐT — bảng đối chiếu thai tức: 60 cặp ngày trụ → thai tức (chuỗi chữ của ô bảng đầu sau khi bỏ thẻ/khoảng trắng/xuống dòng)', url_b, ngayTai('lichngaytot.com', 'bang-doi-chieu-thai-tuc'),
                       trichBangHtml=flat, nguonTrich='bảng HTML — chuỗi chữ sau khi bỏ thẻ và khoảng trắng (không phải chuỗi con nguyên văn; verify_dot4.py kiểm lại từ HTML)', bangGiaiMa=b_lnt)]
    trich += [s2, s2b]
    rel = D4 + 'phongthuytuongminh.com/luan-giai-thai-cung-menh-cung-thai-tuc-bat-tu.txt'; s3, d3 = cut(T(rel), 'Điểm mấu chốt trong tính toán Thai Tức', 'Tiên Thiên.')
    nguon.append(N(rel, s3, d3, 'trang web tiếng Việt hiện đại (chỉ nêu neo, không có ví dụ)', 'Phong Thủy Tường Minh《Luận Giải Chi Tiết Ý Nghĩa Thai Cung – Mệnh Cung – Thai Tức Trong Bát Tự》', 'https://www.phongthuytuongminh.com/vi/luan-giai-chi-tiet-y-nghia-thai-cung-menh-cung-thai-tuc-trong-bat-tu.html', ngayTai('phongthuytuongminh.com', 'luan-giai-thai-cung'))); trich.append(s3)
    rel = D4 + 'sina.cn/sizhu-bazi-rumen-9dfdccbb001010ohu.txt'; s4, d4 = ln(T(rel), 51); assert '推胎息之法' in s4
    nguon.append(N(rel, s4, d4, 'trang web tiếng Trung hiện đại', '新浪《四柱八字入门详细步骤》(周易八字起名谢咏, 2022-03-17) — 【胎息】推胎息之法，以日柱干支相合…', 'https://k.sina.cn/article_2650655931_9dfdccbb001010ohu.html', ngayTai('sina.cn', 'sizhu-bazi-rumen'))); trich.append(s4)
    rel = D4 + 'suanzhun.net/bazipaipan-3063-shengchen-bazi-cesuan-buli.txt'; s5, d5 = ln(T(rel), 46); assert '息元' in s5
    nguon.append(N(rel, s5, d5, 'trang web tiếng Trung hiện đại (gọi là 息元)', '算准网《生辰八字测算命理步骤》— 息元：以日柱干支为基准，取与日柱干支相合者', 'https://www.suanzhun.net/bazipaipan/3063.html', ngayTai('suanzhun.net', 'bazipaipan-3063'))); trich.append(s5)
    rel = D4 + 'zhuanyunpan.com/tai-yuan-yu-tai-xi.txt'; t = T(rel)
    s6, d6 = ln(t, 35); s6b, d6b = between(t, '| 原日柱 | 胎息 |', '| 乙丑 | 庚子 |'); assert '己丑' in s6
    b_zyp = {hv(x[0]) + ' ' + hv(x[1]): hv(y[0]) + ' ' + hv(y[1]) for x, y in re.findall(PZ + r' \| ' + PZ, s6b)}
    nguon += [N(rel, s6, d6, 'trang web tiếng Trung hiện đại', '转运盘命理术语《胎元胎息怎么看？》— phép + ví dụ 甲子日 → 己丑', 'https://zhuanyunpan.com/bazi/concepts/tai-yuan-yu-tai-xi', ngayTai('zhuanyunpan.com', 'tai-yuan-yu-tai-xi')),
              N(rel, s6b, d6b, 'trang web tiếng Trung hiện đại (bảng 2 dòng)', '转运盘 — bảng 原日柱 | 胎息 (2 dòng)', 'https://zhuanyunpan.com/bazi/concepts/tai-yuan-yu-tai-xi', ngayTai('zhuanyunpan.com', 'tai-yuan-yu-tai-xi'), bangGiaiMa=b_zyp)]; trich += [s6, s6b]
    rel = D4 + 'huidinglaoshi.com/bazi-taixi-shi-shenme-yisi-1425.txt'; t = T(rel)
    s7, d7 = ln(t, 23); s8, d8 = ln(t, 25); assert '胎息为己丑' in s8
    b_hd = {hv(x[0]) + ' ' + hv(x[1]): hv(y[0]) + ' ' + hv(y[1]) for x, y in re.findall(r'日柱' + PZ + r'，' + CAN_RE + r'合' + CAN_RE + r'、' + CHI_RE + r'合' + CHI_RE + r'，胎息为' + PZ, s8)}; assert len(b_hd) == 3
    nguon += [N(rel, s7, d7, 'trang web tiếng Trung hiện đại', '惠定观象《八字胎息是什么意思》(2026-11-17) — phép: 天干五合 + 地支六合', 'https://www.huidinglaoshi.com/article-1425', ngayTai('huidinglaoshi.com', 'bazi-taixi')),
              N(rel, s8, d8, 'trang web tiếng Trung hiện đại', '惠定观象 — 3 ví dụ (甲子→己丑, 丙寅→辛亥, 戊辰→癸酉)', 'https://www.huidinglaoshi.com/article-1425', ngayTai('huidinglaoshi.com', 'bazi-taixi'), bangGiaiMa=b_hd)]; trich += [s7, s8]
    vidu = {'NGUỒN ĐẦU 福山堂 辛巳日 → 丙申': ['Tân Tỵ', 'Bính Thân'], 'NGUỒN ĐẦU 网易 甲子日 → 己丑': ['Giáp Tý', 'Kỷ Sửu'],
            'lichngaytot Giáp Tý → Kỷ Sửu': [vd_vn, 'Kỷ Sửu'], 'zhuanyunpan 甲子日 → 己丑': ['Giáp Tý', 'Kỷ Sửu'], 'huidinglaoshi 3 ví dụ': b_hd}
    ktra = {}
    for k, v in vidu.items():
        if isinstance(v, list): ktra[k] = {'ngay': v[0], 'nguonGhi': v[1], 'theoLuatHop': expected[v[0]], 'khop': v[1] == expected[v[0]]}
        else: ktra[k] = {d: {'nguonGhi': x, 'theoLuatHop': expected[d], 'khop': x == expected[d]} for d, x in v.items()}
    return {'ten': 'Thai tức 胎息 = can ngũ hợp + chi lục hợp của TRỤ NGÀY', 'trangThai': 'có nguồn thứ hai — khớp', 'trich': trich, 'nguon': nguon,
            'bang': {'bang60Ngay_theoLuatHop_thanPhongThongKhao': {'bang': expected, 'ghiChu': 'lập bằng chương trình từ 2 dòng hợp 神峰通考 (bảng hợp đã có ở đợt 3)'},
                     'lichngaytot_bangDoiChieu60Ngay': {'bang': b_lnt, 'soVoiLuatHop': cmp(expected, b_lnt)},
                     'zhuanyunpan_2dong': {'bang': b_zyp, 'soVoiLuatHop': cmp(expected, b_zyp)}, 'huidinglaoshi_3viDu': {'bang': b_hd, 'soVoiLuatHop': cmp(expected, b_hd)}},
            'soVoiNguonDau': {'lichngaytot bảng 60 ngày so với luật hợp': cmp(expected, b_lnt), 'zhuanyunpan (2 dòng)': cmp(expected, b_zyp), 'huidinglaoshi (3 ví dụ)': cmp(expected, b_hd),
                              'ghiChu': 'Bảng lichngaytot lệch 3 ô (giữ nguyên của nguồn, không sửa) — xem lech.'},
            'thiDuKiemDuoc': ktra,
            'ghiChu': 'Nguồn Việt: lichngaytot.com (phép + ví dụ Giáp Tý → Kỷ Sửu + bảng 60 ngày), phongthuytuongminh (chỉ nêu neo = trụ ngày). Nguồn Trung hiện đại: sina 谢咏, 算准网 (gọi 息元), 转运盘 (bảng + ví dụ), 惠定观象 (3 ví dụ). Tất cả đồng thuận: can ngũ hợp + chi lục hợp của TRỤ NGÀY. Bảng 60 ngày của lichngaytot có 3 ô ghi Ất thay vì Kỷ (Giáp Ngọ, Giáp Thìn, Giáp Dần) — có thể là lỗi của trang; ghi nguyên.'}

# ================================================================= B2 — THÂN CUNG tứ trụ
def than_cung_chi(thang, gio):
    P = (thang - 1) % 12; steps = (CHI_IDX[gio] - CHI_IDX['Dậu']) % 12
    return CHIS[(P + steps) % 12], CHIS[P], steps
def menh_cung_chi(thang, gio):
    P = (1 - thang) % 12; steps = (CHI_IDX['Mão'] - CHI_IDX[gio]) % 12
    return CHIS[(P + steps) % 12], CHIS[P], steps
NGU_DAN = {'Giáp': 'Bính', 'Kỷ': 'Bính', 'Ất': 'Mậu', 'Canh': 'Mậu', 'Bính': 'Canh', 'Tân': 'Canh', 'Đinh': 'Nhâm', 'Nhâm': 'Nhâm', 'Mậu': 'Giáp', 'Quý': 'Giáp'}
def can_ngu_am(can_nam, chi):   # 五虎遁: can của cung chi theo CAN NĂM
    return CANS[(CANS.index(NGU_DAN[can_nam]) + CHI_IDX[chi] - 2) % 10]
def muc_b2():
    nguon, trich = [], []
    t = T(OLD['sohubody'][0]); s0, d0 = ln(t, 42); s0b, d0b = ln(t, 44); assert s0.startswith('身宫与“命宫”推排法') and s0b.startswith('例如：某男生于甲辰月')
    nguon += [NG('sohubody', s0, d0, 'trang web tiếng Trung hiện đại (NGUỒN ĐẦU — đợt 3)', 'sohu.com —口诀身宫 + phép'), NG('sohubody', s0b, d0b, 'trang web tiếng Trung hiện đại (NGUỒN ĐẦU — đợt 3)', 'sohu.com — thí dụ 甲辰月丑时 → 丙午')]; trich += [s0, s0b]
    rel = D4 + '163.com/taiyuan-minggong-shengong-shili-e5m1rhdv05481y36.txt'; t = T(rel); url = 'https://www.163.com/dy/article/E5M1RHDV05481Y36.html'
    s1, d1 = cut(t, '另有身宫一说', '卯为命宫、酉为身宫。'); s2, d2 = ln(t, 243); assert s2.startswith('身宫起法')
    m = re.search(r'某男(\d{4})年在(' + CAN_RE + CHI_RE + r')岁(' + CAN_RE + CHI_RE + r')月（([^）]+)）(' + CHI_RE + r')时生', s2); assert m
    thang_n = {'正月': 1, '一月': 1, '二月': 2, '三月': 3, '四月': 4, '五月': 5, '六月': 6, '七月': 7, '八月': 8, '九月': 9, '十月': 10, '十一月': 11, '冬月': 11, '十二月': 12, '腊月': 12}[m.group(4)]
    gio = hv(m.group(5)); tc, P, steps = than_cung_chi(thang_n, gio); can_tc = can_ngu_am(hv(m.group(2)[0]), tc)
    vd_163 = {'nam': hv(m.group(2)[0]) + ' ' + hv(m.group(2)[1]), 'thang': hv(m.group(3)[0]) + ' ' + hv(m.group(3)[1]), 'thangSo': thang_n, 'gio': gio, 'cungThangAo_TyKhoiThangGheng_thuan': P,
              'soBuoc': steps, 'thanCung_tinh': can_tc + ' ' + tc, 'nguonGhi': '辛酉 (「辛酉即为本造的身宫」)', 'khop': (can_tc + ' ' + tc) == 'Tân Dậu',
              'thanCungDungTruocChiThangThat_(chieuThuanTrenVong)': (CHI_IDX[hv(m.group(3)[1])] - CHI_IDX[tc]) % 12, 'thanCungDungTruocCungThangAo': (CHI_IDX[P] - CHI_IDX[tc]) % 12,
              'ghiChu': 'Khoảng cách (số cung đi THUÂN từ Thân cung tới chi tháng) > 0 nghĩa là Thân cung đứng TRƯỚC chi tháng theo chiều thuận.'}
    nguon += [N(rel, s1, d1, 'trang web tiếng Trung hiện đại', '网易订阅《“胎元、命宫”与四柱命运之间福祸吉凶关系的重要性及实例题解》(2019-01-16) — 命宫/身宫 thuận nghịch', url, ngayTai('163.com', 'taiyuan-minggong-shengong-shili'), trichDoan='1/2'),
              N(rel, s2, d2, 'trang web tiếng Trung hiện đại', '网易 — 身宫起法 + thí dụ 戊戌岁甲子月申时 → 辛酉 (can theo 「生年五子元遁，戊癸起壬子…顺延至酉为辛干」)', url, ngayTai('163.com', 'taiyuan-minggong-shengong-shili'), trichDoan='2/2')]; trich += [s1, s2]
    rel = D4 + 'sina.cn/piaoyi-bazi-minggong-aeee4c1800101wma0.txt'; t = T(rel); url = 'https://k.sina.cn/article_2934852632_aeee4c1800101wma0.html'
    s3, d3 = ln(t, 55); s4, d4 = ln(t, 57); s5, d5 = ln(t, 59); assert s3.startswith('身宫的含义及起法') and s5.startswith('坤造')
    m2 = re.search(r'坤造：' + PZ + PZ + r' ' + PZ + r' ' + PZ + r'。胎元：' + PZ + r' 命宫：' + PZ + r' 身宫：' + PZ, s5); assert m2
    g = m2.groups(); pil = [hv(x[0]) + ' ' + hv(x[1]) for x in g[:4]]; y = hv(g[0][0])
    thang_n2 = ((CHI_IDX[hv(g[1][1])] - 2) % 12) + 1; tc2, P2, st2 = than_cung_chi(thang_n2, hv(g[3][1])); mc2, Pm, stm = menh_cung_chi(thang_n2, hv(g[3][1]))
    vd_py = {'tuTru': pil, 'thangSo': thang_n2, 'thanCung_tinh': can_ngu_am(y, tc2) + ' ' + tc2, 'thanCung_nguonGhi': hv(g[6][0]) + ' ' + hv(g[6][1]),
             'menhCung_tinh': can_ngu_am(y, mc2) + ' ' + mc2, 'menhCung_nguonGhi': hv(g[5][0]) + ' ' + hv(g[5][1]), 'soBuoc_than': st2, 'soBuoc_menh': stm,
             'khop_than': (can_ngu_am(y, tc2) + ' ' + tc2) == (hv(g[6][0]) + ' ' + hv(g[6][1])), 'khop_menh': (can_ngu_am(y, mc2) + ' ' + mc2) == (hv(g[5][0]) + ' ' + hv(g[5][1]))}
    nguon += [N(rel, s3, d3, 'trang web tiếng Trung hiện đại', '新浪 朴易天下/灵遁者《怎么解读八字命宫》(2026-09-27) —口诀 (câu 4 viết 「月建天干两头数，顺推逆推干五行」)', url, ngayTai('sina.cn', 'piaoyi-bazi-minggong'), trichDoan='1/3'),
              N(rel, s4, d4, 'trang web tiếng Trung hiện đại', '新浪 朴易天下 — thí dụ 甲辰月丑时 → 丙午 (cùng nội dung sohu)', url, ngayTai('sina.cn', 'piaoyi-bazi-minggong'), trichDoan='2/3'),
              N(rel, s5, d5, 'trang web tiếng Trung hiện đại', '新浪 朴易天下 — 坤造 壬子 癸卯 壬寅 丙午: 胎元 甲午, 命宫 戊申, 身宫 庚戌 (lá đủ 4 trụ)', url, ngayTai('sina.cn', 'piaoyi-bazi-minggong'), trichDoan='3/3')]; trich += [s3, s4, s5]
    rel = D4 + 'shenjige.cn/bazi-taiyuan-minggong-shengong-wofeltxmd.txt'; s6, d6 = ln(T(rel), 40); assert '身宫口诀记心中' in s6
    nguon.append(N(rel, s6, d6, 'trang web tiếng Trung hiện đại (bản sao cùng nội dung với nguồn đầu)', '神机阁《八字胎元、命宫、身宫查法及作用》—口诀 (giống hệt sohu)', 'http://www.shenjige.cn/details/WOFELTxmD.html', ngayTai('shenjige.cn', 'bazi-taiyuan-minggong'))); trich.append(s6)
    rel = D4 + 'choiphongthuy.com/xac-dinh-menh-cung-trong-tu-tru-2-2240.txt'; t = T(rel); url = 'https://choiphongthuy.com/xac-dinh-menh-cung-trong-tu-tru-2-2240.html'
    s7, d7 = ln(t, 31); s8, d8 = ln(t, 33); s9, d9 = one(t, 'Xác định can mệnh cung theo luật Ngũ Dần. Năm Tân – Bính: tháng Giêng là Canh Dần, nên tháng mệnh cung Mùi là Ất Mùi.')
    assert s7.startswith('Cung mệnh là cuộc đời thu nhỏ') and s8.startswith('Ví dụ: sinh giờ Dậu')
    mc, Pm, stm = menh_cung_chi(12, 'Dậu')
    vd_vn = {'nguonGhi': 'mệnh cung Mùi; can Ất Mùi', 'tinhLai_theoPhepDoiXung': can_ngu_am('Tân', mc) + ' ' + mc, 'khop': can_ngu_am('Tân', mc) == 'Ất Mùi',
             'ghiChu': 'Thí dụ của nguồn ghi trục trặc: 「… Ngọ là Dần, Mão là Mùi dừng lại: cung Mùi là mệnh cung」 (「Mão là Mùi」 nghi là lỗi chữ); tính đúng phép (tháng Chạp đặt giờ Dậu, đếm thuận tới Mão) được Mùi.'}
    nguon += [N(rel, s7, d7, 'trang web tiếng Việt hiện đại (MỆNH CUNG — phép đối xứng, không nói thân cung)', 'Chơi Phong Thuỷ《Xác định mệnh cung trong tứ trụ》(2026-06-27) — phương pháp', url, ngayTai('choiphongthuy.com', 'xac-dinh-menh-cung')),
              N(rel, s8, d8, 'trang web tiếng Việt hiện đại (MỆNH CUNG)', 'Chơi Phong Thuỷ — thí dụ giờ Dậu tháng Chạp năm Tân Mùi → mệnh cung Ất Mùi', url, ngayTai('choiphongthuy.com', 'xac-dinh-menh-cung')),
              N(rel, s9, d9, 'trang web tiếng Việt hiện đại (MỆNH CUNG)', 'Chơi Phong Thuỷ — câu 「Xác định can mệnh cung theo luật Ngũ Dần」', url, ngayTai('choiphongthuy.com', 'xac-dinh-menh-cung'))]
    trich += [s7, s8, s9]
    rel = D4 + 'thayungkhiem.vn/btl2-than-cung-thai-nguyen-menh-cung.txt'; s10, d10 = ln(T(rel), 15); assert 'Thân Cung' in s10
    nguon.append(N(rel, s10, d10, 'trang web tiếng Việt hiện đại (chỉ nhắc tên, không có phép)', 'thayungkhiem.vn《Thân Cung, Thai Nguyên & Mệnh Cung là gì?》', 'https://thayungkhiem.vn/tu-dien/btl2-than-cung-thai-nguyen-menh-cung', ngayTai('thayungkhiem.vn', 'btl2-than-cung'))); trich.append(s10)
    tc0, P0, st0 = than_cung_chi(3, 'Sửu')
    vd_sohu = {'thangSo': 3, 'cungThangAo': P0, 'gio': 'Sửu', 'soBuoc': st0, 'thanCungChi_tinh': tc0, 'nguonGhi': '丙午', 'can_tinhTheoCachNguon_demTuCanThangGiapViThinh': CANS[(CANS.index('Giáp') + CHI_IDX[tc0] - CHI_IDX['Thìn']) % 10],
                'can_tinhTheoNguAmCanNamViDinh': None, 'ghiChu': 'nguồn không cho can năm; đếm từ cặp can chi tháng thật 甲辰.'}
    return {'ten': 'Thân cung 身宫 (tứ trụ): 子起正月顺查行，生月支上起生时，逆推至酉知身宫', 'trangThai': 'có nguồn thứ hai — khớp (cùng phép; 3 thí dụ kiểm được, trong đó 1 thí dụ Thân cung ĐỨNG TRƯỚC chi tháng); nguồn tiếng Việt cho thân cung: không tìm thấy',
            'trich': trich, 'nguon': nguon,
            'pseudoCode': 'THÂN CUNG (chi): (1) từ Tý khởi tháng Giêng, đếm THUÂN đến tháng sinh → cung tháng ảo P (tháng 1 = Tý, tháng 2 = Sửu …; P = Tý + (tháng − 1)); (2) đặt GIỜ SINH lên P rồi đi THUÂN qua các cung trong khi nhãn giờ đếm NGHỊCH, dừng khi nhãn giờ = Dậu → cung dừng là Thân cung. Công thức: chi = Tý + ((tháng − 1) + (chỉ số giờ − 9)) mod 12 (Tý = 0 … Dậu = 9). MỆNH CUNG đối xứng: tháng đếm NGHỊCH từ Tý, giờ đếm THUÂN tới Mão. Cách đọc này kiểm được bằng 4 thí dụ (xem thiDuKiemDuoc); bản chữ các nguồn đều viết 「逆推至酉所临之地支」/「生时安在生月之支逆推至酉」. CAN của cung: lấy theo CAN NĂM (163: 「生年五子元遁，戊癸起壬子…顺延至酉为辛干」; choiphongthuy: 「luật Ngũ Dần」) hoặc đếm từ cặp can chi THÁNG thật (sohu/piaoyi: 「生月干支为甲辰，午在辰之后，因而从甲顺数…」) — hai cách cùng kết quả khi can tháng theo 五虎遁 của can năm.',
            'thiDuKiemDuoc': {'nguonDau_sohu_甲辰月丑时': vd_sohu, '163_戊戌岁甲子月申时_THAN_CUNG_DUNG_TRUOC_chiThang': vd_163, 'piaoyi_坤造_壬子癸卯壬寅丙午': vd_py, 'choiphongthuy_VIET_menhCung_gioDau_thangChap_namTanMui': vd_vn},
            'daThu': ['WebSearch tiếng Việt: 「"thân cung" bát tự "từ Tý khởi tháng Giêng" "nghịch" "Dậu"」, 「"cung mệnh" "cung thân" bát tự "công thức" … -tử vi đẩu số」, 「"Cung Thân" bát tự "Cung Mệnh" tứ trụ "26" "chi tháng" "chi giờ"」 → chỉ ra Chơi Phong Thuỷ (mệnh cung), blog.rever.vn (mệnh cung), thayungkhiem.vn (chỉ tên), Facebook/Scribd (không tải được bằng curl).',
                      'mt.sohu.com/20160423/n445822908 (刁吉祥 胎元命宫身宫(二), 2016) → HTTP 200 nhưng thân bài tải bằng JS (HTML tĩnh GB2312 không có nội dung); m.douban.com/note/772008893 → timeout; masterso.com, blog.rever.vn chỉ nói mệnh cung.'],
            'ghiChu': 'Nguồn thứ hai: (1) 网易 2019-01-16 — cùng phép, thí dụ 戊戌岁 甲子月（十一月）申时 → 身宫 辛酉: Thân cung Dậu đứng TRƯỚC cả cung tháng ảo (Tuất) và chi tháng thật (Tý); nguồn lấy can bằng 五子遁 từ CAN NĂM (「戊癸起壬子…顺延至酉为辛干」), KHÔNG đếm ngược từ can tháng. (2) 新浪 朴易天下 2026-09-27 —口诀 (câu 4 biến thể 「月建天干两头数，顺推逆推干五行」), thí dụ 甲辰月丑时→丙午 và 坤造 壬子 癸卯 壬寅 丙午 → 身宫 庚戌, 命宫 戊申 (kiểm được 2/2). (3) 神机阁 — bản sao giống hệt nguồn đầu. Nguồn TIẾNG VIỆT nêu口诀/ví dụ THÂN CUNG: KHÔNG tìm thấy; chỉ có Chơi Phong Thuỷ nói MỆNH CUNG (phép đối xứng: Tý khởi tháng Giêng NGHỊCH, giờ đếm thuận tới Mão, can theo 「luật Ngũ Dần」) và thayungkhiem chỉ nhắc tên.'}

# ================================================================= C1 — LƯU NIÊN VĂN TINH
def muc_c1():
    nguon, trich = [], []
    t = T(OLD['thangpham'][0]); s0h, d0h = ln(t, 792); s0, d0 = ln(t, 810); assert s0.startswith('| Văn Tinh |')
    b_tp = dict(zip(CANS, re.findall(ZRE, s0))); assert len(b_tp) == 10
    nguon += [NG('thangpham', s0h, d0h, 'trang web (ứng viên bảng chữ — đợt 3)', 'thangpham.free.fr — dòng tiêu đề 「An Sao Theo Thiên Can Tuổi」'), NG('thangpham', s0, d0, 'trang web (ứng viên bảng chữ — đợt 3)', 'thangpham.free.fr — dòng Văn Tinh (NGUỒN ĐẦU ứng viên)', bangGiaiMa=b_tp)]; trich += [s0h, s0]
    s0b, d0b = cut(T(OLD['bai10'][0]), '– An sao Lưu niên Văn Tinh:', 'an-luu-nien-van-tinh.png]')
    nguon.append(NG('bai10', s0b, d0b, 'giáo trình Việt (NGUỒN ĐẦU — bảng chỉ có trong ảnh đã chết)', 'Minh Tuệ — Bài 10, mục An sao Lưu niên Văn Tinh (ảnh 404)')); trich.append(s0b)
    s0c, d0c = ln(T(OLD['ancan'][0]), 19); assert s0c.startswith('An theo can')
    nguon.append(NG('ancan', s0c, d0c, 'trang web (đợt 3)', 'hocvienlyso.org — An Các Bộ Lưu Phi Tinh: xếp Lưu Niên Văn Tinh vào nhóm AN THEO CAN')); trich.append(s0c)
    pdf1 = D4 + 'tuvilyso.net/tu-vi-giang-minh-tap1.pdf'; txt1 = D4 + 'tuvilyso.net/tu-vi-giang-minh-tap1.pdftotext.txt'; t = T(txt1); url1 = 'http://tuvilyso.net/forum/upload/files/soida/2004-08-02_225045_Tu_Vi_Giang_Minh_-_Tap1.pdf'
    s1, d1 = cut(t, 'Lưu Niên Văn Tinh:', 'Lưu Niên Văn Tinh ở đấy:')
    b_so_do = {'Giáp': 'Tỵ', 'Ất': 'Ngọ', 'Bính': 'Thân', 'Đinh': 'Dậu', 'Mậu': 'Thân', 'Kỷ': 'Dậu', 'Canh': 'Hợi', 'Tân': 'Tý', 'Nhâm': 'Dần', 'Quý': 'Mão'}
    boCuc = 'Bố cục 12 cung của lưới 4×4 trong sách (xác nhận bằng 3 sơ đồ khác trên trang 26–27): cột trái từ DƯỚI lên = Dần, Mão, Thìn, Tỵ; hàng trên = Tỵ, Ngọ, Mùi, Thân; cột phải từ TRÊN xuống = Thân, Dậu, Tuất, Hợi; hàng dưới từ PHẢI sang = Hợi, Tý, Sửu, Dần.'
    nguon += [N(txt1, s1, d1, 'PDF sách — bản chữ pdftotext (sidecar; PDF là nguồn gốc)', 'Tử Vi Giảng Minh (Thiên Phúc Vũ Tiến Phúc, Tủ sách Tử Vi Lý Số) Tập 1, tr.27 in (PDF tr.28): 「Lưu Niên Văn Tinh: Hàng Can ở đâu, Lưu Niên Văn Tinh ở đấy:」', url1, ngayTai('tuvilyso.net', 'tu-vi-giang-minh-tap1'),
                   ghiChu='raw là bản chữ do pdftotext -layout tạo từ PDF; sha256 PDF gốc = ' + SHA(pdf1) + '; PDF tạo 03/08/2004 (pdfinfo).'),
              IMG(D4 + 'tuvilyso.net/render-tap1-pdfp28-28.png', 'ảnh — sơ đồ LƯU NIÊN VĂN TINH, Tử Vi Giảng Minh Tập 1 tr.27 (PDF tr.28), render pdftoppm 110 dpi', url1, ngayTai('tuvilyso.net', 'tu-vi-giang-minh-tap1'),
                  moTa='Lưới 4×4 kiểu lá số Tử Vi Việt, ô giữa ghi LƯU NIÊN VĂN TINH. Can ghi ở: góc trên-trái Giáp; ô trên cột 2 Ất; cột phải hàng 1 Bính và Mậu; cột phải hàng 2 Đinh và Kỷ; cột trái hàng 3 Quý; góc dưới-trái Nhâm; hàng dưới cột 3 Tân; góc dưới-phải Canh. ' + boCuc + ' Suy ra 10 can → chi như bangDoMat.',
                  bangDoMat=b_so_do, sha256NguonGoc=SHA(pdf1), rawNguonGoc=REL + pdf1, trang='Tập 1 tr.27 in (PDF tr.28)'),
              IMG(D4 + 'tuvilyso.net/render-tap1-pdfp27-27.png', 'ảnh — sơ đồ THIÊN QUAN và THIÊN PHÚC trang 26 (PDF tr.27), dùng xác nhận bố cục 12 cung', url1, ngayTai('tuvilyso.net', 'tu-vi-giang-minh-tap1'),
                  moTa='THIÊN QUAN: Bính góc trên-trái, Quý ô trên cột 2, Giáp ô trên cột 3, Kỷ/Tân cột phải hàng 2, Ất cột trái hàng 2, Mậu cột trái hàng 3, Nhâm cột phải hàng 3, Đinh góc dưới-trái, Canh góc dưới-phải → theo bố cục: Giáp Mùi, Ất Thìn, Bính Tỵ, Đinh Dần, Mậu Mão, Kỷ Dậu, Canh Hợi, Tân Dậu, Nhâm Tuất, Quý Ngọ (khớp bảng Thiên Quan Tử Vi). THIÊN PHÚC: Tân/Quý góc trên-trái, Canh/Nhâm cột 2, Ất góc trên-phải, Giáp cột phải hàng 2, Mậu cột trái hàng 3, Kỷ góc dưới-trái, Bính hàng dưới cột 3, Đinh góc dưới-phải → Giáp Dậu, Ất Thân, Bính Tý, Đinh Hợi, Mậu Mão, Kỷ Dần, Canh Ngọ, Tân Tỵ, Nhâm Ngọ, Quý Tỵ (khớp bảng Thiên Phúc).',
                  sha256NguonGoc=SHA(pdf1), rawNguonGoc=REL + pdf1, trang='Tập 1 tr.26 in (PDF tr.27)')]
    trich += [s1]
    pdf2 = D4 + 'tuvilyso.net/tu-vi-giang-minh-tap2.pdf'; txt2 = D4 + 'tuvilyso.net/tu-vi-giang-minh-tap2.pdftotext.txt'; t = T(txt2); url2 = 'http://tuvilyso.net/forum/upload/files/soida/2004-08-02_230502_Tu_Vi_Giang_Minh_-_Tap2.pdf'
    s2, d2 = cut(t, 'Lưu Niên Văn Tinh an theo hàng Can, chỉ sai lệch 2 cung', 'là cái phúc của con người.')
    s3, d3 = cut(t, 'Như người tuổi Giáp, Lưu Niên Văn Tinh ở Tỵ', 'cũng là Dương).')
    s4, d4 = cut(t, 'Các tuổi được hưởng Lưu Niên Văn Tinh là:', 'Quý ( Hợi, Mão, Mùi): Lưu Niên Văn Tinh ở Mão.')
    b_gm = {'Giáp': 'Tỵ'}
    b_gm.update({m.group(1): m.group(2).replace('Tí', 'Tý') for m in re.finditer(r'(Bính|Đinh|Mậu|Kỷ|Nhâm|Quý) \([^)]*\): Lưu Niên Văn Tinh ở (Tý|Sửu|Dần|Mão|Thìn|Tỵ|Ngọ|Mùi|Thân|Dậu|Tuất|Hợi)', s4)})
    assert len(b_gm) == 7 and b_gm['Nhâm'] == 'Dần' and b_gm['Quý'] == 'Mão', b_gm
    nguon += [N(txt2, s2, d2, 'PDF sách — bản chữ pdftotext (sidecar; PDF là nguồn gốc)', 'Tử Vi Giảng Minh Tập 2 tr.94 in (PDF tr.39): 「Lưu Niên Văn Tinh an theo hàng Can, chỉ sai lệch 2 cung còn theo đúng thứ tự như Lộc Tồn…」', url2, ngayTai('tuvilyso.net', 'tu-vi-giang-minh-tap2'), ghiChu='raw là bản chữ do pdftotext -layout tạo từ PDF; sha256 PDF gốc = ' + SHA(pdf2)),
              N(txt2, s3, d3, 'PDF sách — bản chữ pdftotext (sidecar)', 'Tử Vi Giảng Minh Tập 2 — câu thí dụ tuổi Giáp → Tỵ; tuổi Bính → Thân', url2, ngayTai('tuvilyso.net', 'tu-vi-giang-minh-tap2')),
              N(txt2, s4, d4, 'PDF sách — bản chữ pdftotext (sidecar)', 'Tử Vi Giảng Minh Tập 2 — 「Các tuổi được hưởng Lưu Niên Văn Tinh」 (7 can nêu rõ chi)', url2, ngayTai('tuvilyso.net', 'tu-vi-giang-minh-tap2'), bangGiaiMa=b_gm),
              IMG(D4 + 'tuvilyso.net/render-tap2-pdfp39-039.png', 'ảnh — sơ đồ LƯU NIÊN VĂN TINH và Lộc Tồn (2 nhóm tuổi), Tử Vi Giảng Minh Tập 2 tr.94 (PDF tr.39)', url2, ngayTai('tuvilyso.net', 'tu-vi-giang-minh-tap2'),
                  moTa='Hai lưới 4×4 cạnh nhau. Lưới trái 「4 tuổi hưởng Lộc Tồn」: Bính/Mậu góc trên-trái (Tỵ), Đinh/Kỷ cột 2 (Ngọ), Canh góc trên-phải (Thân), Ất cột trái hàng 3 (Mão), Giáp góc dưới-trái (Dần), Quý gạch chéo hàng dưới cột 3 (Tý), Nhâm gạch chéo góc dưới-phải (Hợi) — khớp bảng Lộc Tồn quen thuộc, dùng xác nhận bố cục. Lưới phải 「6 tuổi hưởng Lưu Niên Văn Tinh」: Giáp gạch chéo góc trên-trái (Tỵ), Ất gạch chéo cột 2 (Ngọ), Bính/Mậu cột phải hàng 1 (Thân), Đinh/Kỷ cột phải hàng 2 (Dậu), Quý cột trái hàng 3 (Mão), Nhâm góc dưới-trái (Dần), Tân gạch chéo hàng dưới cột 3 (Tý), Canh gạch chéo góc dưới-phải (Hợi). Vị trí 10 can giống hệt sơ đồ Tập 1 tr.27.',
                  bangDoMat=b_so_do, sha256NguonGoc=SHA(pdf2), rawNguonGoc=REL + pdf2, trang='Tập 2 tr.94 in (PDF tr.39)')]
    trich += [s2, s3, s4]
    rel = D4 + 'lyso.vn/luu-nien-van-tinh-t115327.txt'; t = T(rel); url = 'https://lyso.vn/xem-tu-vi/luu-nien-van-tinh-t115327.html'
    s5, d5 = cut(t, 'Lưu niên văn tinh:', 'mới được hưởng lộc của Lưu Niên Văn Tinh.'); s6, d6 = one(t, 'LNVT là một sao nhỏ chỉ về ưu đãi học vấn thường an cùng sao thiên trù! Luôn đứng trước lộc tồn hai cung.')
    b_ly = {'Giáp': 'Tỵ'}
    b_ly.update({m.group(1): m.group(2) for m in re.finditer(r'- (Bính|Đinh|Mậu|Kỷ|Nhâm|Quý) \([^)]*\) Lưu Niên Văn Tinh ở (Tý|Sửu|Dần|Mão|Thìn|Tỵ|Ngọ|Mùi|Thân|Dậu|Tuất|Hợi)', s5)}); assert len(b_ly) == 7, b_ly
    nguon += [N(rel, s5, d5, 'trang web tiếng Việt (trích lại y nguyên đoạn Tử Vi Giảng Minh)', 'lyso.vn diễn đàn《Lưu niên văn tình!》— bài đăng 22:00 01/12/20 (chephoarong), 「Trích dẫn sách cho bạn」', url, ngayTai('lyso.vn', 'luu-nien-van-tinh'), bangGiaiMa=b_ly),
              N(rel, s6, d6, 'trang web tiếng Việt (câu của người đăng)', 'lyso.vn — câu đầu bài (「LNVT là một sao nhỏ… luôn đứng trước lộc tồn hai cung」)', url, ngayTai('lyso.vn', 'luu-nien-van-tinh'))]; trich += [s5, s6]
    rel = D4 + 'archive.today/_fetch-log.txt'; t = T(rel)
    rows = [r for r in t.split('\n') if r and not r.startswith('url\t')]
    arcs = [N(rel, r, str(line1(t, t.index(r))), 'nhật ký tải (bằng chứng đã thử)', f'archive.ph (archive.today) — HTTP {r.split(chr(9))[2]} (không có snapshot)',
             r.split('\t')[0], next(x for x in r.split('\t') if re.match(r'\d{4}-\d{2}-\d{2} ', x)), trichDoan=f'{i + 1}/{len(rows)}') for i, r in enumerate(rows)]
    bang = {'NGUON_DAU_ungVien_thangpham': {'bang': b_tp, 'ghiChu': 'ứng viên bảng chữ (đợt 3); bảng ảnh gốc đã chết', 'soVoiNguonDau': cmp(C1_DAU, b_tp)},
            'tuViGiangMinh_tap1_p27_soDo_docMat': {'bang': b_so_do, 'soVoiNguonDau': cmp(C1_DAU, b_so_do), 'nguonTrich': 'ảnh — đọc bằng mắt, có thể sai'},
            'tuViGiangMinh_tap2_p94_chu': {'bang': b_gm, 'soVoiNguonDau': cmp(C1_DAU, b_gm), 'nguonTrich': 'chữ PDF (pdftotext)'},
            'lyso.vn_trichLai': {'bang': b_ly, 'soVoiNguonDau': cmp(C1_DAU, b_ly)}}
    return {'ten': 'Lưu niên Văn Tinh (Tử Vi) — an theo can', 'trangThai': 'có nguồn thứ hai — LỆCH ở ô Nhâm (thangpham: Dậu; Tử Vi Giảng Minh: Dần); 9/10 khớp', 'trich': trich, 'nguon': nguon + arcs,
            'bang': bang, 'soVoiNguonDau': {'Giảng Minh Tập 1 sơ đồ (đọc mắt, 10 can)': cmp(C1_DAU, b_so_do), 'Giảng Minh Tập 2 chữ (7 can)': cmp(C1_DAU, b_gm), 'lyso.vn (7 can)': cmp(C1_DAU, b_ly)},
            'daThu': ['archive.ph/newest/<url ảnh an-luu-nien-van-tinh.png> → HTTP 404 (không có snapshot); archive.ph/newest/<Bài 10 hocvienlyso> → 404; archive.ph/newest/<Bài 10 tuvisaigon> → 404 (nhật ký raw/nguon-dot4/archive.today/_fetch-log.txt).',
                      'Công cụ tìm ảnh (truy vấn 「an-luu-nien-van-tinh hocvienlyso」, gl=vn) → không có ảnh nào của bảng; Wayback không dò lại (đợt 3 đã 429/timeout — dừng site).',
                      'WebSearch tiếng Việt 「"Lưu niên Văn Tinh" an sao Giáp Tỵ Ất Ngọ …」 → lyso.vn t115327 (đã tải) + 1 bài Facebook (không tải được).',
                      'WebSearch tiếng Việt 「"Lưu Niên Văn Tinh" "Lộc Tồn thứ hai" …」 → nguồn gốc là giáo trình Tử Vi Giảng Minh (PDF trên tuvilyso.net) — đã tải 2 tập; các trích lại trên lyso.vn t22102, Facebook, Scribd không tải thêm.',
                      'WebSearch tiếng Trung 流年文星 → chỉ ra 流昌流曲 (安流昌流曲诀: 流昌起巳位，甲乙顺流去) — KHÔNG phải bảng này; cổ thư Wikisource đã grep ở đợt 3 (0 hit).'],
            'ghiChu': 'Bảng chữ ứng viên thangpham (Giáp Tỵ, Ất Ngọ, Bính Thân, Đinh Dậu, Mậu Thân, Kỷ Dậu, Canh Hợi, Tân Tý, Nhâm Dậu, Quý Mão) được Tử Vi Giảng Minh (Vũ Tiến Phúc, PDF 2004) xác nhận 9/10 ô (đọc sơ đồ bằng mắt ở Tập 1 tr.27; 7 can có chữ kèm ở Tập 2 tr.94: Giáp→Tỵ, Bính→Thân, Đinh→Dậu, Mậu→Thân, Kỷ→Dậu, Nhâm→Dần, Quý→Mão). LỆCH duy nhất: ô Nhâm — thangpham ghi Dậu, Giảng Minh ghi Dần (cả sơ đồ lẫn chữ 「Nhâm (Dần, Ngọ, Tuất): Lưu Niên Văn Tinh ở Dần」). Vị trí chi của sơ đồ đọc theo bố cục 12 cung đã xác nhận bằng 3 sơ đồ khác (Thiên Quan, Thiên Phúc, Thiên Trù; Lộc Tồn ở Tập 2) trên cùng trang — vẫn là đọc ảnh, có thể sai. lyso.vn trích lại y nguyên đoạn Giảng Minh (không độc lập).'}

# ================================================================= C2 — THIÊN QUAN / THIÊN PHÚC / THIÊN TRÙ (Tử Vi, theo can năm)
def muc_c2():
    t = T(OLD['abnewdu'][0]); s_hdr, d_hdr = one(t, '13、安生年干系诸星：以下天干均为出生年的天干，地支即为星曜所在地支宫。')
    s_q, d_q = ln(t, 160); s_p, d_p = ln(t, 161); assert s_q.startswith('安天官星') and s_p.startswith('安天福星')
    b_q = decode_pairs(s_q, r'(' + CAN_RE + r')年在(' + CHI_RE + '|戍)'); b_p = decode_pairs(s_p, r'(' + CAN_RE + r')年在(' + CHI_RE + '|戍)'); assert len(b_q) == 10 and len(b_p) == 10
    tn = T(OLD['ncc'][0]); s_nq, d_nq = cut(tn, '安天官天福貴人訣：', '壬犬馬癸馬蛇游」'); s_nt, d_nt = cut(tn, '安天廚訣：', '壬雞癸豬堂」')
    tf = T(OLD['fush3084'][0]); s_fq, d_fq = cut(tf, '安天官天福貴人', '壬犬馬癸馬蛇遊。'); s_ft, d_ft = cut(tf, '安天廚', '壬雞癸豬堂。')
    vq = lambda s: decode_stem_animals(re.search(r'甲喜羊雞.*?癸馬蛇[游遊]', s.replace('\n', '')).group(0))
    vt = lambda s: decode_stem_animals(re.sub(r'食|從|於|得|口|方|房|頭上|堂', '', re.search(r'甲丁食蛇口.*?壬雞癸豬堂', s.replace('\n', '')).group(0)))
    an_n, an_f, th_n, th_f = vq(s_nq), vq(s_fq), vt(s_nt), vt(s_ft)
    for d in (an_n, an_f, th_n, th_f): assert len(d) == 10, d
    q1 = lambda d: {k: v[0] for k, v in d.items()}; p2 = lambda d: {k: (v[1] if len(v) > 1 else v[0]) for k, v in d.items()}; t1 = lambda d: {k: v[0] for k, v in d.items()}
    tp = T(OLD['thangpham'][0]); rows = {}
    for n_, name in ((816, 'Thiên Quan'), (818, 'Thiên Phúc'), (820, 'Thiên Trù')):
        s, d_ = ln(tp, n_); assert s.startswith(f'| {name} |'); rows[name] = (s, d_, dict(zip(CANS, re.findall(ZRE, s))))
    ta = T(D4 + 'aihuyenhoc.com/sao-thien-quan-thien-phuc.txt'); hdr_a, d_ha = one(ta, '| Can năm | Thiên Quan | Thiên Phúc | Thiên Khôi | Thiên Việt | Lộc Tồn |')
    b_aq = {m.group(1): m.group(2) for m in re.finditer(r'\| (Giáp|Ất|Bính|Đinh|Mậu|Kỷ|Canh|Tân|Nhâm|Quý) \| (Tý|Sửu|Dần|Mão|Thìn|Tỵ|Ngọ|Mùi|Thân|Dậu|Tuất|Hợi) \| (Tý|Sửu|Dần|Mão|Thìn|Tỵ|Ngọ|Mùi|Thân|Dậu|Tuất|Hợi) \|', ta)}
    b_ap = {m.group(1): m.group(3) for m in re.finditer(r'\| (Giáp|Ất|Bính|Đinh|Mậu|Kỷ|Canh|Tân|Nhâm|Quý) \| (Tý|Sửu|Dần|Mão|Thìn|Tỵ|Ngọ|Mùi|Thân|Dậu|Tuất|Hợi) \| (Tý|Sửu|Dần|Mão|Thìn|Tỵ|Ngọ|Mùi|Thân|Dậu|Tuất|Hợi) \|', ta)}
    va, d_va = one(ta, 'Bài vè người học tử vi Việt hay đọc cho Thiên Quan: Giáp ở Dê (Mùi), Ất ở Rồng (Thìn), Bính ở Rắn (Tỵ), Đinh ở Hổ (Dần), Mậu ở Thỏ (Mão), Kỷ ở Gà (Dậu), Canh ở Lợn (Hợi), Tân ở Gà, Nhâm ở Chó (Tuất), Quý ở Ngựa (Ngọ). Thiên Phúc thì Giáp Dậu, Ất Thân, Bính Tý, Đinh Hợi, Mậu Mão, Kỷ Dần, Canh Ngọ, Tân Tỵ, Nhâm Ngọ, Quý Tỵ.')
    b_vq, ghi_vq = {}, []
    for m in re.finditer(VRE + r' ở (Dê|Rồng|Rắn|Hổ|Thỏ|Gà|Lợn|Chó|Ngựa)(?: \((' + ZRE[1:] + ')?', va.split('Thiên Phúc thì')[0]):
        b_vq[m.group(1)] = VN_ANIMAL[m.group(2)]
        if m.group(3): assert m.group(3) == VN_ANIMAL[m.group(2)], m.group(0)
        else: ghi_vq.append(f'「{m.group(0)}」: nguồn không ghi chi trong ngoặc, lấy theo con vật ({VN_ANIMAL[m.group(2)]})')
    b_vp = {m.group(1): m.group(2) for m in re.finditer(VRE + r' ' + ZRE, va.split('Thiên Phúc thì')[1])}
    assert len(b_vq) == 10 and len(b_vp) == 10
    fu = T(D4 + 'fushantang.com/1012c-j3010-lun-mingli-shensha.big5.txt'); url_fu = 'http://www.fushantang.com/1012/1012c/j3010.html'
    s_fu, d_fu = cut(fu, '神煞查法對照表-以年幹為主', '16 歲幹合 己 庚 辛 壬 癸 甲 乙 丙 丁 戊')
    r = {n_: [hv(x) for x in re.findall(CHI_RE + '|醜', L(fu, k).split(' ', 2)[2])] for n_, k in (('07 天廚', 1951), ('12 天福', 1956), ('13 天官', 1957))}
    b_ftu = dict(zip(CANS, r['07 天廚'])); b_fp = dict(zip(CANS, r['12 天福'])); b_fq = dict(zip(CANS, r['13 天官'])); assert all(len(v) == 10 for v in (b_ftu, b_fp, b_fq))
    # cổ thư Wikisource đã lưu (đợt 2): grep 天官/天福/天厨 → không có bảng an
    common = {'nguon': [
        NG('abnewdu', s_hdr, d_hdr, 'trang web tiếng Trung hiện đại (đợt 3 tải)', '国学典籍网 ab.newdu.com — câu dẫn: 「以下天干均为出生年的天干」 (neo = can NĂM)'),
        NG('ncc', s_nq, d_nq, 'trang web tiếng Trung hiện đại (đợt 2 tải)', 'ncc.com.tw 紫微教學 安星訣 — 安天官天福貴人訣 (口诀 ghép 2 sao; không ghi rõ con vật nào là 天官/天福)'),
        NG('fush3084', s_fq, d_fq, 'trang web tiếng Trung hiện đại (đợt 2 tải)', '福山堂 安星訣 — 安天官天福貴人 (cùng口诀, chữ 「遊」)'),
        N(D4 + 'aihuyenhoc.com/sao-thien-quan-thien-phuc.txt', hdr_a, d_ha, 'trang web tiếng Việt hiện đại', 'aihuyenhoc.com《Thiên Quan, Thiên Phúc: hai quý tinh theo can năm sinh…》— dòng tiêu đề bảng 「Can năm | Thiên Quan | Thiên Phúc | …」', 'https://aihuyenhoc.com/sao-thien-quan-thien-phuc', ngayTai('aihuyenhoc.com', 'sao-thien-quan-thien-phuc')),
        N(D4 + 'fushantang.com/1012c-j3010-lun-mingli-shensha.big5.txt', s_fu, d_fu, 'trang web tiếng Trung hiện đại (bảng đối chiếu TỨ TRỤ; giải mã Big5 bằng extract_as.py)', '福山堂 論命理神煞 — 神煞查法對照表 以年幹為主 (dòng 07 天廚, 12 天福, 13 天官)', url_fu, ngayTai('fushantang.com', '1012c-j3010'))],
        'ghiChuChung': 'Bảng đã nạp trong sao-tap-quy.json (an theo can năm, nguồn iztro + khẩu quyết Toàn Tập §35–36; bảng ảnh Bài 10 đã chết). Cổ thư Wikisource đã lưu (紫微斗數全書 c1–3, 紫微斗數 全集) grep 天官 = 0 hit; 天福 22 hit nhưng chỉ là miêu tả sao (「天福 象陽屬土申卯」, 「天福申卯作才郎」), 天廚 1 hit (văn xuôi) — KHÔNG có bảng an theo can.'}
    def star(name, dau, trich, extra_nguon, bang, so, ghiChu, trangThai):
        return {'ten': name, 'trangThai': trangThai, 'trich': trich, 'nguon': common['nguon'] + extra_nguon, 'bang': bang, 'soVoiNguonDau': so, 'ghiChu': ghiChu, 'ghiChuChung': common['ghiChuChung']}
    return {
      'thienQuan': star('Thiên Quan 天官 (Tử Vi) — can năm → chi', C2_Q,
          [s_q, s_nq, s_fq, rows['Thiên Quan'][0], va],
          [NG('abnewdu', s_q, d_q, 'trang web tiếng Trung hiện đại (đợt 3 tải)', '国学典籍网 ab.newdu.com — 安天官星：甲年在未，乙年在辰，…癸年在午。'),
           NG('thangpham', rows['Thiên Quan'][0], rows['Thiên Quan'][1], 'trang web tiếng Việt (đợt 3 tải)', 'thangpham.free.fr — bảng An Sao Theo Thiên Can Tuổi, dòng Thiên Quan', bangGiaiMa=rows['Thiên Quan'][2]),
           N(D4 + 'aihuyenhoc.com/sao-thien-quan-thien-phuc.txt', va, d_va, 'trang web tiếng Việt hiện đại', 'aihuyenhoc.com — 「Bài vè」 Thiên Quan (Giáp ở Dê (Mùi) …) và Thiên Phúc', 'https://aihuyenhoc.com/sao-thien-quan-thien-phuc', ngayTai('aihuyenhoc.com', 'sao-thien-quan-thien-phuc'), bangGiaiMa={'Thiên Quan (bài vè)': b_vq, 'Thiên Phúc (bài vè)': b_vp},
                    ghiChu='; '.join(ghi_vq) or 'mỗi can đều có chi trong ngoặc')],
          {'abnewdu_安天官星_X年在Y': {'bang': b_q, 'neo': 'can NĂM (「X年在Y」)', 'soVoiNguonDau': cmp(C2_Q, b_q)},
           'ncc_安星訣_conVatThu1': {'bang': q1(an_n), 'ghiChu': 'con vật THỨ NHẤT của mỗi can;口诀 không ghi con nào là 天官 — thứ tự lấy theo đối chiếu với ab.newdu', 'soVoiNguonDau': cmp(C2_Q, q1(an_n))},
           'fushantang_安星訣_conVatThu1': {'bang': q1(an_f), 'ghiChu': 'như trên (bản chữ 「遊」)', 'soVoiNguonDau': cmp(C2_Q, q1(an_f))},
           'thangpham_dongThienQuan': {'bang': rows['Thiên Quan'][2], 'soVoiNguonDau': cmp(C2_Q, rows['Thiên Quan'][2])},
           'aihuyenhoc_bangCanNam': {'bang': b_aq, 'neo': '「Can năm」', 'soVoiNguonDau': cmp(C2_Q, b_aq)},
           'aihuyenhoc_baiVe': {'bang': b_vq, 'soVoiNguonDau': cmp(C2_Q, b_vq)},
           'fushantang_tuTru_bang以年幹為主_dòng13_天官': {'bang': b_fq, 'ghiChu': 'bảng TỨ TRỤ của 福山堂 (cùng trang nói tứ trụ) cũng có dòng 天官 bằng đúng bảng Tử Vi', 'soVoiNguonDau': cmp(C2_Q, b_fq)},
           'tuViGiangMinh_tap1_p26_soDo_docMat': {'bang': {'Giáp': 'Mùi', 'Ất': 'Thìn', 'Bính': 'Tỵ', 'Đinh': 'Dần', 'Mậu': 'Mão', 'Kỷ': 'Dậu', 'Canh': 'Hợi', 'Tân': 'Dậu', 'Nhâm': 'Tuất', 'Quý': 'Ngọ'}, 'nguonTrich': 'ảnh — đọc bằng mắt, có thể sai (xem mucTieu.C1: ảnh render-tap1-pdfp27-27.png)', 'soVoiNguonDau': cmp(C2_Q, {'Giáp': 'Mùi', 'Ất': 'Thìn', 'Bính': 'Tỵ', 'Đinh': 'Dần', 'Mậu': 'Mão', 'Kỷ': 'Dậu', 'Canh': 'Hợi', 'Tân': 'Dậu', 'Nhâm': 'Tuất', 'Quý': 'Ngọ'})}},
          {'ab.newdu (bảng chữ, X年在Y)': cmp(C2_Q, b_q), 'ncc 安星訣 (con 1)': cmp(C2_Q, q1(an_n)), '福山堂 安星訣 (con 1)': cmp(C2_Q, q1(an_f)), 'thangpham': cmp(C2_Q, rows['Thiên Quan'][2]), 'aihuyenhoc (bảng + bài vè)': cmp(C2_Q, b_aq), '福山堂 tứ trụ bảng 天官': cmp(C2_Q, b_fq)},
          'Bảng đã nạp: Giáp Mùi, Ất Thìn, Bính Tỵ, Đinh Dần, Mậu Mão, Kỷ Dậu, Canh Hợi, Tân Dậu, Nhâm Tuất, Quý Ngọ — khớp 10/10 ở mọi nguồn chữ (Trung + Việt).', 'có nguồn thứ hai — khớp'),
      'thienPhuc': star('Thiên Phúc 天福 (Tử Vi) — can năm → chi', C2_P,
          [s_p, s_nq, s_fq, rows['Thiên Phúc'][0], va],
          [NG('abnewdu', s_p, d_p, 'trang web tiếng Trung hiện đại (đợt 3 tải)', '国学典籍网 ab.newdu.com — 安天福星：甲年在酉，乙年在申，…癸年在巳。'),
           NG('thangpham', rows['Thiên Phúc'][0], rows['Thiên Phúc'][1], 'trang web tiếng Việt (đợt 3 tải)', 'thangpham.free.fr — bảng An Sao Theo Thiên Can Tuổi, dòng Thiên Phúc', bangGiaiMa=rows['Thiên Phúc'][2]),
           N(D4 + 'aihuyenhoc.com/sao-thien-quan-thien-phuc.txt', va, d_va, 'trang web tiếng Việt hiện đại', 'aihuyenhoc.com — 「Bài vè」 Thiên Phúc (Giáp Dậu, Ất Thân …)', 'https://aihuyenhoc.com/sao-thien-quan-thien-phuc', ngayTai('aihuyenhoc.com', 'sao-thien-quan-thien-phuc'), bangGiaiMa={'Thiên Phúc (bài vè)': b_vp})],
          {'abnewdu_安天福星_X年在Y': {'bang': b_p, 'neo': 'can NĂM (「X年在Y」)', 'soVoiNguonDau': cmp(C2_P, b_p)},
           'ncc_安星訣_conVatThu2': {'bang': p2(an_n), 'ghiChu': 'con vật THỨ HAI của mỗi can (Mậu chỉ có 「玉兔」 → Mão cho cả hai sao); thứ tự lấy theo đối chiếu với ab.newdu', 'soVoiNguonDau': cmp(C2_P, p2(an_n))},
           'fushantang_安星訣_conVatThu2': {'bang': p2(an_f), 'soVoiNguonDau': cmp(C2_P, p2(an_f))},
           'thangpham_dongThienPhuc': {'bang': rows['Thiên Phúc'][2], 'soVoiNguonDau': cmp(C2_P, rows['Thiên Phúc'][2])},
           'aihuyenhoc_bangCanNam': {'bang': b_ap, 'soVoiNguonDau': cmp(C2_P, b_ap)},
           'aihuyenhoc_baiVe': {'bang': b_vp, 'soVoiNguonDau': cmp(C2_P, b_vp)},
           'fushantang_tuTru_bang以年幹為主_dòng12_天福': {'bang': b_fp, 'ghiChu': 'bảng TỨ TRỤ của 福山堂 — dòng 天福 bằng đúng bảng Thiên Phúc Tử Vi', 'soVoiNguonDau': cmp(C2_P, b_fp)},
           'tuViGiangMinh_tap1_p26_soDo_docMat': {'bang': {'Giáp': 'Dậu', 'Ất': 'Thân', 'Bính': 'Tý', 'Đinh': 'Hợi', 'Mậu': 'Mão', 'Kỷ': 'Dần', 'Canh': 'Ngọ', 'Tân': 'Tỵ', 'Nhâm': 'Ngọ', 'Quý': 'Tỵ'}, 'nguonTrich': 'ảnh — đọc bằng mắt, có thể sai (xem mucTieu.C1)', 'soVoiNguonDau': cmp(C2_P, {'Giáp': 'Dậu', 'Ất': 'Thân', 'Bính': 'Tý', 'Đinh': 'Hợi', 'Mậu': 'Mão', 'Kỷ': 'Dần', 'Canh': 'Ngọ', 'Tân': 'Tỵ', 'Nhâm': 'Ngọ', 'Quý': 'Tỵ'})}},
          {'ab.newdu (bảng chữ)': cmp(C2_P, b_p), 'ncc 安星訣 (con 2)': cmp(C2_P, p2(an_n)), '福山堂 安星訣 (con 2)': cmp(C2_P, p2(an_f)), 'thangpham': cmp(C2_P, rows['Thiên Phúc'][2]), 'aihuyenhoc (bảng + bài vè)': cmp(C2_P, b_ap), '福山堂 tứ trụ bảng 天福': cmp(C2_P, b_fp)},
          'Bảng đã nạp: Giáp Dậu, Ất Thân, Bính Tý, Đinh Hợi, Mậu Mão, Kỷ Dần, Canh Ngọ, Tân Tỵ, Nhâm Ngọ, Quý Tỵ — khớp 10/10 ở mọi nguồn chữ. Lưu ý: trong truyền tứ trụ (A1) bảng này được gọi là 天福/天福貴人.', 'có nguồn thứ hai — khớp'),
      'thienTru': star('Thiên Trù 天厨 (Tử Vi) — can năm → chi', C2_T,
          [s_nt, s_ft, rows['Thiên Trù'][0]],
          [NG('ncc', s_nt, d_nt, 'trang web tiếng Trung hiện đại (đợt 2 tải)', 'ncc.com.tw 安星訣 — 安天廚訣: 甲丁食蛇口　乙戊辛馬方　丙從鼠口得　己食於猴房　庚食虎頭上　壬雞癸豬堂', bangGiaiMa=t1(th_n)),
           NG('fush3084', s_ft, d_ft, 'trang web tiếng Trung hiện đại (đợt 2 tải)', '福山堂 安星訣 — 安天廚 (cùng口诀: 甲丁食蛇口，乙戊辛馬方。丙從鼠口得，己食于猴房。庚食虎頭上，壬雞癸豬堂。)', bangGiaiMa=t1(th_f)),
           NG('thangpham', rows['Thiên Trù'][0], rows['Thiên Trù'][1], 'trang web tiếng Việt (đợt 3 tải) — LỆCH 1 ô', 'thangpham.free.fr — bảng An Sao Theo Thiên Can Tuổi, dòng Thiên Trù (Quý → Tuất)', bangGiaiMa=rows['Thiên Trù'][2])],
          {'ncc_安天廚訣': {'bang': t1(th_n), 'soVoiNguonDau': cmp(C2_T, t1(th_n))},
           'fushantang_安星訣_安天廚': {'bang': t1(th_f), 'soVoiNguonDau': cmp(C2_T, t1(th_f))},
           'thangpham_dongThienTru_LECH_Quy': {'bang': rows['Thiên Trù'][2], 'soVoiNguonDau': cmp(C2_T, rows['Thiên Trù'][2])},
           'fushantang_tuTru_bang以年幹為主_dòng07_天廚': {'bang': b_ftu, 'ghiChu': 'bảng TỨ TRỤ của 福山堂 — dòng 07 天廚 bằng đúng bảng Thiên Trù Tử Vi', 'soVoiNguonDau': cmp(C2_T, b_ftu)},
           'tuViGiangMinh_tap1_p27_soDo_docMat': {'bang': {'Giáp': 'Tỵ', 'Ất': 'Ngọ', 'Bính': 'Tý', 'Đinh': 'Tỵ', 'Mậu': 'Ngọ', 'Kỷ': 'Thân', 'Canh': 'Dần', 'Tân': 'Ngọ', 'Nhâm': 'Dậu', 'Quý': 'Hợi'}, 'nguonTrich': 'ảnh — đọc bằng mắt, có thể sai (xem mucTieu.C1: ảnh render-tap1-pdfp28-28.png, sơ đồ THIÊN TRÙ ngay trên sơ đồ Văn Tinh)', 'soVoiNguonDau': cmp(C2_T, {'Giáp': 'Tỵ', 'Ất': 'Ngọ', 'Bính': 'Tý', 'Đinh': 'Tỵ', 'Mậu': 'Ngọ', 'Kỷ': 'Thân', 'Canh': 'Dần', 'Tân': 'Ngọ', 'Nhâm': 'Dậu', 'Quý': 'Hợi'})}},
          {'ncc 安天廚訣': cmp(C2_T, t1(th_n)), '福山堂 安天廚': cmp(C2_T, t1(th_f)), '福山堂 tứ trụ bảng 天廚': cmp(C2_T, b_ftu), 'LỆCH thangpham (Quý → Tuất)': cmp(C2_T, rows['Thiên Trù'][2])},
          'Bảng đã nạp (iztro + ví dụ giáo trình 「Kỷ Hợi an Thiên Trù ở cung Thân」): Giáp Tỵ, Ất Ngọ, Bính Tý, Đinh Tỵ, Mậu Ngọ, Kỷ Thân, Canh Dần, Tân Ngọ, Nhâm Dậu, Quý Hợi — khớp 10/10 với口诀 ncc/福山堂 (甲丁食蛇口…) và bảng tứ trụ 福山堂. NGUỒN LỆCH: thangpham ghi Quý → Tuất (thay vì Hợi); ghi hết, không chọn thay. Giải nghĩa口诀: mỗi can 「食」 ở một con vật = nơi an sao (甲丁→蛇 Tỵ, 乙戊辛→馬 Ngọ, 丙→鼠 Tý, 己→猴 Thân, 庚→虎 Dần, 壬→雞 Dậu, 癸→豬 Hợi).', 'có nguồn thứ hai — khớp (một nguồn Việt LỆCH ô Quý)')}

# ================================================================= D — 29 thần sát mức "chỉ cổ thư": quét trang tổng hợp hiện đại
def muc_d():
    sats = [('Nguyệt Không', '月空', ['月空', '月空']), ('Văn Xương Quý', '文昌貴', ['文昌貴', '文昌贵', '文昌贵人']), ('Văn Tinh Quý', '文星貴', ['文星貴', '文星贵', '文星贵人']),
            ('Thiên Ấn Quý', '天印貴', ['天印貴', '天印贵', '天印贵人']), ('Nhật Quý', '日貴', ['日貴', '日贵']), ('Nhật Đức', '日德', ['日德']),
            ('Bát Chuyên', '八專', ['八專', '八专']), ('Cửu Xú', '九丑', ['九丑', '九醜']), ('Cô Loan Quá Xước', '孤鸞寡鵲煞', ['孤鸞寡鵲', '孤鸾寡鹊', '孤鸞寡鵠', '孤鸾寡鹄', '孤鸞煞', '孤鸾煞', '孤鸞', '孤鸾']),
            ('Âm Dương Sát', '陰陽煞', ['陰陽煞', '阴阳煞']), ('Tự Võng Sát', '自縊煞', ['自縊煞', '自缢煞']), ('Thiên Hình Sát', '天刑煞', ['天刑煞']),
            ('Quá Kiếm Sát', '掛劍煞', ['掛劍煞', '挂剑煞']), ('Nhật Nhẫn', '日刃', ['日刃']), ('Lôi Đình Sát', '雷霆煞', ['雷霆煞']), ('Thiên Đồ Sát', '天屠煞', ['天屠煞']),
            ('Trạch Mộ Sát', '宅墓煞', ['宅墓煞']), ('Loại Tài Sát (U Vi Sát)', '类财煞 幽微煞', ['类财煞', '類財煞', '幽微煞']), ('Tài Hội Sát', '财会煞', ['财会煞', '財會煞']),
            ('Tam Công Sát', '三公煞', ['三公煞']), ('Kho Đầu Quỷ (Hiên Xa Sát)', '库头鬼 轩车煞', ['库头鬼', '庫頭鬼', '轩车煞', '軒車煞']), ('Kho Đầu Tài', '库头财', ['库头财', '庫頭財']),
            ('Mộ Sát', '墓煞', ['墓煞']), ('Phan An', '攀鞍', ['攀鞍']), ('Thiên Hỏa Sát', '天火煞', ['天火煞']), ('Dự Sát', '誉煞', ['誉煞', '譽煞']),
            ('Ám Kim Đức Sát', '暗金的煞', ['暗金的煞', '暗金的杀']), ('Chính Ấn (thần sát)', '正印', ['正印']), ('Từ Quán', '詞館', ['詞館', '词馆'])]
    pages = [('zhuxingsheng.com 神煞查法总表与起法口诀 (传习子平; quét HTML gốc — một phần bảng nằm trong JS)', OLD['zxhtml'][3], OLD['zxhtml'][0], 'trang web tiếng Trung hiện đại (tứ trụ)', OLD['zxhtml'][1]),
             ('福山堂 論命理神煞 (bảng đối chiếu 以年幹/年支/納音/月支/日幹/日支; giải mã Big5)', 'http://www.fushantang.com/1012/1012c/j3010.html', D4 + 'fushantang.com/1012c-j3010-lun-mingli-shensha.big5.txt', 'trang web tiếng Trung hiện đại (tứ trụ)', ngayTai('fushantang.com', '1012c-j3010')),
             ('Phong Thủy Tường Minh — Tổng hợp thần sát trạch nhật thường dùng', OLD['ptmtonghop'][3], OLD['ptmtonghop'][0], 'trang web tiếng Việt hiện đại (trạch nhật)', OLD['ptmtonghop'][1]),
             ('lishirenwu.com 三命通会 总论诸神煞 (bản sao cổ thư, quét HTML gốc)', OLD['lishirenwu'][3], OLD['lishirenwu'][0], 'trang web tiếng Trung (bản sao cổ thư 三命通會)', OLD['lishirenwu'][1]),
             ('kaigold.vn Thần Sát Của Tứ Trụ', 'https://kaigold.vn/than-sat-cua-tu-tru/', D4 + 'kaigold.vn/than-sat-cua-tu-tru.txt', 'trang web tiếng Việt hiện đại (tứ trụ; bảng tra nhanh nằm trong ảnh)', ngayTai('kaigold.vn', 'than-sat-cua-tu-tru')),
             ('thayungkhiem.vn các thần sát tứ trụ', OLD['zk52'][3], OLD['zk52'][0], 'trang web tiếng Việt hiện đại (tứ trụ)', OLD['zk52'][1])]
    out = []
    for ten, han, hans in sats:
        row = {'ten': ten, 'tenHan': han, 'trang': []}
        for pten, url, rel, loai, _ngay in pages:
            t = T(rel); n_h = sum(t.count(h) for h in hans); n_v = vcount(t, ten.split(' (')[0])
            row['trang'].append({'ten': pten, 'url': url, 'raw': REL + rel, 'loai': loai, 'soLan': n_h + n_v, 'coKhong': 'có' if (n_h + n_v) else 'không'})
        row['tongSoTrangCo'] = sum(1 for x in row['trang'] if x['coKhong'] == 'có')
        out.append(row)
    nguon = [{'loai': loai, 'ten': pten, 'url': url, 'raw': REL + rel, 'dong': None, 'sha256': SHA(rel), 'ngayTai': ngay, 'revid': None, 'trich': None,
              'nguonTrich': 'mục D KHÔNG cắt trích (brief: chỉ ghi nhận coKhong + url); raw là trang đã tải, sha256 kiểm lại bởi verify_dot4.py'}
             for pten, url, rel, loai, ngay in pages]
    n_co = sum(1 for r in out if r['tongSoTrangCo']); n_0 = sum(1 for r in out if not r['tongSoTrangCo'])
    ghi = 'Chỉ GHI NHẬN (theo brief): quét chuỗi tên Hán (giản + phồn) và tên Việt trong 6 trang tổng hợp đã tải (4 hiện đại + 1 bản sao cổ thư + 1 trang trạch nhật); đếm số lần xuất hiện, KHÔNG cắt bảng, KHÔNG kết luận bảng đúng/sai. 「có」 = tên xuất hiện ít nhất 1 lần (có thể chỉ trong danh sách, không kèm bảng). tenHan lấy từ packages/engine/data/rules/than-sat.json (chỉ đọc). Danh sách brief ghi 33 nhưng liệt kê 29 tên — quét đủ 29 tên liệt kê. zhuxingsheng và lishirenwu quét trên HTML gốc vì bản .txt đợt 3 chỉ trích được một phần.'
    return {'ten': 'D — 29 thần sát mức "chỉ cổ thư": quét ghi nhận trên trang tổng hợp hiện đại',
            'trangThai': f'đã quét {len(sats)} sat trên {len(pages)} trang — {n_co} sat thấy tên ở ≥1 trang, {n_0} sat không thấy ở trang nào (chỉ ghi nhận, không đối chiếu bảng)',
            'trich': None, 'nguon': nguon, 'bang': out, 'soVoiNguonDau': None, 'daThu': None, 'ghiChu': ghi, 'soTrangQuet': len(pages)}
def vcount(t, name):
    tn = vnorm(t); nn = vnorm(name); return tn.count(nn)
def vnorm(s):
    s = unicodedata.normalize('NFD', s); s = ''.join(c for c in s if unicodedata.category(c) != 'Mn'); return s.lower().replace('đ', 'd')

# ================================================================= danh mục file tải trong đợt 4 (từ _fetch-log.txt) + site đã dừng
def giao_trinh():
    out, loi = [], []
    base = os.path.join(RAW, D4)
    for root, dirs, files in sorted(os.walk(base)):
        if '_fetch-log.txt' not in files: continue
        dom = os.path.relpath(root, base)
        for row in open(os.path.join(root, '_fetch-log.txt'), encoding='utf-8'):
            row = row.rstrip('\n')
            if not row or row.startswith('url\tfile\thttp') or row.startswith('url\ttitle\trevid'): continue
            if row.startswith('url='):
                kv = dict(p.split('=', 1) for p in row.split('\t') if '=' in p)
                fnames = [kv['wiki']] if 'wiki' in kv else [kv['file']]
                for fn in fnames:
                    rel = D4 + dom + '/' + fn
                    out.append({'ten': fn, 'url': kv['url'], 'raw': REL + rel, 'sha256': SHA(rel), 'ngayTai': kv.get('ngay_tai', ''), 'http': kv.get('http'), 'revid': kv.get('revid'),
                                'loai': 'wikitext Wikisource (MediaWiki API, đợt 4)', 'trangThai': 'đã tải', 'tenTrang': kv.get('title'), 'ghiChu': 'file .api.json kèm theo (nguyên văn API) cùng sha256 trong _fetch-log.txt'})
                api = D4 + dom + '/' + (kv.get('file') or '')
                if kv.get('file') and os.path.exists(os.path.join(RAW, api)):
                    out.append({'ten': kv['file'], 'url': kv['url'], 'raw': REL + api, 'sha256': SHA(api), 'ngayTai': kv.get('ngay_tai', ''), 'http': kv.get('http'), 'revid': kv.get('revid'), 'loai': 'JSON API Wikisource (nguyên văn)', 'trangThai': 'đã tải', 'tenTrang': kv.get('title')})
            else:
                c = row.split('\t'); url, fn, http = c[0], c[1], c[2]
                ts = next((x for x in c if re.search(r'\+\d{4}$', x)), '')
                if re.search(r'[\u4e00-\u9fff]', fn) and len(c) >= 10:      # dạng fetch_wiki_render.py: url title revid http bytes_json sha_json file_json file_html sha_html ngay_tai
                    for f_, loai_ in ((c[6], 'JSON API Wikisource action=parse (nguyên văn, có revid)'), (c[7], 'HTML dựng Wikisource action=parse (đợt 4)')):
                        rel = D4 + dom + '/' + f_
                        if not os.path.exists(os.path.join(RAW, rel)): continue
                        out.append({'ten': f_, 'url': url, 'raw': REL + rel, 'sha256': SHA(rel), 'ngayTai': ts, 'http': http, 'revid': c[2], 'loai': loai_, 'trangThai': 'đã tải', 'tenTrang': fn})
                    continue
                if http == '200':
                    rel = D4 + dom + '/' + fn
                    if not os.path.exists(os.path.join(RAW, rel)): continue
                    sha = SHA(rel)
                    if len(c) > 4 and c[4] and c[4] != sha: raise SystemExit(f'sha256 log khác file: {rel}')
                    out.append({'ten': fn, 'url': url, 'raw': REL + rel, 'sha256': sha, 'ngayTai': ts, 'http': http, 'loai': 'trang web (curl → html)' if fn.endswith('.html') else 'PDF (curl)', 'trangThai': 'đã tải'})
                else:
                    gh = ('DỪNG site theo brief (403/429 — không thử lại)' if http in ('403', '429') else 'không có trang (404)' if http == '404' else
                          'timeout — không thử lại' if http == '0' else f'HTTP {http} — không thử lại')
                    loi.append({'url': url, 'http': http, 'ngayTai': ts, 'ghiChu': gh})
    # 2 file HTML chép nguyên byte từ raw/than-sat-dot3 vào raw/nguon-dot4 để quét lại (mục D)
    for k in ('zxhtml', 'lishirenwu'):
        rel, ngay, _, url, ten = OLD[k]
        out.append({'ten': os.path.basename(rel), 'url': url, 'raw': REL + rel, 'sha256': SHA(rel), 'ngayTai': ngay, 'http': '200', 'loai': 'trang web (curl → html; bản chép nguyên byte từ raw/than-sat-dot3, sha256 như log đợt 3)', 'trangThai': 'đã tải (đợt 3)', 'tenTrang': ten})
    # file chuyển đổi (không có trong log)
    for root, dirs, files in sorted(os.walk(base)):
        dom = os.path.relpath(root, base)
        for fn in sorted(files):
            if fn == '_fetch-log.txt' or fn.endswith(('.api.json',)): continue
            rel = D4 + dom + '/' + fn
            if any(o['raw'] == REL + rel for o in out): continue
            loai = ('bản render pdftoppm từ PDF' if fn.endswith('.png') else 'bản chữ pdftotext -layout từ PDF' if '.pdftotext.' in fn else
                    'bản giải mã ép Big5 (extract_as.py) từ HTML' if fn.endswith('.big5.txt') else 'văn bản trích từ HTML (extract.py)' if fn.endswith('.txt') else 'file')
            out.append({'ten': fn, 'url': None, 'raw': REL + rel, 'sha256': SHA(rel), 'ngayTai': None, 'http': None, 'loai': loai, 'trangThai': 'bản chuyển đổi (sinh trong phiên, không tải)'})
    return out, loi

# ================================================================= MAIN
ORDER = ['ten', 'trangThai', 'trich', 'nguon', 'bang', 'soVoiNguonDau', 'daThu', 'ghiChu']
def reorder(m):
    return {**{k: m[k] for k in ORDER if k in m}, **{k: v for k, v in m.items() if k not in ORDER}}

def chuan_hoa(muc):
    """Bổ sung ĐỦ khóa theo brief cho MỌI mục (trangThai, trich, nguon[], bang, soVoiNguonDau, daThu, ghiChu) từ dữ liệu đã có —
    chỉ gom/kết hợp lại, KHÔNG thêm nội dung mới; mục không có bảng/không phải "không tìm thấy" → None."""
    for k, m in muc.items():
        m['daThu'] = None if m.get('daThu') is None else m['daThu']   # mục đã tìm thấy: daThu = None (brief: daThu chỉ khi không tìm thấy)
        if k == 'C2':
            saos = [m['thienQuan'], m['thienPhuc'], m['thienTru']]
            m.update({'ten': 'C2 — Thiên Quan / Thiên Phúc / Thiên Trù (Tử Vi) an theo CAN NĂM: bảng chữ thay bảng ảnh đã chết',
                      'trangThai': 'có nguồn thứ hai — khớp (Thiên Quan, Thiên Phúc: 10/10 ở mọi nguồn chữ; Thiên Trù: khớp 10/10 với口诀 ncc/福山堂 và bảng tứ trụ 福山堂) nhưng LỆCH 1 ô ở một nguồn Việt: thangpham dòng Thiên Trù ghi Quý → Tuất (bảng đã nạp: Hợi)',
                      'trich': [x for s in saos for x in s['trich']],
                      'nguon': [n for s in saos for n in s['nguon']],
                      'bang': {'thienQuan': m['thienQuan']['bang'], 'thienPhuc': m['thienPhuc']['bang'], 'thienTru': m['thienTru']['bang']},
                      'soVoiNguonDau': {nm: m[nm]['soVoiNguonDau'] for nm in ('thienQuan', 'thienPhuc', 'thienTru')},
                      'daThu': None, 'ghiChu': m['thienQuan']['ghiChuChung'], 'trichGhiChu': 'trich ở cấp mục = gộp trich của 3 sao (xem thienQuan/thienPhuc/thienTru)'})
            for s in saos: s['daThu'] = None
        if k == 'A3':
            gjoin = lambda g: g if isinstance(g, str) else ' ; '.join(str(x) for x in (g or [])) or 'xem tanDucSat/tanVietSat'
            m.update({'bang': {'tanDucSat': m['tanDucSat']['bang'], 'tanVietSat': m['tanVietSat']['bang']},
                      'soVoiNguonDau': {'tanDucSat': m['tanDucSat']['soVoiNguonDau'], 'tanVietSat': m['tanVietSat']['soVoiNguonDau']},
                      'daThu': None, 'ghiChu': 'Tân Đức Sát — ' + gjoin(m['tanDucSat'].get('ghiChu')) + ' || Tân Việt Sát loại 1 — ' + gjoin(m['tanVietSat'].get('ghiChu'))})
        if k == 'B2':
            so = {}
            for nm, v in m['thiDuKiemDuoc'].items():
                if not isinstance(v, dict): continue
                so[nm] = {kk: v[kk] for kk in ('khop', 'khop_than', 'khop_menh') if kk in v} or ({'khop_chi': any(hv(c) == v['thanCungChi_tinh'] for c in v['nguonGhi'])} if 'thanCungChi_tinh' in v else None)   # nguồn ghi chi bằng chữ Hán (午) → đổi qua hv() rồi so
            m.update({'bang': None, 'soVoiNguonDau': so, 'trichGhiChu': 'thân cung là PHÉP TÍNH (không có bảng): bang = None; xem pseudoCode + thiDuKiemDuoc (so từng thí dụ ở soVoiNguonDau)'})
    return {k: reorder(m) for k, m in muc.items()}

def main():
    muc = {}
    muc['A1'] = muc_a1(); muc['A2'] = muc_a2(); muc['A3'] = muc_a3(); muc['A4'] = muc_a4(); muc['A5'] = muc_a5()
    muc['B1'] = muc_b1(); muc['B2'] = muc_b2(); muc['C1'] = muc_c1(); muc['C2'] = muc_c2(); muc['D'] = muc_d()
    muc = chuan_hoa(muc)
    gt, loi = giao_trinh()
    danhSach = ('Nghiên cứu nguồn đối chiếu — ĐỢT 4, 27/12/2026 (21:37–22:10 GMT+7). Mục tiêu: tìm NGUỒN THỨ HAI độc lập cho các bảng vừa nạp (A1–A5 thần sát Tử Bình, B1–B2 thai tức/thân cung, C1–C2 Tử Vi) và quét ghi nhận 29 thần sát mức "chỉ cổ thư" (D). '
                'Phương pháp: tìm bằng công cụ tìm web + zh.wikisource API search; tải bằng curl (UA trình duyệt, -L, nghỉ ≥2,5 giây giữa hai lần tải; 403/429 → dừng site) vào raw/nguon-dot4/<domain>/ (html nguyên văn + .txt trích bằng extract.py; _fetch-log.txt ghi url, http, sha256, giờ tải GMT+7). '
                'MỌI `trich` là chuỗi con NGUYÊN VĂN cắt bằng CHƯƠNG TRÌNH từ file raw (build_dot4.py: cut/ln/one — assert trước khi ghi); MỌI bảng giải mã bằng regex/bảng ánh xạ chữ Hán→tên engine từ chính chuỗi trích (hàm decode_pairs/decode_stem_animals/grp3) — không gõ tay từng ô; soVoiNguonDau so từng ô bằng chương trình (cmp). '
                'Ảnh/PDF: trich = null, mô tả trung thực ở moTa, đánh dấu nguonTrich "ảnh — đọc bằng mắt, có thể sai"; PDF sách Tử Vi Giảng Minh tải về kèm bản chữ pdftotext (sidecar) và render trang. KHÔNG suy diễn, KHÔNG điền từ trí nhớ; mục không tìm thấy ghi "không tìm thấy" + daThu; nguồn mâu thuẫn ghi hết (tiền tố LECH_ trong bang), không chọn thay. '
                'Site ĐÃ DỪNG/KHÔNG TẢI ĐƯỢC: ly.yishihui.net (403 — dừng), blog.csdn.net (521), m.douban.com (timeout), lyso.vn (1 lần 404 do thiếu .html, lần sau 200), archive.ph (404 ×3: không có snapshot), mt.sohu.com/20160423 (200 nhưng thân bài JS). Không dò lại Wayback (đợt 3 đã 429/timeout), không thử lại zhuanlan.zhihu.com (403 đợt 3). '
                'zh.wikisource.org API: 200 suốt phiên (2 trang dựng action=parse + 3 wikitext + 5 truy vấn search; ngủ 3 giây). '
                'Công cụ: raw/_cong-cu-dot4/ (fetch_page.py, fetch_img.py, fetch_wiki.py, wayback_probe.py, extract.py, scan.py, ws_search.py chép từ đợt 3; mới: fetch_wiki_render.py, extract_as.py, build_dot4.py, verify_dot4.py). '
                'Chữ Hán giữ nguyên dạng của nguồn (giản/phồn). Quy ước tên: chi Tý…Hợi, can Giáp…Quý của engine. Bảng nguồn đầu lấy theo brief nguon-dot4.md và cắt lại từ raw đợt 1–3 để so máy.')
    doc = {'nguonDanhSach': danhSach, 'mucTieu': muc, 'giaoTrinhTaiThem': gt, 'siteDungHoacKhongTaiDuoc': loi,
           'congCu': 'docs/tham-khao/raw/_cong-cu-dot4/', 'thoiGhi': datetime.datetime.now().astimezone().strftime('%Y-%m-%d %H:%M %z')}
    d = os.path.join(tempfile.gettempdir(), 'tu-binh-dot4'); os.makedirs(d, exist_ok=True)
    p = os.path.join(d, 'tu-binh-tu-vi-nguon-dot4.json')
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(doc, f, ensure_ascii=False, indent=1); f.write('\n')
    print('OK →', p, os.path.getsize(p), 'byte;', len(gt), 'mục giaoTrinhTaiThem;', len(loi), 'mục site dừng/không tải được')

if __name__ == '__main__':
    main()

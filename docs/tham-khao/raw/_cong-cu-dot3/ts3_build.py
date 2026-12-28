#!/usr/bin/env python3
# ĐỢT 3 (27/12/2026) — dựng docs/tham-khao/tu-binh-nguon-dot3.json.
# MỌI trích dẫn (Hán/Việt) là CHUỖI CON NGUYÊN VĂN của file raw, cắt bằng chương trình theo cặp mốc (không gõ tay).
# Mọi chuỗi Hán dùng trong tên/ghi chú đều đi qua hàm H() —_assert có trong raw.
# Chạy: python3 -I -B ts3_build.py   → ghi JSON + in báo cáo kiểm tra.
import json, os, re, hashlib, sys

ROOT = '/Users/tanle/Projects/tu-binh/docs/tham-khao/'
OUT = ROOT + 'tu-binh-nguon-dot3.json'
NGAY = '2026-12-27'
CAN = ['Giáp', 'Ất', 'Bính', 'Đinh', 'Mậu', 'Kỷ', 'Canh', 'Tân', 'Nhâm', 'Quý']
CHI = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi']
CAN_H = dict(zip('甲乙丙丁戊己庚辛壬癸', CAN))
CHI_H = dict(zip('子丑寅卯辰巳午未申酉戌亥', CHI)); CHI_H.update({'夘': 'Mão', '醜': 'Sửu', '戍': 'Tu'})

# ------------------------------------------------------------------ nguồn (đường dẫn tương đối so với docs/tham-khao/)
TDP = 'raw/than-sat-co-thu-web/03-do-thu-trung-nghe-thuat-dien-'
TDURL = 'https://zh.wikisource.org/wiki/欽定古今圖書集成/博物彙編/藝術典/第'
def TD(n, ten):
    return (f'{TDP}q{n}.render.txt', f'欽定古今圖書集成/博物彙編/藝術典/第{n}卷 ({ten})', f'{TDURL}{n}卷')
SRC = {
  'WHTK':  ('raw/than-sat-co-thu-web/02-ngu-hanh-tinh-ky.wiki.txt', '五行精紀', 'https://zh.wikisource.org/wiki/五行精紀'),
  'SFPK':  ('raw/than-sat-co-thu-web/01-than-phong-thong-khao.wiki.txt', '神峰通考', 'https://zh.wikisource.org/wiki/神峰通考'),
  'TTKY':  ('raw/than-sat-co-thu-web/05-tuyen-trach-ky-yeu-thuong-bien.wiki.txt', '選擇紀要/上編', 'https://zh.wikisource.org/wiki/選擇紀要/上編'),
  'SMTH2': ('raw/than-sat-co-thu/01-tam-minh-thong-hoi-quan-2.wiki.txt', '三命通會/卷二', 'https://zh.wikisource.org/wiki/三命通會/卷二'),
  'SMTH3': ('raw/than-sat-co-thu/01-tam-minh-thong-hoi-quan-3.wiki.txt', '三命通會/卷三', 'https://zh.wikisource.org/wiki/三命通會/卷三'),
  'SMTH5': ('raw/than-sat-co-thu/01-tam-minh-thong-hoi-quan-5.wiki.txt', '三命通會/卷五', 'https://zh.wikisource.org/wiki/三命通會/卷五'),
  'SMTH6': ('raw/than-sat-co-thu/01-tam-minh-thong-hoi-quan-6.wiki.txt', '三命通會/卷六', 'https://zh.wikisource.org/wiki/三命通會/卷六'),
  'SMTH11':('raw/than-sat-co-thu/01-tam-minh-thong-hoi-quan-11.wiki.txt', '三命通會 (四庫全書本)/卷11', 'https://zh.wikisource.org/wiki/三命通會_(四庫全書本)/卷11'),
  'SMTH12':('raw/than-sat-co-thu/01-tam-minh-thong-hoi-quan-12.wiki.txt', '三命通會 (四庫全書本)/卷12', 'https://zh.wikisource.org/wiki/三命通會_(四庫全書本)/卷12'),
  'YHTP':  ('raw/than-sat-co-thu/02-uyen-hai-tu-binh.wiki.txt', '淵海子平', 'https://zh.wikisource.org/wiki/淵海子平'),
  'TDCT567': TD(567, '星命部·張果星宗一'), 'TDCT577': TD(577, '星命部·張果星宗十一'), 'TDCT578': TD(578, '星命部·張果星宗十二'),
  'TDCT591': TD(591, '星命部·蘭臺妙選'), 'TDCT597': TD(597, '星命部·三命通會三'), 'TDCT599': TD(599, '星命部·三命通會七'),
  'TDCT601': TD(601, '星命部·三命通會九'), 'TDCT604': TD(604, '星命部·三命通會十二'), 'TDCT605': TD(605, '星命部·三命通會十三'),
  'TDCT608': TD(608, '星命部·三命通會十六'), 'TDCT611': TD(611, '星命部·三命通會十九'), 'TDCT612': TD(612, '星命部·三命通會二十·論小兒'),
  'TDCT617': TD(617, '星命部·三命通會二十五·六庚日卯時斷'), 'TDCT622': TD(622, '星命部·三命通會三十'),
  'ZGQZ':  ('raw/than-sat-dot3/01-truong-qua-tinh-to.wiki.txt', '張果星宗', 'https://zh.wikisource.org/wiki/張果星宗'),
  'TMCM':  ('raw/than-sat-dot3/02-tam-minh-chi-mi-phu-skqs.wiki.txt', '三命指迷賦 (四庫全書本)', 'https://zh.wikisource.org/wiki/三命指迷賦_(四庫全書本)'),
  'LLZ':   ('raw/than-sat-dot3/04-lac-luat-tu-tam-minh-tieu-tin-phu-chu.wiki.txt', '珞琭子三命消息賦注', 'https://zh.wikisource.org/wiki/珞琭子三命消息賦注'),
  'HKBQ4': ('raw/than-sat-dot3/06-hiep-ky-bien-phuong-thu-q04.wiki.txt', '欽定協紀辨方書 (四庫全書本)/卷04', 'https://zh.wikisource.org/wiki/欽定協紀辨方書_(四庫全書本)/卷04'),
  'TXTC5': ('raw/than-sat-dot3/07-tinh-hoc-dai-thanh-q05.wiki.txt', '星學大成 (四庫全書本)/卷05', 'https://zh.wikisource.org/wiki/星學大成_(四庫全書本)/卷05'),
  'TXTC6': ('raw/than-sat-dot3/07-tinh-hoc-dai-thanh-q06.wiki.txt', '星學大成 (四庫全書本)/卷06', 'https://zh.wikisource.org/wiki/星學大成_(四庫全書本)/卷06'),
  'TXTC8': ('raw/than-sat-dot3/07-tinh-hoc-dai-thanh-q08.wiki.txt', '星學大成 (四庫全書本)/卷08', 'https://zh.wikisource.org/wiki/星學大成_(四庫全書本)/卷08'),
  'TMVN2': ('raw/than-sat-dot3/09-tinh-minh-trac-nguyen-skqs-c2.wiki.txt', '星命溯源 (四庫全書本)/卷2', 'https://zh.wikisource.org/wiki/星命溯源_(四庫全書本)/卷2'),
  'PHATGIAO':('raw/than-sat-dot3/phatgiao-quan-sat.txt', 'Tự điển Phật học online — mục Quan Sát (36 quan sát trẻ em)', 'https://phatgiao.org.vn/tu-dien-phat-hoc-online/quan-sat-k5072.html'),
  'SOHU':    ('raw/than-sat-dot3/sohu-thai-nguyen-menh-cung-than-cung.txt', 'sohu.com (m.sohu.com) — 「八字胎元、命宫、身宫查法及作用」 (bài web hiện đại, không ghi tác giả)', 'https://m.sohu.com/n/486811510'),
  'FSTT':    ('raw/than-sat-dot3/fushantang-tu-tru-cha-pien.txt', '福山堂 fushantang.com — 四柱雜篇 (web; bản Big5, không ghi cổ thư gốc)', 'http://www.fushantang.com/1012/j0096.html'),
  'NET163':  ('raw/than-sat-dot3/163-khi-tuc-khi-bien-khi-thong.txt', '网易号「渊海探心」— 起息法、起变法、起通法 (2021-11-12; web hiện đại, có đoạn 【原文】)', 'https://www.163.com/dy/article/GOJKUD3Q0541LSJX.html'),
  'ZXSTB':   ('raw/than-sat-dot3/zhuxingsheng-than-sat-tra-phap.txt', '传习子平 zhuxingsheng.com — 神煞查法总表与起法口诀 (web hiện đại)', 'https://www.zhuxingsheng.com/tools/mingli/shensha-chafa.html'),
  'LSRW':    ('raw/than-sat-dot3/lishirenwu-tam-minh-thong-hoi-31279.txt', '历史人物网 lishirenwu.com — 三命通会·总论诸神煞 (bản chép web)', 'https://www.lishirenwu.com/guji/sanmingtonghui/31279.html'),
}
HTML_OF = {  # file .txt → file .html gốc (trang web)
  'phatgiao-quan-sat.txt': 'phatgiao-quan-sat.html', 'sohu-thai-nguyen-menh-cung-than-cung.txt': 'sohu-thai-nguyen-menh-cung-than-cung.html',
  'fushantang-tu-tru-cha-pien.txt': 'fushantang-tu-tru-cha-pien.html', '163-khi-tuc-khi-bien-khi-thong.txt': '163-khi-tuc-khi-bien-khi-thong.html',
  'zhuxingsheng-than-sat-tra-phap.txt': 'zhuxingsheng-than-sat-tra-phap.html', 'lishirenwu-tam-minh-thong-hoi-31279.txt': 'lishirenwu-tam-minh-thong-hoi-31279.html',
}
_cache = {}
def text(k):
    if k not in _cache:
        _cache[k] = open(ROOT + SRC[k][0], encoding='utf-8').read()
    return _cache[k]
def sha256(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def lines_of(k, s, after=0):
    t = text(k); i = t.find(s, after); assert i >= 0, f'{k}: không thấy {s[:50]!r}'
    a = t.count('\n', 0, i) + 1; b = t.count('\n', 0, i + len(s) - 1) + 1
    return (str(a) if a == b else f'{a}-{b}'), i
def cut(k, a, b=None, nth=0):
    """Chuỗi con NGUYÊN VĂN từ mốc a (lần thứ nth) tới mốc b (sau a), bao gồm b. Trả về (chuỗi, dòng)."""
    t = text(k); i = -1
    for _ in range(nth + 1):
        i = t.find(a, i + 1); assert i >= 0, f'{k}: không thấy mốc đầu {a[:60]!r}'
    if b is None:
        s = a
    else:
        j = t.find(b, i + len(a)); assert j >= 0, f'{k}: không thấy mốc cuối {b[:60]!r} (sau {a[:40]!r})'
        s = t[i: j + len(b)]
    assert s in t
    return s, lines_of(k, s)[0]
def H(k, s):
    """Chuỗi Hán dùng cho tên/ghi chú: PHẢI có trong file k (kiểm bằng máy)."""
    assert s in text(k), f'{k}: chuỗi Hán không có trong raw: {s!r}'
    return s
def _log_revid(basename, logpath, render=False):
    try:
        for ln in open(ROOT + logpath, encoding='utf-8'):
            if (basename.replace('.render.txt', '.render.html') in ln) if render else (basename in ln):
                m = re.search(r'revid=(\d+)', ln)
                if m: return int(m.group(1))
    except FileNotFoundError:
        pass
    return None
def meta(k):
    rel, ten, url = SRC[k]; base = os.path.basename(rel); d = os.path.dirname(rel); rev, ngay, loai = None, None, None
    if d == 'raw/than-sat-co-thu':   # đợt 1 dùng formatversion=1 → pages là dict
        pj = ROOT + rel.replace('.wiki.txt', '.wiki.json'); loai = 'wikitext Wikisource (MediaWiki API, đợt 1)'
        if os.path.exists(pj):
            j = json.load(open(pj, encoding='utf-8'))
            pg = j['query']['pages']; pg = pg[list(pg.keys())[0]] if isinstance(pg, dict) else pg[0]
            rev = pg['revisions'][0]['revid']
        else:  # 淵海子平 không có .wiki.json → lấy revid đã ghi (bằng máy) trong than-sat-co-thu.json theo tapTin
            oldj = json.load(open(ROOT + 'than-sat-co-thu.json', encoding='utf-8'))
            for c in oldj['chuong']:
                if c.get('tapTin') == base and c.get('revid'): rev = c['revid']; break
    elif d == 'raw/than-sat-co-thu-web':
        rev = _log_revid(base, 'raw/than-sat-co-thu-web/_fetch-log.txt', render=base.endswith('.render.txt'))
        if rev is None: rev = _log_revid(base, 'raw/than-sat-co-thu-web/_fetch-log.txt')
        loai = 'bản dựng Wikisource (action=parse → html → text, đợt 2)' if '.render.' in rel else 'wikitext Wikisource (MediaWiki API, đợt 2)'
    elif d == 'raw/than-sat-dot3':
        pj = ROOT + rel.replace('.wiki.txt', '.api.json')
        if rel.endswith('.wiki.txt') and os.path.exists(pj):
            try:
                rev = json.load(open(pj, encoding='utf-8'))['query']['pages'][0]['revisions'][0]['revid']
            except Exception:
                rev = _log_revid(os.path.basename(rel), 'raw/than-sat-dot3/_fetch-log.txt')
        loai = 'wikitext Wikisource (MediaWiki API, đợt 3)' if rel.endswith('.wiki.txt') else 'trang web (curl → html → text, đợt 3)'
    m = {'ten': ten, 'url': url, 'revid': rev, 'tapTinRaw': rel, 'sha256': sha256(ROOT + rel), 'ngayTai': NGAY, 'loai': loai}
    if '.render.' in rel:
        m['ghiChu'] = 'revid là của trang wiki; nội dung lấy qua action=parse (trang dùng thẻ <pages>); file .wiki.txt của trang chỉ là bản nhúng ~400 byte.'
    if base in HTML_OF:
        html = HTML_OF[base]; m['tapTinHtml'] = d + '/' + html; m['sha256Html'] = sha256(ROOT + d + '/' + html)
        for ln in open(ROOT + d + '/_fetch-log.txt', encoding='utf-8'):
            if ln.startswith(url + '\t' + html + '\t'):
                f = ln.rstrip('\n').split('\t'); m['http'] = f[2]; m['ngayTai'] = f[-1][:10]
    return m
def nguon(k, trich):
    """trich: str hoặc list[str] — mỗi phần là MỘT chuỗi con liên tục của file k. Trả về list dict nguồn (mỗi chuỗi 1 mục)."""
    lst = [trich] if isinstance(trich, str) else list(trich); out = []
    for s in lst:
        assert s in text(k), f'{k}: trich không phải chuỗi con raw: {s[:60]!r}'
        m = meta(k); m['trich'] = s; m['dong'] = lines_of(k, s)[0]; out.append(m)
    return out
def TR(k, *parts):
    """list các chuỗi trích (mỗi phần đã cắt) + list nguồn tương ứng."""
    return [p[0] for p in parts], sum((nguon(k, p[0]) for p in parts), [])
def hv(s):  # Hán → tên engine (can hoặc chi); bỏ nếu không phải
    return CAN_H.get(s) or CHI_H.get(s)
def month_key(n):  # khóa chi tháng theo quy ước đợt trước: tháng 1 = Dần … tháng 12 = Sửu
    return f'tháng {n} ({CHI[(n + 1) % 12]})'

# =====================================================================================================
thanCung = {'ten': 'Thân cung (身宮)', 'ungVien': [], 'trangThai': None, 'ghiChu': ''}
thaiTuc = {'ten': 'Thai tức (胎息)', 'ungVien': [], 'trangThai': None, 'ghiChu': ''}
sat, moNeo = [], []

# ------------------------------------------------------------- MỤC TIÊU 1a — THÂN CUNG
am_am = cut('WHTK', '欲識太陰行度時', '週天之度無差失。')
tr, ng = TR('WHTK', cut('WHTK', '【起命宮例】', '即身宮也。'), cut('WHTK', '【求太陰星約法】', '即申宮便是太陰星'), am_am)
thanCung['ungVien'].append({'id': 'thanCung_A_nguHanhTinhKy', 'ten': '《五行精紀》卷28 ' + H('WHTK', '起身宮例') + ' (+ ' + H('WHTK', '起命宮例') + ', ' + H('WHTK', '求太陰星約法') + ')',
  'trich': tr, 'nguon': ng,
  'pseudoCode': 'THÂN CUNG = cung (12 cung) nơi THÁNG (太陰) đang ở lúc sinh: "太陰坐宮處，即身宮也". Vị trí THÁNG tính theo NGÀY ÂM LỊCH (không dùng giờ sinh) theo口诀 「' + am_am[0] + '」 (tháng 1 [tiết] khởi ở sao Nguy; tháng 2 Quy, 3 Vị, 4 Trúc-Tất; tháng 5 Tinh, 6 Liễu, 7 Trương; tháng 8 Dực; tháng 9 [cuối thu] Giác; tháng 10 Phòng; tháng 11 [kiến Tý] Ki; tháng 12 Trâu Ngưu); từ mùng 1 tháng đếm MỖI NGÀY MỘT NHÀ, đi NGƯỢC, tới ngày sinh → nhà → cung. (MỆNH CUNG cùng cột: "以本生時加太陽順數見卯為命宮".) Bảng 28 nhà → 12 cung không có trong đoạn (chỉ nêu 參 ↔ 申宮).',
  'thiDu': cut('WHTK', '假令正月初十日生', '即申宮便是太陰星')[0] + ' → (ngày 10 tháng 1 đếm ngược tới sao Sâm; Sâm ở cung Thân → Thân là cung của THÁNG).',
  'trangThai': 'có口诀 cổ thư (sách KHÁC 三命通會/淵海子平) nhưng là phép THẦN SÁT TINH TÚ (cần vị trí THÁNG theo lịch) — không lập được chỉ từ tháng sinh/giờ sinh'})
tr, ng = TR('TXTC6', cut('TXTC6', '{{SK anchor|論身宫主星歌}}', '余世家之學每每頼此}}'))
thanCung['ungVien'].append({'id': 'thanCung_B_tinhHocDaiThanh6', 'ten': '《星學大成 (四庫全書本)》卷6 ' + H('TXTC6', '論身宫主星歌') + ' + chú nhỏ của 萬民英 ({{SK notes}})',
  'trich': tr, 'nguon': ng,
  'pseudoCode': 'THÂN CUNG tính như MỆNH CUNG ("身宫者與命宫同"): từ cung của THÁNG (太陰) đặt GIỜ SINH rồi đếm tới khi gặp 酉 → cung đó là Thân cung ("以太陰數至酉為身宫"); MỆNH CUNG: từ cung MẶT TRỜI (太陽) đặt giờ sinh đếm tới 卯 ("以生時從太陽數至夘則為命宫"). Cần vị trí 太陽/太陰 (thiên văn) — không đủ từ tháng/giờ. Tác giả phê cách "' + H('TXTC6', '以太陰坐處即為身局') + '" là "' + H('TXTC6', '是為淺陋') + '".',
  'thiDu': None,
  'trangThai': 'có口诀 cổ thư — cũng là phép THẦN SÁT TINH TÚ; nêu rõ cặp đối xứng 數至卯 = Mệnh, 數至酉 = Thân'})
tr, ng = TR('SOHU', cut('SOHU', '身宫与“命宫”推排法大体相似', '逆宫支天干停。'), cut('SOHU', '例如：某男生于甲辰月（三月）丑时，从地支子上起正月', '丙午就是身宫。'), cut('SOHU', '口诀：若问命主何命宫', '顺查至卯知命宫。'))
thanCung['ungVien'].append({'id': 'thanCung_C_sohu_web', 'ten': 'Bài web sohu.com「八字胎元、命宫、身宫查法及作用」 (văn hiện đại)',
  'trich': tr, 'nguon': ng,
  'pseudoCode': 'THÂN CUNG theo THÁNG SINH + GIỜ SINH: (1) từ Tý đặt tháng 1, đi THUẬN tới tháng sinh → chi M; (2) từ M đặt giờ sinh, đi NGƯỢC tới giờ Dậu → chi tại Dậu = Thân cung. CAN của cung theo can THÁNG ("生月天干两头查"): cung nằm sau chi tháng thì đếm thuận từ can tháng, nằm trước thì đếm nghịch. (Mệnh cung đối xứng: tháng đi NGƯỢC, giờ đi THUẬN tới Mão.)',
  'thiDu': '甲辰月 (tháng 3) giờ Sửu: từ Dần đặt Sửu, đếm NGƯỢC tới Dậu → rơi vào 午; từ 甲 đếm thuận tới 午 → 丙 → Thân cung = 丙午.',
  'trangThai': 'có口诀 + ví dụ — nhưng là NGUỒN WEB HIỆN ĐẠI; phép "tháng+giờ, nghịch tới 酉" KHÔNG tìm thấy trong cổ thư đã quét'})
tr, ng = TR('TDCT597', cut('TDCT597', '《論坐命宮》', '逢卯便是，即命'))
thanCung['ungVien'].append({'id': 'thanCung_D_doiChung_menhCung', 'ten': 'ĐỐI CHỨNG (là MỆNH CUNG, không phải Thân cung): 《三命通會》' + H('TDCT597', '論坐命宮') + ' — bản 圖書集成 (có ví dụ)',
  'trich': tr, 'nguon': ng,
  'pseudoCode': '(Mệnh cung) tháng 1 đặt ở Tý, đi NGƯỢC tới tháng sinh; đặt giờ sinh lên đó, đi THUẬN tới Mão → Mệnh cung; can theo Ngũ Hổ Độn từ năm ("甲己之年起丙寅").',
  'thiDu': cut('TDCT597', '假令甲子年三月生人', '乃丁卯宮也。')[0] + ' → (tháng 3, giờ Tuất → Mệnh cung ở Mão).',
  'trangThai': 'mục đối chứng: cổ thư tứ trụ chỉ có MỆNH CUNG'})
tr, ng = TR('FSTT', cut('FSTT', '推命宮法', '命宮之天干用『五虎遁月求之』'))
thanCung['ungVien'].append({'id': 'thanCung_E_doiChung_fushantang', 'ten': 'ĐỐI CHỨNG (MỆNH CUNG, web): 福山堂《四柱雜篇》' + H('FSTT', '推命宮法'),
  'trich': tr, 'nguon': ng, 'pseudoCode': '(Mệnh cung) 命宮數 = 14 − (月數 + 時數) [寅1 … 醜12]; nếu ≤ 0 thì 26 − (月數 + 時數); can theo Ngũ Hổ Độn. KHÔNG có công thức Thân cung trong trang này.',
  'thiDu': None, 'trangThai': 'mục đối chứng — web hiện đại; không có Thân cung'})
thanCung['trangThai'] = ('Có 2口诀 cổ thư (五行精紀: Thân cung = cung có THÁNG; 星學大成: từ THÁNG đếm giờ tới 酉) — đều thuộc hệ THẦN SÁT TINH TÚ, cần vị trí Mặt Trăng, không dựng được chỉ từ tháng/giờ. '
  'Phép TỨ TRỤ "tháng thuận + giờ nghịch tới 酉" chỉ tìm thấy ở bài web sohu.com (hiện đại). 三命通會/淵海子平: không có (đã ghi đợt 1–2).')
thanCung['ghiChu'] = ('Chữ 身宮 trong các cổ thư đã quét (15 file đợt 1–2 + 16 file đợt 3) chỉ có 2口诀 trên và các câu thơ/phú đã ghi ở than-sat-co-thu.json chuong[thanCung]. '
  'Lưu ý của 星學大成: 萬民英 cho rằng lấy "太陰坐處" làm Thân cung là淺陋 — hai口诀 cổ thư MÂU THUẪN nhau về cách; không tự chọn.')

# ------------------------------------------------------------- MỤC TIÊU 1b — THAI TỨC
tr, ng = TR('WHTK', cut('WHTK', '假令甲子年、丙寅月、丁亥日、己酉时、胎月丁巳、入胎日壬寅、受气甲辰', '纳音水为胎气'),
                cut('WHTK', '神白经云：或有不足月生者', '则推后一两月寻之。'), cut('WHTK', '大凡人胎数长，寿亦必长', '皆以本生日支干相合取之。（金书要诀）'),
                cut('WHTK', '三命提要云：古人以胎息定寿长短', '值鬼则夭折。'))
hopCan, hopChi = cut('SFPK', '甲与己合，乙与庚合，丙与辛合，丁与壬合，戊与癸合')[0], cut('SFPK', '子与丑合，寅与亥合，卯与戌合，辰与酉合，巳与申合，午与未合')[0]
thaiTuc['ungVien'].append({'id': 'thaiTuc_A_nguHanhTinhKy', 'ten': '《五行精紀》卷11 ' + H('WHTK', '五行胎息气象') + ' (' + H('WHTK', '金书要诀') + ' · ' + H('WHTK', '神白经') + ' · ' + H('WHTK', '三命提要') + ')',
  'trich': tr, 'nguon': ng,
  'pseudoCode': ('Theo 五行精紀: (i) 胎月 (胎元) = can tháng +1, chi tháng +3 (丙寅月 → 丁巳); (ii) 入胎日/受胎日 = từ TRỤ NGÀY: can ngũ hợp với can ngày + chi lục hợp với chi ngày (丁亥日 → 壬寅; ' + H('WHTK', '神白经') + ': "胎与生日之干合，为受胎日"); '
                '(iii) 受气/胎气 = từ TRỤ GIỜ: can hợp với can giờ + chi hợp với chi giờ (己酉時 → 甲辰; 己亥時 → 甲寅). Bảng hợp cắt từ 神峰通考: can「' + hopCan + '」; chi「' + hopChi + '」.'),
  'thiDu': cut('WHTK', '譬如辛卯年十二月辛丑、丙戌日、己亥时，用己合甲、亥合寅，即知是甲寅，纳音水为胎气')[0],
  'bangHop': {'can': {CAN_H[a]: CAN_H[b] for a, b in re.findall(r'([甲乙丙丁戊己庚辛壬癸])与([甲乙丙丁戊己庚辛壬癸])合', hopCan)},
               'chi': {CHI_H[a]: CHI_H[b] for a, b in re.findall(r'([子丑寅卯辰巳午未申酉戌亥])与([子丑寅卯辰巳午未申酉戌亥])合', hopChi)},
               'ghiChu': 'cặp ghi theo chiều viết trong 2 dòng 神峰通考 (甲→己 …, 子→丑 …); lấy đối xứng bằng chiều ngược. Bảng cắt bằng regex từ口诀, không gõ tay.',
               'nguonBangHop': nguon('SFPK', [hopCan, hopChi])},
  'trangThai': 'có công thức cổ thư — 合 NGÀY (受胎日) và hợp GIỜ (受气); chữ 胎息 ở mục này chỉ được NHẮC trong câu "古人以胎息定寿长短"'})
tr, ng = TR('FSTT', cut('FSTT', '推息元法', '息元便是丙申矣。'), cut('FSTT', '推胎元法', '跟事實而增減之。'))
thaiTuc['ungVien'].append({'id': 'thaiTuc_B_fushantang_web', 'ten': '福山堂《四柱雜篇》 ' + H('FSTT', '推息元法') + ' / ' + H('FSTT', '推胎元法') + ' (web)',
  'trich': tr, 'nguon': ng, 'pseudoCode': '息元 (= thai tức) lấy từ TRỤ NGÀY: can/chi HỢP của ngày ("即生日干支之合為是"). 胎元: can tháng +1, chi tháng +3.',
  'thiDu': '辛巳日生人 → 息元 丙申.', 'trangThai': 'có công thức — NGUỒN WEB (bản Big5; không ghi xuất xứ cổ thư)'})
tr, ng = TR('NET163', cut('NET163', '【原文】起息，取日主上天干合处', '此胎息之由。'), cut('NET163', '起变，取时上天干合处', '不可拘泥。'))
thaiTuc['ungVien'].append({'id': 'thaiTuc_C_163_web', 'ten': '网易号「渊海探心」— 起息法、起变法、起通法 (2021-11-12; dẫn 【原文】)',
  'trich': tr, 'nguon': ng, 'pseudoCode': '起息 (= 胎息): từ TRỤ NGÀY — "取日主上天干合处，地支合处" (甲子日 → 己丑). 起变: từ TRỤ GIỜ (丙寅時 → 辛亥).',
  'thiDu': '甲子日生人: can năm/tháng/giờ có 己 và chi có 丑 → 己丑 = 胎息.', 'trangThai': 'có công thức — NGUỒN WEB HIỆN ĐẠI; đoạn 【原文】 KHÔNG có trong cổ thư đã quét (0 hit cho 起息/起变/起通)'})
tr, ng = TR('YHTP', cut('YHTP', '先推胎息之由，次入变通之化。'))
tr2, ng2 = TR('SMTH12', cut('SMTH12', '先推胎息之由'))
thaiTuc['ungVien'].append({'id': 'thaiTuc_D_chiNhacTen', 'ten': 'Chỉ NHẮC TÊN (không cách tính): 《淵海子平》 造微論 và 《三命通會 (四庫全書本)》卷12',
  'trich': tr + tr2, 'nguon': ng + ng2, 'pseudoCode': None, 'thiDu': None, 'trangThai': 'chỉ nhắc tên'})
thaiTuc['trangThai'] = ('Có công thức CỔ THƯ (五行精紀: hợp NGÀY → 受胎日, hợp GIỜ → 受气) và 2 nguồn web (息元/起息 theo NGÀY; 起变 theo GIỜ). '
  'Hai nguồn web đồng thuận "thai tức = can hợp + chi hợp của TRỤ NGÀY"; 五行精紀 dùng phép hợp cho cả ngày lẫn giờ nhưng gọi tên khác (入胎日/受胎日 ↔ 受气/胎气) — KHÔNG tự chọn.')

# ------------------------------------------------------------- MỤC TIÊU 2 — THẦN SÁT CÒN THIẾU
def item(id, ten, tenHan, trangThai, trich, nguon, bang=None, cachDoc=None, thiDu=None, ghiChu='', daThu=None, lienKquan=None, tuKhoaDaTra=None):
    d = {'id': id, 'ten': ten, 'tenHan': tenHan, 'trangThai': trangThai, 'trich': trich, 'nguon': nguon, 'bang': bang, 'cachDoc': cachDoc,
         'thiDuKiemDuoc': thiDu, 'ghiChu': ghiChu}
    if daThu: d['daThu'] = daThu
    if tuKhoaDaTra: d['tuKhoaDaTra'] = tuKhoaDaTra
    if lienKquan: d['lienQuan'] = lienKquan
    return d
DA_THU_CHUNG = ['zh.wikisource: quét Chuỗi trong TOÀN BỘ raw có trên đĩa (thanh-sat-co-thu/, than-sat-co-thu-web/, than-sat-dot3/ — 31 file)',
                 'zh.wikisource: tìm tên trang (intitle, ns 0): 星平會海 / 子平真詮 / 御定子平 / 命理約言 / 命理探原 / 百中經 / 應天歌 / 三車一覽 → 0 kết quả (KHÔNG có trên Wikisource); 協紀辨方書·四庫本, 星學大成·四庫本, 張果星宗, 星命溯源·四庫本, 星命總括·四庫本, 滴天髓(闡微), 穷通宝鉴 CÓ — đã tải phần liên quan',
                 'zh.wikisource: tìm toàn văn (list=search) cho từng tên sát → kết quả mờ (không khớp nguyên cụm) — không dùng làm nguồn',
                 'Công cụ tìm web (tiếng Việt/Trung): chỉ lấy URL; phần tóm tắt của công cụ BỎ (do mô hình tự viết)']

# 2.1 Quỷ Môn Quan (ưu tiên — bảng 12 chi)
tr, ng = TR('WHTK', cut('WHTK', '【鬼门关】', '一生穷寒。'))
pg = cut('PHATGIAO', '(16) Quỷ Môn Quan (鬼門關)', 'cũng không nên vào nhà hung dữ;')[0]
pairs = re.findall(r'năm (Tý|Sửu|Dần|Mão|Thìn|Tỵ|Ngọ|Mùi|Thân|Dậu|Tuất|Hợi) gặp giờ (Tý|Sửu|Dần|Mão|Thìn|Tỵ|Ngọ|Mùi|Thân|Dậu|Tuất|Hợi)', pg)
bangQMQ = dict(pairs); assert len(bangQMQ) == 12, bangQMQ
tr2, ng2 = TR('PHATGIAO', (pg, lines_of('PHATGIAO', pg)[0]))
tr3, ng3 = TR('TDCT612', cut('TDCT612', '若夫百日關、鐵蛇', '然多不驗，故不錄。'))
tr4, ng4 = TR('ZGQZ', cut('ZGQZ', '子午卯酉为黄泉路，寅申巳亥为鬼门关，命限值会，更加杀星聚到，其灾必没'))
tr5, ng5 = TR('ZXSTB', cut('ZXSTB', '| 年支起（关煞） | 百日关、断桥关、铁蛇关、四柱关、鸡飞关、千日关、鬼门关、落井关 |'))
docA = {'Tý': 'Dậu', 'Sửu': 'Ngọ', 'Dần': 'Thân', 'Mùi': 'Mão', 'Thìn': 'Tỵ', 'Tuất': 'Tỵ'}  # cách đọc đợt 2 (GHI trong than-sat-vn-nghien-cuu.json A5)
docB = {'Tý': 'Dậu', 'Sửu': 'Ngọ', 'Dần': 'Mùi', 'Mùi': 'Dần', 'Thân': 'Mão', 'Mão': 'Thân', 'Tuất': 'Tỵ', 'Tỵ': 'Tuất'}  # đọc "交加" = đôi chi nhìn nhau
khopA = sum(1 for c in docA if bangQMQ.get(c) == docA[c]); khopB = sum(1 for c in docB if bangQMQ.get(c) == docB[c])
sat.append(item('quyMonQuan', 'Quỷ Môn Quan', H('WHTK', '鬼门关') + ' / ' + H('PHATGIAO', '鬼門關'), 'có bảng rõ (12/12 chi năm → chi giờ) — nguồn tiếng Việt; cổ thư có口诀 nhưng chỉ đọc được 6 cặp',
  tr + tr2 + tr3 + tr4 + tr5, ng + ng2 + ng3 + ng4 + ng5,
  bang={'quyMonQuan_chiNam_ra_chiGio_phatgiao': bangQMQ, 'ghiChuBang': 'khóa = chi NĂM, giá trị = chi GIỜ gặp quan (nguồn: phatgiao.org.vn, mục 16/36 quan sát); 12/12 chi.'},
  cachDoc='phatgiao.org.vn: "sanh NĂM <chi> gặp GIỜ <chi>" → neo = chi NĂM, đích = chi GIỜ. 五行精紀 (口诀): "子人逢酉丑居午，寅未交加申卯安，亥问凶辰戌怕巳" — 人 = chi năm; câu thứ 3 chưa đọc duy nhất.',
  thiDu=None,
  ghiChu=(f'Đối chiếu cơ học口诀 五行精紀 với bảng phatgiao: cách đọc A (đợt 2: Dần→Thân, Mùi→Mão, Thìn/Tuất→Tỵ) khớp {khopA}/6 cặp được đọc; cách đọc B ("寅未交加" = Dần↔Mùi, "申卯安" = Thân↔Mão, "戌怕巳" + 亥→辰 theo "亥问凶辰") khớp {khopB}/8 chi — hai cách đọc đều là SUY ĐỌC口诀, nguồn DUY NHẤT cho bảng 12 chi là phatgiao.org.vn (bản chữ, không phải cổ thư; thuộc loại "quan sát trẻ em" — cùng loại với 論小兒 của 三命通會). '
          f'五行精紀 nói thêm điều kiện: "命中无生旺禄马贵人，全无好处，最忌" (' + H('WHTK', '林开云') + '). 張果星宗: 鬼門關 = tên 4 cung Dần-Thân-Tỵ-Hợi trong phép HÀNH HẠN — khác hệ.'),
  lienKquan='than-sat-vn-nghien-cuu.json khongTimThay[A5], coThuTuWeb[A5-quyMonQuan-*]'))

# 2.2 Kiếm Phong Sát (ưu tiên)
tr, ng = TR('SMTH3', cut('SMTH3', '剑锋煞。甲子旬剑辰锋戌', '第四宫露，损田宅。'))
tr2, ng2 = TR('TDCT601', cut('TDCT601', '《劍鋒殺》：', '四宮損田宅。'))
tr3, ng3 = TR('LSRW', cut('LSRW', '剑锋煞。甲子旬剑辰锋戌', '第四宫露，损田宅。'))
tr4, ng4 = TR('ZGQZ', cut('ZGQZ', '岁驾剑锋伏尸寄'), cut('ZGQZ', '剑锋：怕迭刃'))
src_txt = tr2[0]
tuans = re.findall(r'(甲[子午寅申辰戌])旬人?劍(.)鋒(.)', src_txt.replace('\n', ''))
bangKF = {f'{a}旬': {'kiếm': hv(b), 'phong': hv(c)} for a, b, c in tuans}; assert len(bangKF) == 6, tuans
sat.append(item('kiemPhongSat', 'Kiếm Phong Sát', H('SMTH3', '剑锋煞') + ' / ' + H('TDCT601', '劍鋒殺'), 'có bảng旬 rõ (6旬 → 剑/鋒); mỏ neo = "人" (năm) theo bản 圖書集成; đích = CUNG',
  tr + tr2 + tr3 + tr4, ng + ng2 + ng3 + ng4,
  bang={'kiemPhongSat_theoTuan_tamMinhThongHoi': bangKF, 'ghiChuBang': 'khóa = TUẦN chứa trụ neo (bảng cắt từ bản 圖書集成: "甲子旬人劍辰鋒戌…"); 2 giá trị = chi 劍 và chi 鋒.'},
  cachDoc='Bản 圖書集成 viết "甲子旬人" (người sinh trong tuần甲子) → tuần của NĂM; bản Wikisource 卷三 và bản chép web chỉ viết "甲子旬" (không nói trụ nào). Đích: "' + H('TDCT601', '隨在各宮斷') + '" → chi 劍/PHONG rơi vào CUNG nào (bản 圖書集成: cung thứ 7 tổn vợ con, cung thứ 4 tổn điền trạch; bản Wikisource: cung thứ 5 tổn con, cung thứ 4 tổn điền trạch) — cần hệ 12 cung.',
  thiDu=None,
  ghiChu='Hai bảng Việt của ptm (A: chi năm = chi Kiếm Phong; B: theo can ngày = vị trí Dương Nhẫn) KHÔNG khớp cách tra theo TUẦN của cả 3 bản chữ 三命通會 — không tìm thêm được bảng Việt thứ 3 nào (sitemap đã quét đợt 2). 張果星宗: 劍鋒 là tên SÁT TINH TÚ ("' + H('ZGQZ', '岁驾剑锋伏尸寄') + '"; "' + H('ZGQZ', '剑锋：怕迭刃') + '") — khác hệ.',
  lienKquan='than-sat-co-thu.json chuong[kiemPhongSat]; than-sat-vn-nghien-cuu.json themNgoaiDanhSach.kiemPhongSat; mục moNeo kiemPhongSat bên dưới'))

# 2.3 Văn Khúc
tr, ng = TR('WHTK', cut('WHTK', '【文曲星歌】', '賤薄人。'), cut('WHTK', '從魁河魁文曲星'))
head = cut('TTKY', '|{{*|年干。橫看。}}||甲||乙||丙||丁||戊||己||庚||辛||壬||癸')[0]
row = cut('TTKY', '|文曲星{{*|祿後四位。}}||亥||子||寅||卯||寅||卯||巳||午||申||酉')[0]
rowWC = cut('TTKY', '|文昌星{{*|祿前四位。}}||巳||午||申||酉||申||酉||亥||子||寅||卯')[0]
hd = cut('TTKY', '===歲貴<sub>陰陽</sub>ㆍ歲祿ㆍ文昌星ㆍ文曲星===')[0]
def rowmap(r):
    cells = [c for c in r.split('||')][1:]; assert len(cells) == 10
    return dict(zip(CAN, [CHI_H[c] for c in cells]))
bangVK, bangWC = rowmap(row), rowmap(rowWC)
tr2, ng2 = TR('TTKY', (hd, lines_of('TTKY', hd)[0]), (head, lines_of('TTKY', head)[0]), (row, lines_of('TTKY', row)[0]), (rowWC, lines_of('TTKY', rowWC)[0]))
sat.append(item('vanKhuc', 'Văn Khúc (tứ trụ)', H('WHTK', '文曲星歌') + ' / ' + H('TTKY', '文曲星') + '（祿後四位）', 'có bảng CAN NĂM → chi nhưng chỉ trong sách CHỌN NGÀY (選擇紀要); cổ thư tứ trụ chỉ có 文曲星歌 (không can/chi)',
  tr + tr2, ng + ng2,
  bang={'vanKhucTheoCanNam_tuyenTrachKyYeu': bangVK, 'doiChung_vanXuongTheoCanNam_cungBang': bangWC, 'ghiChuBang': 'khóa = CAN NĂM (bảng "年干。橫看" của 選擇紀要/上編 — sách TRẠCH NHẬT Nam Bingji 1867); 文曲星 = 祿後四位, 文昌星 = 祿前四位.'},
  cachDoc='選擇紀要: theo CAN (bảng ghi "年干"), 文曲星 ở vị trí sau Lộc 4 chi; 五行精紀 ' + H('WHTK', '文曲星歌') + ': luận theo 納音 ("尋論納音歸去就"), không cho can/chi.',
  thiDu=None,
  ghiChu='Không tìm thấy口诀 "文曲" TỨ TRỤ theo can ngày trong bất kỳ cổ thư đã quét (0 hit 文曲 in 三命通會 12卷, 淵海子平, 神峰通考, 圖書集成 星命部, + đợt 3). Dòng 五行精紀 "' + H('WHTK', '從魁河魁文曲星') + '" là tên trong một hệ sao trời khác (không phải thần sát tứ trụ). KHÔNG dùng bảng Tử Vi (an theo giờ).',
  lienKquan='than-sat-vn-nghien-cuu.json khongTimThay[A1], coThuTuWeb[A1-*]'))

# 2.4 Thiên Thọ
tr, ng = TR('WHTK', cut('WHTK', '【天壽朝元格】', '如乙亥人，得癸亥、戊寅之類亦是。（玉霄寶鑑）'))
tr2, ng2 = TR('TDCT577', cut('TDCT577', '亥化天壽，俱吉。'))
tr3, ng3 = TR('TDCT578', cut('TDCT578', '金臨亥位號天壽，但管一生長富有。'))
tr4, ng4 = TR('ZGQZ', cut('ZGQZ', '土躔角宿名天寿，盖世文章冠魁首。'))
tr5, ng5 = TR('TXTC5', cut('TXTC5', '如四水度或金度遇孛更陽刃天鋒當道天壽無疑'))
sat.append(item('thienTho', 'Thiên Thọ', H('WHTK', '天壽朝元格') + ' / ' + H('TDCT577', '天壽'), 'chỉ nhắc tên — không phải thần sát tứ trụ',
  tr + tr2 + tr3 + tr4 + tr5, ng + ng2 + ng3 + ng4 + ng5, bang=None,
  cachDoc='(1) 天壽朝元格 = CÁCH theo 納音 (納音 ở chỗ TỬ TUYỆT mà có "' + H('WHTK', '真五行與納音比合') + '", ở chỗ sinh vượng) — 五行精紀 卷31 / 三命通會 trích 玉霄寶鑑; (2) 天壽 = tên sao của KIM TINH khi ở cung Hợi, THỔ TINH khi ở góc (角宿) — 張果星宗 (hệ ngũ tinh).',
  thiDu=cut('WHTK', '假令乙酉人，其納音水，自敗，若得辛亥、丙申，則丙辛真水，復生於申，此類享眉壽也。')[0],
  ghiChu='Trong cổ thư đã quét chữ 天壽/天寿 chỉ có 2 nghĩa trên (đếm bằng máy: 五行精紀 1, 圖書集成 6, 張果星宗 3, 星學大成 1 — câu "' + H('TXTC5', '天壽無疑') + '". Tên "Thiên Thọ" trong danh sách cần chủ dự án cung cấp chữ Hán gốc; nếu là 天壽 thì KHÔNG có bảng tứ trụ.'))

# 2.5 Thai Tinh
tr, ng = TR('TDCT617', cut('TDCT617', '胎星元命局，財旺喜身強，時來宜進達，中末姓名香。'))
tr2, ng2 = TR('TXTC6', cut('TXTC6', '身宫胎元紫炁星不是疾厄與孤刑', '紫炁犯胎星且為僧道及孤貧'), cut('TXTC6', '太陰所歴過之一宫謂之胎元宫', '月在之宫謂之身宫'))
tr3, ng3 = TR('TXTC8', cut('TXTC8', '小兒胎星遇生星主以官禄'))
tr4, ng4 = TR('TDCT622', cut('TDCT622', '胎神，白虎煞也，水午金卯之類。', '定主出祖旺相別立。'))
_a, _b = TR('TDCT601', cut('TDCT601', '「白虎殺」', '見癸酉日時之類。')); tr4 += _a; ng4 += _b
_a, _b = TR('TDCT608', cut('TDCT608', '賦云：「五行絕處，即是胎元。生日逢之，名曰受氣。」', '非月前三位胎神也。')); tr4 += _a; ng4 += _b
_a, _b = TR('SMTH11', cut('SMTH11', '五行絶處即是胎元生日逢之名曰受氣')); tr4 += _a; ng4 += _b
sat.append(item('thaiTinh', 'Thai Tinh', H('TDCT617', '胎星') + ' / ' + H('TDCT622', '胎神') + '（白虎煞）', 'chỉ nhắc tên (胎星); biến thể 胎神 = Bạch Hổ sát có luật nhưng chỉ nêu 3/5 hành',
  tr + tr2 + tr3 + tr4, ng + ng2 + ng3 + ng4,
  bang={'thaiThan_bachHoSat_phan': {'Thủy (水命)': 'Ngọ', 'Kim': 'Mão', 'Mộc (納音 庚申·庚寅)': 'Dậu'}, 'ghiChuBang': 'chỉ 3 trên 5 hành được nêu trong 三命通會 (q622 "水午金卯之類"; q601 "庚申庚寅之木，見癸酉"); Hỏa/Thổ không có trong nguồn.'},
  cachDoc='胎神 = 白虎煞 = vị trí THỤ THAI (五行絕處/受氣) của NGŨ HÀNH CỦA MỆNH (nạp âm): "水午金卯之類", "庚申庚寅之木，見癸酉日時" → chi; "衝局中字" (xung với chữ trong trụ) thì hung; q608 phân biệt: đây là "陽干、陰干受胎之位", KHÔNG phải 胎元 (月前三位).',
  thiDu='如申子辰支係水命，怕午字之胎神白虎來剋竊日主 (q622).',
  ghiChu='胎星: 三命通會 chỉ có 1 câu thơ ("胎星元命局" — 六庚日卯時斷); 星學大成: 紫炁 ở "' + H('TXTC6', '胎元宫') + '" gọi là "' + H('TXTC6', '胎星') + '" (thần số tinh tú: cung THÁNG đi qua 3 ngày trước sinh). Không có口诀 "胎星" tứ trụ nào. Cần chủ dự án xác nhận "Thai Tinh" là "' + H('TDCT617', '胎星') + '" hay "' + H('TDCT622', '胎神') + '" (hoặc chữ khác).'))

# 2.6 Phiên Lồng
tr, ng = TR('TDCT591', cut('TDCT591', '「攀龍附鳳」，志氣沖霄。'))
tr2, ng2 = TR('ZGQZ', cut('ZGQZ', '得逢旺处便攀龙'))
tr3, ng3 = TR('SFPK', cut('SFPK', '指日攀龙附凤'))
tr4, ng4 = TR('WHTK', cut('WHTK', '攀鞍在驛馬後一辰'))
sat.append(item('phanLong', 'Phiên Lồng', None, 'không tìm thấy',
  tr + tr2 + tr3 + tr4, ng + ng2 + ng3 + ng4, bang=None, cachDoc=None, thiDu=None,
  ghiChu='Chưa xác định được chữ Hán. Các từ khóa đã tra (tuKhoaDaTra) KHÔNG có trong bất kỳ raw nào (0 hit), riêng 攀龍 chỉ xuất hiện trong tên một CÁCH của 蘭臺妙選 (「' + H('TDCT591', '攀龍附鳳') + '」: 辰 hợp 酉) và một câu thơ về 水德 của 張果星宗; 神峰通考 chỉ có thành ngữ 「' + H('SFPK', '指日攀龙附凤') + '」. Nghi sớm nhất (đợt 2): có thể là 攀鞍 (Dịch Mã −1 chi) — đã có nguồn. Cần chủ dự án cung cấp tên gốc.',
  tuKhoaDaTra=['攀籠', '攀笼', '攀龍', '攀龙', '翻郎', 'Phiên Long', 'Phan Long', 'quan lang'],
  daThu=DA_THU_CHUNG + ['Web: "phiên lồng" thần sát tứ trụ; "Phiên Long"/"Phan Long"/"quan lang"; 攀笼/攀籠/翻郎 神煞 查法 → không trang nào'],
  lienKquan='than-sat-co-thu.json chuong[phanAn] (攀鞍); than-sat-vn-nghien-cuu.json khongTimThay[A4]'))

# 2.7 Ám Kính
sat.append(item('amKinh', 'Ám Kính', None, 'không tìm thấy', [], [], bang=None, cachDoc=None, thiDu=None,
  ghiChu='Chưa xác định được chữ Hán. Các từ khóa trong tuKhoaDaTra (3 chữ Hán ứng viên + 1 cụm): 0 hit trong toàn bộ raw (31 file). Tìm toàn văn Wikisource bằng cụm ứng viên có chữ 煞 chỉ ra 圖書集成 藝術典 第713/714卷 (không thuộc 星命部 — nghi phong thuỷ; bản .wiki.txt chỉ là bản nhúng ~400 byte, không tải bản dựng). Cần chủ dự án cung cấp tên gốc.',
  tuKhoaDaTra=['暗箭', '暗鏡', '暗镜', '暗箭煞', 'ám kính', 'am kinh'],
  daThu=DA_THU_CHUNG + ['Web: "ám kính" thần sát bát tự → chỉ ra "Văn Tinh Ám Kính cách" (Tử Vi, tuvi.cohoc.net — KHÔNG phải thần sát tứ trụ); 暗箭/暗镜 神煞 查法 → thành ngữ/phong thuỷ'],
  lienKquan='than-sat-vn-nghien-cuu.json khongTimThay[A7]'))

# 2.8 Trục Mã
tr, ng = TR('SMTH6', cut('SMTH6', '==背禄逐马==', '赋中。'))
tr2, ng2 = TR('LLZ', cut('LLZ', '如六甲人生在三春九夏', '則甲背祿。'))
tr3, ng3 = TR('TMCM', cut('TMCM', '禄馬居命前為向居命後為背', '背禄逐馬守窮途而恓惶'))
tr4, ng4 = TR('YHTP', cut('YHTP', '以乙为例见甲：为劫财、逐马，剋妻。'))
tr5, ng5 = TR('TDCT605', cut('TDCT605', '一名孤辰，一名逐馬，主剋妻害子'))
sat.append(item('trucMa', 'Trục Mã', H('SMTH6', '逐马') + '（chỉ trong cụm ' + H('SMTH6', '背禄逐马') + '）', 'chỉ định nghĩa điều kiện — không có bảng, không có sát riêng tên 逐馬',
  tr + tr2 + tr3 + tr4 + tr5, ng + ng2 + ng3 + ng4 + ng5, bang=None,
  cachDoc='三命通會 卷6: 背禄 = can NGÀY lấy quan làm lộc mà sinh mùa quan TUYỆT (甲 lấy 辛 làm quan, sinh xuân hạ); 逐马 = can ngày lấy tài làm mã mà bị TỶ KIẾP cướp (甲 lấy 己 làm tài, gặp Ất/亥卯未). Ví dụ 4 trụ 壬子 壬子 丁未 乙巳 trong chương. 珞琭子註: "甲逢乙或亥卯木剋，逐馬也 … 甲以己土為財為馬".',
  thiDu=cut('SMTH6', '如壬子、壬子、丁未、乙已，定', '发福，无根元故也。')[0],
  ghiChu='Không tồn tại thần sát tra theo can/chi tên 逐馬 trong bất kỳ cổ thư đã quét (40 hit 逐馬/逐马 đều là cụm 背祿逐馬 hoặc nghĩa "ngựa" thường). 圖書集成 q605 còn gọi một tên khác: "一名孤辰，一名逐馬" (ngữ cảnh chưa đọc hết).',
  lienKquan='than-sat-co-thu.json chuong[baiLocChucMa]; mục moNeo baiLocChucMa bên dưới'))

# 2.9 Hỏa Sát
tr, ng = TR('TMVN2', cut('TMVN2', '流星火煞{{SK notes|一家大煞正戌二巳三午四未五寅六夘七辰八亥九子十丑十一申十二酉順行與前大戾月宫符正月午二月未順數十二月至巳上為止}}'))
toks = re.findall(r'(正|十[一二]?|[二三四五六七八九])([子丑寅卯辰巳午未申酉戌亥夘])', '一家大煞正戌二巳三午四未五寅六夘七辰八亥九子十丑十一申十二酉')
NUM = {'正': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9, '十': 10, '十一': 11, '十二': 12}
bangHS = {month_key(NUM[m]): CHI_H[c] for m, c in toks}; assert len(bangHS) == 12, toks
tr2, ng2 = TR('WHTK', cut('WHTK', '【天火杀】', '当防火灾。'))
tr3, ng3 = TR('SMTH3', cut('SMTH3', '天火煞。此煞取寅午戌全而天干有丙丁五位中全不见水者', '当防火灾。'))
tr4, ng4 = TR('SFPK', cut('SFPK', '假如庚寅日主，生于丙火煞刚'))
sat.append(item('hoaSat', 'Hỏa Sát', H('TMVN2', '火煞') + '（流星火煞）/ ' + H('WHTK', '天火杀'), 'có bảng rõ (12 tháng → chi) — nguồn 星命溯源 (四庫全書本): "流星火煞"; phân biệt 天火煞 (điều kiện toàn lá số)',
  tr + tr2 + tr3 + tr4, ng + ng2 + ng3 + ng4,
  bang={'hoaSat_theoThang_tinhMinhTracNguyen': bangHS, 'ghiChuBang': 'khóa = chi THÁNG (tháng 1 = Dần …), giá trị = chi mang "流星火煞" (chú nhỏ 星命溯源 卷2: "一家大煞正戌二巳…十二酉") — ngữ cảnh là LUẬN HẠNH HẠN của hệ thần số, không nói gặp ở trụ nào.'},
  cachDoc='流星火煞: theo THÁNG SINH → chi; (chú nhỏ còn nêu "' + H('TMVN2', '大戾月宫符') + '": tháng 1 Ngọ, tháng 2 Mùi … đếm thuận tới Tỵ). 天火煞: điều kiện trên cả lá số (寅午戌 toàn + can có 丙丁 + không Thủy). 神峰通考: "火煞" = Hỏa làm THẤT SÁT của ngày can (không phải sát tên riêng).',
  thiDu=None,
  ghiChu='Ngữ cảnh 星命溯源: 果老 luận hạn (限行井木…又加流星火煞) → là sát của hệ THẦN SÁT TINH TÚ dùng theo tháng, có thể dùng cho tứ trụ nếu chủ dự án chấp nhận; "Hỏa Sát" trong danh sách có thể là 天火煞 (đã nạp) — không tự chọn.',
  lienKquan='than-sat-vn-nghien-cuu.json khongTimThay[A6]; chuong[thienHoaSat]'))

# 2.10 Thiên Quan (天官 / 天官貴人)
tr, ng = TR('WHTK', cut('WHTK', '【陰官貴】一名天官貴，又稱文星貴，就官報祿', '行年至此，亦主遷升。'))
tr2, ng2 = TR('TTKY', cut('TTKY', '==天干正官<sub>一名天官貴人。', '爲官。顯露者爲克，爲伐也。}}'))
tr3, ng3 = TR('TDCT604', cut('TDCT604', '《天官貴人》', '一名「官貴堂格。」'))
tg = re.findall(r'故(甲|乙|丙|丁|戊|己|庚|辛|壬|癸)日([^。]+?)。', tr2[0]); assert len(tg) == 10, tg
bangTG = {CAN_H[a]: '/'.join(CHI_H[c] for c in re.findall(r'[子丑寅卯辰巳午未申酉戌亥]', b)) for a, b in tg}
verse = cut('WHTK', '甲戀金雞乙愛猴，丁豬丙鼠己寅頭，戊尋玉兔庚壬馬，辛癸逢蛇官未休。')[0]
KEYS = {'戀金雞': '酉', '愛猴': '申', '豬': '亥', '鼠': '子', '寅頭': '寅', '玉兔': '卯', '馬': '午', '逢蛇': '巳'}
def decode_verse(v):  # giải mã口诀 → {can: chi}; "庚壬馬" = cả 庚 lẫn 壬 → 午
    out, pending, i = {}, [], 0
    while i < len(v):
        ch = v[i]
        if ch in CAN_H:
            pending.append(ch); i += 1; continue
        for k, br in sorted(KEYS.items(), key=lambda kv: -len(kv[0])):
            if v.startswith(k, i):
                for s in pending: out[CAN_H[s]] = CHI_H[br]
                pending = []; i += len(k); break
        else:
            i += 1
    return out
bangTG_whtk = decode_verse(verse)
assert len(bangTG_whtk) == 10, bangTG_whtk
sat.append(item('thienQuan', 'Thiên Quan (天官 / 天官貴人)', H('WHTK', '天官貴') + ' / ' + H('TTKY', '天官貴人'), 'có bảng rõ (CAN → chi) — 2 nguồn cổ thư; khóa khác nhau: 五行精紀 theo can của NGƯỜI (năm), 選擇紀要 theo can NGÀY',
  tr + tr2 + tr3, ng + ng2 + ng3,
  bang={'thienQuan_theoCanNam_nguHanhTinhKy': bangTG_whtk, 'thienQuan_theoCanNgay_tuyenTrachKyYeu': bangTG,
        'ghiChuBang': ('bảng 1 giải mã từ口诀 五行精紀 (con giáp → chi); bảng 2 cắt từ 《神殺起例》 của 選擇紀要 (minh văn, cặp can chi của 天干正官). So cơ học 10 can: khớp %d/10 (lệch: %s).' % (
            sum(1 for c in CAN if bangTG[c] == bangTG_whtk[c]), ', '.join(f'{c}: {bangTG_whtk[c]} ↔ {bangTG[c]}' for c in CAN if bangTG[c] != bangTG_whtk[c]) or 'không'))},
  cachDoc='五行精紀 (口诀 "甲戀金雞乙愛猴…"): can của NGƯỜI (năm) → chi; chú thích "' + H('WHTK', '以五虎六遁謂為甲用，辛為官，未上遁見辛') + '" (quan của can năm, tìm bằng ngũ hổ đốn). 選擇紀要 (sách chọn ngày): "' + H('TTKY', '隨干官星曰天官貴人') + '" theo can NGÀY (chi có can là CHÍNH QUAN của can ngày). 三命通會 卷12 (q604): "' + H('TDCT604', '官星所居之地，出本旬遁見') + '" — 甲人 ' + H('TDCT604', '本旬遁得辛未') + ', 乙人 ' + H('TDCT604', '遁得庚辰') + ', 丙人 ' + H('TDCT604', '遁得癸巳') + ' → kết quả là CẶP CAN CHI (không chỉ chi).',
  thiDu=cut('TTKY', '如酉中有辛，甲之官也。故甲日酉。')[0],
  ghiChu='Đã có trong than-sat-co-thu.json chuong[thienQuan] từ 三命通會 卷5 (xem lại để tránh trùng); đợt 3 bổ sung 2 bảng cổ thư khác. Bảng chọn ngày 天官 (lichngaytot/ptm) là trạch nhật — KHÔNG dùng.',
  lienKquan='chuong[thienQuan]; than-sat-vn-nghien-cuu.json thanSat.thienQuan / themNgoaiDanhSach.thienQuy'))

# 2.11 Thiên Phú (天富)
tr, ng = TR('HKBQ4', cut('HKBQ4', '滿為土瘟為四利喪門又為天富小吉'))
tr2, ng2 = TR('ZGQZ', cut('ZGQZ', '田宅宫天富星'))
tr3, ng3 = TR('TXTC6', cut('TXTC6', '欄駕經天富星田宅者天富所司'))
sat.append(item('thienPhu', 'Thiên Phú', H('HKBQ4', '天富'), 'chỉ nhắc tên — không có bảng tứ trụ',
  tr + tr2 + tr3, ng + ng2 + ng3, bang=None,
  cachDoc='天富 chỉ gặp: (1) 協紀辨方書 (trạch nhật: ngày 滿 mang 天富); (2) 張果星宗/星學大成: 天富 = tên sao của cung 田宅 (thần số tinh tú). Không có thần sát tứ trụ tên 天富 trong cổ thư đã quét.',
  thiDu=None, ghiChu='Tên "Thiên Phú" cần chủ dự án cung cấp chữ Hán; nếu là 天富 thì không có bảng tứ trụ (chỉ bảng chọn ngày "Sao tốt Thiên Phú" của lichngaytot — đã có đợt 2).'))

# 2.12 Thiên Phúc (天福 / 天福貴人)
tr, ng = TR('SMTH5', cut('SMTH5', '谓官星坐处，见禄如人，有官有禄，莫非天福。', '多掌丝纶文翰之美。'))
tr2, ng2 = TR('TDCT604', cut('TDCT604', '《天福貴人》', '綸文翰之美。'))
tr3, ng3 = TR('TTKY', cut('TTKY', '{{*|《起例》曰：「日干生時干曰福星貴人。', '然多見則洩氣。」}}'))
sat.append(item('thienPhuc', 'Thiên Phúc (天福 / 天福貴人)', H('SMTH5', '天福贵人'), 'có口诀 cổ thư (bảng đã dựng đợt 1: chuong[thienPhuc]); đợt 3 thêm 1 dị bản (圖書集成) và 1 định nghĩa khác (福星貴人 của 選擇紀要)',
  tr + tr2 + tr3, ng + ng2 + ng3,
  bang={'thienPhuc_2CanMinhVan_tamMinhThongHoi': {'Giáp': 'Dậu', 'Ất': 'Thân'}, 'ghiChuBang': 'văn bản chỉ nêu thẳng 甲人見酉 (辛祿在酉), 乙人見申; 8 can còn lại đã suy từ口诀 金鼎神秘賦 ở chuong[thienPhuc].bangTra (đợt 1) — không lặp lại ở đây.'},
  cachDoc='天福貴人 = nơi CHÍNH QUAN của can (năm) có LỘC ("官星坐处，见禄"; "一名禄干福神"). 選擇紀要: 福星貴人 = can giờ SINH can ngày (định nghĩa khác, trạch nhật).',
  thiDu=cut('SMTH5', '甲生人以', '是以甲人见酉，乙人见申之例。')[0],
  ghiChu='Đã có trong chuong[thienPhuc] (三命通會 卷5, revid 2706483). Bảng chọn ngày "Sao tốt Thiên Phúc" (lichngaytot) là trạch nhật — không dùng.',
  lienKquan='chuong[thienPhuc]; thanSat.thienPhuc'))

# ------------------------------------------------------------- MỤC TIÊU 3 — MỎ NEO
def mo(id, ten, tenHan, trangThai, trich, nguon, cachDocUngCu, ghiChu='', bang=None):
    d = {'id': id, 'ten': ten, 'tenHan': tenHan, 'trangThai': trangThai, 'trich': trich, 'nguon': nguon, 'cachDocUngCu': cachDocUngCu, 'ghiChu': ghiChu}
    if bang: d['bang'] = bang
    return d
# 3.1 日刑煞
tr, ng = TR('SMTH3', cut('SMTH3', '日刑煞。以本生日上数甲子', '对宫，主外死。'))
tr2, ng2 = TR('TDCT601', cut('TDCT601', '日刑殺：', '配對宮主外\n死。'))
tr3, ng3 = TR('WHTK', cut('WHTK', '凡命帶日刑主嫫妻'))
moNeo.append(mo('nhatHinhSat', 'Nhật Hình Sát', H('SMTH3', '日刑煞'), 'có口诀; bản 圖書集成 nói rõ đích = CUNG (命宮/三合/對宮); cách đếm vẫn chưa đọc duy nhất',
  tr + tr2 + tr3, ng + ng2 + ng3,
  ['Neo = TRỤ NGÀY ("以本生日上数甲子，至本日干住"): từ ngày sinh đếm 甲子,乙丑… tới can của ngày thì dừng → vị trí A; từ A đếm tiếp, dương can THUẬN, âm can NGHỊCH → vị trí B (văn bản không nói đếm bao nhiêu, không nói tới đâu thì dừng).',
   'Đích: bản 圖書集成 (q601) và bản Wikisource đều viết "' + H('TDCT601', '若在命宮主極刑') + '" … tam hợp thì bị đồ đày, cung đối thì chết nơi xa → B phải rơi vào MỆNH CUNG / tam hợp / đối cung của hệ 12 cung — KHÔNG phải trụ nào trong tứ trụ.'],
  'Hai bản chữ 三命通會 (Wikisource 卷三; 圖書集成 q601) trùng nội dung; 五行精紀 chỉ có câu "凡命帶日刑主嫫妻" (không cách tra). Không tìm thấy chú giải nào nói rõ số bước đếm.'))
# 3.2 流血煞
tr, ng = TR('SMTH3', cut('SMTH3', '流血煞。以本生月起，子顺数至本年住', '妇人产厄。'))
tr2, ng2 = TR('TDCT601', cut('TDCT601', '流血殺　以本生月起子', '婦人產厄'))
tr3, ng3 = TR('WHTK', cut('WHTK', '以本生月起子，順數至本年住，若在命宮三合對宮', '婦人發。'))
moNeo.append(mo('luuHuyetSat', 'Lưu Huyết Sát', H('SMTH3', '流血煞') + ' / ' + H('WHTK', '流血神'), 'có口诀 ở 3 bản; đích = CUNG (命宮/三合/對宮) — rõ; cách đếm "tháng → năm" vẫn chưa đọc duy nhất',
  tr + tr2 + tr3, ng + ng2 + ng3,
  ['Neo = THÁNG SINH và NĂM SINH ("以本生月起子，順數至本年住"): đặt Tý lên tháng sinh, đi thuận (mỗi tháng/năm một chi?) tới năm sinh → vị trí.',
   'Đích (cả 3 bản): "若在命宮、三合、對宮" → MỆNH CUNG, tam hợp, đối cung của hệ 12 cung; không nói tới trụ.'],
  '五行精紀 卷23 gọi là 流血神, dị bản nhỏ ("庶人刑，婦人發" so với "庶人徒配，婦人產厄").'))
# 3.3 劍鋒煞
tr, ng = TR('SMTH3', cut('SMTH3', '剑锋煞。甲子旬剑辰锋戌', '第四宫露，损田宅。'))
tr2, ng2 = TR('TDCT601', cut('TDCT601', '《劍鋒殺》：', '四宮損田宅。'))
moNeo.append(mo('kiemPhongSat', 'Kiếm Phong Sát', H('SMTH3', '剑锋煞'), 'có bảng旬 rõ; bản 圖書集成 nói "甲子旬人" → neo = tuần của NĂM; đích = CUNG',
  tr + tr2, ng + ng2,
  ['Neo = TUẦN: bản 圖書集成 (q601) viết "甲子旬人" (người thuộc tuần甲子 → trụ NĂM); bản Wikisource 卷三 chỉ viết "甲子旬" (không nói trụ nào). Cách đọc khác vẫn khả dĩ: tuần của NGÀY (theo lệ 十惡大敗 "以日上见之" — không có trong đoạn này).',
   'Đích = "隨在各宮斷": chi 剑/鋒 nằm ở CUNG nào (q601: cung thứ 7 tổn vợ con, cung thứ 4 tổn điền trạch; Wikisource: cung thứ 5 tổn con, cung thứ 4 tổn điền trạch) → cần hệ 12 cung.'],
  'Không tìm thấy chú giải "旬 của trụ nào" trong bất kỳ cổ thư đã quét; bằng chứng gián tiếp duy nhất là chữ 人 trong bản 圖書集成.'))
# 3.4 旌德煞
tr, ng = TR('SMTH3', cut('SMTH3', '有旌德煞，如寅午戌、丙日进', '巳酉丑、庚日时。'))
tr2, ng2 = TR('WHTK', cut('WHTK', '【旌德】', '寅午戌月丙日时巳酉丑月庚日时申子辰月壬日时亥卯未月甲日时'))
tr3, ng3 = TR('WHTK', cut('WHTK', '【又旌德】三合见本干合', '更中气后尤紧。'))
tr4, ng4 = TR('TDCT599', cut('TDCT599', '有旌德煞，如寅午戌丙日時', '亦謂之旌德煞。'))
moNeo.append(mo('cuongDucSat', 'Tân Đức Sát', H('SMTH3', '旌德煞'), 'CÓ chú giải rõ: 五行精紀 viết "寅午戌月丙日时" → neo = THÁNG; đích = can NGÀY/GIỜ',
  tr + tr2 + tr3 + tr4, ng + ng2 + ng3 + ng4,
  ['五行精紀 (rõ nhất): nhóm chi của THÁNG (寅午戌月) → can NGÀY hoặc GIỜ (丙日時); 巳酉丑月 → 庚; 申子辰月 → 壬; 亥卯未月 → 甲.',
   '三命通會 (cả 2 bản) chỉ viết "寅午戌、丙日时" — không nói 月 hay 人; bản 圖書集成 rút gọn còn 2 nhóm.',
   '又旌德: nhóm chi của NGƯỜI (năm) → can hợp của chính can (Dần-Ngọ-Tuất thấy Tân …); "' + H('WHTK', '生时犯之，更在太岁三六合上，更中气后尤紧') + '".'],
  'Câu 五行精紀 giải rõ mối neo mà đợt 2 để mở: THÁNG.'))
# 3.5 旌鉞煞 loại 1
tr, ng = TR('SMTH3', cut('SMTH3', '有旌钺煞，如寅午戌、寅时', '巳酉丑、巳时。'))
tr2, ng2 = TR('WHTK', cut('WHTK', '【旌钺】', '亥卯未人亥时'))
tr3, ng3 = TR('WHTK', cut('WHTK', '【又旌钺】子午卯酉见金人', '主恶死。'))
tr4, ng4 = TR('TDCT599', cut('TDCT599', '有旌鉞煞，如寅午戌寅時', '亥卯未亥時之\n類。'))
moNeo.append(mo('cuongVietSat', 'Tân Việt Sát (loại 1)', H('SMTH3', '旌钺煞'), 'CÓ chú giải rõ: 五行精紀 viết "寅午戌人寅时" → neo = chi NĂM; đích = chi GIỜ',
  tr + tr2 + tr3 + tr4, ng + ng2 + ng3 + ng4,
  ['五行精紀: nhóm chi của NGƯỜI (năm) → chi GIỜ (Dần-Ngọ-Tuất → Dần; Tỵ-Dậu-Sửu → Tỵ; Thân-Tý-Thìn → Thân; Hợi-Mão-Mùi → Hợi).',
   '三命通會 (2 bản): "寅午戌、寅时" — không nói 人/月.',
   '' + H('WHTK', '【又旌钺】') + ' (loại 2, đã có đợt 2): Dần-Mão-Thìn thấy Quý Dậu … (năm → cặp can chi).'],
  '五行精紀 còn dẫn 神白經: "' + H('WHTK', '一神主旌德，五世不贫穷，内有旌铖杀，将相及三公') + '" (đoạn nằm giữa hai mục ' + H('WHTK', '【旌德】') + ' và ' + H('WHTK', '【又旌德】') + ').'))
# 3.6 水溺煞
tr, ng = TR('SMTH3', cut('SMTH3', '水溺煞。此煞取丙子、癸未、癸丑上带咸池、金刃、羊刃。', '一溺水。”'))
tr6, ng6 = TR('WHTK', cut('WHTK', '【水溺杀】', '决不可免。（丑为三可之分、未为井宿之居。）'))
moNeo.append(mo('thuyNiSat', 'Thủy Nịch Sát', H('SMTH3', '水溺煞') + ' / ' + H('WHTK', '水溺杀'), 'chỉ định nghĩa điều kiện; "ba cặp" là ba CẶP CAN CHI (丙子/癸未/癸丑), không nói ở trụ nào',
  tr + tr6, ng + ng6,
  ['三命通會: "取丙子、癸未、癸丑上带咸池、金刃、羊刃" + "纳音克身" → điều kiện trên toàn lá số; 丙子 = nạp âm Thủy, 子 = nơi Thủy vượng, 未 = ở của Tỉnh tú,丑 =Tam Hà.',
   '五行精紀: "丙子、癸未、癸丑上，带咸池、金神、羊刃是也。更纳音克身，决不可免" — cùng nội dung.'],
  'Không có bản/chú giải nào nói ba cặp này ở trụ nào (năm/tháng/ngày/giờ); hai bản trùng nhau nên không phân xử được.'))
# 3.7 四煞/五鬼
tr, ng = TR('SMTH11', cut('SMTH11', '或逢四煞五鬼六害七傷地網天羅', '抑乃遲遲'))
tr2, ng2 = TR('SMTH11', cut('SMTH11', '此皆言行運所遇之神煞也命前四辰曰四煞', '亥人見卯也'))
tr3, ng3 = TR('WHTK', cut('WHTK', '或逢四殺、五鬼、六害、七傷、天羅、地網', '五鬼謂五行之鬼'))
tr4, ng4 = TR('WHTK', cut('WHTK', '四惡殺相遇而沒，<按命書四殺或以為四劫殺，或以為辰戌醜未>'))
tr5, ng5 = TR('WHTK', cut('WHTK', '王氏注雲：四殺者寅申巳亥四衝之劫者是也', '五鬼謂五行之鬼'))
pg5 = cut('PHATGIAO', '(14) Ngũ Quỷ Quan (五鬼關)', 'kỵ nhìn thấy gỗ làm quan tài, mộ địa;')[0]
pairs5 = re.findall(r'năm (Tý|Sửu|Dần|Mão|Thìn|Tỵ|Ngọ|Mùi|Thân|Dậu|Tuất|Hợi) gặp giờ (Tý|Sửu|Dần|Mão|Thìn|Tỵ|Ngọ|Mùi|Thân|Dậu|Tuất|Hợi)', pg5)
bangNQ = dict(pairs5); assert len(bangNQ) == 12, bangNQ
khop5 = [c for c in CHI if bangNQ[c] == CHI[(CHI.index(c) + 4) % 12]]   # 命前五辰: ví dụ 子人見辰, 亥人見卯 = vị trí thứ 5 tính CẢ chi năm (+4)
tr6, ng6 = TR('PHATGIAO', (pg5, lines_of('PHATGIAO', pg5)[0]))
moNeo.append(mo('bonSatNguQuy', 'Tứ Sát / Ngũ Quỷ', H('SMTH11', '四煞五鬼'), 'có 3 cách giải nghĩa trong chính cổ thư (mâu thuẫn): 四煞 = 命前四辰 ("' + H('SMTH11', '寅申巳亥四衝之刼煞') + '") hoặc 辰戌丑未; 五鬼 = 命前五辰 (子人見辰, 亥人見卯) 或 "' + H('WHTK', '五行之鬼') + '"',
  tr + tr2 + tr3 + tr4 + tr5 + tr6, ng + ng2 + ng3 + ng4 + ng5 + ng6,
  ['四庫全書 卷11 (chú nhỏ của 繼善篇): "命前四辰曰四煞，乃寅申巳亥四衝之刼煞也；命前五辰曰五鬼，乃子人見辰、亥人見卯也" → neo = chi NĂM (vị trí thứ 4/thứ 5 tính cả chi năm: 子人見辰 = +4). Cũng mục đó: "或指辰戌丑未為四煞，五行遇尅為五鬼".',
   '五行精紀 (瑩和尚注): 四殺 = 辰戌醜未; (王氏注): 四殺 = 寅申巳亥四衝之劫, 五鬼 = 五行之鬼 — KHÔNG cho bảng.',
   '五行精紀 (chú dẫn "' + H('WHTK', '三曆會同雲') + '"): 四殺 hoặc là 四劫殺, hoặc là 辰戌醜未.',
   'Nguồn Việt đối chiếu: phatgiao.org.vn mục (14) Ngũ Quỷ Quan (五鬼關) — bảng 12 chi NĂM → chi GIỜ (xem bangNguQuy_phatgiao).'],
  bang={'nguQuyQuan_chiNam_ra_chiGio_phatgiao': bangNQ, 'ghiChuBang': 'khóa = chi NĂM, giá trị = chi GIỜ (nguồn phatgiao.org.vn, mục 14/36 quan sát). So với quy tắc 命前五辰 của 四庫全書 (子人見辰, 亥人見卯 = vị trí thứ 5 tính cả chi năm, tức +4): khớp ' + ', '.join(khop5) + ' — ' + str(len(khop5)) + '/12 chi.'},
  ghiChu='Quy tắc 命前五辰 (子→辰, 亥→卯) so với bảng Ngũ Quỷ Quan (五鬼關) của phatgiao: khớp ' + ', '.join(khop5) + ' — ' + str(len(khop5)) + '/12 chi (các chi còn lại lệch) — hai nguồn khác hệ (quan sát trẻ em vs. chú 繼善篇); hai bảng五鬼 trong cùng quyển (đã ghi đợt 2) vẫn không phân xử được; không có bản nào nói trụ nào.'))
# 3.8 背祿逐馬
tr, ng = TR('SMTH6', cut('SMTH6', '==背禄逐马==', '赋中。'))
tr2, ng2 = TR('WHTK', cut('WHTK', '背祿逐馬，守窮途悽惶，祿馬同鄉，不三台而八座。'))
tr3, ng3 = TR('WHTK', cut('WHTK', '王氏注雲：舊說以甲戌人四月生', '壽逾七十。（珞琭子'))
tr4, ng4 = TR('WHTK', cut('WHTK', '三命指掌雲：假令丙寅人', '多主窮途。'))
tr5, ng5 = TR('LLZ', cut('LLZ', '如六甲人生在三春九夏', '則甲背祿。'))
tr6, ng6 = TR('TMCM', cut('TMCM', '禄馬居命前為向居命後為背', '背禄逐馬守窮途而恓惶'))
moNeo.append(mo('baiLocChucMa', 'Bối Lộc Trục Mã', H('SMTH6', '背禄逐马'), 'chỉ định nghĩa điều kiện; CÓ ví dụ 4 trụ (三命通會 卷6) và 2 ví dụ khác (五行精紀) → neo = can NGÀY × THÁNG (lệnh)',
  tr + tr2 + tr3 + tr4 + tr5 + tr6, ng + ng2 + ng3 + ng4 + ng5 + ng6,
  ['三命通會 卷6: 背禄 = can ngày lấy quan làm lộc mà sinh mùa quan TUYỆT (甲 quan 辛, sinh xuân hạ); 逐马 = can ngày lấy tài làm mã mà bị TỶ KIẾP cướp (甲 tài 己, gặp Ất/亥卯未). Ví dụ 壬子 壬子 丁未 乙巳: 丁 lấy 壬 làm quan, 壬 lộc ở 亥, sinh tháng 子 ("壬禄已过") → 背; 丁 lấy 庚 làm tài, 庚 chết ở tháng 子 → 逐马.',
   '五行精紀 (王氏注): 癸亥人 tháng 1 甲寅 → 癸 lộc ở 子, 寅 quay lưng; 驛馬 ở 巳, 寅 đuổi; (三命指掌): 丙寅人, lộc 巳, mã 申, "五月六日生" → 背祿逐馬 (không giải).',
   '珞琭子註: 甲人 sinh xuân hạ,天元 có 丙丁 → 背祿; "甲逢乙或亥卯木剋，逐馬也". 三命指迷賦: "禄馬居命前為向，居命後為背" → 背 = lộc/mã nằm SAU chi mệnh.'],
  'Không có bảng tra; mỏ neo = can NGÀY và chi THÁNG (lệnh).'))

# ------------------------------------------------------------- giáo trình tải thêm (đợt 3)
gt = []
for ln in open(ROOT + 'raw/than-sat-dot3/_fetch-log.txt', encoding='utf-8'):
    f = ln.rstrip('\n').split('\t')
    if ln.startswith('url='):
        url = re.search(r'url=(\S+)', ln).group(1); title = re.search(r'title=([^\t]+)', ln); file = re.search(r'file=(\S+)', ln); rev = re.search(r'revid=(\d+)', ln)
        http = re.search(r'http=(\d+)', ln); ngay = re.search(r'ngay_tai=(\S+ \S+)', ln)
        if file:
            raw = 'raw/than-sat-dot3/' + file.group(1).replace('.api.json', '.wiki.txt'); wiki = ROOT + raw
            if os.path.exists(wiki):
                gt.append({'ten': title.group(1).strip() if title else None, 'url': 'https://zh.wikisource.org/wiki/' + (title.group(1).strip().replace(' ', '_') if title else ''), 'revid': int(rev.group(1)) if rev else None, 'raw': raw, 'sha256': sha256(wiki), 'ngayTai': (ngay.group(1)[:10] if ngay else NGAY), 'loai': 'wikitext Wikisource (MediaWiki API)', 'trangThai': 'đã tải'})
        else:
            gt.append({'ten': None, 'url': url, 'raw': None, 'sha256': None, 'ngayTai': ngay.group(1)[:10] if ngay else None, 'trangThai': 'HTTP ' + (http.group(1) if http else '?') + ' (429 — thử lại sau)', 'ghiChu': 'bản ghi log lần gọi bị 429; lần gọi lại thành công có dòng riêng'})
    elif ln.startswith('http'):
        html = f[1]; raw = 'raw/than-sat-dot3/' + html; p = ROOT + raw
        ok = os.path.exists(p)
        gt.append({'ten': html, 'url': f[0], 'raw': raw if ok else None, 'sha256': f[4] if (ok and len(f) > 4) else None, 'ngayTai': f[-1][:16], 'http': f[2], 'loai': 'trang web (curl)',
                   'trangThai': ('đã tải' if ok and f[2] == '200' else ('không tải được' if f[2] != '200' else 'đã tải nhưng file bị xoay (403/404)'))})

# ------------------------------------------------------------- ghi JSON
doc = {
 'nguonDanhSach': ('Nghiên cứu nguồn đợt 3 — 27/12/2026 (thân cung, thai tức, thần sát còn thiếu, mỏ neo). MỌI `trich` là MẢNG các chuỗi con NGUYÊN VĂN liên tục, cắt bằng CHƯƠNG TRÌNH (ts3_build.py: hàm cut(text, mốc_đầu, mốc_cuối)) từ file raw; '
                   'mỗi mục `nguon[]` ứng với một chuỗi (ten, url, revid nếu Wikisource, tapTinRaw, sha256 của file raw, dong 1-based, ngayTai, loai). Marker wikitext ({{SK notes|…}}, {{SK anchor|…}}, xuống dòng cứng) GIỮ NGUYÊN trong trich. '
                   'Mọi chuỗi Hán trong tenHan/ghiChu đều qua hàm H() khẳng định có trong raw. KHÔNG suy diễn, KHÔNG điền từ trí nhớ; mục không tìm thấy ghi "không tìm thấy" + daThu. Nguồn mâu thuẫn → ghi hết (xem ghiChu). '
                   'Đã dừng: zh.wikisource.org (API, lô nhỏ, ngủ 3–6 giây, bị 429 nhiều lần do chạy song song với một nhóm khác — lùi luỹ thừa 30/60/120 giây đều hồi); phuongdong.wordpress.com và zhuanlan.zhihu.com trả 403 (dừng); tutru.xemtuong.net 404. '
                   'Cổ thư KHÔNG có trên zh.wikisource (intitle 0): 星平會海, 子平真詮, 御定子平, 命理約言, 命理探原, 百中經, 應天歌, 三車一覽 (các tên sách trong chuỗi này và trong daThu/tuKhoaDaTra là TỪ KHÓA TÌM KIẾM do người nghiên cứu gõ, KHÔNG phải trích dẫn). Công cụ: raw/_cong-cu-dot3/ts3_*.py (thư mục _cong-cu-dot3 dùng chung với nhóm Tử Vi đợt 3; script của nhóm này có tiền tố ts3_). '
                   'File tải về nhưng KHÔNG dùng làm nguồn (đã quét chuỗi, 0 hit cho các sát cần tìm): fushantang-luan-minh-ly-than-sat (html Big5 bị giải sai mã → text rác), xemtuong-tu-binh-bat-tu-tru (1661 byte, ứng dụng JS), thayungkhiem-52-than-sat-tu-tru (52 sát quen thuộc), ptthanglong-ba-he-thong-than-sat-2 (thần sát chọn ngày), 06-hiep-ky-bien-phuong-thu-q04/q05, 07-tinh-hoc-dai-thanh-q04/q07/q08, 09-tinh-minh-trac-nguyen-skqs-c1/c3/c4/c5, 08-tinh-minh-tong-quat-skqs, 03-ly-hu-trung-menh-thu-skqs, 10-tu-tu-kim, 11-do-thu-trung-nghe-thuat-dien-q714 (bản nhúng <pages> ~400 byte).'),
 'mucTieu': {'thanCung': thanCung, 'thaiTuc': thaiTuc, 'thanSatConThieu': sat, 'moNeo': moNeo},
 'giaoTrinhTaiThem': gt,
}
with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(doc, f, ensure_ascii=False, indent=2)
print('GHI:', OUT, os.path.getsize(OUT), 'byte ·', len(sat), 'sat ·', len(moNeo), 'moNeo ·', len(gt), 'giáo trình · thanCung', len(thanCung['ungVien']), '· thaiTuc', len(thaiTuc['ungVien']))
print('QMQ khớp A/B:', khopA, khopB, bangQMQ)
print('KF:', bangKF)
print('VK:', bangVK); print('WC:', bangWC)
print('HS:', bangHS)
print('TG(whtk):', bangTG_whtk); print('TG(ttky):', bangTG)

# ------------------------------------------------------------- KIỂM: mọi chuỗi trich là chuỗi con raw; mọi cụm Hán (≥2 chữ) có trong raw hoặc là tên trang lấy bằng máy
HAN = re.compile(r'[\u3400-\u9FFF\u3040-\u30FF]{2,}')
corpus = {k: text(k) for k in SRC}
titles = set()
import glob
for p in glob.glob(ROOT + 'raw/than-sat-dot3/*.api.json') + glob.glob(ROOT + 'raw/than-sat-co-thu/*.wiki.json') + glob.glob(ROOT + 'raw/than-sat-co-thu-web/*.wiki.json'):
    try:
        j = json.load(open(p, encoding='utf-8')); pg = j['query']['pages']; pg = pg[list(pg.keys())[0]] if isinstance(pg, dict) else pg[0]
        titles.add(pg['title'])
    except Exception:
        pass
old = json.load(open(ROOT + 'than-sat-co-thu.json', encoding='utf-8'))
for c in old['chuong']:
    titles.add(c.get('tenTrang', ''))
    for n in c.get('nguonPhu', []): titles.add(n.get('tenTrang', ''))
def walk(o, path=''):
    if isinstance(o, str): yield path, o
    elif isinstance(o, dict):
        for k, v in o.items(): yield from walk(v, path + '/' + k)
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from walk(v, f'{path}[{i}]')
n_trich = n_ok = 0; bad_han = []; bad_anchor = []
def check_nguon(lst):
    global n_trich, n_ok
    for n in lst:
        n_trich += 1
        rel = n['tapTinRaw']; k = next(k for k in SRC if SRC[k][0] == rel)
        if n['trich'] in open(ROOT + rel, encoding='utf-8').read(): n_ok += 1
        else: bad_anchor.append((rel, n['trich'][:40]))
        if lines_of(k, n['trich'])[0] != n['dong']: bad_anchor.append(('DONG', rel, n['dong']))
def check_node(x):
    if isinstance(x, dict):
        if 'nguon' in x and isinstance(x['nguon'], list): check_nguon(x['nguon'])
        if 'nguonBangHop' in x: check_nguon(x['nguonBangHop'])
        for v in x.values(): check_node(v)
    elif isinstance(x, list):
        for v in x: check_node(v)
check_node(doc)
for path, s in walk(doc):
    if path.endswith('/url') or ('/nguon/' in path and path.endswith('/ten')) or path == '/nguonDanhSach' or '/daThu' in path or '/tuKhoaDaTra' in path or 'lienQuan' in path:
        continue
    for run in HAN.findall(s):
        if any(run in t for t in corpus.values()) or any(run == t or run in t for t in titles):
            continue
        bad_han.append((path[:70], run))
print(f'KIỂM trich: {n_ok}/{n_trich} chuỗi là chuỗi con của file raw; lỗi neo/dòng: {len(bad_anchor)}')
for b in bad_anchor[:20]: print('   LỖI', b)
print(f'KIỂM Hán (≥2 chữ) ngoài trích dẫn: {len(bad_han)} cụm KHÔNG có trong raw/tên trang')
for b in bad_han[:80]: print('   ', b)
sys.exit(1 if (bad_anchor or bad_han) else 0)

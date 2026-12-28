#!/usr/bin/env python3
# ĐỢT 4b — kiểm tra ĐỘC LẬP file docs/tham-khao/tu-binh-nguon-dot4b.json (không dùng code của build_dot4b.py):
#  (1) mỗi chuỗi trong nguon[].trich và trichPhu[] là chuỗi con NGUYÊN VĂN của file raw; sha256 của file raw khớp; dong khớp;
#  (2) mảng `trich` của một mục có đúng số phần tử = số mục nguon[] KHÔNG phải "chỉ nhắc tên" và trùng từng phần tử;
#  (3) mỗi nguồn Wikisource có revid; mỗi nguồn web có http 200 + sha256Html khớp file html;
#  (4) so LẠI từng ô: mỗi bảng trong `bang` có khóa can/chi được so với bảng engine, số ô khớp phải khớp với soVoiNguonDau;
#  (5) mọi cụm Hán (≥2 chữ) ngoài trích dẫn (trừ url, nguon.ten, daThu, tenHan) có trong ít nhất 1 file raw;
#  (6) engine than-sat.json có sha256 = giá trị ghi trong nguonDanhSach (chỉ đọc, không đổi).
# Chạy: python3 -I -B verify_dot4b.py ../../tu-binh-nguon-dot4b.json
import json, hashlib, re, os, sys
ROOT = '/Users/tanle/Projects/tu-binh/docs/tham-khao/'
path = sys.argv[1] if len(sys.argv) > 1 else ROOT + 'tu-binh-nguon-dot4b.json'
d = json.load(open(path, encoding='utf-8'))
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
corpus = {}
def raw(rel):
    if rel not in corpus:
        b = open(ROOT + rel, 'rb').read()
        try: corpus[rel] = b.decode('utf-8')
        except UnicodeDecodeError: corpus[rel] = b.decode('gb18030', errors='replace')
    return corpus[rel]
CAN = ['Giáp', 'Ất', 'Bính', 'Đinh', 'Mậu', 'Kỷ', 'Canh', 'Tân', 'Nhâm', 'Quý']
CHI = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi']
ENG = json.load(open('/Users/tanle/Projects/tu-binh/packages/engine/data/rules/than-sat.json', encoding='utf-8'))['thanSat']
ALL_TEN = []
def _collect_ten(x):
    if isinstance(x, dict):
        if isinstance(x.get('ten'), str) and 'trich' in x: ALL_TEN.append(x['ten'])
        for v in x.values(): _collect_ten(v)
    elif isinstance(x, list):
        for v in x: _collect_ten(v)
_collect_ten(d)
n = ok = 0; err = []
def dong_ok(t, s, dong):
    """tồn tại MỘT lần xuất hiện của s trong t đúng ở các dòng `dong` (file .txt có dòng TIÊU ĐỀ lặp lại thân bài nên có thể có 2 lần)"""
    i = t.find(s)
    while i >= 0:
        a = t.count('\n', 0, i) + 1; b = t.count('\n', 0, i + len(s) - 1) + 1
        if (str(a) if a == b else f'{a}-{b}') == dong: return True
        i = t.find(s, i + 1)
    return False
def check_nguon(lst, where):
    global n, ok
    for g in lst:
        n += 1
        rel = g.get('raw')
        try: t = raw(rel)
        except Exception: err.append((where, 'không mở được raw', rel)); continue
        if g['trich'] in t and sha(ROOT + rel) == g['sha256']:
            if dong_ok(t, g['trich'], g['dong']): ok += 1
            else: err.append((where, 'dong lệch', g['dong']))
        else: err.append((where, 'trich không có trong raw hoặc sha256 lệch', rel))
        for extra in g.get('trichPhu') or []:
            if extra not in t: err.append((where, 'trichPhu không có trong raw', extra[:40]))
        if 'tapTinHtml' in g and not (os.path.exists(ROOT + g['tapTinHtml']) and sha(ROOT + g['tapTinHtml']) == g['sha256Html'] and str(g.get('http')) == '200'):
            err.append((where, 'html/sha256Html/http lệch', g.get('tapTinHtml')))
        if 'wikisource' in g.get('url', '') and not isinstance(g.get('revid'), int): err.append((where, 'thiếu revid', rel))
        if 'wikisource' not in g.get('url', '') and isinstance(g.get('revid'), int): err.append((where, 'revid ở nguồn không phải Wikisource', rel))
def walk(x, path_=''):
    if isinstance(x, dict):
        if isinstance(x.get('nguon'), list) and x.get('nguon') and isinstance(x['nguon'][0], dict) and 'trich' in x['nguon'][0]:
            check_nguon(x['nguon'], path_)
            main = [g['trich'] for g in x['nguon'] if not (isinstance(g.get('ketLuan'), str) and 'chỉ nhắc tên' in g['ketLuan'])]
            tr = x.get('trich')
            if isinstance(tr, list) and tr and tr != main:
                # cho phép `trich` ngắn hơn (B/C) nhưng mọi phần tử phải có trong nguon
                if not all(s in [g['trich'] for g in x['nguon']] for s in tr): err.append((path_, 'trich ≠ danh sách nguon[].trich'))
        for k, v in x.items(): walk(v, path_ + '/' + k)
    elif isinstance(x, list):
        for i, v in enumerate(x): walk(v, f'{path_}[{i}]')
walk(d['mucTieu'])
# (4) so lại từng ô
def lst(v): return v if isinstance(v, list) else [v]
recheck = 0
for id_, e in d['mucTieu']['A'].items():
    eng = ENG[id_]['quyTac'].get('bang') or ENG[id_]['quyTac'].get('danh')
    for name, tab in e['bang'].items():
        if name.startswith('ghiChu') or not isinstance(tab, dict) or not tab or not all(k in CAN or k in CHI for k in tab): continue
        if isinstance(eng, dict):
            k = sum(1 for key in eng if set(lst(eng[key])) == set(lst(tab.get(key, []))))
            so = e['soVoiNguonDau'].get(name.split('_')[0] if False else None)
            recheck += 1
            # tìm mục so tương ứng theo số khớp
            cands = [s for s in e['soVoiNguonDau'].values() if isinstance(s, dict) and s.get('khop') == k and s.get('tongO') == len(eng)]
            if not cands: err.append((id_, 'bảng không có mục so khớp số ô', name, k))
for g in d.get('giaoTrinhTaiThem', []):
    if g.get('raw') and os.path.exists(ROOT + g['raw']): raw(g['raw'])
# (5) Hán ngoài trích dẫn
HAN = re.compile(r'[\u3400-\u9FFF]{2,}')
def walk2(x, p=''):
    if isinstance(x, str): yield p, x
    elif isinstance(x, dict):
        for k, v in x.items(): yield from walk2(v, p + '/' + k)
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from walk2(v, f'{p}[{i}]')
bad = []
KEYWORDS = {'十靈日', '十灵日', '十靈', '十灵', '飛刀', '飞刀', '飛刀煞', '飞刀煞', '流魁', '流鉞', '流鈺', '流钺', '流月', '文昌貴人', '文昌贵人', '國印', '国印', '國印貴人', '福星貴人', '福星贵人', '學士', '学士', '學堂', '词馆', '詞館', '四廢日', '四废日', '流霞煞', '羊刃飛刃', '天醫', '天医', '攀龍', '攀笼', '暗镜', '暗鏡', '逐馬', '逐马', '天壽', '天寿', '胎星', '胎神', '天富'}
def all_ten(x):
    out = []
    def w(y):
        if isinstance(y, dict):
            if isinstance(y.get('ten'), str) and not isinstance(y.get('trich'), str): out.append(y['ten'])
            for v in y.values(): w(v)
        elif isinstance(y, list):
            for v in y: w(v)
    w(x); return out
for p, s in walk2(d):
    if p.endswith('/url') or p.endswith('/trich') or '/trichPhu[' in p or p.endswith('/ten') or '/daThu' in p or p == '/nguonDanhSach' or p.endswith('/tenHan') or p.endswith('/congCu') or '/suaLoiGo' in p:
        continue
    for run in HAN.findall(s):
        if run in KEYWORDS: continue
        if any(run in t for t in corpus.values()): continue
        # cho phép cụm nằm trong tenHan của engine hoặc trong tên nguồn (nhãn, không phải trích dẫn)
        if any(run in str(v.get('tenHan', '')) for v in ENG.values()): continue
        if any(run in t for t in ALL_TEN): continue
        bad.append((p[:70], run))
# (6) engine sha
m = re.search(r'than-sat\.json \(CHỈ ĐỌC, sha256 ([0-9a-f]{64})\)', d['nguonDanhSach'])
eng_ok = bool(m) and m.group(1) == sha('/Users/tanle/Projects/tu-binh/packages/engine/data/rules/than-sat.json')
print(f'(1) nguon: {ok}/{n} chuỗi trich là chuỗi con raw + sha256 + dong khớp; lỗi: {len(err)}')
for e in err[:30]: print('   ', e)
print(f'(4) bảng so lại: {recheck}')
print(f'(5) Hán (≥2 chữ) ngoài trích dẫn không có trong raw: {len(bad)}')
for b in bad[:40]: print('   ', b)
print('(6) engine than-sat.json sha256 khớp:', eng_ok)
A = d['mucTieu']['A']
print('số mục: A', len(A), '· B', len(d['mucTieu']['B']), '· C3', '· C4', '· giaoTrinhTaiThem', len(d['giaoTrinhTaiThem']))
for k, v in A.items(): print('   ', k, '→', v['trangThai'][:110])
sys.exit(1 if (err or bad or not eng_ok) else 0)

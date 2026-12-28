#!/usr/bin/env python3
# ĐỢT 4b — dựng docs/tham-khao/tu-binh-nguon-dot4b.json (chỉ dùng Python 3 chuẩn; KHÔNG sửa packages/).
# MỌI `trich` cắt bằng CHƯƠNG TRÌNH: cut(text, mốc_đầu, mốc_cuối) hoặc exact(text, chuỗi) — assert là chuỗi con NGUYÊN VĂN của file raw.
# MỌI `bang` dựng bằng CHƯƠNG TRÌNH từ trich (hàm parse_*), rồi so máy TỪNG Ô với bảng engine (than-sat.json, CHỈ ĐỌC).
# Chạy: python3 -I -B build_dot4b.py   → ghi <tempdir>/tu-binh-dot4b/tu-binh-nguon-dot4b.json (dùng cmp rồi mới chép vào docs/tham-khao/).
import json, hashlib, re, os, sys, datetime, unicodedata

PROJ = '/Users/tanle/Projects/tu-binh/'
TK = PROJ + 'docs/tham-khao/'
RAW = TK + 'raw/'
ENGINE_PATH = PROJ + 'packages/engine/data/rules/than-sat.json'
OUT_DIR = os.path.join(os.environ.get('TMPDIR', '/tmp'), 'tu-binh-dot4b')
OUT = os.path.join(OUT_DIR, 'tu-binh-nguon-dot4b.json')
os.makedirs(OUT_DIR, exist_ok=True)

CAN = ['Giáp', 'Ất', 'Bính', 'Đinh', 'Mậu', 'Kỷ', 'Canh', 'Tân', 'Nhâm', 'Quý']
CAN_H = '甲乙丙丁戊己庚辛壬癸'
CHI = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi']
CHI_H = '子丑寅卯辰巳午未申酉戌亥'
H2V = {h: v for h, v in zip(CHI_H, CHI)} | {h: v for h, v in zip(CAN_H, CAN)}
# con giáp → chi (chỉ dùng để ĐỌC口诀 có chữ con giáp; ánh xạ 12 con giáp là qui ước, ghi rõ trong cachDoc)
ZODIAC = {'鼠': 'Tý', '牛': 'Sửu', '虎': 'Dần', '兔': 'Mão', '龍': 'Thìn', '龙': 'Thìn', '蛇': 'Tỵ', '馬': 'Ngọ', '马': 'Ngọ',
          '羊': 'Mùi', '猴': 'Thân', '雞': 'Dậu', '鸡': 'Dậu', '犬': 'Tuất', '狗': 'Tuất', '豬': 'Hợi', '猪': 'Hợi'}
# tháng âm lịch 1..12 ↔ chi tháng (qui ước; ghi rõ trong cachDoc)
MONTH_CHI = ['Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi', 'Tý', 'Sửu']
CN_MONTH = {'正': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9, '十': 10, '十一': 11, '冬': 11, '十二': 12, '腊': 12, '臘': 12}
SEASON_CHI = {'春': ['Dần', 'Mão', 'Thìn'], '夏': ['Tỵ', 'Ngọ', 'Mùi'], '秋': ['Thân', 'Dậu', 'Tuất'], '冬': ['Tý', 'Sửu', 'Hợi']}
V_LOW = {}
for v in CAN + CHI:
    V_LOW[v.lower()] = v
    V_LOW[unicodedata.normalize('NFD', v.lower())] = v

# ----------------------------------------------------------------- raw / metadata
_cache = {}
def raw_text(rel):
    if rel not in _cache:
        b = open(TK + rel, 'rb').read()
        try:
            _cache[rel] = b.decode('utf-8')
        except UnicodeDecodeError:
            _cache[rel] = b.decode('gb18030', errors='replace')
    return _cache[rel]

def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()

def mtime_gmt7(path):
    ts = os.stat(path).st_mtime
    return datetime.datetime.fromtimestamp(ts, datetime.timezone(datetime.timedelta(hours=7))).strftime('%Y-%m-%d %H:%M')

def log_time(rawrel):
    """giờ tải GMT+7 ghi trong _fetch-log*.txt gần file (nếu có); không có → mtime."""
    d, base = os.path.split(rawrel)
    for n in sorted(os.listdir(TK + d)) if os.path.isdir(TK + d) else []:
        if n.startswith('_fetch-log') and n.endswith('.txt'):
            for line in open(TK + d + '/' + n, encoding='utf-8', errors='replace'):
                if base in line or base.replace('.render.txt', '.render.html') in line or (base + '.html') in line or base.replace('.txt', '.html') in line:
                    m = re.search(r'(2026-\d\d-\d\d)[ T](\d\d:\d\d(?::\d\d)?)', line)
                    if m:
                        return f'{m.group(1)} {m.group(2)} (ghi trong {n})'
    return mtime_gmt7(TK + rawrel) + ' (mtime file raw)'

def log_revid(rawrel):
    d, base = os.path.split(rawrel)
    slug = base.rsplit('.', 2)[0] if base.endswith('.wiki.txt') else base.rsplit('.', 2)[0]
    api = f'{d}/{slug}.api.json'
    if os.path.exists(TK + api):
        try:
            dd = json.load(open(TK + api, encoding='utf-8'))
            return dd['query']['pages'][0]['revisions'][0]['revid']
        except Exception:
            pass
    for n in os.listdir(TK + d) if os.path.isdir(TK + d) else []:
        if n.startswith('_fetch-log') and n.endswith('.txt'):
            for line in open(TK + d + '/' + n, encoding='utf-8', errors='replace'):
                if (base in line or base.replace('.render.txt', '.render.html') in line) and 'revid=' in line:
                    m = re.search(r'revid=(\d+)', line)
                    if m:
                        return int(m.group(1))
    # đợt 1: revid ghi trong docs/tham-khao/than-sat-co-thu.json ("tapTin" → "revid")
    j1 = TK + 'than-sat-co-thu.json'
    if os.path.exists(j1):
        _found = []
        def _walk(x):
            if isinstance(x, dict):
                if x.get('tapTin') == base and isinstance(x.get('revid'), int):
                    _found.append(x['revid'])
                for v in x.values(): _walk(v)
            elif isinstance(x, list):
                for v in x: _walk(v)
        try:
            _walk(json.load(open(j1, encoding='utf-8')))
        except Exception:
            pass
        if _found:
            assert len(set(_found)) == 1, _found
            return _found[0]
    return None

def cut(text, a, b):
    m = re.search(r'^={20,}$', text, re.M)          # file .txt do extract.py tạo: 6 dòng meta + '====' → cắt phần THÂN BÀI, không cắt dòng TIÊU ĐỀ
    start = m.end() if m and m.start() < 400 else 0
    i = text.find(a, start)
    if i < 0:
        i = text.find(a)
    assert i >= 0, f'không thấy mốc đầu: {a[:40]!r}'
    j = text.find(b, i)
    assert j >= 0, f'không thấy mốc cuối: {b[:40]!r}'
    s = text[i:j + len(b)]
    assert s in text
    return s

def exact(text, s):
    assert s in text, f'không có nguyên văn: {s[:60]!r}'
    return s

def dong_of(text, s):
    m = re.search(r'^={20,}$', text, re.M)          # file .txt do extract.py tạo có 6 dòng meta + dòng '===='; ưu tiên lần xuất hiện SAU đó
    start = m.end() if m and m.start() < 400 else 0
    i = text.find(s, start)
    if i < 0:
        i = text.find(s)
    a = text.count('\n', 0, i) + 1
    b = text.count('\n', 0, i + len(s) - 1) + 1
    return str(a) if a == b else f'{a}-{b}'

NGUON_CNT = {}
def src(key, ten, url, rawrel, loai, trich, htmlrel=None, http=None, **extra):
    text = raw_text(rawrel)
    assert trich in text, f'{key}: trich không phải chuỗi con raw'
    assert trich, key
    g = {'loai': loai, 'ten': ten, 'url': url, 'raw': rawrel, 'dong': dong_of(text, trich), 'sha256': sha(TK + rawrel),
         'ngayTai': log_time(rawrel), 'trich': trich}
    rv = log_revid(rawrel)
    if rv and ('wikisource' in url):
        g['revid'] = rv
    if htmlrel:
        g['tapTinHtml'] = htmlrel
        g['sha256Html'] = sha(TK + htmlrel)
        g['http'] = str(http)
    g['_key'] = key
    g.update(extra)
    return g

# ----------------------------------------------------------------- parsers (dựng bảng từ trich)
def lst(x):
    return x if isinstance(x, list) else [x]

def parse_pairs_gz(s):
    """甲辰、乙亥… → [ 'Giáp Thìn', … ] (cặp can-chí liền nhau)"""
    out = []
    for m in re.finditer(r'([' + CAN_H + '])([' + CHI_H + '])', s):
        out.append(H2V[m.group(1)] + ' ' + H2V[m.group(2)])
    return out

def parse_koujue(trich):
    """口诀 dạng '甲鸡乙犬丙羊加，丁是猴乡…' → {can: chi}. Đọc THEO TỪNG NHÓM: một dãy k can liên tiếp, bỏ qua chữ nối
    (是見见逢逐向入到赶带骑… = mọi chữ không phải can/chi/con giáp), rồi dãy m ký hiệu (con giáp hoặc chi) liên tiếp.
    m == k → ghép tuần tự 1:1 ('甲乙巳午' → 甲巳, 乙午); m == 1 → k can cùng một chi ('丙戊申宮' → 丙,戊→申). Kết quả là cách
    đọc CƠ HỌC, ghi trong cachDoc; con giáp → chi theo bảng ZODIAC."""
    def sym(c):
        if c in ZODIAC: return ZODIAC[c]
        if c in CHI_H: return H2V[c]
        return None
    res, i, n, groups = {}, 0, len(trich), []
    while i < n:
        if trich[i] in CAN_H:
            cans = []
            while i < n and trich[i] in CAN_H:
                cans.append(H2V[trich[i]]); i += 1
            while i < n and sym(trich[i]) is None and trich[i] not in '，。；、：「」,.:;':
                i += 1
            syms = []
            while i < n and sym(trich[i]) is not None:
                syms.append(sym(trich[i])); i += 1
            groups.append((cans, syms))
            if len(syms) == len(cans):
                for k, v in zip(cans, syms): res[k] = [v]
            elif len(syms) == 1:
                for k in cans: res[k] = list(syms)
            elif len(syms) > 1:
                for k, v in zip(cans + [cans[-1]] * (len(syms) - len(cans)), syms): res[k] = [v]
        else:
            i += 1
    # câu nối KHÔNG có can ("更逢鼠穴", "更逢鼠穴最高强") → ghép vào nhóm can đứng ngay trước
    for m in re.finditer(r'[，。；]\s*(更逢|又逢|再见|又见)([' + ''.join(ZODIAC) + CHI_H + '])', trich):
        if groups:
            for k in groups[-1][0]:
                res.setdefault(k, [])
                if sym(m.group(2)) not in res[k]: res[k].append(sym(m.group(2)))
    return {k: (v[0] if len(v) == 1 else v) for k, v in res.items()}

def parse_cn_start_rule(trich):
    """'正月起戌順行十二辰' → {chiTháng: chi} (tháng 1 = Dần khởi ở chi ghi trong câu, đi thuận)"""
    m = re.search(r'正月起([' + CHI_H + r'])順行', trich)
    assert m, trich
    start = CHI.index(H2V[m.group(1)])
    return {MONTH_CHI[k]: CHI[(start + k) % 12] for k in range(12)}

def parse_x_months(trich):
    """'寅月为戌，卯月为亥，…' → {chiTháng: chi}"""
    out = {}
    for m in re.finditer(r'([' + CHI_H + r'])月为([' + CHI_H + r'])', trich):
        out[H2V[m.group(1)]] = H2V[m.group(2)]
    return out

def parse_seq10(s):
    m = re.search('[' + CHI_H + ']{10}', s)
    assert m, s
    return dict(zip(CAN, [H2V[c] for c in m.group(0)]))

def parse_wiki_row(line):
    """hàng bảng wiki '||' hoặc bảng text '|': ô đầu = nhãn; các ô sau chỉ nhận ô là 1–2 chữ chi; phải đủ 10 ô giá trị (cột 甲…癸)."""
    cells = [c.strip() for c in re.split(r'\s*\|+\s*', line.strip().strip('|'))]
    vals = [([H2V[ch] for ch in c] if len(c) > 1 else H2V[c]) for c in cells[1:] if re.fullmatch('[' + CHI_H + ']{1,2}', c)]
    assert len(vals) == 10, cells
    return dict(zip(CAN, vals))

def parse_season_days(trich):
    """春庚申、辛酉，夏壬子… → {chiTháng: ['Canh Thân','Tân Dậu']} theo SEASON_CHI"""
    out = {}
    for m in re.finditer('([' + ''.join(SEASON_CHI) + '])([^' + ''.join(SEASON_CHI) + ']*)', trich):
        days = parse_pairs_gz(m.group(2))
        if not days:
            continue
        for chi in SEASON_CHI[m.group(1)]:
            out[chi] = days
    return out

def parse_cn_month_rule(trich):
    out = {}
    for m in re.finditer('(' + '|'.join(sorted(CN_MONTH, key=len, reverse=True)) + ')月生见([' + CHI_H + '])', trich):
        out[MONTH_CHI[CN_MONTH[m.group(1)] - 1]] = H2V[m.group(2)]
    return out

def parse_cn_month_seq(trich):
    """'正月起辰，二月在巳，三月在午…' → {chiTháng: chi}"""
    out = {}
    for m in re.finditer('(' + '|'.join(sorted(CN_MONTH, key=len, reverse=True)) + ')月[起在]([' + CHI_H + '])', trich):
        out[MONTH_CHI[CN_MONTH[m.group(1)] - 1]] = H2V[m.group(2)]
    return out

# LỖI GÕ trong nguyên văn tiếng Việt (chỉ áp cho đúng các token này, ghi lại trong `suaLoiGo`).
# Ở vị trí CHI: "tị" = Tỵ, "tí" = Tý, "hơi" = Hợi. Ở vị trí CAN: "tị" = Kỷ, "hợi" = Quý (không có can tên tị/hợi).
TYPO_CHI = {'tị': 'Tỵ', 'tí': 'Tý', 'hơi': 'Hợi'}
TYPO_CAN = {'tị': 'Kỷ', 'hợi': 'Quý'}
SUA_LOI = []
def _nfd(s):
    return unicodedata.normalize('NFD', s.lower())
def _strip(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')
def vl(s, kind, typomap=None):
    """token tiếng Việt → tên chuẩn; trả (tên_chuẩn | None, nguyên văn). kind='can' | 'chi'.
    (1) khớp đúng có dấu (so sánh NFD); (2) khớp khi bỏ dấu CHỈ khi không mơ hồ (Tý/Tỵ, Trí… đều mất dấu); (3) bảng lỗi gõ."""
    pool = CAN if kind == 'can' else CHI
    k = _nfd(s)
    for v in pool:
        if _nfd(v) == k:
            return v, s
    ks = _strip(s)
    cand = [v for v in pool if _strip(v) == ks]
    if len(cand) == 1:
        return cand[0], s
    if typomap:
        for t, v in typomap.items():
            if _nfd(t) == k:
                SUA_LOI.append(f'vị trí {kind}: "{s}" → đọc là "{v}"')
                return v, s
    return None, s

def parse_vn_month_rule(trich):
    """'chi tháng dần còn gặp sửu ; …' → {chiTháng: (chi, nguyên văn)}"""
    out, raw_tokens = {}, {}
    for m in re.finditer(r'chi tháng ([^\s;]+)\s+còn gặp\s+([^\s.;]+)', trich, re.I):
        k, _ = vl(m.group(1), 'chi', TYPO_CHI); v, rawv = vl(m.group(2), 'chi', TYPO_CHI)
        if k:
            out[k] = v if v else rawv; raw_tokens[k] = f'{m.group(1)} → {m.group(2)}'
    return out, raw_tokens

def parse_vn_can_rule(trich):
    """'Can ngày, năm giáp thấy tị ; Can ngày, năm bính, mậu\\nthấy thân ; …' → ({can: (chi|nguyên văn)}, nguyên văn)"""
    out, raw_tokens = {}, {}
    flat = re.sub(r'\s+', ' ', trich)
    for m in re.finditer(r'Can ngày, năm ([^;]+?)\s+thấy\s+([^\s.;]+)', flat, re.I):
        cans = [vl(x.strip(), 'can', TYPO_CAN)[0] for x in m.group(1).split(',') if x.strip()]
        v, rawv = vl(m.group(2), 'chi', TYPO_CHI)
        for k in cans:
            if k:
                out[k] = v if v else rawv
                raw_tokens[k] = f'"{m.group(1).strip()} thấy {m.group(2)}"'
    return out, raw_tokens

# ----------------------------------------------------------------- so máy
def compare(engine, table):
    """so TỪNG Ô: engine {k: str|list} vs table {k: str|list}; trả khớp n/m, một phần, lệch, thiếu."""
    res = {'tongO': len(engine), 'khop': 0, 'motPhan': [], 'lech': [], 'thieu': []}
    for k in engine:
        e = set(lst(engine[k]))
        if k not in table or table[k] in (None, '', []):
            res['thieu'].append(k); continue
        s = set(lst(table[k]))
        if e == s:
            res['khop'] += 1
        elif s & e:
            res['motPhan'].append({'o': k, 'engine': sorted(e), 'nguon': sorted(s)})
        else:
            res['lech'].append({'o': k, 'engine': sorted(e), 'nguon': sorted(s)})
    res['ketLuan'] = ('khớp toàn bộ' if not res['motPhan'] and not res['lech'] and not res['thieu']
                      else f"khớp {res['khop']}/{res['tongO']}" + (f", một phần {len(res['motPhan'])}" if res['motPhan'] else '') + (f", lệch {len(res['lech'])}" if res['lech'] else '') + (f", thiếu {len(res['thieu'])}" if res['thieu'] else ''))
    return res

ENG = json.load(open(ENGINE_PATH, encoding='utf-8'))['thanSat']
assert sha(ENGINE_PATH)  # chỉ đọc
ENGINE_SHA = sha(ENGINE_PATH)

def entry(id_, **kw):
    e = {'id': id_, 'ten': ENG[id_]['ten'], 'tenHan': ENG[id_]['tenHan'],
         'bangEngine': ENG[id_]['quyTac'].get('bang') or ENG[id_]['quyTac'].get('danh'),
         'kieuEngine': ENG[id_]['quyTac'].get('kieu'), 'truEngine': ENG[id_]['quyTac'].get('tru')}
    e.update(kw)
    return e

def finalize(e, nguon_list, bang, so, trangThai, ghiChu, daThu=None, **extra):
    e['trangThai'] = trangThai
    e['trich'] = [g['trich'] for g in nguon_list]
    e['nguon'] = nguon_list
    e['bang'] = bang
    e['soVoiNguonDau'] = so
    if daThu:
        e['daThu'] = daThu
    e['ghiChu'] = ghiChu
    e.update(extra)
    return e

WS = 'https://zh.wikisource.org/wiki/'
TD = '欽定古今圖書集成/博物彙編/藝術典/'
A = {}

# ================================================================ A. vanXuong 文昌
id_ = 'vanXuong'; eng = ENG[id_]['quyTac']['bang']
r1 = 'raw/than-sat-co-thu-web/05-tuyen-trach-ky-yeu-thuong-bien.wiki.txt'
t1 = raw_text(r1)
q1 = cut(t1, '===歲貴<sub>陰陽</sub>ㆍ歲祿ㆍ文昌星ㆍ文曲星===', '|文昌星{{*|祿前四位。}}||巳||午||申||酉||申||酉||亥||子||寅||卯')
b1 = parse_wiki_row('|文昌星||巳||午||申||酉||申||酉||亥||子||寅||卯')
r2 = 'raw/than-sat-co-thu-web/03-do-thu-trung-nghe-thuat-dien-q568.render.txt'
t2 = raw_text(r2)
q2 = cut(t2, '### 文昌〈此星入垣主大貴〉', '戌在辛之方位，以其有從魁河魁夾之也')
b2 = parse_seq10(exact(t2, '巳午申酉申酉亥戌寅卯'))
r3 = 'raw/than-sat-co-thu-web/03-do-thu-trung-nghe-thuat-dien-q587.render.txt'
t3 = raw_text(r3)
q3 = cut(t3, '《文昌星例》詩曰：「甲乙巳午報君知', '癸人見兔上雲梯。」')
b3 = parse_koujue(q3)
r4 = 'raw/nguon-dot4b/ncc.com.tw/bat-zi-co-van-than-sat.txt'
t4 = raw_text(r4)
q4 = cut(t4, '| 神煞 | 含義 | 甲 | 乙 | 丙 | 丁 | 戊 | 己 | 庚 | 辛 | 壬 | 癸 |', '| 文昌 | 聰明好學 | 巳 | 午 | 申 | 酉 | 申 | 酉 | 亥 | 子 | 寅 | 卯 |')
b4 = parse_wiki_row('| 文昌 | 聰明好學 | 巳 | 午 | 申 | 酉 | 申 | 酉 | 亥 | 子 | 寅 | 卯')
r5 = 'raw/than-sat-dot3/zhuxingsheng-than-sat-tra-phap.html'
t5 = raw_text(r5)
q5 = exact(t5, '甲乙巳午报君知，丙戊申宫丁己鸡。庚猪辛鼠壬逢虎，癸人见卯入云梯')
b5 = parse_koujue(q5)
r6 = 'raw/than-sat-vn/dongquang-van-xuong.txt'
t6 = raw_text(r6)
q6 = cut(t6, 'Cách tra là lấy can ngày, can năm làm chuẩn', 'thấy dần ; Can ngày, năm hợi thấy mão ;')
SUA_LOI.clear(); b6, tok6 = parse_vn_can_rule(q6); sua6 = list(SUA_LOI)
ng = [src('vx1', '選擇紀要/上編 (Wikisource) — bảng 歲貴·歲祿·文昌星·文曲星 (年干。橫看)', WS + '選擇紀要/上編', r1, 'wikitext Wikisource (MediaWiki API, đợt 2)', q1),
      src('vx2', '欽定古今圖書集成·藝術典·第568卷 (星命部·果老星宗) — 文昌〈此星入垣主大貴〉 (口诀 + lời giải) và dòng bảng 《文昌〉', WS + TD + '第568卷', r2, 'bản dựng Wikisource (action=parse → html → text, đợt 2)', q2, trichPhu=[exact(t2, '《文昌》：　利小試，　巳午申酉申酉亥戌寅卯')]),
      src('vx3', '欽定古今圖書集成·藝術典·第587卷 (星命部) — 《文昌星例》詩', WS + TD + '第587卷', r3, 'bản dựng Wikisource (action=parse → html → text, đợt 2)', q3),
      src('vx4', 'ncc.com.tw — 八字古文「神煞表」 (web Đài Loan hiện đại)', 'https://www.ncc.com.tw/fate/paleo/bg/bg_37.htm', r4, 'trang web (curl → html → text, đợt 4b)', q4, htmlrel='raw/nguon-dot4b/ncc.com.tw/bat-zi-co-van-than-sat.html', http=200),
      src('vx5', '传习子平 zhuxingsheng.com — 神煞查法总表与起法口诀 (dữ liệu nhúng trong HTML, thẻ文昌)', 'https://www.zhuxingsheng.com/tools/mingli/shensha-chafa.html', r5, 'trang web (curl, đợt 3; trích từ dữ liệu nhúng trong HTML)', q5, htmlrel='raw/than-sat-dot3/zhuxingsheng-than-sat-tra-phap.html', http=200),
      src('vx6', 'Đông Quang (dongquangus.com) — Sao VĂN XƯƠNG trong Tứ trụ (web Việt, 17/11/2018)', 'https://www.dongquangus.com/2018/11/sao-van-xuong-trong-tu-tru.html', r6, 'trang web Việt (đợt 1, đã có trên đĩa)', q6, htmlrel='raw/than-sat-vn/dongquang-van-xuong.html', http=200)]
so = {g['_key']: compare(eng, b) for g, b in zip(ng, [b1, b2, b3, b4, b5, b6])}
A[id_] = finalize(entry(id_), ng, {
    'chonTrachKyYeu_vanXuongSat_namCan': b1, 'quaLaoTinhTo_q568_bang': b2, 'quaLaoTinhTo_q587_choKoujue': b3,
    'ncc_bang': b4, 'zhuxingsheng_koujue': b5, 'dongquang_vn': b6,
    'ghiChuBang': 'khóa = can (năm/ngày), giá trị = chi. Bảng ncc + zhuxingsheng đọc bằng parse_wiki_row/parse_koujue; con giáp → chi theo 12 con giáp (鸡→Dậu, 鼠→Tý…).'},
    so, 'có cổ thư — khớp (選擇紀要 10/10) + có cổ thư — LỆCH (果老星宗 q568/q587: Tân → 戌, engine Tý)',
    'Cổ thư: 選擇紀要 (bảng chữ, ghi chú "祿前四位", cột "年干") khớp 10/10; 果老星宗 (q568 口诀 "庚豬辛犬", q587 "庚豬辛戌", kèm lời giải "獨辛不以生，而以戌為文昌") khớp 9/10, LỆCH ô Tân: cổ thư 戌 (Tuất) vs engine Tý. Dòng口诀 q568 viết "丙戊申宮丁巳雞" (khác q587 "丁己雞"; dòng bảng q568 và lời giải đều cho 丁/己→酉) — ghi nguyên văn, không sửa. Nguồn thứ hai hiện đại: ncc.com.tw (bảng) và zhuxingsheng (口诀 "庚猪辛鼠") khớp 10/10; Việt: dongquangus.com khớp về giá trị nhưng nguyên văn có 2 chỗ ghi sai tên can ("đinh, tị thấy dậu" — engine Đinh/Kỷ→Dậu; "hợi thấy mão" — engine Quý→Mão): ' + json.dumps(tok6, ensure_ascii=False) + '. Engine trước đây ghi "CHỈ nguồn Việt (1 nguồn: kaigold.vn)" — bản raw/than-sat-vn/dongquang-van-xuong.txt đã có từ đợt 1 nhưng chưa được liệt kê.',
    neo='Engine: can năm hoặc can ngày. 選擇紀要 ghi "年干。橫看"; dongquang ghi "can ngày, can năm"; zhuxingsheng ghi nguồn "年干 / 日干".', suaLoiGo=sua6)

# ================================================================ A. thienY 天醫
id_ = 'thienY'; eng = ENG[id_]['quyTac']['bang']
r1 = 'raw/than-sat-dot3/06-hiep-ky-bien-phuong-thu-q04.wiki.txt'; t1 = raw_text(r1)
q1 = cut(t1, '總要厯曰天醫者天之巫醫其日宜請藥避病尋巫禱祀', '如正月建寅三合為寅午戌而戌為寅之後辰是也餘倣此')
b1 = parse_cn_start_rule(q1)   # "正月起戌順行十二辰"
r2 = 'raw/nguon-dot4b/w.china95.net/329.txt'; t2 = raw_text(r2)
q2 = cut(t2, '正月生见丑，二月生见寅', '查法: 以月支查其它地支，见者为是。')
b2 = parse_cn_month_rule(q2)
r3 = 'raw/nguon-dot4b/shenjige.cn/tian-yi.txt'; t3 = raw_text(r3)
q3 = cut(t3, '正月生见丑，二月生见寅', '十二月生见子。')
b3 = parse_cn_month_rule(q3)
r4 = 'raw/nguon-dot4b/xifengduzui.com/tian-yi.txt'; t4 = raw_text(r4)
q4 = cut(t4, '天医贵人要如何查询呢？其实比较简单', '这就是天医贵人的查法。')
b4 = parse_x_months(q4); assert len(b4) == 12, b4
r5 = 'raw/nguon-dot4b/sina.cn/tian-yi.txt'; t5 = raw_text(r5)
q5a = cut(t5, '天医：正月起辰，二月在巳', '冬月在申，腊月在酉。')
b5a = parse_cn_month_seq(q5a.split('\n')[0])
b5b = parse_cn_month_seq(q5a.split('\n')[2])
q5c = cut(t5, '今人流传月令后一位“病符”为“天医”，可留备一说。', '十二月生见子。')
b5c = parse_cn_month_rule(q5c)
r6 = 'raw/than-sat-vn/dongquang-thien-y.txt'; t6 = raw_text(r6)
q6 = cut(t6, 'Lấy chi tháng để tra các chi khác trong Tứ trụ .', 'chi tháng hợi còn gặp tuất .')
SUA_LOI.clear(); b6, tok6 = parse_vn_month_rule(q6); sua6 = list(SUA_LOI)
ng = [src('ty1', '欽定協紀辨方書 (四庫全書本)/卷04 — 天醫 (trạch nhật)', WS + '欽定協紀辨方書_(四庫全書本)/卷04', r1, 'wikitext Wikisource (MediaWiki API, đợt 3)', q1),
      src('ty2', '元亨利贞网 w.china95.net — 四柱八字神煞之天医 (web Trung hiện đại)', 'https://w.china95.net/329', r2, 'trang web (curl → html → text, đợt 4b)', q2, htmlrel='raw/nguon-dot4b/w.china95.net/329.html', http=200),
      src('ty3', '神机阁 shenjige.cn — 八字神煞解析——天医贵人 (墨谷先生, 2022-11-21)', 'https://www.shenjige.cn/details/sUrY9jtsh.html', r3, 'trang web (curl → html → text, đợt 4b)', q3, htmlrel='raw/nguon-dot4b/shenjige.cn/tian-yi.html', http=200),
      src('ty4', '西风独醉的博客 xifengduzui.com — 八字中天医贵人的作用和查法 (2020-01-27)', 'https://www.xifengduzui.com/article497.html', r4, 'trang web (curl → html → text, đợt 4b)', q4, htmlrel='raw/nguon-dot4b/xifengduzui.com/tian-yi.html', http=200),
      src('ty5', '新浪 k.sina.cn — 命带天医者… (琴鹤堂易学, 2017-03-30): 天医/地医 + "病符天医"留备一说', 'https://k.sina.cn/article_3876048085_e707ccd50010025f9.html', r5, 'trang web (curl → html → text, đợt 4b)', q5c, htmlrel='raw/nguon-dot4b/sina.cn/tian-yi.html', http=200, trichPhu=[q5a]),
      src('ty6', 'Đông Quang (dongquangus.com) — Sao THIÊN Y trong môn Tứ trụ (web Việt, 17/11/2018)', 'https://www.dongquangus.com/2018/11/sao-thien-y-trong-mon-tu-tru-tu-binh.html', r6, 'trang web Việt (đợt 1, đã có trên đĩa)', q6, htmlrel='raw/than-sat-vn/dongquang-thien-y.html', http=200)]
so = {g['_key']: compare(eng, b) for g, b in zip(ng, [b1, b2, b3, b4, b5c, b6])}
so['sina_天医(正月起辰)'] = compare(eng, b5a); so['sina_地医(正月起戌)'] = compare(eng, b5b)
A[id_] = finalize(entry(id_), ng, {
    'hiepKyBienPhongThu_q04_trachNhat': b1, 'china95': b2, 'shenjige': b3, 'xifengduzui_banVanChinh': b4,
    'sina_tianYi_thang1_Thin': b5a, 'sina_diYi_thang1_Tuat': b5b, 'sina_benhPhuThienY': b5c, 'dongquang_vn': b6,
    'ghiChuBang': 'khóa = chi THÁNG (tháng 1 = Dần … tháng 12 = Sửu), giá trị = chi gặp 天醫. Bảng 協紀/xifengduzui dựng theo câu "正月起戌，順行十二辰" (tháng k → chi tháng k+8).'},
    so, 'có cổ thư — LỆCH (協紀辨方書: 天醫 trạch nhật "正月起戌" = chi tháng+8; engine = chi tháng−1) + có nguồn thứ hai — khớp (china95, shenjige, dongquangus: 12/12)',
    'Cổ thư duy nhất có phép 天醫 là 協紀辨方書 (sách TRẠCH NHẬT, không phải thần sát tứ trụ): ' + exact(t1, '厯例曰天醫者正月起戌順行十二辰') + ' → lệch toàn bộ 12 ô so với engine (Dần→Tuất thay vì Dần→Sửu). Nguyên văn cách của engine: ' + exact(t2, '正月生见丑，二月生见寅') + '… ' + 'Cách của engine (chi tháng − 1) có ở: china95.net, shenjige.cn (khớp 12/12), dongquangus.com (Việt, khớp 12/12; nguyên văn ghi "hơi" cho chi Hợi — lỗi gõ), và ở k.sina.cn dưới tên ' + exact(t5, '今人流传月令后一位“病符”为“天医”，可留备一说。') + ' (cùng trang nêu ' + exact(t5, '天医：正月起辰') + ' và ' + exact(t5, '地医：正月起戌') + '). xifengduzui nêu cả hai cách, cho là ' + exact(t4, '但在传统阴阳五行中以《协纪辨方书》为准') + '. ' + 'Nguồn mâu thuẫn → ghi hết, không chọn thay. 三命通會/五行精紀 chỉ nhắc tên 天醫 trong danh sách (吉神/太歲十二殺), không có bảng.',
    neo='Engine: trụ THÁNG (chi tháng − 1). Nguồn hiện đại: "以月支查其它地支" / "Lấy chi tháng để tra các chi khác trong Tứ trụ".', suaLoiGo=sua6)

# ================================================================ A. quocAn 國印貴人
id_ = 'quocAn'; eng = ENG[id_]['quyTac']['bang']
r1 = r2 = 'raw/than-sat-co-thu-web/03-do-thu-trung-nghe-thuat-dien-q568.render.txt'; t1 = raw_text(r1)
q1 = cut(t1, '### 祿勳陽刃唐符國印〈唐符又名飛刃〉', '申為「國印。」')
q1b = exact(t1, '國印：\u3000主掌印，\u3000戌亥丑寅丑寅辰巳未申。')
b1 = parse_seq10(q1b)
r3 = 'raw/than-sat-co-thu-web/03-do-thu-trung-nghe-thuat-dien-q570.render.txt'; t3 = raw_text(r3)
q3 = cut(t3, '老仙曰：「論命以斗杓卦氣、唐符國印，天雄地雌為主', '朝廷之印也。')
r4 = 'raw/than-sat-co-thu-web/01-than-phong-thong-khao.wiki.txt'; t4 = raw_text(r4)
q4 = cut(t4, '符印，官印之星也。此等星辰，为唐符国印之星。', '专用此二星取贵。')
KOUJUE_QUOCAN = exact(t1, '祿前八位號「唐符」，第九名為「國印宮。」')
COT = exact(t1, '祿勳：　「主勳祿。」　寅卯巳午巳午申酉亥子')
ng = [src('qa1', '欽定古今圖書集成·藝術典·第568卷 (星命部·果老星宗) — 祿勳陽刃唐符國印 (口诀 + bảng)', WS + TD + '第568卷', r1, 'bản dựng Wikisource (action=parse → html → text, đợt 2)', q1, trichPhu=[q1b]),
      src('qa2', '欽定古今圖書集成·藝術典·第570卷 (星命部·果老星宗) — 後天口訣〈李憕問答〉 (định nghĩa 國印)', WS + TD + '第570卷', r3, 'bản dựng Wikisource (action=parse → html → text, đợt 2)', q3),
      src('qa3', '神峰通考 (Wikisource) — 符印 (nói 唐符国印 là của 張果老通玄先生命理)', WS + '神峰通考', r4, 'wikitext Wikisource (MediaWiki API, đợt 2)', q4)]
so = {ng[0]['_key']: compare(eng, b1)}
A[id_] = finalize(entry(id_), ng, {'quaLaoTinhTo_q568_bang': b1, 'ghiChuBang': 'khóa = can (10 cột can, hàng đầu bảng ghi: ' + COT + '), giá trị = chi. Dựng từ dòng bảng "國印：主掌印，戌亥丑寅丑寅辰巳未申";口诀 trong trich: ' + KOUJUE_QUOCAN},
    so, 'có cổ thư — khớp (圖書集成 q568 果老星宗: 10/10)',
    'Bảng 國印 trong 圖書集成 q568 (星命部·果老星宗 — theo 神峰通考: "' + q4 + '") khớp 10/10 với engine (Giáp→Tuất … Quý→Thân). Lưu ý: đây là sao của hệ 果老 (theo nguyên văn 神峰通考 trích ở trên), cổ thư KHÔNG có口诀 nào mang tên 國印 + 貴人 — tên đó là cách gọi của nguồn Việt. Bốn nguồn Việt trước đây đồng thuận 10/10 — nay có cổ thư đối chiếu.',
    cachDoc='果老星宗: ' + KOUJUE_QUOCAN + ' — tính từ vị trí LỘ của can (nguyên văn: ' + exact(t1, '《甲祿到寅\u3000》，卯為陽刃\u3000，酉為。〈《飛刃唐符》。〉\u3000戌為國印') + ' …).')

# ================================================================ A. phucTinhQuyNhan 福星貴人
id_ = 'phucTinhQuyNhan'; eng = ENG[id_]['quyTac']['bang']
r1 = 'raw/than-sat-co-thu-web/01-than-phong-thong-khao.wiki.txt'; t1 = raw_text(r1)
q1 = cut(t1, '福星贵人  解曰：甲丙相邀入虎乡', '壬骑龙背喜非常.')
b1 = {'Giáp': ['Dần', 'Tý'], 'Bính': ['Dần', 'Tý'], 'Ất': ['Sửu'], 'Quý': ['Sửu'], 'Mậu': ['Thân'], 'Kỷ': ['Mùi'], 'Đinh': ['Hợi'], 'Canh': ['Ngọ'], 'Tân': ['Tỵ'], 'Nhâm': ['Thìn']}
assert parse_koujue('戊申己未丁亥遇，乙癸逢牛福禄昌。庚赶马头辛带巳，壬骑龙背') == {'Mậu': 'Thân', 'Kỷ': 'Mùi', 'Đinh': 'Hợi', 'Ất': 'Sửu', 'Quý': 'Sửu', 'Canh': 'Ngọ', 'Tân': 'Tỵ', 'Nhâm': 'Thìn'}
r2 = 'raw/than-sat-co-thu/01-tam-minh-thong-hoi-quan-6.wiki.txt'; t2 = raw_text(r2)
q2 = cut(t2, '==福星贵人==', '若以日遁则非。')
b2 = {'Giáp': ['Dần', 'Tý'], 'Ất': ['Hợi', 'Sửu']}   # chỉ 2 can có trong nguyên văn
r3 = 'raw/than-sat-co-thu-web/05-tuyen-trach-ky-yeu-thuong-bien.wiki.txt'; t3 = raw_text(r3)
q3 = cut(t3, '|日祿||寅||卯||巳||午||巳||午||申||酉||亥||子', '|福星貴人||寅||丑亥||子戌||酉||申||未||午||巳||辰||卯')
b3 = parse_wiki_row('|福星貴人||寅||丑亥||子戌||酉||申||未||午||巳||辰||卯')
assert b3 == {'Giáp': 'Dần', 'Ất': ['Sửu', 'Hợi'], 'Bính': ['Tý', 'Tuất'], 'Đinh': 'Dậu', 'Mậu': 'Thân', 'Kỷ': 'Mùi', 'Canh': 'Ngọ', 'Tân': 'Tỵ', 'Nhâm': 'Thìn', 'Quý': 'Mão'}
r4 = 'raw/than-sat-co-thu-web/05-tuyen-trach-ky-yeu-thuong-bien.wiki.txt'
q4 = cut(t3, '==天干食神<sub>一名福星貴人。取十干隔一位是。</sub>==', '然多見則洩氣。」}}')
ng = [src('fs1', '神峰通考 (Wikisource) — 福星贵人 解曰', WS + '神峰通考', r1, 'wikitext Wikisource (MediaWiki API, đợt 2)', q1),
      src('fs2', '三命通會/卷六 — 福星贵人', WS + '三命通會/卷六', r2, 'wikitext Wikisource (MediaWiki API, đợt 1)', q2),
      src('fs3', '選擇紀要/上編 (Wikisource) — bảng 天官貴人·福星貴人·喜神 (theo can, cột 甲…癸)', WS + '選擇紀要/上編', r3, 'wikitext Wikisource (MediaWiki API, đợt 2)', q3),
      src('fs4', '選擇紀要/上編 (Wikisource) — 天干食神 "一名福星貴人" (định nghĩa khác: 日干生時干)', WS + '選擇紀要/上編', r4, 'wikitext Wikisource (MediaWiki API, đợt 2)', q4)]
so = {g['_key']: compare(eng, b) for g, b in zip(ng[:3], [b1, b2, b3])}
so[ng[3]['_key']] = {'ketLuan': 'định nghĩa khác (天干食神 = 日干生時干), không có bảng can→chi để so'}
A[id_] = finalize(entry(id_), ng, {'thanPhongThongKhao_koujue': b1, 'tamMinhThongHoi_q6_2can': b2, 'chonTrachKyYeu_bang': b3, 'ghiChuBang': 'khóa = can, giá trị = chi (hoặc list chi). thanPhongThongKhao_koujue: Ất/Quý chỉ có Sửu (口诀 "乙癸逢牛", không nêu Mão).'},
    so, 'có cổ thư — LỆCH (神峰通考 khớp 8/10, Ất/Quý chỉ nêu Sửu; 選擇紀要 lệch Giáp/Ất/Bính/Đinh/Quý; 三命通會 chỉ định nghĩa Giáp, Ất)',
    'Ba cổ thư, ba cách: (1) 口诀 神峰通考 (nguyên văn trong trich) → Giáp/Bính Dần+Tý (虎乡 + 鼠穴), Ất/Quý Sửu, Mậu Thân, Kỷ Mùi, Đinh Hợi, Canh Ngọ, Tân Tỵ, Nhâm Thìn: khớp engine 8 can đầy đủ; Ất/Quý engine có [Mão, Sửu] còn cổ thư chỉ nêu Sửu (một phần). (2) 三命通會 卷六 (nguyên văn: ' + exact(t2, '甲人见丙寅、丙子，乙人见丁亥、丁丑') + '; "是以年论") → Giáp Dần/Tý khớp; Ất Hợi/Sửu (engine Mão/Sửu — lệch Hợi/Mão). (3) 選擇紀要 bảng: Giáp Dần; Ất Sửu/Hợi; Bính Tý/Tuất; Đinh Dậu; Mậu Thân; Kỷ Mùi; Canh Ngọ; Tân Tỵ; Nhâm Thìn; Quý Mão → lệch ở Đinh (Dậu vs Hợi), Bính (thêm Tuất, thiếu Dần), Giáp (thiếu Tý), Ất/Quý. 選擇紀要 còn định nghĩa "天干食神 一名福星貴人" (日干生時干) — không phải bảng. Nguồn mâu thuẫn → ghi hết.',
    cachDoc='Engine: can năm hoặc can ngày → chi. 三命通會 卷六 ghi ' + exact(t2, '是以年论') + ' (nói về ' + exact(t2, '《甲丙相') + '…).')

# ================================================================ A. hocSi 學士
id_ = 'hocSi'; eng = ENG[id_]['quyTac']['bang']
r1 = 'raw/than-sat-dot3/zhuxingsheng-than-sat-tra-phap.html'; t1 = raw_text(r1)
q1 = exact(t1, '学堂取天干五行之长生位：甲亥、乙午、丙寅、丁酉、戊寅、己酉、庚巳、辛子、壬申、癸卯')
b1 = {p.split(' ')[0]: p.split(' ')[1] for p in parse_pairs_gz(q1)}
r2 = 'raw/than-sat-co-thu/01-tam-minh-thong-hoi-quan-3.wiki.txt'; t2 = raw_text(r2)
q2 = cut(t2, '==论学堂词馆==', '以类推。')
r3 = 'raw/than-sat-vn/phatgiao-tu-dien-than-sat.txt'; t3 = raw_text(r3)
q3 = exact(t3, '(13) Học Sĩ (學士), người gặp sao này thì có tâm nghiên cứu, lòng hiếu kỳ, muốn tìm hiểu, có năng lực học thuộc lòng, nhớ dai.')
ng = [src('hs1', '传习子平 zhuxingsheng.com — 神煞查法总表与起法口诀 (thẻ 學堂, nguồn "年干 / 日干")', 'https://www.zhuxingsheng.com/tools/mingli/shensha-chafa.html', r1, 'trang web (curl, đợt 3; trích từ dữ liệu nhúng trong HTML)', q1, htmlrel='raw/than-sat-dot3/zhuxingsheng-than-sat-tra-phap.html', http=200),
      src('hs2', '三命通會/卷三 — 论学堂词馆 (學堂 cổ thư theo NẠP ÂM, khác bảng engine)', WS + '三命通會/卷三', r2, 'wikitext Wikisource (MediaWiki API, đợt 1)', q2),
      src('hs3', 'Tự điển Phật học online (phatgiao.org.vn) — mục Thần Sát, (13) Học Sĩ (學士) — chỉ nhắc tên', 'https://phatgiao.org.vn/tu-dien-phat-hoc-online/than-sat-k5336.html', r3, 'trang web Việt (đợt 2, đã có trên đĩa)', q3, htmlrel='raw/than-sat-vn/phatgiao-tu-dien-than-sat.html', http=200)]
so = {ng[0]['_key']: compare(eng, b1)}
so[ng[1]['_key']] = {'ketLuan': 'không so được: 學堂 cổ thư theo nạp âm trụ năm (xem trich), khác khóa với engine (can ngày)'}
so[ng[2]['_key']] = {'ketLuan': 'chỉ nhắc tên 學士, không có bảng'}
A[id_] = finalize(entry(id_), ng, {'zhuxingsheng_xueTang': b1, 'ghiChuBang': 'khóa = can, giá trị = chi; dựng bằng parse_pairs_gz từ chuỗi "甲亥、乙午、丙寅、丁酉、戊寅、己酉、庚巳、辛子、壬申、癸卯".'},
    so, 'có nguồn thứ hai — khớp (zhuxingsheng 學堂 10/10); cổ thư: không tìm thấy thần sát 學士',
    'Cổ thư đã tải (142 file .txt) KHÔNG có thần sát tên 學士: 68 lần 學士/学士 đều là chức danh (ví dụ trong trich: ' + exact(raw_text('raw/than-sat-co-thu-web/02-ngu-hanh-tinh-ky.wiki.txt'), '如韩学士戊戌年丁巳月戊戌日丁巳时是也') + ') — đếm bằng máy (scan_raw.py). 學堂 trong 三命通會 卷三 lấy theo NẠP ÂM của TRỤ NĂM (nguyên văn: ' + exact(t2, '命见辛巳，金长生在巳；辛巳，纳音又属金是也') + ') — khác bảng engine. Bảng engine (Giáp Hợi, Ất Ngọ, Bính Dần, Đinh Dậu, Mậu Dần, Kỷ Dậu, Canh Tỵ, Tân Tý, Nhâm Thân, Quý Mão) khớp 10/10 với zhuxingsheng.com dưới tên 學堂 ("学堂取天干五行之长生位：甲亥、乙午、…") — lưu ý engine ghi tenHan 學士 (theo ptm) còn lophoctutru/zhuxingsheng gọi 學堂. Tự điển Phật học online (Việt) có mục "Học Sĩ (學士)" nhưng chỉ mô tả, không có bảng. Lưu ý: bảng .txt trích từ HTML zhuxingsheng KHÔNG chứa chuỗi này (nằm trong khối dữ liệu nhúng); trích dẫn lấy từ file .html.',
    neo='Engine: can NGÀY. zhuxingsheng: "年干 / 日干".')

# ================================================================ A. tuPhe 四廢
id_ = 'tuPhe'; eng = ENG[id_]['quyTac']['bang']
r1 = 'raw/than-sat-co-thu-web/02-ngu-hanh-tinh-ky.wiki.txt'; t1 = raw_text(r1)
q1 = cut(t1, '【四废日】', '春申酉，夏亥子，秋寅卯，冬巳午，百\n\n事凶。')
b1 = parse_season_days(cut(q1, '三曆会同有正四废日', '冬丙午，丁巳'))
assert b1 == eng, b1
r2 = 'raw/than-sat-dot3/06-hiep-ky-bien-phuong-thu-q05.wiki.txt'; t2 = raw_text(r2)
q2 = cut(t2, '廣聖歴曰四廢者四時衰謝之辰也', '假令庚申辛酉絶於春寅卯辰也他倣此')
b2 = parse_season_days(exact(t2, '歴例曰春庚申辛酉夏壬子癸亥秋甲寅乙卯冬丙午丁巳'))
r3 = 'raw/than-sat-co-thu-web/03-do-thu-trung-nghe-thuat-dien-q600.render.txt'; t3 = raw_text(r3)
q3 = cut(t3, '尤的有四廢日，春庚申，夏壬子，秋', '廢\n者，囚死無用之謂也。')
q3a = cut(q3, '春庚申，夏壬子', '冬丙午')
b3 = parse_season_days(q3a)
_them = parse_pairs_gz(cut(q3, '又添', '丁未'))
b3b = {k: list(v) for k, v in b3.items()}
for (chi, _d), extra in zip([(c, d) for c in SEASON_CHI['春'] for d in [None]], []): pass
for season, extra in zip(['春', '夏', '秋', '冬'], _them):
    for chi in SEASON_CHI[season]:
        b3b[chi] = b3[chi] + [extra]      # SUY ĐỌC: ghép "又添…" theo THỨ TỰ với春夏秋冬 — ghi rõ trong cachDoc
assert _them == ['Tân Dậu', 'Quý Hợi', 'Ất Mão', 'Đinh Mùi'], _them
ng = [src('tp1', '五行精紀 (Wikisource) — 【四废日】', WS + '五行精紀', r1, 'wikitext Wikisource (MediaWiki API, đợt 2)', q1),
      src('tp2', '欽定協紀辨方書 (四庫全書本)/卷05 — 四廢 (trạch nhật, 歴例)', WS + '欽定協紀辨方書_(四庫全書本)/卷05', r2, 'wikitext Wikisource (MediaWiki API, đợt 3)', q2),
      src('tp3', '欽定古今圖書集成·藝術典·第600卷 (星命部·三命通會十九) — 四廢日 (dị bản)', WS + TD + '第600卷', r3, 'bản dựng Wikisource (action=parse → html → text, đợt 2)', q3)]
so = {g['_key']: compare(eng, b) for g, b in zip(ng, [b1, b2, b3])}
so['tp3-ghép-theo-thứ-tự(suy đọc)'] = compare(eng, b3b)
A[id_] = finalize(entry(id_), ng, {'nguHanhTinhKy_chonTuPhue': b1, 'hiepKyBienPhuongThu_q05': b2, 'doThuQ600_diBan_1ngàyMùa': b3, 'doThuQ600_diBan_ghépThêmTheoThứTự_suyĐọc': b3b,
    'ghiChuBang': 'khóa = chi THÁNG, giá trị = 2 ngày (can chí). Mùa → tháng theo: xuân = Dần/Mão/Thìn, hạ = Tỵ/Ngọ/Mùi, thu = Thân/Dậu/Tuất, đông = Tý/Sửu/Hợi (đúng khóa bảng engine).'},
    so, 'có cổ thư — khớp (五行精紀, 協紀辨方書: 10/10) + có cổ thư — LỆCH (圖書集成 q600: đông thêm 丁未 thay 丁巳)',
    '五行精紀 【四废日】: "春庚申、辛酉，夏壬子、癸亥，秋甲寅乙卯，冬丙午，丁巳" và 協紀辨方書 卷五 歴例 "春庚申辛酉夏壬子癸亥秋甲寅乙卯冬丙午丁巳" khớp 10/10 → giải rõ chỗ lệch của nguồn Việt (Bính Ngọ vs Bính Tý): cổ thư là Bính Ngọ (丙午) + Đinh Tỵ (丁巳). Dị bản 圖書集成 q600: "春庚申，夏壬子，秋甲寅，冬丙午，三曆會同，又添辛酉、癸亥、乙卯、丁未" → lệch 1 ngày (丁未 vs 丁巳). 五行精紀 còn nêu "大四废日: 春申酉，夏亥子，秋寅卯，冬巳午" (theo chi, khác bảng). 協紀辨方書 là sách trạch nhật ("其日忌出軍征伐造舍迎親…"), 五行精紀/q600 là sách mệnh.',
    cachDoc='Engine: mùa (theo chi THÁNG) → cặp ngày. Cổ thư: "春…夏…秋…冬…" (mùa), ở mệnh thư là NGÀY tứ phế trong tứ trụ.')

# ================================================================ A. luuHa 流霞
id_ = 'luuHa'; eng = ENG[id_]['quyTac']['bang']
r1 = 'raw/than-sat-co-thu-web/01-than-phong-thong-khao.wiki.txt'; t1 = raw_text(r1)
q1 = cut(t1, '流霞杀  解曰：甲鸡乙犬丙羊加', '女主产后亡。')
b1 = parse_koujue(q1)
assert b1 == eng, b1
r2 = 'raw/than-sat-dot3/zhuxingsheng-than-sat-tra-phap.html'; t2 = raw_text(r2)
q2 = exact(t2, '甲鸡乙犬丙羊加，丁是猴乡戊见蛇；己马庚龙辛逐兔，壬猪癸虎是流霞')
b2 = parse_koujue(q2)
ng = [src('lh1', '神峰通考 (Wikisource) — 流霞杀 解曰', WS + '神峰通考', r1, 'wikitext Wikisource (MediaWiki API, đợt 2)', q1),
      src('lh2', '传习子平 zhuxingsheng.com — 神煞查法总表 (thẻ 流霞, nguồn "年干 / 日干")', 'https://www.zhuxingsheng.com/tools/mingli/shensha-chafa.html', r2, 'trang web (curl, đợt 3; trích từ dữ liệu nhúng trong HTML)', q2, htmlrel='raw/than-sat-dot3/zhuxingsheng-than-sat-tra-phap.html', http=200)]
so = {g['_key']: compare(eng, b) for g, b in zip(ng, [b1, b2])}
A[id_] = finalize(entry(id_), ng, {'thanPhongThongKhao_koujue': b1, 'zhuxingsheng_koujue': b2, 'ghiChuBang': 'khóa = can, giá trị = chi; đọc口诀 bằng parse_koujue (鸡→Dậu, 犬→Tuất, 羊→Mùi, 猴→Thân, 蛇→Tỵ, 马→Ngọ, 龙→Thìn, 兔→Mão, 猪→Hợi, 虎→Dần).'},
    so, 'có cổ thư — khớp (神峰通考: 10/10)',
    '神峰通考 "流霞杀 解曰：甲鸡乙犬丙羊加，丁是猴乡戊见蛇，己马庚龙辛逐兔，壬猪癸虎是流霞。男主他乡死，女主产后亡。" khớp 10/10 với engine, và giải rõ mâu thuẫn nội tại của ptm: Đinh → THÂN (猴鄉), không phải Dậu. zhuxingsheng (hiện đại) cùng口诀, khớp 10/10. Engine trước đây ghi "cổ thư không có chữ 流霞" — thực tế 神峰通考.wiki.txt (đã tải đợt 2) có 2 lần.',
    cachDoc='Engine: can NGÀY. 神峰通考 không nói rõ trụ nào ("解曰" cho thần sát theo can).')

# ================================================================ A. thapLinhNhat 十靈日
id_ = 'thapLinhNhat'; eng = ENG[id_]['quyTac']['danh']
r1 = 'raw/nguon-dot4b/sina.cn/shi-ling-ri-1.txt'; t1 = raw_text(r1)
q1 = cut(t1, '八字中的十灵日，日柱是（甲辰', '聪明伶俐（并非一定是读书好）。')
b1 = parse_pairs_gz(q1)
r2 = 'raw/nguon-dot4b/sohu.com/shi-ling-ri.txt'; t2 = raw_text(r2)
q2 = exact(t2, '十灵日就是八字中日柱为：甲辰、乙亥、丙辰、丁酉、戊午、庚戌、庚寅、辛亥、壬寅、癸未等十个干支其中之一者，为命带十灵。')
b2 = parse_pairs_gz(q2)
r3 = 'raw/nguon-dot4b/sina.cn/shi-ling-ri-2.txt'; t3 = raw_text(r3)
q3 = cut(t3, '十灵日这十个日子\n甲辰、乙亥、丙辰、丁酉、戊午、\n庚戌、庚寅、辛亥、壬寅、癸未', '在命li圈一直有个说法叫灵性开关')
b3 = parse_pairs_gz(q3)
r4 = 'raw/nguon-dot4b/sohu.com/ba-zi-shen-sha-53.txt'; t4 = raw_text(r4)
q4 = cut(t4, '15、十灵日', '此日生者容易出名。')
b4 = ['Quý Mùi']
r5 = 'raw/than-sat-vn/phatgiao-tu-dien-than-sat.txt'; t5 = raw_text(r5)
q5 = exact(t5, '(10) Thập Linh Nhật (十靈日), là ngôi sao thuộc về tôn giáo, người gặp sao này thì có trực giác linh nhuệ, khéo quán sát lời nói, nhìn sắc mặt người, năng lực lãnh ngộ, khéo hiểu ý người, v.v.')
def cmp_days(eng_list, days):
    e, s = set(eng_list), set(days)
    return {'tongO': len(e), 'khop': len(e & s), 'motPhan': [], 'lech': sorted(s - e), 'thieu': sorted(e - s),
            'ketLuan': ('khớp toàn bộ' if e == s else f"khớp {len(e & s)}/{len(e)}" + (f", nguồn thêm {sorted(s - e)}" if s - e else '') + (f", nguồn thiếu {sorted(e - s)}" if e - s else ''))}
ng = [src('tl1', '新浪 k.sina.cn — 马师傅微博 (2026-03-10): 八字中的十灵日', 'https://www.sina.cn/news/detail/5274965994898453.html', r1, 'trang web (curl → html → text, đợt 4b)', q1, htmlrel='raw/nguon-dot4b/sina.cn/shi-ling-ri-1.html', http=200),
      src('tl2', '搜狐 sohu.com — 丙丁先生: 简谈八字命理中的十灵日 (2021-05-12)', 'https://www.sohu.com/a/465999433_406476', r2, 'trang web (curl → html → text, đợt 4b)', q2, htmlrel='raw/nguon-dot4b/sohu.com/shi-ling-ri.html', http=200),
      src('tl3', '新浪 k.sina.cn — 月澄星渡 (2026-11-27): 十灵日里谁最强', 'https://www.sina.cn/news/detail/5369884750906929.html', r3, 'trang web (curl → html → text, đợt 4b)', q3, htmlrel='raw/nguon-dot4b/sina.cn/shi-ling-ri-2.html', http=200),
      src('tl4', '搜狐 sohu.com — 八字五十三种神煞解析 (2021-06-24): mục 15 十灵日 (dị bản: chỉ 癸未)', 'https://www.sohu.com/a/473832356_121138760', r4, 'trang web (curl → html → text, đợt 4b)', q4, htmlrel='raw/nguon-dot4b/sohu.com/ba-zi-shen-sha-53.html', http=200),
      src('tl5', 'Tự điển Phật học online (phatgiao.org.vn) — mục Thần Sát, (10) Thập Linh Nhật (十靈日) — chỉ nhắc tên', 'https://phatgiao.org.vn/tu-dien-phat-hoc-online/than-sat-k5336.html', r5, 'trang web Việt (đợt 2, đã có trên đĩa)', q5, htmlrel='raw/than-sat-vn/phatgiao-tu-dien-than-sat.html', http=200)]
so = {g['_key']: cmp_days(eng, b) for g, b in zip(ng[:4], [b1, b2, b3, b4])}
so[ng[4]['_key']] = {'ketLuan': 'chỉ nhắc tên, không có danh sách ngày'}
A[id_] = finalize(entry(id_), ng, {'sina_1_ngayTru': b1, 'sohu_ngayTru': b2, 'sina_2_ngayTru': b3, 'sohu_53_diBan': b4, 'ghiChuBang': 'danh sách 10 ngày (trụ NGÀY), tên engine.'},
    so, 'có nguồn thứ hai — khớp (3 nguồn Trung hiện đại: 10/10); cổ thư: không tìm thấy',
    'Cổ thư: 0 lần 十靈/十灵 trong 142 file .txt đã tải (scan_raw.py); Wikisource API search "十靈日", "十靈" → 203.395/206.149 kết quả mờ, 15 kết quả đầu đều không phải thần sát (論語, 海內十洲記…). Ba nguồn Trung hiện đại (sina.cn 马师傅微博 2026, sina.cn 月澄星渡 2026, sohu.com 丙丁先生 2021) liệt kê đúng 10 ngày của engine → khớp 10/10, xác nhận cả "Canh Tuất" và "Canh Dần". Dị bản: sohu "八字五十三种神煞解析" mục 15: "通书刊载的十灵日只有癸未日" (1 ngày; câu dẫn 《星平会海》 trong mục này nói về 受气, không phải十靈日). Việt: Tự điển Phật học online có mục "Thập Linh Nhật (十靈日)" nhưng chỉ mô tả; nguồn ptm (đã có) là nguồn bảng Việt duy nhất. baike.baidu.com (mục 十灵日) trả 403 — dừng.',
    daThu=['raw scan: "十靈/十灵" 0/142 file', 'Wikisource list=search: "十靈日" (203395 hit mờ, 15 đầu không phù hợp), "十靈" (206149, không phù hợp)', 'baike.baidu.com/item/十灵日/68352632 → HTTP 403 (dừng site)', 'zhuanlan.zhihu.com/p/7096562036 → không tải (site zhihu 403)'])

# ================================================================ A. phiDao 飛刀
id_ = 'phiDao'; eng = ENG[id_]['quyTac']['bang']
r1 = 'raw/than-sat-co-thu-web/03-do-thu-trung-nghe-thuat-dien-q568.render.txt'; t1 = raw_text(r1)
q1 = cut(t1, '### 祿勳陽刃唐符國印〈唐符又名飛刃〉', '申為「國印。」')
q1b = exact(t1, '《飛刃》：\u3000同前斷，\u3000酉戌子丑子丑卯辰午未')
q1c = exact(t1, '《唐符》\u3000主重權。\u3000〈唐符即飛刃也併凶則以飛刃斷會吉則以唐符論〉')
b1 = parse_seq10(q1b)
assert b1 == eng, b1
r2 = 'raw/than-sat-vn/phatgiao-tu-dien-than-sat.txt'; t2 = raw_text(r2)
q2 = exact(t2, '(43) Phi Nhận (飛刃)')
ng = [src('pd1', '欽定古今圖書集成·藝術典·第568卷 (星命部·果老星宗) — 祿勳陽刃唐符國印〈唐符又名飛刃〉: bảng 飛刃', WS + TD + '第568卷', r1, 'bản dựng Wikisource (action=parse → html → text, đợt 2)', q1, trichPhu=[q1b, q1c]),
      src('pd2', 'Tự điển Phật học online (phatgiao.org.vn) — mục Thần Sát, (43) Phi Nhận (飛刃) — chỉ nhắc tên', 'https://phatgiao.org.vn/tu-dien-phat-hoc-online/than-sat-k5336.html', r2, 'trang web Việt (đợt 2, đã có trên đĩa)', q2, htmlrel='raw/than-sat-vn/phatgiao-tu-dien-than-sat.html', http=200)]
so = {ng[0]['_key']: compare(eng, b1)}
so[ng[1]['_key']] = {'ketLuan': 'chỉ nhắc tên 飛刃, không có bảng'}
A[id_] = finalize(entry(id_), ng, {'quaLaoTinhTo_q568_bang_PhiNhan': b1, 'ghiChuBang': 'khóa = can, giá trị = chi; dựng từ dòng bảng "《飛刃》：同前斷，酉戌子丑子丑卯辰午未" (cột 甲…癸).'},
    so, 'có cổ thư — khớp về BẢNG (果老星宗 q568 飛刃/唐符: 10/10); tên 飛刀: không tìm thấy trong cổ thư',
    'Chữ 飛刀 (飛刀/飞刀): 0 lần trong 142 file .txt cổ thư; Wikisource search "飛刀" → 70.386 kết quả mờ toàn tiểu thuyết (薛剛反唐, 蜀山劍俠傳…), "飛刀 煞" → 0 kết quả phù hợp. Bảng của engine (Giáp Dậu, Ất Tuất, Bính Tý, Đinh Sửu, Mậu Tý, Kỷ Sửu, Canh Mão, Tân Thìn, Nhâm Ngọ, Quý Mùi) KHỚP 10/10 với bảng 飛刃 (nguyên văn: ' + q1c + ') trong 圖書集成 q568 = chi XUNG với 陽刃/羊刃 (bảng cùng trang: 陽刃 "卯辰午未午未酉戌子丑"). Tự điển Phật học online (Việt) gọi là "Phi Nhận (飛刃)". Nguồn hiện đại dùng đúng tên 飛刀 với bảng này: KHÔNG tải được (zhuanlan.zhihu.com 403; kết quả tìm kiếm gợi ý zhihu "飞刀煞" nhưng không kiểm được). Vậy "Phi Đao" của ptm nhiều khả năng là 飛刃 — đây là ghi nhận đối chiếu bảng, không phải kết luận về tên.',
    daThu=['raw scan: "飛刀/飞刀" 0/142 file; "飛刃/飞刃" 120 lần/24 file (表 ở q568)', 'Wikisource list=search: "飛刀 煞" (6866 hit mờ, không phù hợp), "飛刀" (70386, toàn tiểu thuyết)', 'zhuanlan.zhihu.com/p/1947779493998605783 → HTTP 403 (dừng site)', 'studocu.com (八字神煞大全讲解) → không tải (site yêu cầu đăng nhập)'],
    cachDoc='果老星宗: 飛刃 = đối cung của 刃 ("唐符即飛刃也"). Engine: can NGÀY.')

# ================================================================ B. 6 tên
B = {}
PHATGIAO_LIST = exact(raw_text('raw/than-sat-vn/phatgiao-tu-dien-than-sat.txt'), '(30) Dịch Mã (驛馬)')
r_ptm_tonghop = 'raw/than-sat-vn/ptm-tong-hop-than-sat-trach-nhat.txt'; t_pt = raw_text(r_ptm_tonghop)
q_tm = cut(t_pt, 'Cách tra cứu:\n\nĐồng hành với trực Mãn, Phúc Đức', 'Hiệp Kỉ Biện Phương Thư.')
r_ptm_tp = 'raw/than-sat-vn/ptm-thien-phu.txt'; t_tp = raw_text(r_ptm_tp)
q_tp = cut(t_tp, 'Thần Sát Thiên Phú - 天富 - Heavenly Wealth\n\n13/06/2024', '| 6 | Dậu | | 12 | Mão |\n\n[/TABLE]')
r_vg = 'raw/than-sat-vn/vugioi-nhtk-q31-tho-yeu-thien-tho-trieu-nguyen.txt'
B['phanLong'] = {'id': 'phanLong', 'ten': 'Phiên Lồng', 'tenHan': None, 'trangThai': 'không tìm thấy', 'trich': [], 'nguon': [], 'bang': None, 'soVoiNguonDau': None,
    'daThu': ['raw Việt (406 file .txt, scan_vn.py, không dấu): "phiên lồng|phiên lông|phiên long|phan long|phiên lang" → 5 lần, đều là "sự phiền lòng" (hocvienlyso, tuvisaigon) hoặc "phản long" (câu văn Tử Vi) — không phải thần sát',
              'Web (WebSearch): "phiên lồng" thần sát; "phiên lồng" "ám kính" thần sát → không trang nào', 'đợt 3 đã quét cổ thư (攀龍 chỉ là tên cách 攀龍附鳳)'],
    'ghiChu': 'Không xác định được chữ Hán; không có trang Việt/Trung nào giải nghĩa tên này là thần sát tứ trụ.'}
B['amKinh'] = {'id': 'amKinh', 'ten': 'Ám Kính', 'tenHan': None, 'trangThai': 'không tìm thấy', 'trich': [], 'nguon': [], 'bang': None, 'soVoiNguonDau': None,
    'daThu': ['raw Việt: "ám kính" → chỉ "ám kinh đả huyệt"/"đàm kinh lưỡi đao" trong văn Tử Vi (hocvienlyso) — không phải thần sát', 'Web: "ám kính" thần sát → chỉ truyện kiếm hiệp, game, phim; "ám kính" "phiên lồng" → 0'],
    'ghiChu': 'Không xác định được chữ Hán; không có trang nào giải nghĩa.'}
B['trucMa'] = {'id': 'trucMa', 'ten': 'Trục Mã', 'tenHan': '逐馬 (chỉ trong cụm 背祿逐馬 — xem đợt 3)', 'trangThai': 'không tìm thấy',
    'trich': [ng['trich'] for ng in [src('tm1', 'Phong Thủy Tường Minh — Bát Tự Thần Sát Trạch Nhật tổng hợp (mục có "Đồng hành với trực Mãn…")', 'https://www.phongthuytuongminh.com/', r_ptm_tonghop, 'trang web Việt (đã có trên đĩa, đợt 2)', q_tm)]],
    'nguon': [src('tm1', 'Phong Thủy Tường Minh — Bát Tự Thần Sát Trạch Nhật tổng hợp (mục có "Đồng hành với trực Mãn…")', 'https://www.phongthuytuongminh.com/', r_ptm_tonghop, 'trang web Việt (đã có trên đĩa, đợt 2)', q_tm)],
    'bang': None, 'soVoiNguonDau': None,
    'daThu': ['raw Việt: "trục mã" → 21 lần/6 file: ptm-tong-hop-than-sat-trach-nhat (trạch nhật: "Cách tra cứu: Đồng hành với trực Mãn…", bảng tháng 1/5/6/7/11 Ngọ, 2/3/4/8/9/10 Trực Mãn), ptm-phuc-duc/thien-khong/thien-phu ("đồng hành với trục mã"), vugioi q17 (Bối lộc trục mã = 背祿逐馬), kientructamlinh-gio-quan-sat ("trục Mão Dậu" = trục 地支 của Tử Vi)',
              'cổ thư: 逐馬 chỉ có trong 背祿逐馬 (đợt 3)'],
    'ghiChu': 'Trong trang Việt, "trục mã" xuất hiện như một SAO TRẠCH NHẬT đồng hành với Trực Mãn/Phúc Đức/Thiên Phú (bảng theo tháng → chi ngày) và như "trục" (地支 trục) trong Tử Vi; không có thần sát TỨ TRỤ riêng tên Trục Mã, không có bảng theo can/chi năm/ngày.'}
B['thienTho'] = {'id': 'thienTho', 'ten': 'Thiên Thọ', 'tenHan': '天壽 / 天壽朝元格 (đợt 3)', 'trangThai': 'không tìm thấy', 'trich': [], 'nguon': [], 'bang': None, 'soVoiNguonDau': None,
    'daThu': ['raw Việt: "thiên thọ" → 98 lần/29 file, đều là sao THIÊN THỌ của TỬ VI (thiên tài/thiên thọ; hocvienlyso, tuvisaigon, lichngaytot…) hoặc 五行精紀 q31 "Thiên Thọ triều nguyên" (cách, vugioi) — không có thần sát tứ trụ', 'Web: "thiên thọ" thần sát bát tự → chỉ ra sao Tử Vi Thiên Thọ/Thiên Phúc'],
    'ghiChu': "Chỉ có 2 nghĩa: sao Tử Vi Thiên Thọ (an từ cung Thân, lichngaytot: 'Thiên thọ: kể từ cung thân (bản thân) gọi là năm tí, tính thuận đến năm sinh, an thiên thọ') và cách 天壽朝元 (cổ thư, đợt 3). Không có bảng tứ trụ."}
B['thaiTinh'] = {'id': 'thaiTinh', 'ten': 'Thai Tinh', 'tenHan': '胎星 / 胎神 (đợt 3)', 'trangThai': 'không tìm thấy', 'trich': [], 'nguon': [], 'bang': None, 'soVoiNguonDau': None,
    'daThu': ['raw Việt: "thai tinh" → 11 lần/5 file, tất cả là trùng chuỗi "hình thái tình cảm"/"hình thái tính" (false positive) hoặc 五行 tinh ky; 0 lần là tên thần sát', 'Web: không có kết quả giải nghĩa'],
    'ghiChu': 'Không có trang tiếng Việt nào dùng "Thai Tinh" như tên thần sát tứ trụ.'}
B['thienPhu'] = {'id': 'thienPhu', 'ten': 'Thiên Phú', 'tenHan': '天富 (trạch nhật; 協紀辨方書)', 'trangThai': 'không tìm thấy',
    'trich': [q_tp],
    'nguon': [src('tp1', 'Phong Thủy Tường Minh — Thần Sát Thiên Phú - 天富 (13/06/2024): bảng TRẠCH NHẬT tháng → chi ngày', 'https://www.phongthuytuongminh.com/vi/than-sat-thien-phu.html', r_ptm_tp, 'trang web Việt (đã có trên đĩa, đợt 2)', q_tp, htmlrel='raw/than-sat-vn/ptm-thien-phu.html', http=200)],
    'bang': {'ghiChuBang': 'chỉ có bảng TRẠCH NHẬT (tháng → chi ngày: 1 Thìn, 2 Tỵ, 3 Ngọ, 4 Mùi, 5 Thân, 6 Dậu, 7 Tuất, 8 Hợi, 9 Tý, 10 Sửu, 11 Dần, 12 Mão); KHÔNG có bảng tứ trụ'},
    'soVoiNguonDau': None,
    'daThu': ['raw Việt: "thiên phú" → 494 lần/56 file nhưng hầu hết là sao Tử Vi Thiên Phủ/Tử Vi Giảng Minh; ptm-thien-phu.txt và ptm-tong-hop-than-sat-trach-nhat.txt là bảng trạch nhật ( 協紀辨方書: "滿…又為天富小吉")', 'lichngaytot "sao tốt Thiên Xả Thiên Phúc Thiên Quan" (trạch nhật, đã có đợt 2)'],
    'ghiChu': 'Trang Việt duy nhất mang tên "Thần Sát Thiên Phú - 天富" (ptm) là sao TRẠCH NHẬT (tháng → chi ngày) dẫn 協紀辨方書 — không phải thần sát tứ trụ theo can/chi năm/ngày. Không có bảng tứ trụ nào.'}

# ================================================================ C3. Lưu tháng
C3 = {}
r1 = 'raw/tu-vi-dot3/hocvienlyso.org/luu-nguyet-luu-nhat-luu-thoi.txt'; t1 = raw_text(r1)
q1 = cut(t1, '1, Định Đấu quân cùng Lưu Nguyệt', 'một tháng một cung.')
r2 = 'raw/nguon-dot4b/99986luck.com/news-483.txt'; t2 = raw_text(r2)
q2 = cut(t2, '1、定斗君及流月', '其余各流月顺盘而布，一月一宫。')
r3 = 'raw/nguon-dot4b/chinazwds.com/ziwei-ru-men.txt'; t3 = raw_text(r3)
q3 = cut(t3, '确定流年斗君的规则是', '再顺时针依次得出二月、三月、四月……十二月。')
r4 = 'raw/nguon-dot4b/ab.newdu.com/book-s199617.txt'; t4 = raw_text(r4)
q4 = cut(t4, '1、定斗君及流月', '其余各流月顺盘而布，一月一宫。')
ng = [src('c3-1', 'Học viện lý số hocvienlyso.org — Lưu Nguyệt, lưu Nhật, lưu thời (dịch "Tử vi đẩu số tinh hoa tập thành – Đại Đức Sơn Nhân", 2022-08-19)', 'https://hocvienlyso.org/luu-nguyet-luu-nhat-luu-thoi.html', r1, 'trang web Việt (đợt 3, đã có trên đĩa)', q1, htmlrel='raw/tu-vi-dot3/hocvienlyso.org/luu-nguyet-luu-nhat-luu-thoi.html', http=200),
      src('c3-2', '99986luck.com — 紫微斗数岁限的分析推断：流月、流日、流时的看法 (bản gốc tiếng Trung của bài trên)', 'http://www.99986luck.com/Newsshow.asp?id=483', r2, 'trang web (curl → html → text, đợt 4b)', q2, htmlrel='raw/nguon-dot4b/99986luck.com/news-483.html', http=200),
      src('c3-3', '紫微斗数心理网 chinazwds.com — 紫微斗数入门_预测的基本概念流程', 'https://www.chinazwds.com/Home/ArticleDetails/820d3cf630984f1ebe2a3d8be8c6ec93', r3, 'trang web (curl → html → text, đợt 4b)', q3, htmlrel='raw/nguon-dot4b/chinazwds.com/ziwei-ru-men.html', http=200),
      src('c3-4', '国学典籍网 ab.newdu.com — 《紫微斗数精成》第02章 紫微斗数排盘方法步骤', 'http://ab.newdu.com/book/s199617.html', r4, 'trang web (curl → html → text, đợt 4b)', q4, htmlrel='raw/nguon-dot4b/ab.newdu.com/book-s199617.html', http=200)]
C3 = {'id': 'C3', 'ten': 'Lưu tháng khởi từ cung Dần (tháng Giêng ở Dần, đi thuận)', 'trangThai': 'có nguồn chữ — LỆCH (4 nguồn đều nói lưu tháng khởi từ cung ĐẤU QUÂN/斗君, không cố định ở Dần)',
      'trich': [g['trich'] for g in ng], 'nguon': ng, 'bang': None,
      'soVoiNguonDau': {'engine': 'tháng Giêng → cung Dần, tháng k → cung Dần+(k−1), đi thuận',
                        'nguon': 'tháng Giêng → cung ĐẤU QUÂN của lưu niên (lấy cung Thái Tuế lưu niên làm tháng giêng, NGHỊCH đếm tới tháng sinh, rồi THUẬN đếm tới giờ sinh); các tháng sau đi thuận, một tháng một cung',
                        'ketLuan': 'LỆCH về điểm khởi: engine cố định Dần; nguồn chữ là cung Đấu quân (khác nhau theo người và theo năm). Chỉ giống nhau ở chỗ "đi thuận, một tháng một cung".'},
      'ghiChu': 'Cổ thư Tử Vi đã tải (zi-wei-dou-shu*, 0 lần 流月 liên quan; "正月起寅" chỉ gặp trong 協紀辨方書/果老星宗 về DƯƠNG ĐẠT 月建, không phải lưu tháng Tử Vi). 4 nguồn chữ (1 Việt + 3 Trung, trong đó 99986luck là bản gốc tiếng Trung của bài hocvienlyso dịch) đều dùng phép Đấu quân: ' + exact(t2, '所在宫起正月，逆数到出生月宫上，再以该宫起子时，顺数到出生时辰止，即在此宫安斗君') + ' … ' + exact(t2, '以斗君宫起正月，其余各流月顺盘而布') + '. KHÔNG tìm được nguồn chữ nào nói "tháng Giêng ở cung Dần". Kết quả tìm kiếm có 2 bài Facebook (nhóm xemtuvionline, tuvilyso.vv) nêu cách lấy cung Tiểu hạn làm tháng Giêng — Facebook, không dùng. m.douban.com/note/139503664 chuyển hướng sang trang chống bot — không dùng.',
      'daThu': ['Web: Tử Vi "lưu tháng" "tháng Giêng" khởi "cung Dần"; 紫微斗数 流月 "正月" 起 "寅宫" → không có nguồn nào nói khởi Dần', 'lyso.vn/thu-ngo/cach-dat-ten-cua-luu-nguyet-han-trong-la-so-tu-vi-t4287 → HTTP 404', 'm.douban.com/note/139503664 → chống bot (bỏ)']}

# ================================================================ C4. Lưu Khôi / Lưu Việt
r1 = 'raw/tu-vi-dot3/hocvienlyso.org/luu-nguyet-luu-nhat-luu-thoi.txt'
q1 = cut(t1, '4, phương pháp suy tính lưu tinh như sau:', 'Lưu loan, lưu hỉ thì lại lấy lưu chi làm chuẩn để an.')
r2 = 'raw/nguon-dot4b/99986luck.com/news-483.txt'
q2 = cut(t2, '根椐大限、流年、流月、流日、流时来推查流星。', '流鸾、流喜则以流支为准来推查。')
r3 = 'raw/tu-vi-giao-trinh/hocvienlyso.org/chuong-4-an-sao-la-so-tu-vi-phan-2.txt'; t3 = raw_text(r3)
q3 = cut(t3, '(45) Lưu Diệu', 'và các sao Lưu Tứ Hóa đều an giống như phương pháp an sao ở nguyên cục.')
q3b = cut(t3, '(13) An Thiên Khôi, Thiên Việt', 'Đó là phương của quý nhân Khôi Việt.')
r4 = 'raw/tu-vi-giao-trinh/hocvienlyso.org/luu-tinh.txt'; t4 = raw_text(r4)
q4 = cut(t4, 'Sao lưu chủ yếu là lấy thiên can địa chi của lưu niên', 'chỉ là mức độ tốt xấu nhẹ hơn, chủ yếu ứng với tiểu cát hoặc tiểu hung, qua năm đó sẽ hết tác dụng.')
r5 = 'raw/nguon-dot4b/ab.newdu.com/book-s199617.txt'
q5 = exact(t4_ := raw_text(r5), '安天魁天钺诀：甲戊庚丑未，乙己子申乡，辛逢午寅是，丙丁亥酉位，壬癸卯巳藏，此是贵人方。(每句天干为出生年天干，前一地支为天魁所在宫，后一地支为天钺所在宫)')
BAN_MENH = {'Giáp': ['Sửu', 'Mùi'], 'Mậu': ['Sửu', 'Mùi'], 'Canh': ['Sửu', 'Mùi'], 'Ất': ['Tý', 'Thân'], 'Kỷ': ['Tý', 'Thân'], 'Tân': ['Ngọ', 'Dần'], 'Bính': ['Hợi', 'Dậu'], 'Đinh': ['Hợi', 'Dậu'], 'Nhâm': ['Mão', 'Tỵ'], 'Quý': ['Mão', 'Tỵ']}
def parse_koujue_khuyViet(s):
    """甲戊庚丑未 → can(s) → 2 chi (trước = Khôi, sau = Việt)"""
    out, i = {}, 0
    m = re.search('甲戊庚([' + CHI_H + ']{2})，乙己([' + CHI_H + ']{2})乡，辛逢([' + CHI_H + ']{2})是，丙丁([' + CHI_H + ']{2})位，壬癸([' + CHI_H + ']{2})藏', s)
    assert m, s
    for cans, g in zip([['Giáp', 'Mậu', 'Canh'], ['Ất', 'Kỷ'], ['Tân'], ['Bính', 'Đinh'], ['Nhâm', 'Quý']], m.groups()):
        for k in cans:
            out[k] = [H2V[g[0]], H2V[g[1]]]
    return out
bm5 = parse_koujue_khuyViet(q5)
assert bm5 == BAN_MENH, bm5
ng = [src('c4-1', 'Học viện lý số hocvienlyso.org — Lưu Nguyệt, lưu Nhật, lưu thời (2022-08-19)', 'https://hocvienlyso.org/luu-nguyet-luu-nhat-luu-thoi.html', r1, 'trang web Việt (đợt 3, đã có trên đĩa)', q1, htmlrel='raw/tu-vi-dot3/hocvienlyso.org/luu-nguyet-luu-nhat-luu-thoi.html', http=200),
      src('c4-2', '99986luck.com — 紫微斗数岁限的分析推断 (bản gốc tiếng Trung)', 'http://www.99986luck.com/Newsshow.asp?id=483', r2, 'trang web (curl → html → text, đợt 4b)', q2, htmlrel='raw/nguon-dot4b/99986luck.com/news-483.html', http=200),
      src('c4-3', 'Học viện lý số hocvienlyso.org — Chương 4: An Sao Lá Số Tử Vi (Phần 2), (45) Lưu Diệu (2022-08-15)', 'https://hocvienlyso.org/chuong-4-an-sao-la-so-tu-vi-phan-2.html', r3, 'trang web Việt (đợt 2, đã có trên đĩa)', q3, htmlrel='raw/tu-vi-giao-trinh/hocvienlyso.org/chuong-4-an-sao-la-so-tu-vi-phan-2.html', http=200, trichPhu=[q3b]),
      src('c4-4', 'Học viện lý số hocvienlyso.org — Lưu tinh (2022-08-15)', 'https://hocvienlyso.org/luu-tinh.html', r4, 'trang web Việt (đợt 2, đã có trên đĩa)', q4, htmlrel='raw/tu-vi-giao-trinh/hocvienlyso.org/luu-tinh.html', http=200),
      src('c4-5', '国学典籍网 ab.newdu.com — 《紫微斗数精成》第02章: 安天魁天钺诀 (bảng BẢN MỆNH)', 'http://ab.newdu.com/book/s199617.html', r5, 'trang web (curl → html → text, đợt 4b)', q5, htmlrel='raw/nguon-dot4b/ab.newdu.com/book-s199617.html', http=200)]
C4 = {'id': 'C4', 'ten': 'Lưu Khôi / Lưu Việt (流魁 / 流鉞)', 'trangThai': 'có nguồn chữ — khớp ("an như nguyên cục" theo THIÊN CAN của lưu niên/lưu tháng…; không có bảng riêng)',
      'trich': [g['trich'] for g in ng], 'nguon': ng,
      'bang': {'banMenh_ThienKhoi_ThienViet_ab.newdu_koujue': bm5,
               'ghiChuBang': 'khóa = can NĂM sinh, giá trị = [chi Thiên Khôi, chi Thiên Việt] (nguyên văn: "前一地支为天魁所在宫，后一地支为天钺所在宫"). Lưu Khôi/Lưu Việt: 0 nguồn có bảng riêng — tất cả nói lấy thiên can của lưu niên (đại hạn/lưu nguyệt/lưu nhật/lưu thời) tra Y NHƯ bảng bản mệnh.'},
      'soVoiNguonDau': compare({'Giáp': ['Sửu', 'Mùi'], 'Mậu': ['Sửu', 'Mùi'], 'Canh': ['Sửu', 'Mùi'], 'Ất': ['Tý', 'Thân'], 'Kỷ': ['Tý', 'Thân'], 'Tân': ['Dần', 'Ngọ'], 'Bính': ['Hợi', 'Dậu'], 'Đinh': ['Hợi', 'Dậu'], 'Nhâm': ['Mão', 'Tỵ'], 'Quý': ['Mão', 'Tỵ']}, bm5),
      'ghiChu': 'Cổ thư Tử Vi đã tải (zi-wei-dou-shu, quan-shu q1–3): 0 lần 流魁/流鉞/流鈺. 4 trang chữ (hocvienlyso ×3: "lưu khôi, lưu việt… đều theo đại nạn, lưu niên, lưu Nguyệt, lưu Nhật, lưu Thời Thiên can làm chuẩn để an giống như an nguyên Mệnh Bàn"; "các lưu diệu như Thiên Khôi, Thiên Việt… đều an giống như phương pháp an sao ở nguyên cục"; 99986luck bản Trung: "流魁、流钺…均可依大限、流年、流月、流日、流时的天干为准来推查，查法和原命盘推查方法一样") → KHÔNG có bảng riêng cho Lưu Khôi/Lưu Việt; an theo thiên can của hạn/niên như bảng bản mệnh. Bảng bản mệnh (ab.newdu.com,口诀 "甲戊庚丑未，乙己子申乡，辛逢午寅是，丙丁亥酉位，壬癸卯巳藏") khớp 10/10 với bảng nêu trong brief (Bính/Đinh → Hợi Dậu; bản hocvienlyso chương 4 cũng ghi "Sinh năm Bính, Đinh: an ở cung Hợi, Dậu" — không thấy biến thể "Hợi Tuất"). Lưu ý 99986luck/hocvienlyso là cùng một bài (bản dịch), tính là 1 nguồn độc lập + ab.newdu.com + hocvienlyso chương 4/luu-tinh (dẫn huyenhocvadoisong).',
      'daThu': ['raw cổ thư Tử Vi (tu-vi-co-thu): "流魁/流鉞/流鈺" → 0/35 file']}

# ================================================================ giaoTrinhTaiThem
def dl(domain, slug, url, http='200', note=None):
    p = RAW + f'nguon-dot4b/{domain}/{slug}'
    for ext in ('.html', '.txt'):
        if os.path.exists(p + ext):
            f = p + ext
            return {'ten': os.path.basename(f), 'url': url, 'raw': f'raw/nguon-dot4b/{domain}/{os.path.basename(f)}', 'sha256': sha(f), 'ngayTai': log_time(f'raw/nguon-dot4b/{domain}/{os.path.basename(f)}'), 'http': http, 'loai': 'trang web (curl → html → text, đợt 4b)', 'trangThai': 'đã tải' + (f' — {note}' if note else '')}
    return {'ten': slug, 'url': url, 'raw': None, 'sha256': None, 'ngayTai': '2026-12-27', 'http': http, 'loai': 'trang web (curl)', 'trangThai': note}
WSR = 'raw/nguon-dot4b/zh.wikisource.org/_ws-search-results-2026-12-27.txt'
GTT = [{'ten': '_ws-search-results-2026-12-27.txt (stdout của ws_search.py: 6 truy vấn list=search)', 'url': 'https://zh.wikisource.org/w/api.php?action=query&list=search&srsearch=…', 'raw': WSR, 'sha256': sha(TK + WSR), 'ngayTai': log_time(WSR), 'http': '200', 'loai': 'nhật ký tìm kiếm Wikisource API — CHỈ để ghi lại từ khóa đã tra và tiêu đề kết quả, KHÔNG dùng làm nguồn', 'trangThai': 'đã ghi'} ,
       dl('ncc.com.tw', 'bat-zi-co-van-than-sat', 'https://www.ncc.com.tw/fate/paleo/bg/bg_37.htm'),
       dl('sohu.com', 'shi-ling-ri', 'https://www.sohu.com/a/465999433_406476'),
       dl('sohu.com', 'ba-zi-shen-sha-53', 'https://www.sohu.com/a/473832356_121138760'),
       dl('sina.cn', 'shi-ling-ri-1', 'https://www.sina.cn/news/detail/5274965994898453.html'),
       dl('sina.cn', 'shi-ling-ri-2', 'https://www.sina.cn/news/detail/5369884750906929.html'),
       dl('sina.cn', 'tian-yi', 'https://k.sina.cn/article_3876048085_e707ccd50010025f9.html'),
       dl('k.sina.cn', 'article-6364154915-17b554c23001001v1u', 'https://k.sina.cn/article_6364154915_17b554c23001001v1u.html'),
       dl('xifengduzui.com', 'tian-yi', 'https://www.xifengduzui.com/article497.html'),
       dl('w.china95.net', '329', 'https://w.china95.net/329'),
       dl('shenjige.cn', 'tian-yi', 'https://www.shenjige.cn/details/sUrY9jtsh.html'),
       dl('fushantang.com', 'j5006', 'http://www.fushantang.com/1012/c/1012e/j5006.html'),
       dl('chinazwds.com', 'ziwei-ru-men', 'https://www.chinazwds.com/Home/ArticleDetails/820d3cf630984f1ebe2a3d8be8c6ec93'),
       dl('99986luck.com', 'news-483', 'http://www.99986luck.com/Newsshow.asp?id=483'),
       dl('ab.newdu.com', 'book-s199617', 'http://ab.newdu.com/book/s199617.html'),
       {'ten': 'shi-ling-ri (baike.baidu.com)', 'url': 'https://baike.baidu.com/item/%E5%8D%81%E7%81%B5%E6%97%A5/68352632', 'raw': None, 'sha256': None, 'ngayTai': '2026-12-27', 'http': '403', 'loai': 'trang web (curl)', 'trangThai': 'không tải được — HTTP 403 (DỪNG site)'},
       {'ten': 'ba-zi-shen-sha-da-quan (zhuanlan.zhihu.com)', 'url': 'https://zhuanlan.zhihu.com/p/1947779493998605783', 'raw': None, 'sha256': None, 'ngayTai': '2026-12-27', 'http': '403', 'loai': 'trang web (curl)', 'trangThai': 'không tải được — HTTP 403 (DỪNG site)'},
       {'ten': 'cach-dat-ten-luu-nguyet-han (lyso.vn)', 'url': 'https://lyso.vn/thu-ngo/cach-dat-ten-cua-luu-nguyet-han-trong-la-so-tu-vi-t4287', 'raw': None, 'sha256': None, 'ngayTai': '2026-12-27', 'http': '404', 'loai': 'trang web (curl)', 'trangThai': 'không tải được — HTTP 404'},
       {'ten': 'note-139503664 (m.douban.com)', 'url': 'https://m.douban.com/note/139503664', 'raw': None, 'sha256': None, 'ngayTai': '2026-12-27', 'http': '200', 'loai': 'trang web (curl)', 'trangThai': 'bỏ — chuyển hướng sang sec.douban.com (trang chống bot), không dùng'}]

RESULT = {
 'nguonDanhSach': ('Nghiên cứu nguồn đợt 4b — 27/12/2026 22:20–23:30 GMT+7 (9 thần sát "chỉ nguồn Việt", 6 tên chưa nạp, Tử Vi C3/C4). '
   'MỌI `trich` là chuỗi con NGUYÊN VĂN cắt bằng CHƯƠNG TRÌNH (raw/_cong-cu-dot4b/build_dot4b.py: cut(text, mốc_đầu, mốc_cuối) / exact(text, chuỗi); assert chuỗi con; verify_dot4b.py kiểm lại) từ file raw; '
   'đường dẫn raw tính từ docs/tham-khao/; dong 1-based; sha256 của file raw; ngayTai = giờ ghi trong _fetch-log gần file hoặc mtime (GMT+7). MỌI `bang` dựng bằng chương trình từ trich (parse_wiki_row / parse_seq10 / parse_koujue / parse_season_days / parse_cn_month_rule / parse_pairs_gz) rồi so TỪNG Ô với bảng engine packages/engine/data/rules/than-sat.json (CHỈ ĐỌC, sha256 ' + ENGINE_SHA + '). '
   'Phương pháp: (1) grep bằng chương trình TOÀN BỘ raw .txt đã tải (scan_raw.py: 142 file cổ thư ở than-sat-co-thu/, than-sat-co-thu-web/, than-sat-dot3/, tu-vi-co-thu/; scan_vn.py: 406 file tiếng Việt) — KHÔNG tải lại 圖書集成 vì đủ q563–q630 từ đợt 2; (2) Wikisource API list=search (ws_search.py, nghỉ 6 giây; chính sách 429: chờ 60 giây, tối đa 2 lần thử lại rồi ghi lại và chuyển) — phiên này 6/6 truy vấn HTTP 200, KHÔNG gặp 429; (3) nguồn hiện đại độc lập: curl → html → text (fetch_page.py, nghỉ 3,2 giây). '
   'Site đã dừng: baike.baidu.com (403), zhuanlan.zhihu.com (403), lyso.vn (404), m.douban.com (chống bot). KHÔNG dùng ảnh nào. KHÔNG suy diễn, KHÔNG điền từ trí nhớ; mâu thuẫn ghi hết. '
   'Từ khóa Hán trong daThu là TỪ KHÓA TÌM KIẾM, không phải trích dẫn.'),
 'mucTieu': {'A': A, 'B': B, 'C3': C3, 'C4': C4},
 'giaoTrinhTaiThem': GTT,
 'congCu': 'docs/tham-khao/raw/_cong-cu-dot4b/ (scan_raw.py, scan_vn.py, ws_search.py, fetch_wiki.py, fetch_page.py, fetch_img.py, extract.py, build_dot4b.py, verify_dot4b.py, _ws_search-log.txt)',
}
with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(RESULT, f, ensure_ascii=False, indent=1)
print('ghi', OUT)
def show_so(so, ind='    '):
    for n, s in so.items():
        if isinstance(s, dict):
            print(ind, n, '→', s.get('ketLuan'), '| lệch:', [(x['o'], x['nguon']) for x in s.get('lech', [])] if isinstance(s.get('lech'), list) else s.get('lech'), '| một phần:', [(x['o'], x['nguon']) for x in s.get('motPhan', [])], '| thiếu:', s.get('thieu'))
        else:
            print(ind, n, '→', s)
for k, v in A.items():
    print('==', k, '|', v['trangThai']); show_so(v['soVoiNguonDau'])
print('== C4'); show_so(C4['soVoiNguonDau'])
print('SUA_LOI:', SUA_LOI)

#!/usr/bin/env python3
# So sánh CƠ HỌC bảng độ sáng cổ thư (紫微斗數全書 卷二, Wikisource wikitext) với iztro STARS_INFO.
# In ra JSON: bảng cổ thư đã parse (chi → sao → cấp), bảng iztro (sao → chi → mã), số ô khớp/lệch, chi tiết lệch.
import re, json, sys, os, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(tempfile.gettempdir(), 'tu-binh-dot2')   # thư mục trung gian (JSON), tự tạo
os.makedirs(WORK, exist_ok=True)
WS = '/Users/tanle/Projects/tu-binh/docs/tham-khao/raw/tu-vi-co-thu/zi-wei-dou-shu-quan-shu-juan-2.wiki.txt'
IZ = '/Users/tanle/Projects/tu-binh/docs/tham-khao/raw/iztro/src/data/stars.ts'

text = open(WS, encoding='utf-8').read()
lines = text.split('\n')
#定位 bảng: tìm dòng header chứa |庙       |旺       |得地
hdr_i = next(i for i, l in enumerate(lines) if l.startswith('|   |庙') and '落陷' in l)
# header levels
hdr = [c.strip() for c in lines[hdr_i].strip()[1:-1].split('|')][1:]
LEVELS = {'庙': 'miao', '旺': 'wang', '得地': 'de', '利益': 'li', '平和': 'ping', '不得地': 'bu', '落陷': 'xian'}
assert [LEVELS[h] for h in hdr] == ['miao', 'wang', 'de', 'li', 'ping', 'bu', 'xian'], hdr
# các dòng dữ liệu tới khi gặp </nowiki>
j = hdr_i + 1
rows = []
group = []
while j < len(lines) and '</nowiki>' not in lines[j]:
    l = lines[j]
    if l.strip().startswith('---+'):
        if group: rows.append(group); group = []
    elif l.strip().startswith('|'):
        group.append(l)
    j += 1
if group: rows.append(group)

STAR = {'紫': 'ziweiMaj', '机': 'tianjiMaj', '日': 'taiyangMaj', '武': 'wuquMaj', '同': 'tiantongMaj', '廉': 'lianzhenMaj',
        '府': 'tianfuMaj', '月': 'taiyinMaj', '贪': 'tanlangMaj', '巨': 'jumenMaj', '相': 'tianxiangMaj', '梁': 'tianliangMaj',
        '杀': 'qishaMaj', '破': 'pojunMaj', '昌': 'wenchangMin', '曲': 'wenquMin', '火': 'huoxingMin', '铃': 'lingxingMin',
        '羊': 'qingyangMin', '陀': 'tuoluoMin', '禄': 'lucunMin'}
BR = {'子': 'Tý', '丑': 'Sửu', '寅': 'Dần', '卯': 'Mão', '辰': 'Thìn', '巳': 'Tỵ', '午': 'Ngọ', '未': 'Mùi', '申': 'Thân', '酉': 'Dậu', '戌': 'Tuất', '亥': 'Hợi'}
BR_ORDER = ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥']

ancient = {}   # chi(Hán) -> {level: [stars]}
raw_rows = {}
for g in rows:
    cells_per_col = [[] for _ in range(8)]
    branch = None
    for l in g:
        # cắt theo độ rộng cố định 9 ký tự/ô: "|xxxxxxxx" lặp
        parts = re.split(r'(?<=\|)', l)  # giữ ký tự '|'
        # đơn giản: tách bằng '|' rồi bỏ rỗng đầu/cuối
        cs = l.strip()[1:-1].split('|') if l.strip().startswith('|') else l.split('|')
        cs = [c for c in cs]
        if len(cs) < 8:
            # cố định theo lát 9 ký tự
            s = l.strip()
            cs = [s[k:k + 9] for k in range(0, min(len(s), 72), 9)]
            cs = [c.replace('|', '') for c in cs]
        for k in range(8):
            if k < len(cs): cells_per_col[k].append(cs[k].strip())
    branch = ''.join(cells_per_col[0]).strip()
    assert branch in BR, (branch, g)
    raw_rows[branch] = [' '.join(x for x in col if x) for col in cells_per_col[1:]]
    d = {}
    for lv, col in zip(hdr, cells_per_col[1:]):
        s = ''.join(col)
        s = re.sub(r'\s+', '', s)
        d[LEVELS[lv]] = list(s)
    ancient[branch] = d

# ---- iztro
iz = open(IZ, encoding='utf-8').read()
izt = {}
for m in re.finditer(r"(\w+): \{\s*brightness: \[([^\]]*)\]", iz):
    key = m.group(1)
    vals = re.findall(r"'([^']*)'", m.group(2))
    assert len(vals) == 12, key
    izt[key] = vals
# iztro index 0 = 寅
IZ_BR = ['寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥', '子', '丑']

# ---- so sánh từng ô
compare = {}
n_match = n_diff = n_iz_only = n_co_only = 0
diffs = []
table = {}
for br in BR_ORDER:
    row = {}
    for lv, stars in ancient[br].items():
        for s in stars:
            key = STAR[s]
            if key not in izt:
                row[key] = {'coThu': lv, 'iztro': None, 'khop': None}
                n_co_only += 1
                continue
            izv = izt[key][IZ_BR.index(br)]
            row[key] = {'coThu': lv, 'iztro': izv, 'khop': izv == lv}
            if izv == lv: n_match += 1
            else:
                n_diff += 1; diffs.append({'chi': BR[br], 'sao': key, 'coThu': lv, 'iztro': izv})
    # ô iztro có giá trị nhưng cổ thư không liệt kê sao ở chi đó
    for key in STAR.values():
        if key == 'lucunMin' or key in row or key not in izt: continue
        izv = izt[key][IZ_BR.index(br)]
        if izv:
            row[key] = {'coThu': None, 'iztro': izv, 'khop': None}
            n_iz_only += 1; diffs.append({'chi': BR[br], 'sao': key, 'coThu': None, 'iztro': izv})
    table[BR[br]] = row

VN_LEVEL = {'miao': 'miếu', 'wang': 'vượng', 'de': 'đắc', 'li': 'lợi', 'ping': 'bình', 'bu': 'bất', 'xian': 'hãm'}
out = {
    'nguonCoThu': {'file': WS.split('/')[-1], 'bang': '卷二 安身命例, bảng 庙/旺/得地/利益/平和/不得地/落陷 theo 12 chi'},
    'rawRows': raw_rows,
    'ancient': {BR[b]: {lv: ''.join(ancient[b][lv]) for lv in ['miao', 'wang', 'de', 'li', 'ping', 'bu', 'xian']} for b in BR_ORDER},
    'compare': {chi: {sao: {'coThu': v['coThu'], 'iztro': v['iztro'], 'khop': v['khop']} for sao, v in row.items()} for chi, row in table.items()},
    'thongKe': {'oKhớp': n_match, 'oLệch': n_diff, 'oIztroCóMàCổThưKhôngLiệtKê': n_iz_only, 'oCổThưCóMàIztroKhôngCóBảng': n_co_only},
    'lech': diffs,
}
json.dump(out, open(WORK + '/brightness_compare.json', 'w'), ensure_ascii=False, indent=1)
print('rows parsed:', len(raw_rows), list(raw_rows))
for b in BR_ORDER:
    print(b, BR[b], '|', ' '.join(f"{lv}={''.join(ancient[b][lv]) or '-'}" for lv in ['miao', 'wang', 'de', 'li', 'ping', 'bu', 'xian']))
print('khớp', n_match, 'lệch', n_diff, 'iztro-only', n_iz_only, 'cổ thư-only', n_co_only)
for d in diffs: print('  LỆCH', d)

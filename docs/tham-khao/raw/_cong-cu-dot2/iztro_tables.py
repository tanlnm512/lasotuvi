#!/usr/bin/env python3
# Chép bảng iztro 2.7.1 (đã lưu trong docs/tham-khao/raw/iztro/src) ra dạng dict tên tiếng Việt của ENGINE, bằng cách
# PHÂN TÍCH CHƯƠNG TRÌNH file .ts (không gõ tay). In JSON ra stdout.
import re, json, sys, os, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(tempfile.gettempdir(), 'tu-binh-dot2')   # thư mục trung gian (JSON), tự tạo
os.makedirs(WORK, exist_ok=True)
IZ = '/Users/tanle/Projects/tu-binh/docs/tham-khao/raw/iztro/src/'
BR_EN = ['zi', 'chou', 'yin', 'mao', 'chen', 'si', 'woo', 'wei', 'shen', 'you', 'xu', 'hai']   # EARTHLY_BRANCHES thứ tự
BR_VI = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi']
BR_EN2 = ['ziEarthly', 'chouEarthly', 'yinEarthly', 'maoEarthly', 'chenEarthly', 'siEarthly', 'wuEarthly', 'weiEarthly', 'shenEarthly', 'youEarthly', 'xuEarthly', 'haiEarthly']
ST_EN = ['jia', 'yi', 'bing', 'ding', 'wu', 'ji', 'geng', 'xin', 'ren', 'gui']
ST_EN2 = [s + 'Heavenly' for s in ST_EN]
ST_VI = ['Giáp', 'Ất', 'Bính', 'Đinh', 'Mậu', 'Kỷ', 'Canh', 'Tân', 'Nhâm', 'Quý']
IZTRO_VI = {  # khóa iztro → tên vi-VN của iztro (i18n/locales/vi-VN/star.js)
    'tanlangMaj': 'Tham Lang', 'jumenMaj': 'Cự Môn', 'lucunMin': 'Lộc Tồn', 'wenquMin': 'Văn Khúc', 'lianzhenMaj': 'Liêm Trinh', 'wuquMaj': 'Vũ Khúc',
    'pojunMaj': 'Phá Quân', 'huoxingMin': 'Hỏa Tinh', 'lingxingMin': 'Linh Tinh', 'tianxiangMaj': 'Thiên Tướng', 'tianliangMaj': 'Thiên Lương',
    'tiantongMaj': 'Thiên Đồng', 'wenchangMin': 'Văn Xương', 'tianjiMaj': 'Thiên Cơ', 'ziweiMaj': 'Tử Vi', 'taiyangMaj': 'Thái Dương', 'tianfuMaj': 'Thiên Phủ',
    'taiyinMaj': 'Thái Âm', 'qishaMaj': 'Thất Sát', 'qingyangMin': 'Kình Dương', 'tuoluoMin': 'Đà La', 'tianmaMin': 'Thiên Mã', 'tiankuiMin': 'Thiên Khôi',
    'tianyueMin': 'Thiên Việt', 'hongluan': 'Hồng Loan', 'tianxi': 'Thiên Hỷ', 'nianjie': 'Niên Giải',
}
LEVEL_VI = {'miao': 'miếu', 'wang': 'vượng', 'de': 'đắc', 'li': 'lợi', 'ping': 'bình', 'bu': 'bất', 'xian': 'hãm', '': None}


def rd(p):
    return open(IZ + p, encoding='utf-8').read()


def br_of(s):
    """'you' → index chi theo EARTHLY_BRANCHES"""
    return BR_EN.index(s)


out = {}

# ---------- 1. Mệnh chủ / Thân chủ (earthlyBranches.ts) ----------
eb = rd('data/earthlyBranches.ts')
soul = {}; body = {}
for m in re.finditer(r"(\w+Earthly): \{([^}]*)\}", eb):
    b = m.group(1); blk = m.group(2)
    soul[BR_VI[BR_EN2.index(b)]] = IZTRO_VI[re.search(r"soul: '(\w+)'", blk).group(1)]
    body[BR_VI[BR_EN2.index(b)]] = IZTRO_VI[re.search(r"body: '(\w+)'", blk).group(1)]
assert len(soul) == 12 and len(body) == 12
astro = rd('astro/astro.ts')
out['menhChuThanChu'] = {
    'file': 'src/data/earthlyBranches.ts (khóa soul/body) · src/astro/astro.ts L174–198',
    'soul': soul, 'body': body,
    'cachDung': "soul: earthlyBranches[algorithm==='zhongzhou' ? chiNăm : chiCungMệnh].soul (astro.ts L181–183); body: earthlyBranches[chiNăm].body (L198)",
    'trichAstro': re.search(r"// 中州派地支以年支找命主\n\s*// 通用派别以命宫地支找命主\n.*?\n.*?\n", astro, re.S).group(0).strip(),
}

# ---------- 2. Độ sáng (stars.ts) ----------
st = rd('data/stars.ts')
bright = {}
for m in re.finditer(r"(\w+): \{\s*brightness: \[([^\]]*)\]", st):
    vals = re.findall(r"'([^']*)'", m.group(2))
    bright[IZTRO_VI[m.group(1)]] = {BR_VI[(2 + i) % 12]: LEVEL_VI[v] for i, v in enumerate(vals)}   # index 0 = 寅
out['doSang'] = {'file': 'src/data/stars.ts (STARS_INFO.brightness, index 0 = Dần) · src/i18n/locales/vi-VN/brightness.ts', 'bang': bright}

# ---------- 3. Tiểu hạn (utils/index.ts getAgeIndex + astro/palace.ts getHoroscope) ----------
ut = rd('utils/index.ts')
ga = re.search(r"getAgeIndex = .*?\n\};", ut, re.S).group(0)
groups = re.findall(r"\[([^\]]*Earthly[^\]]*)\]\.includes\(earthlyBranch\)\) \{\s*ageIdx = (?:fixIndex\()?(?:fixEarthlyBranchIndex\('(\w+)'\))?", ga)
age_start = {}
for lst, br in groups:
    for b in re.findall(r"(\w+Earthly)", lst):
        age_start[BR_VI[BR_EN2.index(b)]] = BR_VI[br_of(br)]
assert len(age_start) == 12, age_start
pal = rd('astro/palace.ts')
ages_code = re.search(r"const ageIdx = getAgeIndex\(yearly\[1\]\);.*?return \{ decadals, ages \};", pal, re.S).group(0)
out['tieuHan'] = {'file': 'src/utils/index.ts (getAgeIndex L181–196) · src/astro/palace.ts (getHoroscope L184–233)', 'cungKhoiTheoChiNăm': age_start,
                  'chieu': 'nam: fixIndex(ageIdx + i) (thuận) · nữ: fixIndex(ageIdx − i) (nghịch)',
                  'tuoiTaiCungLechI': 'age = 12*j + i + 1 (j = 0..9) → cung khởi 1 tuổi, chu kỳ 12 năm', 'trichCode': ages_code}

# ---------- 4. Lưu diệu (star/horoscopeStar.ts + location.ts) ----------
loc = rd('star/location.ts')
def arr_in(fn_name, var):
    seg = re.search(rf"export const {fn_name} = .*?\n\}};", loc, re.S).group(0)
    m = re.search(rf"{var} = fixIndex\(\s*fixEarthlyBranchIndex\(\s*\[([^\]]*)\]", seg)
    return [BR_VI[br_of(x)] for x in re.findall(r"'(\w+)'", m.group(1))]
# Niên Giải
seg = re.search(r"export const getNianjieIndex = .*?\n\};", loc, re.S).group(0)
nianjie = [BR_VI[br_of(x)] for x in re.findall(r"'(\w+)'", re.search(r"\[([^\]]*)\]", seg).group(1))]
assert len(nianjie) == 12, nianjie
# Lộc Tồn theo can (switch)
seg = re.search(r"export const getLuYangTuoMaIndex.*?\n\};", loc, re.S).group(0)
lu = {}; ma = {}
for m in re.finditer(r"((?:case '\w+Heavenly':\s*\{?\s*)+)luIndex = fixEarthlyBranchIndex\('(\w+)'\);", seg):
    for s in re.findall(r"case '(\w+Heavenly)'", m.group(1)):
        lu[ST_VI[ST_EN2.index(s)]] = BR_VI[br_of(m.group(2))]
for m in re.finditer(r"((?:case '\w+Earthly':\s*)+)maIndex = fixEarthlyBranchIndex\('(\w+)'\);", seg):
    for b in re.findall(r"case '(\w+Earthly)'", m.group(1)):
        ma[BR_VI[BR_EN2.index(b)]] = BR_VI[br_of(m.group(2))]
assert len(lu) == 10 and len(ma) == 12, (lu, ma)
# Khôi Việt theo can
seg = re.search(r"export const getKuiYueIndex.*?\n\};", loc, re.S).group(0)
kui = {}; yue = {}
for m in re.finditer(r"((?:case '\w+Heavenly':\s*)+)kuiIndex = fixEarthlyBranchIndex\('(\w+)'\);\s*yueIndex = fixEarthlyBranchIndex\('(\w+)'\);", seg):
    for s in re.findall(r"case '(\w+Heavenly)'", m.group(1)):
        kui[ST_VI[ST_EN2.index(s)]] = BR_VI[br_of(m.group(2))]; yue[ST_VI[ST_EN2.index(s)]] = BR_VI[br_of(m.group(3))]
if not kui:
    # dạng khác: đọc thủ công bên dưới
    kui = {}; yue = {}
# Lưu Xương/Lưu Khúc theo can
seg = re.search(r"export const getChangQuIndexByHeavenlyStem.*?\n\};", loc, re.S).group(0)
lchang = {}; lqu = {}
cur = []
for line in seg.split('\n'):
    c = re.match(r"\s*case '(\w+Heavenly)':", line)
    if c: cur.append(c.group(1)); continue
    m1 = re.match(r"\s*changIndex = fixIndex\(fixEarthlyBranchIndex\('(\w+)'\)\);", line)
    if m1 and cur:
        for s in cur: lchang[ST_VI[ST_EN2.index(s)]] = BR_VI[br_of(m1.group(1))]
    m2 = re.match(r"\s*quIndex = fixIndex\(fixEarthlyBranchIndex\('(\w+)'\)\);", line)
    if m2 and cur:
        for s in cur: lqu[ST_VI[ST_EN2.index(s)]] = BR_VI[br_of(m2.group(1))]
        cur = []
assert len(lchang) == 10 and len(lqu) == 10, (lchang, lqu)
# Hồng Loan / Thiên Hỷ theo chi: mão - idx; +6
luan = {BR_VI[i]: BR_VI[(3 - i) % 12] for i in range(12)}
xi = {b: BR_VI[(BR_VI.index(v) + 6) % 12] for b, v in luan.items()}
hs = rd('star/horoscopeStar.ts')
out['luuDieu'] = {
    'file': 'src/star/horoscopeStar.ts (getHoroscopeStar) · src/star/location.ts (getKuiYueIndex, getChangQuIndexByHeavenlyStem, getLuYangTuoMaIndex, getLuanXiIndex, getNianjieIndex)',
    'trichCode': re.search(r"/\*\*\n \* 获取流耀.*?\*/", hs, re.S).group(0),
    'nam': {'Lưu Lộc': lu, 'Lưu Kình': {k: BR_VI[(BR_VI.index(v) + 1) % 12] for k, v in lu.items()}, 'Lưu Đà': {k: BR_VI[(BR_VI.index(v) - 1) % 12] for k, v in lu.items()},
            'Lưu Khôi': kui, 'Lưu Việt': yue, 'Lưu Xương': lchang, 'Lưu Khúc': lqu},
    'chi': {'Lưu Mã': ma, 'Lưu Loan': luan, 'Lưu Hỷ': xi, 'Niên Giải (chỉ scope yearly)': dict(zip(BR_VI, nianjie))},
}
# getKuiYueIndex thực tế
seg2 = re.search(r"export const getKuiYueIndex = .*?\n\};", loc, re.S).group(0)
out['luuDieu']['trichKuiYue'] = seg2

# ---------- 7. Các sao khoQuyet null ----------
def switch_table(fn, var_prefix):
    seg = re.search(rf"export const {fn} = .*?\n\}};", loc, re.S).group(0)
    res = {}
    m = re.search(rf"{var_prefix} = fixIndex\(\s*fixEarthlyBranchIndex\(\s*\[([^\]]*)\]\s*\[([^\]]*)\]", seg)
    arr = re.findall(r"'(\w+)'", m.group(1)); idxexpr = m.group(2)
    if 'HEAVENLY_STEMS.indexOf' in idxexpr:
        keys = ST_VI
    else:
        keys = BR_VI
    if '% 3' in idxexpr or '% 4' in idxexpr or '% 6' in idxexpr:
        arr = [arr]
    return [BR_VI[br_of(x)] for x in arr], keys
ys = re.search(r"export const getYearlyStarIndex.*?\n\};", loc, re.S).group(0)
def yarr(var):
    m = re.search(rf"{var} = fixIndex\(\s*fixEarthlyBranchIndex\(\s*\[([^\]]*)\]\s*\[([^\]]*)\]", ys)
    return [BR_VI[br_of(x)] for x in re.findall(r"'(\w+)'", m.group(1))], m.group(2)
feilian, _ = yarr('feilianIndex')
ms = re.search(r"export const getMonthlyStarIndex.*?\n\};", loc, re.S).group(0)
def marr(var):
    m = re.search(rf"{var} = fixIndex\(\s*fixEarthlyBranchIndex\(\s*\[([^\]]*)\]\s*\[([^\]]*)\]", ms)
    return [BR_VI[br_of(x)] for x in re.findall(r"'(\w+)'", m.group(1))], m.group(2)
tianwu, e1 = marr('tianwuIndex'); tianyue, e2 = marr('tianyueIndex'); yinsha, e3 = marr('yinshaIndex')
MONTH_VI = [str(i) for i in range(1, 13)]
out['khoQuyetNull'] = {
    'file': 'src/star/location.ts (getYearlyStarIndex L631–746, getNianjieIndex L778–788, getMonthlyStarIndex L813–843) · src/star/decorativeStar.ts (getJiangqian12StartIndex L172–187, getYearly12 L206–277)',
    'Phi Liêm': dict(zip(BR_VI, feilian)),
    'Thiên Đức': dict(zip(BR_VI, [BR_VI[(br_of('you') + i) % 12] for i in range(12)])),
    'Nguyệt Đức': dict(zip(BR_VI, [BR_VI[(br_of('si') + i) % 12] for i in range(12)])),
    'Niên Giải': dict(zip(BR_VI, nianjie)),
    'Thiên Vu': dict(zip(MONTH_VI, [tianwu[i % 4] for i in range(12)])),
    'Thiên Nguyệt': dict(zip(MONTH_VI, tianyue)),
    'Âm Sát': dict(zip(MONTH_VI, [yinsha[i % 6] for i in range(12)])),
    'trichCode': {
        'feilian': re.search(r"const feilianIndex = fixIndex\(.*?\);\n", ys, re.S).group(0).rstrip(),
        'tiande_yuede': "const tiandeIndex = fixIndex(fixEarthlyBranchIndex('you') + EARTHLY_BRANCHES.indexOf(earthlyBranch));\n  const yuedeIndex = fixIndex(fixEarthlyBranchIndex('si') + EARTHLY_BRANCHES.indexOf(earthlyBranch));",
        'nianjie': re.search(r"/\*\*\n \* 获取年解的索引.*?\n\};", loc, re.S).group(0).rstrip(),
        'monthly': re.search(r"/\*\*\n \* 获取以月份索引为基准的星耀索引.*?export const getMonthlyStarIndex", loc, re.S).group(0).rstrip(),
    },
}
# Tướng Tinh ring (decorativeStar.ts)
ds = rd('star/decorativeStar.ts')
jq = re.search(r"const jq12shen: StarKey\[\] = \[([^\]]*)\]", ds).group(1)
jq_keys = re.findall(r"'(\w+)'", jq)
JQ_VI = {'jiangxing': 'Tướng Tinh', 'panan': 'Bàn An', 'suiyi': 'Tuế Dịch', 'xiishen': 'Tức Thần', 'huagai': 'Hoa Cái (vòng Tướng Tinh)', 'jiesha': 'Kiếp Sát (vòng Tướng Tinh)',
         'zhaisha': 'Tai Sát', 'tiansha': 'Thiên Sát', 'zhibei': 'Chỉ Bối', 'xianchi': 'Hàm Trì (vòng Tướng Tinh)', 'yuesha': 'Nguyệt Sát', 'wangshen': 'Vong Thần'}
jq_names = [JQ_VI[k] for k in jq_keys]
seg = re.search(r"export const getJiangqian12StartIndex.*?\n\};", ds, re.S).group(0)
jq_start = {}
for m in re.finditer(r"\[([^\]]*Earthly[^\]]*)\]\.includes\(earthlyBranchOfYear\)\) \{\s*jqStartIdx = fixEarthlyBranchIndex\('(\w+)'\)", seg):
    for b in re.findall(r"(\w+Earthly)", m.group(1)):
        jq_start[BR_VI[BR_EN2.index(b)]] = BR_VI[br_of(m.group(2))]
assert len(jq_start) == 12, jq_start
ring = {}
for yb, start in jq_start.items():
    s = BR_VI.index(start)
    ring[yb] = {jq_names[i]: BR_VI[(s + i) % 12] for i in range(12)}
out['tuongTinhVong'] = {'file': 'src/star/decorativeStar.ts', 'thuTu': jq_names, 'khoiTheoChiNăm': jq_start, 'bang': ring,
                        'trichCode': re.search(r"/\*\*\n \* 安流年将前诸星.*?\*/", ds, re.S).group(0).rstrip()}
json.dump(out, open(WORK + '/iztro_tables.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps({k: (list(v.keys()) if isinstance(v, dict) else type(v).__name__) for k, v in out.items()}, ensure_ascii=False))
print('soul', soul); print('body', body); print('age_start', age_start); print('lu', lu); print('ma', ma); print('kui', kui); print('lchang', lchang); print('lqu', lqu)
print('feilian', feilian); print('tianwu', tianwu, e1); print('tianyue', tianyue, e2); print('yinsha', yinsha, e3); print('jq', jq_names, jq_start)

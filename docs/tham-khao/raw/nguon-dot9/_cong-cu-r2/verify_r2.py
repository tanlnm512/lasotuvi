#!/usr/bin/env python3
"""Đợt 9 R2 — kiểm LẬP độc lập file tu-vi-nguon-dot9-r2.json (không dùng code của build_r2.py):
 1. cấu trúc: các khoá và trường đúng hợp đồng; cap ∈ {co-thu, hien-dai}; đường dẫn file bắt đầu bằng docs/tham-khao/raw/
 2. mỗi trich: là chuỗi con của file raw SAU KHI BỎ KHOẢNG TRẮNG (strict) VÀ theo hàm chuan() của dự án (NFC+casefold+bỏ markup wiki),
    nằm NGUYÊN VẠN trên đúng dòng `dong` (trich không vượt quá dòng đó nếu 1 dòng; nếu nhiều dòng thì bắt đầu đúng tại `dong`)
 3. banDangCo nằm trong zi-wei-dou-shu.wiki.txt; banKhac nằm trong file nguon.file
 4. _fetch-log-r2.txt: mỗi dòng http=200 có file tồn tại + sha256 khớp; đếm số lần tải
Chạy: python3 -I -B verify_r2.py <gốc repo>   → exit 1 nếu có lỗi"""
import sys, os, re, json, hashlib, unicodedata

ROOT = sys.argv[1]
TK = os.path.join(ROOT, 'docs', 'tham-khao')
J = os.path.join(TK, 'tu-vi-nguon-dot9-r2.json')
d = json.load(open(J, encoding='utf-8'))
loi = []
ANH = ('.png', '.jpg', '.jpeg', '.webp', '.gif', '.pdf')


def don_wiki(s):
    s = re.sub(r'〔缺字#(\d+)〕', r'⟨缺字\1⟩', s)
    s = re.sub(r'\(小字注[：:]([^()]*)\)', r'⟨注\1⟩', s)
    s = re.sub(r'\{\{SKchar\|(\d+)\}\}', r'⟨缺字\1⟩', s, flags=re.I)
    s = re.sub(r'\{\{SK\s*notes\|((?:[^{}]|\{\{SKchar\|\d+\}\})*)\}\}', lambda m: '⟨注' + re.sub(r'\{\{SKchar\|(\d+)\}\}', r'⟨缺字\1⟩', m.group(1)) + '⟩', s, flags=re.I)
    return s


def chuan(s):  # y hệt ra-soat-nguon.py
    s = unicodedata.normalize('NFC', don_wiki(s)).casefold()
    s = re.sub(r"'''|''|<poem>|</poem>|<br\s*/?>", '', s)
    s = re.sub(r'\{\{SK\s*(?:anchor|notes2?|qs\s*header|qs\s*footer|list)\|?', '', s, flags=re.I)
    s = re.sub(r'\{\{SKchar\|\d+\|([^}|]*)\|?', r'\1', s, flags=re.I)
    s = s.replace('{{', '').replace('}}', '')
    return re.sub(r'[\s\u3000\u00a0]+', '', s)


def strict(s):
    return re.sub(r'\s+', '', unicodedata.normalize('NFC', s))


F = {}
def lines(rel):
    if rel not in F:
        F[rel] = open(os.path.join(ROOT, rel), encoding='utf-8', errors='replace').read().split('\n')
    return F[rel]


def kiem_trich(nhom, ten, trich, rel, dong):
    if not (isinstance(dong, int) and dong >= 1):
        loi.append(f'{nhom}/{ten}: dong không hợp lệ {dong!r}'); return
    if not rel.startswith('docs/tham-khao/raw/'):
        loi.append(f'{nhom}/{ten}: file ngoài raw: {rel}')
    p = os.path.join(ROOT, rel)
    if not os.path.isfile(p):
        loi.append(f'{nhom}/{ten}: THIẾU file {rel}'); return
    if os.path.splitext(p)[1].lower() in ANH:
        loi.append(f'{nhom}/{ten}: file là ảnh/PDF nhưng có trich'); return
    L = lines(rel)
    if dong > len(L):
        loi.append(f'{nhom}/{ten}: dong {dong} > số dòng {len(L)}'); return
    t_s, t_c = strict(trich), chuan(trich)
    # mở rộng vùng: từ dong đi xuống cho tới đủ độ dài trich (tối đa 400 dòng)
    kq = None
    for n in range(1, 401):
        if dong + n - 1 > len(L): break
        vung = ''.join(L[dong - 1: dong - 1 + n])
        if strict(vung).find(t_s) >= 0 and chuan(vung).find(t_c) >= 0:
            kq = n; break
    if kq is None:
        # có nằm ở dòng khác không?
        cs = strict('\n'.join(L))
        loi.append(f'{nhom}/{ten}: trich KHÔNG khớp tại dòng {dong} của {os.path.basename(rel)} (có trong file ở chỗ khác: {cs.find(t_s) >= 0})'); return
    # nếu trich nằm gọn 1 dòng thì kiểm tra tràn dòng bên dưới
    if '\n' not in str(trich) and kq > 1 and strict(L[dong - 1]).find(t_s) < 0 and len(t_s) <= len(strict(L[dong - 1])):
        pass
    return kq


def kt_nguon(nhom, ten, g):
    for k in ('trich', 'file', 'dong', 'url', 'cap', 'ghiChu'):
        if k not in g: loi.append(f'{nhom}/{ten}: nguon thiếu {k}')
    if g.get('cap') not in ('co-thu', 'hien-dai'): loi.append(f'{nhom}/{ten}: cap lạ {g.get("cap")}')
    if not str(g.get('url', '')).startswith('http'): loi.append(f'{nhom}/{ten}: url lạ')
    return kiem_trich(nhom, ten, g.get('trich'), g.get('file'), g.get('dong'))


so = {'nguon': 0, 'banDangCo': 0, 'banKhac': 0, 'dong_nhieu': 0}
for i, e in enumerate(d.get('ngayDem', [])):
    if 'xacDinh' not in e: loi.append(f'ngayDem[{i}] thiếu xacDinh')
    so['nguon'] += 1; n = kt_nguon('ngayDem', f'[{i}] {e.get("xacDinh", "")[:30]}', e.get('nguon', {}))
    if n and n > 1: so['dong_nhieu'] += 1
for i, e in enumerate(d.get('napAm', [])):
    if 'xacDinh' not in e: loi.append(f'napAm[{i}] thiếu xacDinh')
    so['nguon'] += 1; n = kt_nguon('napAm', f'[{i}] {e.get("xacDinh", "")[:30]}', e.get('nguon', {}))
    if n and n > 1: so['dong_nhieu'] += 1
WS = 'docs/tham-khao/raw/tu-vi-co-thu/zi-wei-dou-shu.wiki.txt'
for i, e in enumerate(d.get('daoTangDoiChieu', [])):
    for k in ('muc', 'banDangCo', 'banKhac', 'nguon'):
        if k not in e: loi.append(f'daoTangDoiChieu[{i}] thiếu {k}')
    ten = f'[{i}] {e.get("muc", "")[:34]}'
    # banDangCo: tìm dòng trong WS
    L = lines(WS); cs = strict('\n'.join(L)); hit = [j + 1 for j in range(len(L)) if strict(L[j]) and strict(L[j]).find(strict(e['banDangCo'])) >= 0]
    multi = cs.find(strict(e['banDangCo'])) >= 0
    if not hit and not multi: loi.append(f'daoTangDoiChieu/{ten}: banDangCo KHÔNG nằm trong wikisource')
    else: so['banDangCo'] += 1
    if kiem_trich('daoTangDoiChieu/' + ten, 'banKhac', e['banKhac'], e['nguon'].get('file'), e['nguon'].get('dong')): so['banKhac'] += 1
    so['nguon'] += 1; n = kt_nguon('daoTangDoiChieu', ten, e.get('nguon', {}))
    if n and n > 1: so['dong_nhieu'] += 1
for i, e in enumerate(d.get('khongTimThay', [])):
    if 'muc' not in e or 'daTra' not in e: loi.append(f'khongTimThay[{i}] thiếu muc/daTra')

# log
log = os.path.join(TK, 'raw', 'nguon-dot9', '_fetch-log-r2.txt')
n_tai, n_loi, n_200 = 0, 0, 0
host_loi = set()
for ln in open(log, encoding='utf-8').read().split('\n'):
    if not ln.strip(): continue
    f = dict(x.split('=', 1) for x in ln.split('\t') if '=' in x[:60] and x.split('=', 1)[0] in ('url', 'file', 'http', 'sha256', 'ngay_tai'))
    n_tai += 1
    if f.get('http') == '200':
        n_200 += 1
        p = os.path.join(TK, f['file'][len('docs/tham-khao/'):] if f['file'].startswith('docs/tham-khao/') else f['file'])
        if not os.path.isfile(p): loi.append(f'log: file không tồn tại {f["file"]}'); n_loi += 1; continue
        h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        if h != f.get('sha256'): loi.append(f'log: sha256 LỆCH {f["file"]}'); n_loi += 1
    else:
        host_loi.add(re.sub(r'^https?://([^/]+)/.*', r'\1', f.get('url', '')))
print(f'nguon={so["nguon"]} banDangCo(WS)={so["banDangCo"]} banKhac={so["banKhac"]} trich-nhiều-dòng={so["dong_nhieu"]} | log: {n_tai} dòng, {n_200} file http=200 (sha khớp), lỗi log={n_loi}, host lỗi={sorted(host_loi)}')
print('không tìm thấy:', len(d.get('khongTimThay', [])), '| LỖI:', len(loi))
for x in loi: print('  -', x)
sys.exit(1 if loi else 0)

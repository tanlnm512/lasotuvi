#!/usr/bin/env python3
# Đợt 9 — R1: kiểm tra ĐỘC LẬP file kết quả docs/tham-khao/tu-vi-cach-cuc-nguon-dot9.json (CHỈ ĐỌC):
#   1. mọi «trich» là chuỗi con NGUYÊN VĂN của đúng dòng «dong» (1-based, tách theo \n) của «file»; đồng thời khớp sau khi bỏ toàn bộ khoảng trắng;
#   2. sha256 của mỗi file raw = sha256 ghi trong raw/nguon-dot9/_fetch-log.txt; dòng log đủ 5 trường theo hợp đồng;
#   3. mọi file trong các thư mục của R1 đều có dòng log (không tính file bắt đầu bằng «_» và thư mục của R2);
#   4. cap ∈ {co-thu, hien-dai}; đủ đúng 17 id của hợp đồng; mỗi cách ≥ 1 nguồn; file nằm trong docs/tham-khao/raw/nguon-dot9/.
# Chạy: python3 -I -B verify.py [đường-dẫn-json]
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
N9 = os.path.dirname(HERE)
TK = os.path.dirname(os.path.dirname(N9))
GOC = os.path.dirname(os.path.dirname(TK))
JSON = sys.argv[1] if len(sys.argv) > 1 else os.path.join(TK, 'tu-vi-cach-cuc-nguon-dot9.json')
LOG = os.path.join(N9, '_fetch-log.txt')
ID = ['kc_ban_01', 'kc_ban_02', 'kc_ban_03', 'kc_ban_04', 'kc_quy_08', 'kc_quy_10', 'kc_quy_11', 'kc_quy_12', 'kc_quy_13', 'kc_quy_14',
      'kc_quy_16', 'kc_quy_19', 'kc_quy_20', 'kc_quy_21', 'kc_quy_24', 'kc_quy_25', 'kc_quy_26']

loi = []
dem = [0]


def sha(duong):
    h = hashlib.sha256()
    with open(duong, 'rb') as f:
        for k in iter(lambda: f.read(1 << 20), b''):
            h.update(k)
    return h.hexdigest()


def khong_trang(s):
    return re.sub(r'[\s\u3000\u00a0]+', '', s)


# ── log ──
log = {}
for i, l in enumerate(open(LOG, encoding='utf-8').read().split('\n'), 1):
    if not l.strip():
        continue
    p = l.split('\t')
    if len(p) < 5 or not p[0].startswith('url=') or not p[1].startswith('file=') or not p[2].startswith('http=') \
            or not p[3].startswith('sha256=') or not p[4].startswith('ngay_tai=2026-12-28'):
        loi.append(f'dòng log {i} sai mẫu: {l[:120]}')
        continue
    f = p[1][5:]
    if f in log:
        loi.append(f'file {f} có ≥2 dòng log')
    log[f] = (p[0][4:], p[2][5:], p[3][7:])
for f, (u, h, s) in log.items():
    d = os.path.join(TK, f)
    if not os.path.isfile(d):
        loi.append(f'log dẫn file không tồn tại: {f}')
    elif not f.startswith('raw/nguon-dot9/'):
        loi.append(f'log dẫn file ngoài nguon-dot9: {f}')
    elif sha(d) != s:
        loi.append(f'sa256 log không khớp: {f}')
    elif h != '200':
        loi.append(f'http ≠ 200 trong log: {f}')
# file của tác vụ R2 chạy song song (ghi ở _fetch-log-r2.txt) không thuộc phạm vi kiểm này
cua_r2 = set()
for ten in os.listdir(N9):
    if ten.startswith('_fetch-log') and ten.endswith('.txt') and ten != '_fetch-log.txt':
        for l in open(os.path.join(N9, ten), encoding='utf-8').read().split('\n'):
            m = re.search(r'(?:^|\t)file=(raw/nguon-dot9/[^\t]+)', l)
            if m:
                cua_r2.add(m.group(1))
thu_muc_r2 = {f.split('/')[2] for f in cua_r2}
for goc, ds_t, ds_f in os.walk(N9):
    if os.path.relpath(goc, N9).split(os.sep)[0] in {'_cong-cu'} | thu_muc_r2:
        continue
    for f in ds_f:
        if f.startswith('_') or f.endswith('.__h__'):
            continue
        rel = os.path.relpath(os.path.join(goc, f), TK).replace(os.sep, '/')
        if rel not in log and rel not in cua_r2:
            loi.append(f'file không có dòng log: {rel}')
print(f'log: {len(log)} dòng · {sum(1 for f in log if f.endswith(".txt"))} .txt · {sum(1 for f in log if not f.endswith(".txt"))} khác · file của R2 (bỏ qua): {len(cua_r2)}')


# ── trích ──
def kiem_trich(q, ten):
    dem[0] += 1
    for k in ('trich', 'file', 'dong', 'url', 'cap', 'ghiChu'):
        if k not in q:
            loi.append(f'{ten}: thiếu trường {k}')
    if q.get('cap') not in ('co-thu', 'hien-dai'):
        loi.append(f'{ten}: cap lạ {q.get("cap")!r}')
    f, n, t = q.get('file'), q.get('dong'), q.get('trich')
    if not (isinstance(f, str) and f.startswith('raw/nguon-dot9/') and isinstance(n, int) and isinstance(t, str) and t):
        loi.append(f'{ten}: trường sai kiểu')
        return
    d = os.path.join(TK, f)
    if not os.path.isfile(d):
        loi.append(f'{ten}: thiếu file {f}')
        return
    if f not in log:
        loi.append(f'{ten}: file {f} không có trong _fetch-log.txt')
    L = open(d, encoding='utf-8').read().split('\n')
    if not (1 <= n <= len(L)):
        loi.append(f'{ten}: dòng {n} ngoài phạm vi {f} ({len(L)} dòng)')
        return
    if t not in L[n - 1]:
        loi.append(f'{ten}: trich KHÔNG nằm nguyên văn ở dòng {n} của {f}: {t[:40]}…')
    elif khong_trang(t) not in khong_trang(L[n - 1]):
        loi.append(f'{ten}: trich không khớp sau khi bỏ khoảng trắng ({f}:{n})')
    if q.get('url') and log.get(f) and log[f][0] != q['url']:
        pass  # url trong JSON là url trang người đọc; url API/redirect ghi ở log — không tính lỗi


d = json.load(open(JSON, encoding='utf-8'))
if [c['id'] for c in d['cach']] != ID:
    loi.append(f'danh sách id lệch hợp đồng: {[c["id"] for c in d["cach"]]}')
for c in d['cach']:
    if not c.get('nguon'):
        loi.append(f'{c["id"]}: không có nguồn')
    for k in ('tenHan', 'nguyenVanSach', 'dinhNghia'):
        if not c.get(k):
            loi.append(f'{c["id"]}: thiếu {k}')
    if c.get('nguyenVanSach') and c.get('nguon'):
        pass
    for j, q in enumerate(c.get('nguon', []), 1):
        kiem_trich(q, f'{c["id"]}[{j}]')
for j, q in enumerate(d.get('khongVong', {}).get('nguon', []), 1):
    kiem_trich(q, f'khongVong[{j}]')
# nguyên văn sách phải nằm trong 全書 卷一 đã lưu
qs1 = os.path.join(TK, 'raw/nguon-dot9/zh.wikisource.org/zi-wei-dou-shu-quan-shu-juan-1.wiki.txt')
van = khong_trang(open(qs1, encoding='utf-8').read())
for c in d['cach']:
    if khong_trang(c['nguyenVanSach']) not in van:
        loi.append(f'{c["id"]}: nguyenVanSach không có trong 全書 卷一')
cap_dem = {}
for c in d['cach']:
    cap_dem[c['id']] = {q['cap'] for q in c['nguon']}
print(f'JSON: {len(d["cach"])} cách · {dem[0]} trích đã kiểm · cách có nguồn co-thu: {sum(1 for v in cap_dem.values() if "co-thu" in v)}/17 · '
      f'chỉ có hien-dai: {[k for k, v in cap_dem.items() if "co-thu" not in v]}')
print('LỖI', len(loi))
for x in loi:
    print('  -', x)
sys.exit(1 if loi else 0)

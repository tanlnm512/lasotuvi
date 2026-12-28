#!/usr/bin/env python3
# Kiểm tra file kết quả đợt 3: JSON hợp lệ; mỗi mục nguồn có đủ khoá; file raw tồn tại; sha256 đúng; mỗi `trich` (nguồn chữ)
# là chuỗi con NGUYÊN VĂN của file raw và `dong` đúng; nguồn "ảnh" có file + sha đúng; mỗi mục tiêu có đủ khoá theo brief.
# Chạy: python3 -I -B verify_dot3.py <file.json>
import sys, json, os, hashlib
ROOT = '/Users/tanle/Projects/tu-binh/docs/tham-khao/'
path = sys.argv[1]
d = json.load(open(path, encoding='utf-8'))
ok = True
for key in ('nguonDanhSach', 'mucTieu', 'giaoTrinhTaiThem'):
    if key not in d: print('THIẾU khoá', key); ok = False
n_trich, bad = 0, []
LOAI = {'cổ thư Wikisource', 'giáo trình Việt', 'trang web', 'ảnh', 'iztro'}
for mt, v in d['mucTieu'].items():
    for key in ('trangThai', 'han', 'trich', 'nguon', 'pseudoCode', 'bang', 'thiDuKiemDuoc', 'ghiChu'):
        if key not in v: print(f'THIẾU khoá {mt}.{key}'); ok = False
    if v['trangThai'] not in ('có quy tắc rõ + thí dụ kiểm được', 'có quy tắc nhưng văn bản nhiễu', 'không tìm thấy') and not v['trangThai'].startswith(('có nguồn thứ hai', 'có nguồn chữ', 'không tìm thấy')):
        print('trangThai lạ', mt, v['trangThai'][:60])
    for n in v['nguon']:
        for key in ('loai', 'ten', 'url', 'raw', 'trich'):
            if key not in n: print('THIẾU khoá nguon', mt, key); ok = False
        if n['loai'] not in LOAI: print('loai lạ', mt, n['loai']); ok = False
        fp = ROOT + n['raw']
        if not os.path.exists(fp): print('KHÔNG CÓ file raw', n['raw']); ok = False; continue
        sha = hashlib.sha256(open(fp, 'rb').read()).hexdigest()
        if n.get('sha256') != sha: print('sha256 KHÁC', n['raw']); ok = False
        if n['loai'] == 'ảnh':
            if n.get('nguonTrich', '').find('ảnh') < 0: print('ảnh thiếu nguonTrich', n['ten']); ok = False
            continue
        txt = open(fp, encoding='utf-8').read()
        n_trich += 1
        if not n['trich'].strip() or n['trich'] not in txt:
            bad.append((mt, n['ten'][:60], n['trich'][:70])); ok = False; continue
        a = txt[:txt.index(n['trich'])].count('\n') + 1
        b = txt[:txt.index(n['trich']) + len(n['trich']) - (1 if n['trich'].endswith('\n') else 0)].count('\n') + 1
        if n.get('dong') != (f'{a}' if a == b else f'{a}–{b}'):
            print('dong KHÁC', mt, n['ten'][:50], n.get('dong'), f'{a}-{b}'); ok = False
    if v['trich']:
        # trich tổng quát phải trùng với một trich trong nguon
        if not any(n.get('trich') == v['trich'] or (isinstance(n.get('trich'), str) and v['trich'] in n['trich']) for n in v['nguon']):
            print('trich tổng quát không khớp mục nguồn nào:', mt); ok = False
for g in d['giaoTrinhTaiThem']:
    fp = ROOT + g['raw']
    if not os.path.exists(fp): print('giaoTrinhTaiThem thiếu file', g['raw']); ok = False; continue
    if hashlib.sha256(open(fp, 'rb').read()).hexdigest() != g['sha256']: print('giaoTrinhTaiThem sha KHÁC', g['raw']); ok = False
print(f'Trích dẫn kiểm tra: {n_trich} đoạn (nguồn chữ), {len(bad)} đoạn KHÔNG phải chuỗi con của file raw; {len(d["giaoTrinhTaiThem"])} file raw đợt 3')
for b in bad: print('  LỖI', b)
print('KẾT QUẢ:', 'ĐẠT' if ok else 'KHÔNG ĐẠT')
sys.exit(0 if ok else 1)

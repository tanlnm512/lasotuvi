#!/usr/bin/env python3
# Kiểm tra file kết quả: (1) mỗi `trich` là chuỗi con NGUYÊN VĂN của file raw tương ứng; (2) bảng iztro đã chép trùng với `ma` trong data engine;
# (3) JSON hợp lệ, đủ khoá theo schema. Chạy: python3 -I verify_dot2.py <file.json>
import sys, json, os
ROOT = '/Users/tanle/Projects/tu-binh/docs/tham-khao/'
path = sys.argv[1]
d = json.load(open(path, encoding='utf-8'))
ok = True
n_trich = 0; bad = []
for k, v in d['mucTieu'].items():
    for key in ('trangThai', 'iztro', 'ma', 'nguon', 'lechVoiIztro', 'ghiChu'):
        if key not in v: print('THIẾU khoá', k, key); ok = False
    if v['trangThai'] not in ('có bảng rõ', 'có một phần', 'không tìm thấy'): print('trangThai sai', k); ok = False
    for n in v['nguon']:
        for key in ('loai', 'url', 'ten', 'truyCap', 'raw', 'trich'):
            if key not in n: print('THIẾU khoá nguon', k, key); ok = False
        if n['loai'] not in ('giáo trình', 'trang web', 'cổ thư'): print('loai sai', k, n['loai']); ok = False
        fp = ROOT + n['raw']
        if not os.path.exists(fp): print('KHÔNG CÓ file raw', n['raw']); ok = False; continue
        txt = open(fp, encoding='utf-8').read()
        n_trich += 1
        if n['trich'] not in txt or not n['trich'].strip():
            bad.append((k, n['ten'], n['trich'][:80])); ok = False
print(f'Trích dẫn kiểm tra: {n_trich} đoạn, {len(bad)} đoạn KHÔNG phải chuỗi con của file raw')
for b in bad: print('  LỖI', b)
# (2) bảng iztro vs data engine (chỉ đọc)
E = '/Users/tanle/Projects/tu-binh/packages/engine/data/tu-vi/'
tq = json.load(open(E + 'sao-tap-quy.json', encoding='utf-8'))
for s in tq['sao']:
    if s['ten'] in ('Phi Liêm', 'Thiên Vu', 'Thiên Nguyệt', 'Âm Sát'):
        iz = d['mucTieu']
        key = {'Phi Liêm': '7a. Phi Liêm (蜚廉, theo chi năm)', 'Thiên Vu': '7c. Thiên Vu / Thiên Nguyệt / Âm Sát (theo tháng)', 'Thiên Nguyệt': '7c. Thiên Vu / Thiên Nguyệt / Âm Sát (theo tháng)', 'Âm Sát': '7c. Thiên Vu / Thiên Nguyệt / Âm Sát (theo tháng)'}[s['ten']]
        b = iz[key]['iztro']['bang'] if s['ten'] == 'Phi Liêm' else iz[key]['iztro']['bang'][s['ten']]
        diff = [kk for kk in s['ma'] if b.get(kk) != s['ma'][kk]]
        print(f"engine.ma[{s['ten']}] == iztro.bang: {'TRÙNG' if not diff else 'KHÁC ' + str(diff)}")
        if diff: ok = False
    if s['ten'] in ('Thiên Đức', 'Nguyệt Đức', 'Niên Giải'):
        b = d['mucTieu']['7b. Thiên Đức / Nguyệt Đức / Niên Giải (theo chi năm)']['iztro']['bang'][s['ten']]
        exp = {}
        if s['ten'] == 'Thiên Đức':
            exp = {c: None for c in []}
        if s.get('khoi'):
            # engine ghi dạng khoi+chieu: mở rộng
            from_ = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi']
            i0 = from_.index(s['khoi']); d_ = 1 if s['chieu'] == 'thuận' else -1
            exp = {c: from_[(i0 + d_ * i) % 12] for i, c in enumerate(from_)}
        diff = [kk for kk in exp if b[kk] != exp[kk]]
        print(f"engine(khoi/chieu)[{s['ten']}] == iztro.bang: {'TRÙNG' if not diff else 'KHÁC ' + str(diff)}")
        if diff: ok = False
vr = json.load(open(E + 'sao-vong-12-cung.json', encoding='utf-8'))
vt = next(v for v in vr['vong'] if v['ten'] == 'Tướng Tinh')
iz_ring = d['mucTieu']['7d. Vòng Tướng Tinh (將前十二星, 12 sao)']['iztro']['bang']
eng_order = [s['ten'] for s in vt['sao']]
print('engine.thứ tự vòng Tướng Tinh == iztro.thuTu:', 'TRÙNG' if eng_order == iz_ring['thuTu'] else 'KHÁC')
# engine: maNhomChi → khởi; kiểm tra 12x12
eng_ring = {}
for yb in ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi']:
    grp = next(g for g in vt['maNhomChi'] if yb in g.split())
    start = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi'].index(vt['maNhomChi'][grp])
    for i, name in enumerate(eng_order):
        eng_ring[(yb, name)] = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi'][(start + i) % 12]
diff = sum(1 for k in eng_ring if iz_ring['viTri12x12'][k[0]].get(k[1]) != eng_ring[k])
print(f'engine vòng Tướng Tinh 12×12 vs iztro: {144 - diff}/144 trùng')
if diff: ok = False
print('KẾT QUẢ:', 'ĐẠT' if ok else 'KHÔNG ĐẠT')
sys.exit(0 if ok else 1)

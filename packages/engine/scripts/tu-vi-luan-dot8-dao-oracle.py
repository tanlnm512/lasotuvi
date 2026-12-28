#!/usr/bin/env python3
"""Đợt 8B — BẢN THAM CHIẾU (oracle) Python của luận giải theo GIỜ SINH từ 《紫微斗數》 bản 續道藏 (phiên chính GLM-5.4 viết, 28/12/2026).

Bản TypeScript `src/engine/luan-giai-tu-vi-dot8-dao.ts` phải cho KẾT QUẢ Y HỆT trên cùng lá số. Engine chỉ đọc data
(tu-vi-luan-co-thu-dot8dao.json → data/tu-vi/luan-giai-dot8-dao.json); giờ sinh lấy từ lsv.input.hour như cách an Văn Xương của engine.
Dùng:
    python3 -I packages/engine/scripts/tu-vi-luan-dot8-dao-oracle.py /tmp/la-so.json
    python3 -I packages/engine/scripts/tu-vi-luan-dot8-dao-snapshot.py     (ghi đáp án cho test)
"""
import json
import os

GOC = '/Users/tanle/Projects/tu-binh'
D = json.load(open(os.path.join(GOC, 'packages', 'engine', 'data', 'tu-vi', 'luan-giai-dot8-dao.json'), encoding='utf-8'))
CHI = list(D['anhXaChi'].keys())          # Tý…Hợi


def chi_gio(gio):
    """Địa chi của giờ đồng hồ 0–23: 23:00–00:59 = Tý, 01:00–02:59 = Sửu, … (cùng cách an Văn Xương/Văn Khúc của engine)."""
    return CHI[((gio + 1) // 2) % 12]


def khung_gio(chi):
    """'23:00–00:59' của giờ chi."""
    i = CHI.index(chi)
    dau = (2 * i - 1) % 24
    return f'{dau:02d}:00–{(dau + 1) % 24:02d}:59'


def dien(mau, tham):
    s = D['mauChuDe'][mau]
    con_thieu = [p for p in __import__('re').findall(r'\{([a-zA-Z0-9]+)\}', s) if p not in tham]
    assert not con_thieu, (mau, con_thieu)
    return __import__('re').sub(r'\{([a-zA-Z0-9]+)\}', lambda m: str(tham[m.group(1)]), s)


def doan(id_, chu_de, dieu_kien=None, trang_thai=None):
    d = D['doan'][id_]
    kq = {'id': id_, 'nhom': d['nhom'], 'chuDe': chu_de}
    if dieu_kien is not None:
        kq['dieuKien'] = dieu_kien
    if trang_thai is not None:
        kq['trangThai'] = trang_thai
    return kq


def chay(lsv):
    gio = int(lsv['input']['hour'])
    assert 0 <= gio <= 23, gio
    chi = chi_gio(gio)
    kq = {'chiGio': chi, 'gioSinh': gio, 'thoiKe': [], 'menhTinhGio': [], 'thamKhao': [], 'sach2': []}
    for id_, d in D['doan'].items():
        if d['nhom'] == 'D.thoiKe':
            if chi in d['chiGio']:
                kq['thoiKe'].append(doan(id_, dien('thoiKe', {'chi': chi, 'gio': khung_gio(chi), 'nhom': '/'.join(d['chiGio'])}),
                                         [f"giờ sinh {gio:02d}:xx thuộc giờ {chi} ({khung_gio(chi)}); câu nêu nhóm {'/'.join(d['chiGio'])} → khớp"], 'khớp'))
        elif d['nhom'] == 'D.menhTinhGio':
            if d['chiGio'][0] == chi:
                kq['menhTinhGio'].append(doan(id_, dien('menhTinhGio', {'tenViet': d['tenViet'], 'muc': d['tenMucViet'], 'tenSao': d['tenSao']}),
                                             [f"giờ sinh {gio:02d}:xx thuộc giờ {chi} ({khung_gio(chi)}); phần khắc nguyên văn: {d['khacNguyenVan']} ({D['phanKhacViet'][d['khac']]})",
                                              'sách không định nghĩa ranh giới khắc trong giờ → in cả các phần của giờ sinh, không chọn theo phút (tham khảo)']))
        elif id_.startswith('dz9_'):
            # đợt 9 — phần còn lại của sách: hiển thị THAM KHẢO (không tính), chuDe từ mẫu sach2 theo tenMucViet
            kq['sach2'].append(doan(id_, dien('sach2', {'muc': d['tenMucViet']})))
        elif d['nhom'] == 'D.thamKhao':
            kq['thamKhao'].append(doan(id_, dien('thamKhao', {'tenViet': d['tenViet']}), ['tên gọi 12 giờ — chỉ in để tham khảo']))
        else:
            raise KeyError(d['nhom'])
    return kq


if __name__ == '__main__':
    import sys
    lsv = json.load(open(sys.argv[1], encoding='utf-8'))
    lsv = lsv.get('laSo', lsv)
    kq = chay(lsv)
    print(f"giờ sinh {kq['gioSinh']} → giờ {kq['chiGio']} · thoiKe {[x['id'] for x in kq['thoiKe']]} · menhTinhGio {[x['id'] for x in kq['menhTinhGio']]} · thamKhao {[x['id'] for x in kq['thamKhao']]}")
    for x in kq['thoiKe'] + kq['menhTinhGio']:
        print(f"  [{x['id']}] {x.get('trangThai', '')} {x['chuDe']}")
        for dd in x['dieuKien']:
            print('     ', dd)

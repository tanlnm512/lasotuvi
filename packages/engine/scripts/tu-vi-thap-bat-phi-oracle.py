#!/usr/bin/env python3
"""Đợt 9 — ORACLE lá số 十八飛星 (Thập Bát Phi Tinh) — bản tham chiếu Python, port của src/tu-vi/phi-tinh.ts (đợt 9b).

Thuật toán đọc THẲNG từ data/tu-vi/thap-bat-phi-tinh.json (generator tu-vi-thap-bat-phi-tinh.py cắt máy từ
《紫微斗數》續道藏本 mục 照膽經 + bản in ctcwri CH0856 卷一) — oracle không cài cứng bất kỳ bảng nào.

Vào: file JSON lá số của CLI (lsv — cần input.ngayAm 'ngay/thang/nam[ (tháng nhuận)]', namCanChi, input.hour, input.gender).
Ra:  {namCanChi, thang, ngay, nhuan, chiGio, canNhieu, sao: {tên: chi}, menh, than, cung[12], daiHan, tieuVan, moTa[]}.

Chạy:  python3 -I packages/engine/scripts/tu-vi-thap-bat-phi-oracle.py <lsv.json> [--json]
       python3 -I packages/engine/scripts/tu-vi-thap-bat-phi-oracle.py --kiem          # tự kiểm các THÍ DỤ TRONG SÁCH
"""
import json
import os
import sys

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
DATA = json.load(open(os.path.join(GOC, 'packages', 'engine', 'data', 'tu-vi', 'thap-bat-phi-tinh.json'), encoding='utf-8'))
CHI = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi']
CAN = ['Giáp', 'Ất', 'Bính', 'Đinh', 'Mậu', 'Kỷ', 'Canh', 'Tân', 'Nhâm', 'Quý']
LUC_HOP = {'Tý': 'Sửu', 'Sửu': 'Tý', 'Dần': 'Hợi', 'Hợi': 'Dần', 'Mão': 'Tuất', 'Tuất': 'Mão', 'Thìn': 'Dậu', 'Dậu': 'Thìn', 'Tỵ': 'Thân', 'Thân': 'Tỵ', 'Ngọ': 'Mùi', 'Mùi': 'Ngọ'}
# dữ liệu dùng: bảng an + danh sách sao (nhóm 12 trao nghịch theo data; nhóm 4; 刑/姚; 哭; 命/身; 大限/小運; can âm/dương; 4 sao them)
A = DATA['an']
NHOM12_TRAO = [next(s['ten'] for s in DATA['sao'] if s['tenHan'] == h) for h in A['nhom12']['thuTuTrao']]
SAO12 = {next(s['ten'] for s in DATA['sao'] if s['tenHan'] == '紫微'): 0, **{NHOM12_TRAO[k - 1]: k for k in range(1, 12)}}
NHIOM4 = [next(s['ten'] for s in DATA['sao'] if s['tenHan'] == h) for h in ['天杖'] + A['sat4']['thuTuTrao']]   # 天杖, 異, 毛, 刃
TEN = {s['tenHan']: s['ten'] for s in DATA['sao']}
NGAY_QUA_CUNG = [3, 8, 13, 18, 23, 28]        # sách nêu tường minh 6 ngày qua cung (giờ 午 chưa qua, từ giờ 未 qua cung)


def chi_gio_cua_gio(gio):
    """Cùng cách chia giờ của engine: 23:00–00:59 = Tý."""
    return CHI[((gio + 1) // 2) % 12]


def lap(nam_can_chi, thang, ngay, hour, gioi_tinh):
    """Dựng lá số. thang = tháng ÂM (đã lấy |giá trị|; tháng nhuận chỉ ghi chú — sách không nói)."""
    can_nam, chi_nam = nam_can_chi.split(' ')
    chi_gio = chi_gio_cua_gio(hour)
    i = CHI.index
    mo_ta = []

    # (1) nhóm 12: 從未上起子 順數至 chi năm → 紫; 11 sao 逆布
    vi_tri_tv = (i('Mùi') + i(chi_nam)) % 12
    sao = {ten: CHI[(vi_tri_tv - k) % 12] for ten, k in SAO12.items()}
    mo_ta.append(f"nhóm 12 (紫微→天祿): 從未上起子 順數至 chi năm {chi_nam} → {TEN['紫微']} ở {CHI[vi_tri_tv]}; "
                 f"11 sao 逆布 theo thứ tự {' · '.join(NHOM12_TRAO[:3])}…")
    assert sao[TEN['紫微']] == CHI[vi_tri_tv]

    # (2) nhóm 4: 從子上起正月 逆數至 tháng sinh → 天杖; 逆布 異毛刃
    vi_tri_truong = (i('Tý') - (thang - 1)) % 12
    for k, ten in enumerate(NHIOM4):
        sao[ten] = CHI[(vi_tri_truong - k) % 12]
    mo_ta.append(f"nhóm 4 (天杖→天刃): 從子上起正月 逆數至 tháng {thang} → {NHIOM4[0]} ở {sao[NHIOM4[0]]}; 逆布 {NHIOM4[1]} · {NHIOM4[2]} · {NHIOM4[3]}")

    # (3) 刑 / 姚: 從酉 / 從丑 起 正月 順數至 tháng sinh
    sao[TEN['天刑']] = CHI[(i('Dậu') + thang - 1) % 12]
    sao[TEN['天姚']] = CHI[(i('Sửu') + thang - 1) % 12]
    mo_ta.append(f"{TEN['天刑']}: 從酉起正月 順數 → {sao[TEN['天刑']]}; {TEN['天姚']}: 從丑起正月 順數 → {sao[TEN['天姚']]}")

    # (4) 哭: chi lục hợp của chi năm
    sao[TEN['天哭']] = LUC_HOP[chi_nam]
    mo_ta.append(f"{TEN['天哭']}: hợp với chi năm {chi_nam} → {sao[TEN['天哭']]}")

    # (5) Mệnh: 從杖星宮起 giờ sinh 順數 đến 卯
    menh = CHI[(vi_tri_truong + (i('Mão') - i(chi_gio))) % 12]
    mo_ta.append(f"Mệnh: 從杖 ({sao[NHIOM4[0]]}) 起 giờ {chi_gio} 順數 đến 卯 → {menh}")

    # (6) Thân: 從杖上逆數 mỗi cung 2,5 ngày; 6 ngày qua cung (giờ 午 chưa qua, từ giờ 未 qua)
    nua = 0.5 if i(chi_gio) in (0, 7, 8, 9, 10, 11) else 0.0        # 未…子: nửa ngày sau ranh giới 午/未
    t = (ngay - 1) + nua
    buoc = int(t / 2.5)
    than = CHI[(vi_tri_truong - buoc) % 12]
    ghi_qua = f" (ngày qua cung {ngay}: giờ {chi_gio} {'từ 未 — ĐÃ qua cung' if nua else 'chưa đến 未 — CHƯA qua cung'})" if ngay in NGAY_QUA_CUNG else ''
    mo_ta.append(f"Thân: 從杖 ({sao[NHIOM4[0]]}) 逆數 {buoc} cung ({t} ngày ÷ 2,5){ghi_qua} → {than}")

    # (7) cung theo thứ tự sách: cung k tại chi Mệnh − k (ngược chiều kim đồng hồ)
    im = i(menh)
    cung = []
    for k, c in enumerate(DATA['cung']):
        chi_c = CHI[(im - k) % 12]
        cung.append({'thuTu': k + 1, 'ten': c['ten'], 'tenHan': c['tenHan'], 'chi': chi_c, 'sao': sorted(ten for ten, ch in sao.items() if ch == chi_c)})
    mo_ta.append('12 cung: ' + ', '.join(f"{c['ten']}({c['chi']})" for c in cung))

    # (8) 大限 / 小運: phân loại 陰陽 của can năm THEO SÁCH (甲丙戊庚壬 陰 / 乙丁己辛癸 陽)
    am_hay_duong = 'am' if can_nam in A['canAmDuong']['am'] else 'duong'
    duong_nam_am_nu = (am_hay_duong == 'duong' and gioi_tinh == 'nam') or (am_hay_duong == 'am' and gioi_tinh == 'nu')
    nhom = '陽男陰女' if duong_nam_am_nu else '陰男陽女'
    i_menh_cung = next(k for k, c in enumerate(cung) if c['ten'] == 'Mệnh')
    vi_tri_shen_cung = i('Thân')
    if duong_nam_am_nu:                          # 大限: 從命宮順數; 小運: 從申宮逆數
        dai_han = [cung[(i_menh_cung + k) % 12]['ten'] for k in range(12)]
        # 逆數 từ cung ở chi 申: danh sách cung đi NGƯỢC thứ tự cung, bắt đầu cung có chi 申
        khoi_tv = next(k for k, c in enumerate(cung) if c['chi'] == 'Thân')
        tieu_van = [cung[(khoi_tv - k) % 12]['ten'] for k in range(12)]
        mo_ta.append(f"đại hạn {nhom}: 從命宮順數 10 năm/cung → {' → '.join(dai_han[:4])}…; tiểu vận: 從申宮逆數 → {' → '.join(tieu_van[:4])}…")
    else:                                        # 大限: 從申宮逆數; 小運: 從命宮順數
        khoi_dh = next(k for k, c in enumerate(cung) if c['chi'] == 'Thân')
        dai_han = [cung[(khoi_dh - k) % 12]['ten'] for k in range(12)]
        tieu_van = [cung[(i_menh_cung + k) % 12]['ten'] for k in range(12)]
        mo_ta.append(f"đại hạn {nhom}: 從申宮逆數 10 năm/cung → {' → '.join(dai_han[:4])}…; tiểu vận: 從命宮順數 → {' → '.join(tieu_van[:4])}…")

    # (9) 4 sao them: 三台/八座 (tháng rồi ngày), 龍池/鳳閣 (giờ)
    san_tai = (i('Tuất') + thang - 1) % 12
    sao[TEN['三台']] = CHI[(san_tai + ngay - 1) % 12]
    bat_toa = (i('Thìn') + thang - 1) % 12
    sao[TEN['八座']] = CHI[(bat_toa + ngay - 1) % 12]
    sao[TEN['龍池']] = CHI[(i('Thìn') + i(chi_gio)) % 12]
    sao[TEN['鳳閣']] = CHI[(i('Tuất') - i(chi_gio)) % 12]
    mo_ta.append(f"{TEN['三台']}({sao[TEN['三台']]}) · {TEN['八座']}({sao[TEN['八座']]}) · {TEN['龍池']}({sao[TEN['龍池']]}) · {TEN['鳳閣']}({sao[TEN['鳳閣']]})")

    for c in cung:
        c['sao'] = sorted(ten for ten, ch in sao.items() if ch == c['chi'])
    return {
        'namCanChi': nam_can_chi, 'thang': thang, 'ngay': ngay, 'nhuan': False, 'chiGio': chi_gio,
        'canNam': can_nam, 'chiNam': chi_nam, 'canNhieu': am_hay_duong, 'gioiTinh': gioi_tinh,
        'sao': {k: sao[k] for k in sorted(sao)}, 'menh': menh, 'than': than,
        'cung': cung, 'daiHan': {'nhom': nhom, 'moiCung': '10 năm', 'tuoiKhoiHan': None, 'thuTu': dai_han},
        'tieuVan': {'nhom': nhom, 'moiCung': '1 năm', 'thuTu': tieu_van},
        'moTa': mo_ta, 'khoQuyet': DATA['khoQuyet'], 'bienThe': DATA['bienThe'],
    }


def tu_lsv(lsv):
    """Lấy (năm can-chi, tháng, ngày, giờ, giới) từ lá số CLI."""
    va = str(lsv['input']['ngayAm']).replace(' (tháng nhuận)', '')
    d, m, y = va.split('/')
    nhuan = ' (tháng nhuận)' in str(lsv['input']['ngayAm'])
    kq = lap(lsv['namCanChi'], abs(int(m)), int(d), lsv['input']['hour'], lsv['input']['gender'])
    kq['nhuan'] = nhuan
    return kq


def _kiem():
    """Tự kiểm đúng các THÍ DỤ TRONG SÁCH (例 + 歌)."""
    # 起紫微例: 寅年 — 從未起子順數至酉起紫; 起天杖例: 正月 — 杖子 異亥 毛戌 刃酉; 哭: 子年 → 丑; 安命例: 杖子 + giờ 申 → Mệnh 未
    kq = lap('Giáp Dần', 1, 1, 15, 'nam')            # năm Dần, tháng 1, ngày 1, giờ 申 (15h), nam
    assert kq['sao']['Tử Vi'] == 'Dậu', kq['sao']['Tử Vi']        # chi năm Dần: 未起子 → 寅 ở 酉
    sao = kq['sao']
    assert sao['Thiên Trượng'] == 'Tý' and sao['Thiên Dị'] == 'Hợi' and sao['Mao Đầu'] == 'Tuất' and sao['Thiên Nhẫn'] == 'Dậu'
    assert sao['Thiên Hình'] == 'Dậu' and sao['Thiên Diêu'] == 'Sửu'              # 正月: 刑 ở 酉, 姚 ở 丑
    # nhóm 12 逆布 từ 酉: 虛申 貴未 印午 壽巳 空辰 鸞卯 庫寅 貫丑 文子 福亥 祿戌
    for ten, chi in [('Thiên Hư', 'Thân'), ('Thiên Quý', 'Mùi'), ('Thiên Ấn', 'Ngọ'), ('Thiên Thọ', 'Tỵ'), ('Thiên Không', 'Thìn'),
                     ('Hồng Loan', 'Mão'), ('Thiên Khố', 'Dần'), ('Thiên Quán', 'Sửu'), ('Văn Xương', 'Tý'), ('Thiên Phúc', 'Hợi'), ('Thiên Lộc', 'Tuất')]:
        assert sao[ten] == chi, (ten, sao[ten], chi)
    assert lap('Canh Tý', 1, 1, 0, 'nu')['sao']['Thiên Khốc'] == 'Sửu'            # 子年 → 哭 ở 丑
    assert kq['menh'] == 'Mùi', kq['menh']                                        # 杖 ở 子 + giờ 申 → Mệnh 未
    assert kq['than'] == 'Tý', kq['than']                                         # ngày 1 → Thân tại cung 杖 (Tý)
    # 安身例: ngày 3 giờ 午 CHƯA qua cung (Thân vẫn ở Tý), giờ 未 QUA cung (Thân ở Hợi)
    assert lap('Giáp Dần', 1, 3, 12, 'nam')['than'] == 'Tý'
    assert lap('Giáp Dần', 1, 3, 13, 'nam')['than'] == 'Hợi'
    # 歌: 陽男陰女 đại hạn từ Mệnh thuận (Giáp Dần = can Giáp → 陰 theo sách, nam → 陰男: 從申宮逆數)
    assert kq['daiHan']['nhom'] == '陰男陽女' and kq['daiHan']['thuTu'][0] == next(c['ten'] for c in kq['cung'] if c['chi'] == 'Thân')
    print('kiểm sách OK — mọi thí dụ 例 khớp')


def _in(kq):
    for m in kq['moTa']:
        print(' ', m)
    print(f"  Mệnh {kq['menh']} · Thân {kq['than']} · {kq['namCanChi']} tháng {kq['thang']} ngày {kq['ngay']} giờ {kq['chiGio']} · can năm {kq['canNhieu']} theo sách")
    for c in kq['cung']:
        print(f"  [{c['thuTu']:2d}] {c['ten']:<10s} {c['chi']:<4s} {', '.join(c['sao'])}")


if __name__ == '__main__':
    if '--kiem' in sys.argv:
        _kiem()
    else:
        kq = tu_lsv(json.load(open(sys.argv[1], encoding='utf-8'))['laSo'] if 'laSo' in json.load(open(sys.argv[1], encoding='utf-8')) else json.load(open(sys.argv[1], encoding='utf-8')))
        if '--json' in sys.argv:
            print(json.dumps(kq, ensure_ascii=False, indent=1))
        else:
            _in(kq)

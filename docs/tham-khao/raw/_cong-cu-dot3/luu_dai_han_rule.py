#!/usr/bin/env python3
# Quy tắc LƯU ĐẠI HẠN (hành năm trong đại hạn) — pseudoCode + kiểm bằng các thí dụ có trong nguồn.
# Quy tắc (theo Chương 7 hocvienlyso/lyso.vn trích sách Tân Biên; Anh Việt/cohoc; huyenhocvietnam):
#   G = cung gốc đại hạn (chi). k = năm thứ k của đại hạn (k = 1..10; k=1 là năm đầu của đại hạn).
#   X = cung xung chiếu của G (G + 6).
#   s = +1 nếu Dương nam / Âm nữ (tiếp tục THUẬN); s = -1 nếu Âm nam / Dương nữ (tiếp tục NGHỊCH).
#     k=1 -> G ; k=2 -> X ; k=3 -> X - s (Dương nam/Âm nữ: lùi lại một cung; Âm nam/Dương nữ: tiến lên một cung)
#     k=4 -> X ; k>=5 -> X + s*(k-4)   (k=10 -> X ± 6 = G)
# Chạy: python3 -I -B luu_dai_han_rule.py
BR = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi']
# tên cung theo thứ tự chi tăng dần kể từ Mệnh (Phụ Mẫu = Mệnh + 1, ... Huynh Đệ = Mệnh + 11)
CUNG = ['Mệnh', 'Phụ Mẫu', 'Phúc', 'Điền', 'Quan', 'Nô', 'Thiên Di', 'Tật Ách', 'Tài Bạch', 'Tử Tức', 'Phối', 'Huynh Đệ']


def vi_tri_luu_dai_han(goc, k, duong_nam_am_nu):
    """goc: chi (index 0..11, Tý=0) của cung gốc đại hạn; k: năm thứ k (1..10); trả về index chi."""
    assert 1 <= k <= 10, k
    G = goc % 12
    X = (G + 6) % 12
    s = 1 if duong_nam_am_nu else -1
    if k == 1: return G
    if k == 2: return X
    if k == 3: return (X - s) % 12
    if k == 4: return X
    return (X + s * (k - 4)) % 12


def bang_10_nam(goc, duong_nam_am_nu):
    return [BR[vi_tri_luu_dai_han(BR.index(goc), k, duong_nam_am_nu)] for k in range(1, 11)]


def kiem_theo_ten_cung(goc_ten, duong_nam_am_nu, tuoi_dau, ky_vong):
    """Ví dụ nguồn ghi TÊN CUNG (Mệnh, Phụ Mẫu, ...). Đổi tên cung → chỉ số chi tương đối (gốc = chỉ số 0 của CUNG)."""
    kq, kh = [], 0
    for tuoi, mv in sorted(ky_vong.items()):
        k = tuoi - tuoi_dau + 1
        idx = vi_tri_luu_dai_han(CUNG.index(goc_ten), k, duong_nam_am_nu)
        got = CUNG[idx]
        ok = got == mv; kh += 1 if ok else 0
        kq.append({'tuổi': tuoi, 'k': k, 'quyTac': got, 'nguon': mv, 'khop': ok})
    return kh, len(kq), kq


def kiem_theo_chi(goc_chi, duong_nam_am_nu, tuoi_dau, ky_vong):
    """Ví dụ nguồn ghi CHI (Tý..Hợi)."""
    kq, kh = [], 0
    for tuoi, mv in sorted(ky_vong.items()):
        k = tuoi - tuoi_dau + 1
        got = BR[vi_tri_luu_dai_han(BR.index(goc_chi), k, duong_nam_am_nu)]
        ok = got == mv; kh += 1 if ok else 0
        kq.append({'tuổi': tuoi, 'k': k, 'quyTac': got, 'nguon': mv, 'khop': ok})
    return kh, len(kq), kq


def main():
    out = {}
    # E1 — Chương 7 hocvienlyso + bản sạch trên lyso.vn t38768: Dương nam, Mộc tam cục, đại hạn 23–32, 27 tuổi ở cung Hợi.
    #      Ảnh sách (lyso photobucket 1-3): Mệnh 3 ở Dần → 13 Mão, 23 Thìn (gốc), 33 Tỵ, 43 Ngọ, 53 Mùi.
    b = bang_10_nam('Thìn', True)
    kh, n, kq = kiem_theo_chi('Thìn', True, 23, {27: 'Hợi'})
    out['E1'] = {'nguon': 'Chương 7 hocvienlyso + lyso t38768 (ảnh 1-3: Mệnh ở Dần)', 'goc': 'Thìn', 'duongNamAmNu': True,
                 'bang': dict(zip(range(23, 33), b)), 'khop': f'{kh}/{n}', 'chiTiet': kq}
    # E2 — Chương 7 + lyso t38768: Âm nam, Kim tứ cục, đại hạn 34–43, 38 tuổi ở cung Dần.
    #      Ảnh sách (2-3): Mệnh 4 ở Tý → 14 Hợi, 24 Tuất, 34 Dậu (gốc), 44 Thân, 54 Mùi.
    b = bang_10_nam('Dậu', False)
    kh, n, kq = kiem_theo_chi('Dậu', False, 34, {38: 'Dần'})
    out['E2'] = {'nguon': 'Chương 7 hocvienlyso + lyso t38768 (ảnh 2-3: Mệnh ở Tý)', 'goc': 'Dậu', 'duongNamAmNu': False,
                 'bang': dict(zip(range(34, 44), b)), 'khop': f'{kh}/{n}', 'chiTiet': kq}
    # E3 — lyso t38768 (tungbachtk, Âm nam, đại hạn 13–22 tại Huynh Đệ): 14 Nô, 15 Thiên Di, 16 Nô, 17 Quan, 18 Điền,
    #      19 Phúc, 20 Phụ Mẫu, 21 Mệnh, 22 Huynh Đệ
    kv = {14: 'Nô', 15: 'Thiên Di', 16: 'Nô', 17: 'Quan', 18: 'Điền', 19: 'Phúc', 20: 'Phụ Mẫu', 21: 'Mệnh', 22: 'Huynh Đệ'}
    kh, n, kq = kiem_theo_ten_cung('Huynh Đệ', False, 13, kv)
    out['E3'] = {'nguon': 'lyso t38768 (tungbachtk, Âm nam 13–22 Huynh Đệ)', 'goc': 'Huynh Đệ', 'duongNamAmNu': False,
                 'khop': f'{kh}/{n}', 'chiTiet': kq}
    # E4 — lyso t38768 (tungbachtk, Dương nam, đại hạn 13–22 tại Huynh Đệ): 14 Nô, 15 Quan, 16 Nô, 17 Thiên Di,
    #      18 Tật Ách, 19 Tài Bạch
    kv = {14: 'Nô', 15: 'Quan', 16: 'Nô', 17: 'Thiên Di', 18: 'Tật Ách', 19: 'Tài Bạch'}
    kh, n, kq = kiem_theo_ten_cung('Huynh Đệ', True, 13, kv)
    out['E4'] = {'nguon': 'lyso t38768 (tungbachtk, Dương nam 13–22 Huynh Đệ)', 'goc': 'Huynh Đệ', 'duongNamAmNu': True,
                 'khop': f'{kh}/{n}', 'chiTiet': kq}
    # E5 — tuvi.cohoc.net (Anh Việt): Kỷ Mùi, Thủy nhị cục, Âm nam, đại hạn 52–61 tại Thân:
    #      52 Thân, 53 Dần, 54 Mão, 55 Dần, 56 Sửu, 57 Tý
    b = bang_10_nam('Thân', False)
    kh, n, kq = kiem_theo_chi('Thân', False, 52, {52: 'Thân', 53: 'Dần', 54: 'Mão', 55: 'Dần', 56: 'Sửu', 57: 'Tý'})
    out['E5'] = {'nguon': 'tuvi.cohoc.net Xét về đại tiểu hạn (Anh Việt): Kỷ Mùi Thủy nhị cục 52–61 tại Thân', 'goc': 'Thân',
                 'duongNamAmNu': False, 'bang': dict(zip(range(52, 62), b)), 'khop': f'{kh}/{n}', 'chiTiet': kq}
    # E6 — tuvi.cohoc.net (Anh Việt): Canh Dần, 23 tuổi, Dương nam, Thủy nhị cục, đại hạn 22–31 tại Tuất:
    #      22 Tuất, 23 Thìn, 24 Mão, 25 Thìn, 26 Tỵ, 27 Ngọ
    b = bang_10_nam('Tuất', True)
    kh, n, kq = kiem_theo_chi('Tuất', True, 22, {22: 'Tuất', 23: 'Thìn', 24: 'Mão', 25: 'Thìn', 26: 'Tỵ', 27: 'Ngọ'})
    out['E6'] = {'nguon': 'tuvi.cohoc.net Xét về đại tiểu hạn (Anh Việt): Canh Dần dương nam Thủy nhị cục 22–31 tại Tuất',
                 'goc': 'Tuất', 'duongNamAmNu': True, 'bang': dict(zip(range(22, 32), b)), 'khop': f'{kh}/{n}', 'chiTiet': kq}
    # E7 — sonchu.vn "Chương 17: Tiểu Vận" (bản sao huyenhocvadoisong.com): người Ất Hợi 1995 (can Âm → nhóm Âm nam/Dương nữ),
    #      đại vận 23–32 tại Thân: 23 Thân, 24 Dần, 25 Sửu, 26 Dần, 27 Mão. Ví dụ này LỆCH pseudoCode ở k=3 và k=5
    #      (pseudoCode cho nhóm này: k=3 = X+1 = Mão, k=5 = X−1 = Sửu) → ghi là nguồn mâu thuẫn, không chọn thay.
    b = bang_10_nam('Thân', False)
    kh, n, kq = kiem_theo_chi('Thân', False, 23, {23: 'Thân', 24: 'Dần', 25: 'Sửu', 26: 'Dần', 27: 'Mão'})
    out['E7'] = {'nguon': 'sonchu.vn Chương 17: Tiểu Vận (Ất Hợi 1995, đại vận 23–32 tại Thân) — NGUỒN MÂU THUẪN', 'goc': 'Thân',
                 'duongNamAmNu': False, 'bang': dict(zip(range(23, 33), b)), 'khop': f'{kh}/{n}', 'chiTiet': kq, 'mauThuan': True}
    import json
    print(json.dumps(out, ensure_ascii=False, indent=1))
    okv = [v for v in out.values() if not v.get('mauThuan')]
    tk = sum(int(v['khop'].split('/')[0]) for v in okv); tn = sum(int(v['khop'].split('/')[1]) for v in okv)
    print('TỔNG (6 thí dụ nhất quán E1–E6):', tk, '/', tn, '· E7 (mâu thuẫn):', out['E7']['khop'])
    return out


if __name__ == '__main__':
    main()

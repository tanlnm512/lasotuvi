#!/usr/bin/env python3
"""Đợt 7 — bổ sung luận giải Tử Vi từ các phần CHƯA DÙNG của 《紫微斗數全書》 (phiên chính GLM-5.4, 28/12/2026).

Nguồn: 3 bản thảo wikitext đã tải trong docs/tham-khao/raw/tu-vi-co-thu/ (revid trong _fetch-log.txt):
  卷一 十二宫诸星得地合格诀 + 失陷破格诀 (Mệnh lập ở cung nào) · 定富局/定贵局/定贫贱局/定杂局 (cách cục) · 斗数骨髓赋 + 女命骨髓赋
  卷三 论立命行限宫歌 → 论太岁小限星辰庙陷遇十二宫中吉凶 (lưu niên theo chi năm) · 论诸星同垣各司所宜… (tổ hợp sao)
Tái dùng lớp BaiThao/BoDoan của bo-sung-tu-vi-luan.py: mọi trich phải là chuỗi con (bỏ khoảng trắng) của đúng bản thảo, đúng số dòng.

Đợt 8 (28/12/2026): sau khi phân tích, generator gán `phanTich.luat` cho từng câu 论诸星同垣 bằng bảng luật do người lập
(tu-vi-luan-dot7-tohop-bang.py) sau khi bộ kiểm phủ (tu-vi-luan-dot7-tohop-luat.py) xác nhận mỗi câu được gán hết từng chữ.

Ra: docs/tham-khao/tu-vi-luan-co-thu-dot7.json (mặc định: cắt lại + GIỮ bản dịch/ghi chú theo id)
    docs/tham-khao/tu-vi-luan-dich-dot7-<k>.json (--batch [NHOM…]: chia đợt dịch cho flash, chỉ đoạn chưa có dịch)
    packages/engine/data/tu-vi/luan-giai-dot7.json (--sinh [--tam-thoi]; thiếu dịch thì thoát ≠0) — KHÔNG bao giờ sửa tay.
"""
import importlib.util
import json
import os
import re
import sys

GOC = '/Users/tanle/Projects/tu-binh'
TK = os.path.join(GOC, 'docs', 'tham-khao')
F_OUT = os.path.join(TK, 'tu-vi-luan-co-thu-dot7.json')
F_DATA = os.path.join(GOC, 'packages', 'engine', 'data', 'tu-vi', 'luan-giai-dot7.json')
_spec = importlib.util.spec_from_file_location('dot6', os.path.join(GOC, 'packages', 'engine', 'scripts', 'bo-sung-tu-vi-luan.py'))
dot6 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dot6)
BoDoan, BaiThao = dot6.BoDoan, dot6.BaiThao

CHI = list('子丑寅卯辰巳午未申酉戌亥')
GIOI_HAN_BATCH = 2600
CAC_NHOM = ['G.menhChiDat', 'G.menhChiDot', 'G.menhSaoChi', 'G.namChi', 'G.thamKhao', 'G.cach', 'G.luanNguoi', 'G.toHop']


CHI_IN = {'戍': '戌'}  # bản thảo in lẫn 戍 thay cho 戌 (xem 757, 760, 766, 779)


def cat_menh_theo_chi(bo, bt1):
    """卷一 754–807: 十二宫诸星得地合格诀 (12 câu) + 失陷破格诀 (9 câu) — mỗi dòng "X安命 …" (Mệnh lập ở chi X);
    十二宫诸星得地富贵论 (10 dòng) + 失陷贫贱论 (6 dòng; mỗi dòng 2 câu) — "sao ở chi thì …" (G.menhSaoChi)."""
    L = bt1.dong
    assert L[753].startswith('===十二宫诸星得地合格诀'), L[753]
    assert L[769].startswith('===十二宫诸星失陷破格诀'), L[769]
    assert L[782].startswith('===十二宫诸星得地富贵论'), L[782]
    assert L[798].startswith('===十二宫诸星失陷贫贱论'), L[798]
    for d_dau, d_cuoi, nhom, tien_to in ((755, 768, 'G.menhChiDat', 'dd'), (771, 781, 'G.menhChiDot', 'sp')):
        assert L[d_dau - 1].strip() == '<poem>' and L[d_cuoi - 1].strip() == '</poem>', (d_dau, d_cuoi)
        for d in range(d_dau + 1, d_cuoi):
            m = re.fullmatch(r'([子丑寅卯辰巳午未申酉戌戍亥]+)安命\s*(\S.*)', L[d - 1].strip())
            assert m, L[d - 1]
            chis = ''.join(CHI_IN.get(c, c) for c in m.group(1))
            assert all(c in CHI for c in chis), m.group(1)
            bo.them('q1', f'{tien_to}_{chis}', nhom, m.group(2), d, tenMuc='十二宫诸星得地合格诀' if nhom == 'G.menhChiDat' else '十二宫诸星失陷破格诀',
                    ten=f'{chis}安命', chiNhom=list(chis), **({'bienThe': '戍 là lỗi in của 戌'} if '戍' in m.group(1) else {}))
    # 得地富贵论: 2 bài (785–790, 793–796) · 失陷贫贱论: 1 bài (801–806)
    for tien_to, d_dau, d_cuoi, ten_muc in (('dc', 784, 797, '十二宫诸星得地富贵论'), ('dp', 800, 807, '十二宫诸星失陷贫贱论')):
        assert L[d_dau - 1].strip() == '<poem>', L[d_dau - 1]
        n = 0
        for d in range(d_dau, d_cuoi):
            x = L[d - 1].strip()
            if not x:
                continue
            if x in ('<poem>', '</poem>'):
                continue
            assert not x.startswith('<'), x
            n += 1
            bo.them('q1', f'{tien_to}_{n:02d}', 'G.menhSaoChi', x, d, tenMuc=ten_muc)
        assert n == (10 if tien_to == 'dc' else 6), (ten_muc, n)
        assert L[d_cuoi - 1].strip() == '</poem>', L[d_cuoi - 1]


def cat_nam_chi(bo, bt3):
    """卷三 143–294: câu ngũ hành + 12 chi năm × 3 khối (入庙化吉 / 不入庙化凶 / 太岁所值吉凶星)."""
    L = bt3.dong
    assert L[142].startswith('===论立命行限宫歌'), L[142]
    assert L[148].startswith('论太岁小限星辰庙陷遇十二宫中吉凶'), L[148]
    assert L[143].strip() == '<poem>' and L[146].strip() == '</poem>', (L[143], L[146])
    bo.them('q3', 'gc_ngu_hanh', 'G.thamKhao', '\n'.join(L[144:146]), 145, tenMuc='论立命行限宫歌', ten='五行遇八卦', bai='nguHanh')
    for k, chi in enumerate(CHI):
        goc = 151 + 12 * k
        assert L[goc - 1].strip() == f'{chi}年太岁并小限到{chi}宫入庙化吉', L[goc - 1]
        assert L[goc + 3].strip() == f'{chi}年太岁并小限到{chi}宫不入庙化凶', L[goc + 3]
        assert L[goc + 7].strip() == f'{chi}年太岁所值吉凶星', L[goc + 7]
        for khoi, d_tieu in ((1, goc), (2, goc + 4), (3, goc + 8)):
            than = [(d, L[d - 1].strip()) for d in range(d_tieu + 1, d_tieu + 3) if L[d - 1].strip()]
            assert len(than) == 1 and not than[0][1].startswith('<'), (chi, khoi, than)
            bo.them('q3', f'tn_{chi}_{khoi}', 'G.namChi', than[0][1], than[0][0], tenMuc='论太岁小限星辰庙陷遇十二宫中吉凶', ten=L[d_tieu - 1].strip(), chiNam=chi, khoi=khoi)


def cat_cach(bo, bt1):
    """卷一 809–873: 定富局/定贵局/定贫贱局/定杂局 — mỗi dòng "tên cách  định nghĩa" (có cách chỉ ghi "见前批注")."""
    L = bt1.dong
    for d_dau, d_cuoi, loai in ((809, 818, 'phu'), (819, 849, 'quy'), (850, 861, 'ban'), (862, 873, 'tap')):
        ten_muc = L[d_dau - 1].strip().strip('=').strip()
        assert L[d_dau - 1].startswith('===定') and L[d_dau].strip() == '<poem>', L[d_dau - 1]
        ket = next(d for d in range(d_dau + 2, d_cuoi + 2) if L[d - 1].strip() in ('</poem>', '</onlyinclude>'))
        n = 0
        for d in range(d_dau + 2, ket):
            x = L[d - 1].strip()
            if not x or x.startswith('<'):
                continue
            m = re.match(r'(\S+)\s*(.*)', x)
            n += 1
            bo.them('q1', f'kc_{loai}_{n:02d}', 'G.cach', x, d, tenMuc=ten_muc, ten=m.group(1), loaiCach=loai, dinhNghia=m.group(2))
        assert n >= 6, (ten_muc, n)


def cat_tham_khao(bo, bt1):
    """卷一 530–644: 斗数骨髓赋 (531–616) + 女命骨髓赋 (618–637) — từng dòng không trống là một đoạn."""
    L = bt1.dong
    assert L[529].startswith('===斗数骨髓赋') and L[530].strip() == '<poem>' and L[615].strip() == '</poem>', (L[529], L[530], L[615])
    assert L[617].startswith('===女命骨髓赋') and L[618].strip() == '<poem>' and L[636].strip() == '</poem>', (L[617], L[618], L[636])
    for bai, d_dau, d_cuoi, ten_muc in (('cot', 532, 615, '斗数骨髓赋'), ('nu', 620, 636, '女命骨髓赋')):
        n = 0
        for d in range(d_dau, d_cuoi + 1):
            x = L[d - 1].strip()
            if not x:
                continue
            n += 1
            bo.them('q1', f'tk_{bai}_{n:02d}', 'G.thamKhao', x, d, tenMuc=ten_muc, bai=bai)
        assert n >= 15, (ten_muc, n)


def cat_to_hop(bo, bt3):
    """卷三 295–670: 论诸星同垣… — dòng đề mục (ngay trước <poem>) ghi độ sáng của sao/khối; mọi dòng khác là một câu luận."""
    L = bt3.dong
    assert L[294].startswith('===论诸星同垣'), L[294]
    assert L[669].strip() == '</onlyinclude>', L[669]
    ten_muc = L[294].strip().strip('=').strip()
    khoi = None
    dem = {}
    for d in range(296, 670):
        x = L[d - 1].strip()
        if not x or x.startswith('<') or x.startswith('=') or x.startswith('{{'):
            continue
        if L[d].strip() == '<poem>':
            khoi = re.sub(r'\s+', '', x)
            dem[khoi] = 0
            continue
        assert khoi, (d, x)
        dem[khoi] += 1
        bo.them('q3', f'ty_{khoi}_{dem[khoi]:02d}', 'G.toHop', x, d, tenMuc=ten_muc, tenKhoi=khoi)


def cat_cach_luan_nguoi(bo, bt1):
    """卷一 641–752: 论…格 (8 cách, có câu định nghĩa + 诗曰) → cg_NN / cg_NN_t (G.cach);
    论人… (12 mục luận người: văn xuôi + 诗曰/又曰) → ln_NN_k (G.luanNguoi); 定富贵贫贱十等论 (10 dòng "X论 如…") → td_NN (G.luanNguoi)."""
    L = bt1.dong
    assert L[640].startswith('论对面朝斗格'), L[640]
    assert L[739].startswith('===定富贵贫贱十等论') and L[740].strip() == '<poem>' and L[751].strip() == '</poem>', (L[739], L[740], L[751])
    k = 0
    loai = ten_muc = tien_to = None
    dem = {}
    for d in range(641, 740):
        x = L[d - 1].strip()
        if not x:
            continue
        assert not x.startswith('<'), x
        if x.startswith('论'):
            k += 1
            loai = 'cg' if '格' in x.split(' ')[0] else 'ln'
            ten_muc, _, dinh_nghia = x.partition(' ')
            tien_to = f'{loai}_{k:02d}'
            dem[tien_to] = 0
            if loai == 'cg':
                bo.them('q1', tien_to, 'G.cach', x, d, tenMuc='论…格', ten=ten_muc, loaiCach='cg', dinhNghia=dinh_nghia.strip())
            continue
        assert tien_to, x
        dem[tien_to] += 1
        if loai == 'cg':
            assert x.startswith('诗曰'), x
            bo.them('q1', f'{tien_to}_t', 'G.cach', x, d, tenMuc='论…格', ten=ten_muc, loaiCach='cg_tho')
        else:
            bo.them('q1', f'{tien_to}_{dem[tien_to]}', 'G.luanNguoi', x, d, tenMuc=ten_muc)
    assert k == 19 and dem['cg_01'] == 1 and dem['ln_09'] == 4 and dem['ln_08'] == 3, (k, dem)
    n = 0
    for d in range(742, 752):
        x = L[d - 1].strip()
        n += 1
        m = re.match(r'(\S+?)论\s*(.*)', x)
        assert m and m.group(2), x
        bo.them('q1', f'td_{n:02d}', 'G.luanNguoi', x, d, tenMuc='定富贵贫贱十等论', ten=m.group(1) + '论', dinhNghia=m.group(2))
    assert n == 10


# ═════════════════════ đợt dịch cho flash ═════════════════════
def ghi_batch(ds, nhoms):
    """Chia các đoạn CHƯA có dịch (của các nhóm được nêu; thiếu thì tất cả) thành file ~2600 chữ Hán; không đè file đã có."""
    chon = [x for x in ds if not x['dich'] and (not nhoms or x['nhom'] in nhoms)]
    cac, hien = [], []
    for x in chon:
        if hien and sum(len(y['trich']) for y in hien) + len(x['trich']) > GIOI_HAN_BATCH:
            cac.append(hien)
            hien = []
        hien.append(x)
    if hien:
        cac.append(hien)
    da_ghi = 0
    # đánh số tiếp sau file đợt đã có (đợt dịch sau này không đè file cũ)
    so = 1 + max([int(f[-7:-5]) for f in os.listdir(TK) if re.fullmatch(r'tu-vi-luan-dich-dot7-\d\d\.json', f)] or [0])
    for g in cac:
        f = os.path.join(TK, f'tu-vi-luan-dich-dot7-{so:02d}.json')
        so += 1
        if os.path.exists(f):
            continue
        json.dump([{k: x[k] for k in ('id', 'nhom', 'ten', 'tenMuc', 'chiNhom', 'chiNam', 'khoi', 'bai', 'loaiCach', 'tenKhoi', 'bienThe', 'trich') if k in x} | {'dich': ''}
                   for x in g], open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        open(f, 'a', encoding='utf-8').write('\n')
        da_ghi += 1
    print(f'batch dịch: {len(cac)} đợt ({len(chon)} đoạn chưa dịch) · ghi mới {da_ghi}')
    return 0


# ═════════════════════ --sinh: data JSON cho engine ═════════════════════
def _nạp(name, file_name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(GOC, 'packages', 'engine', 'scripts', file_name))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


phan_tich_mod = _nạp('dot7_phan_tich', 'tu-vi-luan-dot7-phan-tich.py')
sinh_mod = _nạp('dot7_sinh', 'tu-vi-luan-dot7-sinh.py')
luat_mod = _nạp('dot8_luat', 'tu-vi-luan-dot7-tohop-luat.py')
luat_bang = _nạp('dot8_bang', 'tu-vi-luan-dot7-tohop-bang.py')


def sinh_data(ds, nguon, tam_thoi=False):
    """Sinh packages/engine/data/tu-vi/luan-giai-dot7.json từ module tu-vi-luan-dot7-sinh.py (bảng cách cục, mẫu chủ đề, quy ước)."""
    out = sinh_mod.sinh(ds, nguon, tam_thoi)
    os.makedirs(os.path.dirname(F_DATA), exist_ok=True)
    json.dump(out, open(F_DATA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(F_DATA, 'a', encoding='utf-8').write('\n')
    print(f"ghi {F_DATA}: {len(out['doan'])} đoạn · cách cục {sum(1 for r in out['cachRule'].values() if 'khongDo' not in r)} dò được / "
          f"{sum(1 for r in out['cachRule'].values() if 'khongDo' in r)} không dò" + (' (TẠM THỜI)' if tam_thoi else ''))
    return 0


# ═════════════════════ MAIN ═════════════════════
def main():
    bo = BoDoan()
    bt1, bt3 = BaiThao('q1'), BaiThao('q3')
    cat_menh_theo_chi(bo, bt1)
    cat_nam_chi(bo, bt3)
    cat_cach(bo, bt1)
    cat_cach_luan_nguoi(bo, bt1)
    cat_tham_khao(bo, bt1)
    cat_to_hop(bo, bt3)
    so_pt = phan_tich_mod.phan_tich(bo.ds)
    print(f'đã phân tích {so_pt} đoạn')
    # đợt 8: bảng luật điều kiện do người lập (tu-vi-luan-dot7-tohop-bang.py) + bộ kiểm phủ từng chữ (tu-vi-luan-dot7-tohop-luat.py)
    dem_luat = luat_mod.ap_dung(bo.ds, luat_bang.LUAT)
    print('bảng luật 论诸星同垣: ' + ' · '.join(f'{k} {v}' for k, v in dem_luat.items()))
    dich_cu = {}
    if os.path.exists(F_OUT):
        dich_cu = {x['id']: x for x in json.load(open(F_OUT, encoding='utf-8'))['doan']}
    for x in bo.ds:
        cu = dich_cu.get(x['id'])
        if cu:
            for k in ('dich', 'ghiChu', 'dichGhiChu'):
                if cu.get(k):
                    x[k] = cu[k]
    theo_nhom = {}
    for x in bo.ds:
        theo_nhom[x['nhom']] = theo_nhom.get(x['nhom'], 0) + 1
    out = {'ngayLap': dot6.NGAY, 'nguon': {k: {'ten': v.ten, 'raw': v.raw, 'url': v.url, 'revid': v.revid, 'sha256': v.sha} for k, v in (('q1', bt1), ('q3', bt3))},
           'theoNhom': theo_nhom, 'doan': bo.ds}
    json.dump(out, open(F_OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    open(F_OUT, 'a', encoding='utf-8').write('\n')
    da_dich = sum(1 for x in bo.ds if x['dich'])
    print(f'ghi {F_OUT}: {len(bo.ds)} đoạn · ' + ' · '.join(f'{k} {v}' for k, v in theo_nhom.items()) + f' · đã có dịch {da_dich}')
    if '--batch' in sys.argv:
        return ghi_batch(bo.ds, sys.argv[sys.argv.index('--batch') + 1:])
    if '--sinh' in sys.argv:
        return sinh_data(bo.ds, {'q1': bt1, 'q3': bt3}, tam_thoi='--tam-thoi' in sys.argv)
    return 0


if __name__ == '__main__':
    sys.exit(main())

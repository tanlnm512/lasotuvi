#!/usr/bin/env python3
"""Đợt 8B — bổ sung từ sách Tử Vi THỨ HAI ngoài 《全書》: 《紫微斗數》 bản 續道藏 (Wikisource, revid 11135824, 28/12/2026).

Khảo sát 28/12/2026 (xem SOURCES.md §2.8): trên zh.wikisource chỉ có hai văn bản Tử Vi thuộc phạm vi công cộng — 《紫微斗數全書》
(đã dùng hết ở đợt 6–7) và 《紫微斗數》 bản 續道藏 (3 quyển, 3.110 dòng). Bản Đạo Tạng dùng hệ sao 十八飛星 (紫微, 天虛, 天貴, 天印,
天壽, 紅鸞, 天庫, 天貫, 文昌, 天福, 天祿, 天杖, 天異, 毛頭, 天刃, 天姚, 天刑, 天哭) và phép an sao riêng (卷一 起紫微例…起小運例)
KHÁC hệ 14 chính tinh của engine. Đợt 8B chỉ lấy phần tính được ngay từ GIỜ SINH, không cần dựng lá số 十八飛星:
  · 論小兒時刻應例 (卷一 73–79) — 3 câu theo nhóm địa chi GIỜ SINH;
  · 命星時刻度數總論 (卷一 89–187) — 37 đoạn theo GIỜ SINH và phần khắc trong giờ (上/中/下 — sách không định nghĩa ranh giới khắc,
    engine in cả các phần của giờ sinh, không chọn theo phút);
  · 定時刻例 (卷一 81–87) — 3 câu tên gọi 12 giờ (tham khảo).
Phần còn lại của sách (12 cung theo sao 十八飛星, 18 sao luận, 卷二 太乙金井局, 卷三) cần lá số 十八飛星 → backlog.

Tái dùng BaiThao/BoDoan của bo-sung-tu-vi-luan.py: mọi trich phải là chuỗi con (bỏ khoảng trắng) của đúng bản thảo, đúng số dòng.

Ra: docs/tham-khao/tu-vi-luan-co-thu-dot8dao.json (mặc định: cắt lại + GIỮ bản dịch/ghi chú theo id — ghi chú sửa của phiên chính sống ở đây)
    docs/tham-khao/tu-vi-luan-dich-dot8dao-<k>.json (--batch: chia đợt dịch cho flash; --gop-dich: gộp bản dịch flash vào)
    packages/engine/data/tu-vi/luan-giai-dot8-dao.json (--sinh [--tam-thoi]; thiếu dịch thì thoát ≠0) — KHÔNG bao giờ sửa tay.
"""
import importlib.util
import json
import os
import re
import sys

GOC = '/Users/tanle/Projects/tu-binh'
TK = os.path.join(GOC, 'docs', 'tham-khao')
F_OUT = os.path.join(TK, 'tu-vi-luan-co-thu-dot8dao.json')
F_DATA = os.path.join(GOC, 'packages', 'engine', 'data', 'tu-vi', 'luan-giai-dot8-dao.json')
_spec = importlib.util.spec_from_file_location('dot6', os.path.join(GOC, 'packages', 'engine', 'scripts', 'bo-sung-tu-vi-luan.py'))
dot6 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dot6)
BoDoan, BaiThao = dot6.BoDoan, dot6.BaiThao

# nguồn thứ tư: bản Đạo Tạng đã tải ngày 27/12/2026 (revid + sha256 trong _fetch-log.txt)
dot6.NGUON['dz'] = ('《紫微斗數》續道藏本 (卷一–三)', dot6.RAW + 'zi-wei-dou-shu.wiki.txt', 'https://zh.wikisource.org/wiki/紫微斗數')

CHI_HAN = list('子丑寅卯辰巳午未申酉戌亥')
CHI_VI = list(dot6.ANH_XA_CHI.keys())            # Tý…Hợi
CHI_VI_THEO_HAN = dict(zip(CHI_HAN, CHI_VI))
GIOI_HAN_BATCH = 2600

# phần khắc trong giờ theo NGUYÊN VĂN sách → 3 loại (sách dùng lẫn 上四刻/初四刻, 中四刻/中刻/中, 下四刻/末四刻/末刻/下刻/末)
PHAN_THEO_NGUYEN_VAN = {
    '上四刻': 'thuong', '初四刻': 'thuong',
    '中四刻': 'trung', '中刻': 'trung', '中': 'trung',
    '下四刻': 'ha', '末四刻': 'ha', '末刻': 'ha', '下刻': 'ha', '末': 'ha',
}
PHAN_VI = {'thuong': 'nửa đầu giờ', 'trung': 'giữa giờ', 'ha': 'cuối giờ'}   # tiêu đề tiếng Việt không chứa chữ Hán; nguyên văn phần khắc ở khacNguyenVan
# đề mục (tên "mệnh tinh" theo giờ) ghi trong sách → tên Việt; nguyên văn giữ ở trường tenSao. 天印官 = lỗi chữ của 天印宮.
SAO_VI = {'天庫宮': 'Thiên Khố cung', '天貫': 'Thiên Quán', '紅鸾宮': 'Hồng Loan cung', '天空星': 'Thiên Không tinh', '天壽宮': 'Thiên Thọ cung',
          '天印官': 'Thiên Ấn cung', '天印宮': 'Thiên Ấn cung', '紫微殿駕': 'Tử Vi điện giá', '天虛': 'Thiên Hư',
          '天祿分宮': 'Thiên Lộc phân cung', '天福分宮': 'Thiên Phúc phân cung', '文昌分宮': 'Văn Xương phân cung', '天貫分宮': 'Thiên Quán phân cung',
          '又天貫分宮': 'Thiên Quán phân cung (bài thứ hai)'}

MUC_VI = {'論小兒時刻應例': 'Luận giờ sinh của trẻ (theo nhóm địa chi giờ)', '命星時刻度數總論': 'Tổng luận mệnh tinh theo giờ và khắc',
          '定時刻例': 'Định tên các giờ'}

MAU_CHU_DE = {
    'thoiKe': 'Sinh giờ {chi} ({gio}) — luận giờ sinh của trẻ (câu nêu nhóm {nhom})',
    'menhTinhGio': '{tenViet} — {muc} · đề mục {tenSao}',
    'thamKhao': '{tenViet}',
}
QUY_UOC = [
    'Đợt 8B lấy từ sách Tử Vi THỨ HAI ngoài 《全書》: 《紫微斗數》 bản 續道藏 (zh.wikisource, revid 11135824, bản thảo raw/tu-vi-co-thu/zi-wei-dou-shu.wiki.txt). '
    'Bản này dùng hệ sao 十八飛星 và phép an sao riêng, KHÁC hệ 14 chính tinh của engine; để tránh trộn hai hệ, đợt 8B chỉ dùng phần tính được từ GIỜ SINH.',
    'Giờ sinh lấy từ giờ đồng hồ của lá số (giờ Tý = 23:00–00:59, Sửu = 01:00–02:59, …), cùng cách an Văn Xương/Văn Khúc của engine. '
    '論小兒時刻應例: câu nêu đúng nhóm chi của giờ sinh (子午卯酉 / 寅申巳亥 / 辰戌丑未) thì khớp.',
    '命星時刻度數總論: mỗi giờ có các đoạn theo phần khắc (上/中/下); sách dùng lẫn 上四刻, 初四刻, 中四刻, 中刻, 下四刻, 末刻… và KHÔNG định nghĩa ranh giới khắc trong giờ '
    '(một giờ 120 phút chia mấy khắc), nên engine in CẢ các đoạn của giờ sinh và không chọn theo phút — chỉ để tham khảo, không gắn nhãn khớp.',
    'Nguyên văn cắt bằng chương trình theo đúng dòng bản thảo; bản dịch là DỊCH THAM KHẢO. Chữ 刻/剋 (khắc) sách dùng lẫn nhau — giữ nguyên văn.',
    'Phần còn lại của bản Đạo Tạng (12 cung theo sao 十八飛星, luận 18 sao, 卷二 太乙金井局, 卷三) cần dựng lá số 十八飛星 riêng — chưa làm.',
]


def cat_theo_gio(bo, bt):
    """卷一 73–187: 論小兒時刻應例 · 定時刻例 · 命星時刻度數總論."""
    L = bt.dong
    assert L[72].strip() == '論小兒時刻應例', L[72]
    assert L[80].strip() == '定時刻例', L[80]
    assert L[88].strip() == '命星時刻度數總論', L[88]
    assert L[188].strip() == '術天機', L[188]
    # ── 論小兒時刻應例: 3 câu, mỗi câu một dòng 14 chữ (2 vế 7 chữ) ──
    nhom_chi = [['子', '午', '卯', '酉'], ['寅', '申', '巳', '亥'], ['辰', '戌', '丑', '未']]
    for k in range(3):
        d = 75 + 2 * k
        cau = L[d - 1].strip()
        assert re.fullmatch(r'[^，。]{7}，[^，。]{7}。', cau), cau
        assert cau.startswith(''.join(nhom_chi[k][:2])), cau
        bo.them('dz', f'dz_k_{k + 1:02d}', 'D.thoiKe', cau, d, tenMuc='論小兒時刻應例', chiGio=[CHI_VI_THEO_HAN[c] for c in nhom_chi[k]],
                tenViet=f"Sinh giờ {'/'.join(CHI_VI_THEO_HAN[c] for c in nhom_chi[k])}")
    # ── 定時刻例: 3 câu (mỗi câu một dòng 14 chữ) — tham khảo ──
    for k in range(3):
        d = 83 + 2 * k
        cau = L[d - 1].strip()
        assert re.fullmatch(r'[^，。]{7}，[^，。]{7}。', cau), cau
        bo.them('dz', f'dz_t_{k + 1:02d}', 'D.thamKhao', cau, d, tenMuc='定時刻例', tenViet=f'Tên các giờ — câu {k + 1}/3')
    # ── 命星時刻度數總論: đề mục (dòng ngắn, không dấu câu) rồi các đoạn bắt đầu bằng "X時<phần khắc>，" ──
    dau_doan = re.compile(r'(?=[子丑寅卯辰巳午未申酉戌亥]時(?:上四刻|中四刻|下四刻|末四刻|初四刻|中刻|末刻|下刻|末|中)，)')
    the_mau = re.compile(r'^([子丑寅卯辰巳午未申酉戌亥])時(上四刻|中四刻|下四刻|末四刻|初四刻|中刻|末刻|下刻|末|中)，')
    muc = None
    dem = {}
    for d in range(90, 188):
        x = L[d - 1].strip()
        if not x:
            continue
        if len(x) <= 5 and not re.search(r'[，。、；：]', x):
            assert x in SAO_VI, (d, x)
            muc = x
            continue
        assert muc, (d, x)
        cac = [p for p in dau_doan.split(x) if p]
        assert ''.join(cac) == x and all(the_mau.match(p) for p in cac), (d, cac)
        for p in cac:
            m = the_mau.match(p)
            chi, phan = m.group(1), m.group(2)
            dem[chi] = dem.get(chi, 0) + 1
            loai = PHAN_THEO_NGUYEN_VAN[phan]
            chi_vi = CHI_VI_THEO_HAN[chi]
            bo.them('dz', f"dz_m_{chi}_{dem[chi]}", 'D.menhTinhGio', p, d, tenMuc='命星時刻度數總論', chiGio=[chi_vi], khac=loai, khacNguyenVan=phan,
                    tenSao=muc, tenViet=f"Sinh giờ {chi_vi} — {PHAN_VI[loai]} · {SAO_VI[muc]}")
    # mỗi giờ 3 đoạn, riêng giờ Hợi 4 (sách có hai bài 天貫分宮 cho 上四刻)
    assert {c: n for c, n in dem.items()} == {**{c: 3 for c in CHI_HAN if c != '亥'}, '亥': 4}, dem


def main():
    bo = BoDoan()
    bt = BaiThao('dz')
    assert len(bt.dong) == 3111 and bt.dong[8].strip() == '==紫微斗數卷之一==', (len(bt.dong), bt.dong[8])
    cat_theo_gio(bo, bt)
    if '--gop-dich' in sys.argv:
        print(f'gộp dịch: {gop_dich(bo.ds)} đoạn có dịch từ các file tu-vi-luan-dich-dot8dao-*.json')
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
    out = {'ngayLap': dot6.NGAY, 'nguon': {'dz': {'ten': bt.ten, 'raw': bt.raw, 'url': bt.url, 'revid': bt.revid, 'sha256': bt.sha}}, 'theoNhom': theo_nhom, 'doan': bo.ds}
    json.dump(out, open(F_OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    open(F_OUT, 'a', encoding='utf-8').write('\n')
    da_dich = sum(1 for x in bo.ds if x['dich'])
    print(f'ghi {F_OUT}: {len(bo.ds)} đoạn · ' + ' · '.join(f'{k} {v}' for k, v in theo_nhom.items()) + f' · đã có dịch {da_dich}')
    if '--batch' in sys.argv:
        chon = [x for x in bo.ds if not x['dich']]
        cac, hien = [], 0
        for x in chon:
            if hien and hien + len(x['trich']) > GIOI_HAN_BATCH:
                cac.append([])
                hien = 0
            if not cac:
                cac.append([])
            cac[-1].append(x)
            hien += len(x['trich'])
        da_ghi = 0
        so = 1 + max([int(f[-7:-5]) for f in os.listdir(TK) if re.fullmatch(r'tu-vi-luan-dich-dot8dao-\d\d\.json', f)] or [0])
        for g in cac:
            f = os.path.join(TK, f'tu-vi-luan-dich-dot8dao-{so:02d}.json')
            so += 1
            if os.path.exists(f):
                continue
            json.dump([{k: x[k] for k in ('id', 'nhom', 'tenMuc', 'chiGio', 'khac', 'tenSao', 'trich') if k in x} | {'dich': ''} for x in g],
                      open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            open(f, 'a', encoding='utf-8').write('\n')
            da_ghi += 1
        print(f'batch dịch: {len(cac)} đợt ({len(chon)} đoạn chưa dịch) · ghi mới {da_ghi}')
    if '--sinh' in sys.argv:
        sinh_data(bo.ds, bo.bt, '--tam-thoi' in sys.argv)
    return 0


def gop_dich(ds):
    """--gop-dich: đưa bản dịch của các file tu-vi-luan-dich-dot8dao-NN.json (flash điền) vào ds theo id; nguyên văn phải trùng khớp."""
    da = set()
    for f in sorted(os.listdir(TK)):
        if not re.fullmatch(r'tu-vi-luan-dich-dot8dao-\d\d\.json', f):
            continue
        for y in json.load(open(os.path.join(TK, f), encoding='utf-8')):
            x = next((z for z in ds if z['id'] == y['id']), None)
            assert x is not None and dot6.chuan(y['trich']) == dot6.chuan(x['trich']), y['id']
            if y.get('dich'):
                assert not x['dich'] or x['dich'] == y['dich'], (y['id'], 'hai file dịch khác nhau')
                x['dich'] = y['dich']
            for k in ('ghiChu', 'dichGhiChu'):
                if y.get(k):
                    x[k] = y[k]
            da.add(y['id'])
    return len(da)


# ═════════════════════ --sinh: data JSON cho engine ═════════════════════
def sinh_data(ds, bt_theo_nguon, tam_thoi=False):
    thieu = [x['id'] for x in ds if not x['dich']]
    if thieu and not tam_thoi:
        raise SystemExit(f'CHƯA dịch đủ {len(thieu)} đoạn: {thieu[:12]} …')
    doan = {}
    for x in ds:
        d = {k: x[k] for k in ('nhom', 'tenMuc', 'chiGio', 'khac', 'khacNguyenVan', 'tenSao', 'tenViet', 'nguonTrich', 'dong', 'sha256', 'raw', 'trich', 'dich', 'ghiChu', 'dichGhiChu') if k in x}
        d['tenMucViet'] = MUC_VI[x['tenMuc']]
        assert not any('\u3400' <= c <= '\u9fff' for v in (d.get('tenViet'), d.get('tenMucViet')) if v for c in v), x['id']
        doan[x['id']] = d
    out = {
        'source': '《紫微斗數》續道藏本 卷一 論小兒時刻應例 · 命星時刻度數總論 · 定時刻例 — ' + bt_theo_nguon['dz'].nguon(),
        'methodFlag': 'DICH-THAM-KHAO',
        'provisional': tam_thoi,
        'note': 'Đợt 8B: sách Tử Vi thứ hai (bản Đạo Tạng, hệ 十八飛星) — chỉ phần tính được theo GIỜ SINH. File nghiên cứu: docs/tham-khao/tu-vi-luan-co-thu-dot8dao.json.',
        'quyUoc': QUY_UOC,
        'nguon': {k: {'ten': v.ten, 'raw': v.raw, 'url': v.url, 'revid': v.revid, 'sha256': v.sha} for k, v in bt_theo_nguon.items()},
        'anhXaChi': dot6.ANH_XA_CHI,
        'phanKhacViet': PHAN_VI,
        'mauChuDe': MAU_CHU_DE,
        'doan': doan,
    }
    os.makedirs(os.path.dirname(F_DATA), exist_ok=True)
    json.dump(out, open(F_DATA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(F_DATA, 'a', encoding='utf-8').write('\n')
    print(f"ghi {F_DATA}: {len(doan)} đoạn")
    return 0


if __name__ == '__main__':
    sys.exit(main())

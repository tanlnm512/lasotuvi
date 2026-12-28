#!/usr/bin/env python3
"""Đợt 7 — BẢN THAM CHIẾU (oracle) Python của phép đối chiếu luận giải đợt 7 (phiên chính GLM-5.4 viết, 28/12/2026).

Bản TypeScript `src/engine/luan-giai-tu-vi-dot7.ts` phải cho KẾT QUẢ Y HỆT (id, chuDe, dieuKien, trangThai) trên cùng lá số.
Dùng:
    npx tsx packages/engine/src/cli/index.ts --solar "1990-12-05 10:30" --gender nam --tu-vi --json > /tmp/la-so.json
    python3 -I packages/engine/scripts/tu-vi-luan-dot7-oracle.py /tmp/la-so.json --nam 2027,2028 --out /tmp/oracle.json [--xem MỤC]
MỤC ∈ menhChi · saoOChi · toHop · nam · cachCuc · thamKhao · thamKhaoSao.
Engine chỉ tra theo kết quả phân tích `phanTich` trong data; chuỗi dieuKien định nghĩa ở đây là chuẩn để so với bản TS.
"""
import json
import os
import re
import sys

GOC = '/Users/tanle/Projects/tu-binh'
D = json.load(open(os.path.join(GOC, 'packages', 'engine', 'data', 'tu-vi', 'luan-giai-dot7.json'), encoding='utf-8'))
DOAN = D['doan']
CHI = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi']
CAN_VI = list(D['anhXaCan'].keys())          # Giáp…Quý (thứ tự giữ nguyên của JSON)
CAN_VIET = {v: k for k, v in D['anhXaCan'].items()}  # 甲 → Giáp
CHI_HAN = D['anhXaChi']                       # Tý → 子
CHI_VIET = {v: k for k, v in CHI_HAN.items()}  # 子 → Tý
HOA_THEO_KHOA = dict(D['anhXaHoa'])           # Lộc → 化禄
KHOA_THEO_HOA = {v: k for k, v in D['anhXaHoa'].items()}  # 化禄 → Lộc
LUC_SAT = ['擎羊', '陀罗', '火星', '铃星', '地劫', '天空']
NGU_HANH_HAN = {'Kim': '金', 'Mộc': '木', 'Thủy': '水', 'Hỏa': '火', 'Thổ': '土'}
NGU_HANH_VIET = {v: k for k, v in NGU_HANH_HAN.items()}  # 金 → Kim


class BoDem:
    """Mọi phép tra của đợt 7 — hàm thuần theo lá số."""

    def __init__(self, lsv):
        self.lsv = lsv
        self.cung = lsv['cung12']
        self.theo_chi = {c['chi']: c for c in self.cung}
        self.can_sinh, chi_sinh = lsv['namCanChi'].split(' ')
        self.can_han = D['anhXaCan'][self.can_sinh]
        self.chi_han_sinh = CHI_HAN[chi_sinh]
        self.menh = next(c for c in self.cung if c['tenCung'] == 'Mệnh')
        self.than = next((c for c in self.cung if c.get('cuThan')), None)
        self.la_nu = lsv['input']['gender'] == 'nu'
        self.ngu_hanh_cuc = NGU_HANH_HAN.get(lsv['cuc']['ten'].split(' ')[0])

    # ── hình học ──
    def tph(self, cung):
        """Tam phương tứ chính: cung đó, hai cung tam hợp, cung đối — đúng thứ tự ấy."""
        i = CHI.index(cung['chi'])
        return [self.theo_chi[CHI[(i + k) % 12]] for k in (0, 4, 8, 6)]

    def ke(self, cung):
        i = CHI.index(cung['chi'])
        return [self.theo_chi[CHI[(i - 1) % 12]], self.theo_chi[CHI[(i + 1) % 12]]]

    def doi(self, cung):
        return self.theo_chi[CHI[(CHI.index(cung['chi']) + 6) % 12]]

    # ── khoá Hán → sao engine ──
    def dang_khoa(self, khoa):
        """Các dạng một khoá chỉ tới: (nhãn, loai, gia_tri) — loai 'ten' = tên sao, 'hoa' = sao mang hóa."""
        if khoa in KHOA_THEO_HOA:
            return [(f'Hóa {KHOA_THEO_HOA[khoa]}', 'hoa', KHOA_THEO_HOA[khoa])]
        if khoa == '禄':
            return [('Lộc Tồn', 'ten', 'Lộc Tồn'), ('Hóa Lộc', 'hoa', 'Lộc')]
        if khoa == '魁钺':
            return [('Thiên Khôi', 'ten', 'Thiên Khôi'), ('Thiên Việt', 'ten', 'Thiên Việt')]
        if khoa == '诸杀':
            return [(D['anhXaSao'][k][0], 'ten', D['anhXaSao'][k][0]) for k in LUC_SAT]
        return [(t, 'ten', t) for t in D['anhXaSao'].get(khoa, [khoa])]

    def ten_khoa(self, khoa):
        return ', '.join(n for n, _, _ in self.dang_khoa(khoa))

    def sao_khop(self, khoa, cung):
        """Tên hiển thị của các sao ở `cung` khớp khoá (Hóa X kèm tên sao mang hóa), theo thứ tự dang_khoa."""
        kq = []
        for nhan, loai, gt in self.dang_khoa(khoa):
            for s in cung['saoTatCa']:
                if loai == 'hoa' and s.get('hoa') == gt:
                    kq.append(f'Hóa {gt} ({s["ten"]})')
                elif loai == 'ten' and s['ten'] == gt:
                    kq.append(s['ten'])
        return kq

    def khop_ten(self, ten, cung):
        """Tên hiển thị của sao ở `cung` khớp TÊN ENGINE của luật cách cục ('Vũ Khúc', 'Hóa Quyền') — so thẳng tên, không qua khoá Hán."""
        if ten.startswith('Hóa '):
            return [f'Hóa {gt} ({s["ten"]})' for s in cung['saoTatCa'] for gt in [ten.split(' ', 1)[1]] if s.get('hoa') == gt]
        return [s['ten'] for s in cung['saoTatCa'] if s['ten'] == ten]

    def vi_tri_khoa(self, khoa, goc):
        """Mỗi dạng của khoá: 'Nhãn: ở Mệnh' / 'tam phương tứ chính (X)' / 'ngoài tam phương tứ chính (X)' / 'không có trong lá số'."""
        khung = {c['chi'] for c in self.tph(goc)[1:]}
        kq = []
        for nhan, loai, gt in self.dang_khoa(khoa):
            tim = None
            for c in self.cung:
                for s in c['saoTatCa']:
                    if (loai == 'hoa' and s.get('hoa') == gt) or (loai == 'ten' and s['ten'] == gt):
                        tim = (f'Hóa {gt} ({s["ten"]})' if loai == 'hoa' else s['ten'], c)
                        break
                if tim:
                    break
            if tim is None:
                kq.append(f'{nhan}: không có trong lá số')
            elif tim[1]['chi'] == goc['chi']:
                kq.append(f'{tim[0]}: ở {goc["tenCung"]}')
            elif tim[1]['chi'] in khung:
                kq.append(f'{tim[0]}: tam phương tứ chính ({tim[1]["tenCung"]})')
            else:
                kq.append(f'{tim[0]}: ngoài tam phương tứ chính ({tim[1]["tenCung"]})')
        return kq

    # ── can ──
    def can_text(self, v):
        """(chuỗi mô tả, khớp hay không) cho vế nêu can / can-chi năm sinh; vế không nêu can → (None, True)."""
        if v.get('canChiNam'):
            dung = v['canChiNam'][0] == self.can_han + self.chi_han_sinh
            return f'can chi năm sinh nhắc: {v["canChiNam"][0]} — lá số {self.lsv["namCanChi"]} ({"khớp" if dung else "không khớp"})', dung
        if v.get('can'):
            dung = self.can_han in v['can']
            return f'can năm sinh nhắc: {", ".join(CAN_VIET[c] for c in v["can"])} — lá số {self.can_sinh} ({"khớp" if dung else "không khớp"})', dung
        return None, True

    # ── vế "sao + chi" (sao ở chi, lưu niên): vế áp khi có ít nhất một sao; thiếu sao nào thì ghi ──
    def ve_sao(self, v, cung):
        """(danh sách tên có mặt, chuỗi thiếu) của một vế tại `cung`."""
        co = [t for kk in v['sao'] for t in self.sao_khop(kk, cung)]
        thieu = [self.ten_khoa(kk) for kk in v['sao'] if not self.sao_khop(kk, cung)]
        return list(dict.fromkeys(co)), thieu

    # ── dựng đoạn ──
    def dien(self, mau, tham):
        s = D['mauChuDe'][mau]
        con_thieu = [p for p in re.findall(r'\{([a-zA-Z0-9]+)\}', s) if p not in tham]
        assert not con_thieu, (mau, con_thieu)
        return re.sub(r'\{([a-zA-Z0-9]+)\}', lambda m: str(tham[m.group(1)]), s)

    def doan(self, id_, chu_de, dieu_kien=None, trang_thai=None):
        d = DOAN[id_]
        kq = {'id': id_, 'nhom': d['nhom'], 'chuDe': chu_de}
        if dieu_kien is not None:
            kq['dieuKien'] = dieu_kien
        if trang_thai is not None:
            kq['trangThai'] = trang_thai
        return kq


# ═══════════ A. Mệnh theo chi ═══════════
def menh_chi(b):
    kq = []
    id_dd = f"dd_{CHI_HAN[b.menh['chi']]}"
    for id_, mau in [(id_dd, 'menhChiDat')] + [(i, 'menhChiDot') for i in sorted(DOAN) if i.startswith('sp_') and CHI_HAN[b.menh['chi']] in DOAN[i]['chiNhom']]:
        dk = []
        for v in DOAN[id_]['phanTich']['ve']:
            phan = [x for k in v['sao'] for x in b.vi_tri_khoa(k, b.menh)]
            can, _ = b.can_text(v)
            if can:
                phan.append(can)
            if phan:
                dk.append(f"「{v['nguyenVan']}」 " + ' · '.join(phan))
        kq.append(b.doan(id_, b.dien(mau, {'chi': b.menh['chi']}), dk))
    return kq


# ═══════════ B. Sao ở chi (mọi cung) ═══════════
def sao_o_chi(b):
    kq = {}
    for c in b.cung:
        ds = []
        for id_ in sorted(i for i in DOAN if DOAN[i]['nhom'] == 'G.menhSaoChi'):
            dong, ten_ap = [], []
            for v in DOAN[id_]['phanTich']['ve']:
                if not v['sao'] or not v['chi'] or CHI_HAN[c['chi']] not in v['chi']:
                    continue
                co, thieu = b.ve_sao(v, c)
                if not co:
                    continue
                ten_ap += co
                text = f"「{v['nguyenVan']}」 chi {', '.join(CHI_VIET[x] for x in v['chi'])}: cung có {', '.join(co)}"
                if thieu:
                    text += f" [cung thiếu: {', '.join(thieu)}]"
                if v.get('nhieuChi'):
                    text += ' [câu nêu nhiều chi trong một vế]'
                if v.get('chiKeThua') or v.get('saoKeThua'):
                    text += ' [vế kế thừa chi/sao của vế trước]'
                dong.append(text)
            if dong:
                ds.append(b.doan(id_, b.dien('saoOChi', {'sao': ', '.join(dict.fromkeys(ten_ap)), 'chi': c['chi'], 'cung': c['tenCung'], 'muc': DOAN[id_]['tenMucViet']}), dong, 'khớp'))
        if ds:
            kq[c['tenCung']] = ds
    return kq


# ═══════════ C. Lưu niên theo chi năm ═══════════
def can_chi_nam(nam):
    lech = nam - 1984
    return f"{CAN_VI[lech % 10]} {CHI[lech % 12]}"


def nam_theo_chi(b, nam):
    can_chi = can_chi_nam(nam)
    cung = b.theo_chi[can_chi.split(' ')[1]]
    tuoi = nam - b.lsv['namAmSinh'] + 1
    kq = []
    for k in (1, 2, 3):
        id_ = f"tn_{CHI_HAN[cung['chi']]}_{k}"
        p = DOAN[id_]['phanTich']
        dk = []
        if 've' in p:
            for v in p['ve']:
                can, can_ok = b.can_text(v)
                if not v['sao'] and can is None:
                    dk.append(f"「{v['nguyenVan']}」 vế kết luận, không nêu sao/can")
                    continue
                if v['sao']:
                    co, thieu = b.ve_sao(v, cung)
                    khop = bool(co) and can_ok
                    text = f"「{v['nguyenVan']}」 " + (f"cung năm có {', '.join(co)}" if co else f"cung năm không có {', '.join(b.ten_khoa(kk) for kk in v['sao'])}")
                    if co and thieu:
                        text += f" [cung năm thiếu: {', '.join(thieu)}]"
                else:
                    khop = can_ok
                    text = f"「{v['nguyenVan']}」 vế không nêu sao"
                dk.append(text + (f' · {can}' if can else '') + f" → {'khớp' if khop else 'không khớp'}")
        else:
            for nhan, nhom in (('danh sách cát', p['cat']), ('danh sách hung', p['hung'])):
                co = [t for kk in nhom['sao'] for t in b.sao_khop(kk, cung)]
                dk.append(f"{nhan}: " + (f"cung năm có {', '.join(dict.fromkeys(co))}" if co else 'cung năm không có sao nào trong danh sách'))
        kq.append(b.doan(id_, b.dien('namChi', {'nam': nam, 'canChi': can_chi, 'tuoi': tuoi, 'chi': cung['chi'], 'cung': cung['tenCung'], 'khoi': D['khoiViet'][str(k)]}), dk,
                         ('khớp' if any(x.endswith('→ khớp') for x in dk) else 'không khớp') if 've' in p else None))
    return kq


# ═══════════ D. Cách cục ═══════════
# đợt 9: điều kiện cách cục dùng đúng bộ đánh giá dg() của bảng luật (đủ mọi loại predicate: khongVong, lucHop, laCung, vongNapAm…);
# trước đợt 9 có bộ riêng nên cách đòi Không Vong / 见前批注 phải ghi "không dò".
def cach_cuc(b):
    kq = []
    for id_, rule in D['cachRule'].items():
        d = DOAN[id_]
        if rule.get('khongDo'):
            kq.append(b.doan(id_, f"Cách cục {d['tenViet']} ({d['ten']}) — {d['tenMucViet']}: không dò", [f"không dò: {rule['khongDo']}"], 'không dò'))
            continue
        mo_ta, theo_cung = [], []
        goc_cung_khop = None
        for ten in rule['cung']:
            goc = b.than if ten == 'Thân' else next((c for c in b.cung if c['tenCung'] == ten), None)
            if goc is None:
                theo_cung.append(False)
                mo_ta.append(f"[{ten}] lá số không có cung này → sai")
                continue
            ket = [dg(b, dk, goc, None) for dk in rule['dk']]
            theo_cung.append(all(x[0] for x in ket))
            if theo_cung[-1] and goc_cung_khop is None:
                goc_cung_khop = goc
            mo_ta += [f"[{ten}] {x[1]}" for x in ket]
        khop = any(theo_cung)  # cách ghi ở Mệnh/Thân (身命): MỘT trong các cung thoả là đủ
        if rule.get('them'):
            mo_ta.append(f"thêm (engine không kiểm): {rule['them']}")
        mo_ta += [f"không kiểm được: {x}" for x in rule.get('khongKiem', [])]
        chu_de = b.dien('cachCuc', {'tenViet': d['tenViet'], 'ten': d['ten'], 'muc': d['tenMucViet'], 'dinhNghiaViet': d['dich'].split('\n')[0]})
        tt = 'khớp' if khop else 'không khớp'
        doan_ = b.doan(id_, chu_de, mo_ta, tt)
        if khop and rule.get('bt'):
            # đợt 9 — biến thể của cách: kiểm tại cung KHỚP ĐẦU (thứ tự rule['cung']), in kèm, không làm đổi trạng thái khớp
            goc_ = goc_cung_khop
            doan_['bienThe'] = [{'moTa': y['moTa'], 'dung': (all(x[0] for x in kq_) if kq_ else None), 'ketQua': [x[1] for x in kq_]}
                                for y in rule['bt'] for kq_ in [[dg(b, z, goc_, None) for z in y.get('dk', [])]]]
        if khop and rule.get('ghiChu'):
            doan_['ghiChu'] = rule['ghiChu']
        kq.append(doan_)
        if id_ + '_t' in DOAN:
            kq.append(b.doan(id_ + '_t', f"Thơ minh họa cách {d['tenViet']} — {DOAN[id_ + '_t']['tenMucViet']}", [f"cách {tt}"], tt))
    return kq


# ═══════════ E. Tham khảo: ngũ hành, phú theo giới, luận người, thập đẳng ═══════════
def _stt(id_):
    """(k, n) = vị trí đoạn among các đoạn cùng tenMuc (để đặt tiêu đề khi không có tenViet)."""
    nhom = [i for i in DOAN if DOAN[i]['tenMuc'] == DOAN[id_]['tenMuc'] and DOAN[i]['nhom'] == DOAN[id_]['nhom'] and i.split('_')[1] == id_.split('_')[1]]
    return nhom.index(id_) + 1, len(nhom)


def tham_khao(b):
    kq = []
    ids = ['gc_ngu_hanh'] + sorted(i for i in DOAN if i.startswith('tk_' + ('nu' if b.la_nu else 'cot') + '_')) + sorted(i for i in DOAN if i.startswith(('ln_', 'td_')))
    for id_ in ids:
        d = DOAN[id_]
        p = d['phanTich']
        gioi = ('nữ mệnh' if b.la_nu else 'nam mệnh') if id_.startswith('tk_') else 'cả hai giới'
        k, n = _stt(id_)
        ten_viet = d.get('tenViet') or f"câu {k}/{n}"
        if id_ == 'gc_ngu_hanh':
            dk = []
            for v in p['ve']:
                if not v.get('nguHanh'):
                    continue
                khop = v['nguHanh'] == b.ngu_hanh_cuc and CHI_HAN[b.menh['chi']] in v['chi']
                dk.append(f"「{v['nguyenVan']}」 mệnh {NGU_HANH_VIET[v['nguHanh']]} gặp {', '.join(CHI_VIET[x] for x in v['chi'])}: cục lá số {b.lsv['cuc']['ten']} ({b.lsv['cuc']['ten'].split(' ')[0]}) — Mệnh ở {b.menh['chi']} ({'khớp' if khop else 'không khớp'})")
            dk.append('ba vế sau là lời tổng kết, engine không đối chiếu')
        elif p.get('sao'):
            dong = []
            for kk in dict.fromkeys(p['sao']):
                vi = b.vi_tri_khoa(kk, b.menh)
                dong.append(f"{b.ten_khoa(kk)} = " + ' · '.join(vi) if len(b.dang_khoa(kk)) > 1 else vi[0])
            dk = ['sao được nhắc — ' + ' · '.join(dong)]
        else:
            dk = ['câu không nêu tên sao nào được nhận diện']
        kq.append(b.doan(id_, b.dien('thamKhao', {'muc': d['tenMucViet'], 'gioi': gioi, 'tenViet': ten_viet}), dk))
    return kq


# ═══════════ G. 论诸星同垣 — câu "đơn giản" tự ghép ═══════════
def to_hop_don_gian(b):
    """Câu đơn giản có ≥ 2 cụm sao (hoặc 1 cụm kèm chi/can): cụm đầu neo ở cung, mỗi cụm còn lại phải có một sao trong cung/tam phương tứ chính."""
    kq = {}
    for c in b.cung:
        ds = []
        for id_, d in DOAN.items():
            p = d['phanTich']
            # một cụm sao lẻ mà không kèm chi/can thì không phải tổ hợp (câu luận về riêng sao) → không tự ghép
            if d['nhom'] != 'G.toHop' or p.get('loai') != 'cau' or not p.get('donGian') or not (len(p.get('token', [])) >= 2 or p['chi'] or p['can']):
                continue
            neo = p['token'][0]
            co_neo = [t for k in neo for t in b.sao_khop(k, c)]
            if not co_neo:
                continue
            khung = b.tph(c)
            dung = True
            mo_ta = [f"cụm neo {' hoặc '.join(b.ten_khoa(k) for k in neo)}: {', '.join(dict.fromkeys(co_neo))} ở {c['tenCung']}"]
            nhan = [f"{', '.join(dict.fromkeys(co_neo))} ({c['tenCung']})"]
            for nhom in p['token'][1:]:
                tim = [(t, cc['tenCung']) for cc in khung for k in nhom for t in b.sao_khop(k, cc)]
                ten = ' hoặc '.join(dict.fromkeys(b.ten_khoa(k) for k in nhom))
                if not tim:
                    dung = False
                    mo_ta.append(f"{ten} — không có trong cung và tam phương tứ chính")
                else:
                    mo_ta.append(f"{ten} — {', '.join(dict.fromkeys(t for t, _ in tim))} ở {', '.join(dict.fromkeys(x for _, x in tim))}")
                    nhan.append('+ ' + ', '.join(dict.fromkeys(t for t, _ in tim)))
            if p['chi']:
                ok = CHI_HAN[c['chi']] in p['chi']
                dung = dung and ok
                mo_ta.append(f"chi: câu nêu {', '.join(CHI_VIET[x] for x in p['chi'])} — cung ở {c['chi']} ({'khớp' if ok else 'không khớp'})")
            if p['can']:
                ok = b.can_han in p['can']
                dung = dung and ok
                mo_ta.append(f"can năm sinh: câu nêu {', '.join(CAN_VIET[x] for x in p['can'])} — lá số {b.can_sinh} ({'khớp' if ok else 'không khớp'})")
            if dung:
                ds.append(b.doan(id_, b.dien('toHop', {'sao': ' '.join(nhan)}), mo_ta, 'khớp'))
        if ds:
            kq[c['tenCung']] = ds
    return kq


# ═══════════ H. Đợt 8 — 论诸星同垣 theo BẢNG LUẬT (phanTich.luat của từng câu) ═══════════
def _duy_nhat(xs):
    return list(dict.fromkeys(xs))


def _co_loai(b, loai, cung):
    """Tên hiển thị của sao thuộc LOAI có ở `cung`."""
    if loai == 'chinhTinh':
        return [s['ten'] for s in cung['saoTatCa'] if s['nhom'] == 'chính tinh']
    return _duy_nhat([t for ten in D['loaiSao'][loai] for t in b.khop_ten(ten, cung)])


def _cung_ten(b, ten):
    return b.than if ten == 'Thân' else next((c for c in b.cung if c['tenCung'] == ten), None)


# ═══════════ đợt 9 — ba định nghĩa có nguồn (port của src/tu-vi/dinh-nghia-dot9.ts; tính ĐỘC LẬP từ data, không gọi engine TS) ═══════════
_GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))


def _triet_lo_khong_vong(can_nam):
    """[Triệt Lộ, Không Vong] theo can năm — đọc thẳng bảng của data/tu-vi/sao-tap-quy.json (hai sao tuỳ chọn)."""
    tq = json.load(open(os.path.join(_GOC, 'packages', 'engine', 'data', 'tu-vi', 'sao-tap-quy.json'), encoding='utf-8'))['sao']
    return [next(s for s in tq if s['ten'] == ten)['ma'][can_nam] for ten in ('Triệt Lộ', 'Không Vong')]


def _tuan_khong(can_nam, chi_nam):
    """Hai chi 旬空 của tuần chứa can-chi năm (甲子旬中空戌亥 …): hai chi kế tiếp sau chi ghép với can Quý."""
    CAN = ['Giáp', 'Ất', 'Bính', 'Đinh', 'Mậu', 'Kỷ', 'Canh', 'Tân', 'Nhâm', 'Quý']
    chi_quy = (CHI.index(chi_nam) + CAN.index('Quý') - CAN.index(can_nam)) % 12
    return [CHI[(chi_quy + 1) % 12], CHI[(chi_quy + 2) % 12]]


def _vong_nap_am(can_nam, chi_nam):
    """(tên nạp âm, ngũ hành, [12 chi theo 12 giai đoạn]) của năm sinh — data/rules/na-am.json + data/tu-vi/nap-am-truong-sinh.json."""
    na = json.load(open(os.path.join(_GOC, 'packages', 'engine', 'data', 'rules', 'na-am.json'), encoding='utf-8'))['naAm']
    dong = next(x for x in na if f'{can_nam} {chi_nam}' in x['cacCanChi'])
    bang = json.load(open(os.path.join(_GOC, 'packages', 'engine', 'data', 'tu-vi', 'nap-am-truong-sinh.json'), encoding='utf-8'))['theoNguHanh']
    return dong['ten'], dong['nguHanh'], bang[dong['nguHanh']]


def _chi_luc_hop(chi):
    """Chi lục hợp với `chi` (Tý–Sửu, Dần–Hợi, Mão–Tuất, Thìn–Dậu, Tỵ–Thân, Ngọ–Mùi) — data/rules/tuong-tac-chi.json."""
    cac_cap = [x['cap'] for x in json.load(open(os.path.join(_GOC, 'packages', 'engine', 'data', 'rules', 'tuong-tac-chi.json'), encoding='utf-8'))['lucHop']['cacCap']]
    return next((b if chi == a else a) for a, b in cac_cap if chi in (a, b))


_NAP_AM_DOT9 = json.load(open(os.path.join(_GOC, 'packages', 'engine', 'data', 'tu-vi', 'nap-am-truong-sinh.json'), encoding='utf-8'))
_GIAI_DOAN = [g['viet'] for g in _NAP_AM_DOT9['giaiDoan']]           # Trường Sinh · Mộc Dục · … · Dưỡng (12, thứ tự của bảng)
_BANG_NAP_AM = _NAP_AM_DOT9['theoNguHanh']                            # {hành: [12 chi theo thứ tự 12 giai đoạn]}
_NGU_HANH_SAO = {t: v['cacHanh'] for t, v in json.load(open(os.path.join(_GOC, 'packages', 'engine', 'data', 'tu-vi', 'ngu-hanh-sao.json'), encoding='utf-8'))['theoSao'].items()}
_HANH_SINH = {'Mộc': 'Hỏa', 'Hỏa': 'Thổ', 'Thổ': 'Kim', 'Kim': 'Thủy', 'Thủy': 'Mộc'}   # 五行相生 — cùng bảng với hanhSinhRa() của bản TS


def _cuoi(dung):
    return f" → {'đúng' if dung else 'sai'}"


def dg(b, d, goc, ctx):
    """(đúng, dòng mô tả, tên sao khớp) của MỘT điều kiện của bảng luật tại `goc`.
    ctx = ngữ cảnh năm lưu (dict luuNien của CLI) khi đánh giá luật lưu, None nếu không. Bản TS đánh giá y hệt từng dòng."""
    k = d['k']
    if k in ('luuVong', 'luuDieu', 'luuHoa', 'laLuuCung', 'hanTaiGoc', 'tieuHanTaiGoc') and ctx is None:
        return False, 'điều kiện lưu niên nhưng không có ngữ cảnh năm → không kiểm', []
    if k == 'trong':
        co = _duy_nhat([t for s in d['sao'] for t in b.khop_ten(s, goc)])
        thieu = [s for s in d['sao'] if not b.khop_ten(s, goc)]
        if d.get('tatCa'):
            dung, nhan = not thieu, ' (đủ tất cả)'
        elif d.get('toiThieu'):
            dung, nhan = len(co) >= d['toiThieu'], f" (ít nhất {d['toiThieu']})"
        else:
            dung, nhan = bool(co), ''
        return dung, f"trong {' + '.join(d['sao'])}{nhan} tại {goc['tenCung']}: " + (f"có {', '.join(co)}" if co else 'không có') \
            + (f" (thiếu: {', '.join(thieu)})" if thieu and co else '') + _cuoi(dung), co
    if k == 'ke':
        tim = list(dict.fromkeys((t, c['tenCung']) for c in b.ke(goc) for s in d['sao'] for t in b.khop_ten(s, c)))
        dung = bool(tim)
        return dung, f"kề {' + '.join(d['sao'])} — hai cung kề {goc['tenCung']}: " + ('; '.join(f"{t} ở {c} (kề)" for t, c in tim) if tim else 'không có') + _cuoi(dung), \
            _duy_nhat([t for t, _ in tim])
    if k == 'tup':
        dong, dung, co = [], True, []
        for s in d['sao']:
            tim = _duy_nhat([(t, c['tenCung']) for c in b.tph(goc) for t in b.khop_ten(s, c)])
            if tim:
                dong.append(f"{s} — {', '.join(dict.fromkeys(t for t, _ in tim))} ở {', '.join(dict.fromkeys(c for _, c in tim))}")
                co += [t for t, _ in tim]
            else:
                dong.append(f"{s} — không có trong tam phương tứ chính")
                dung = False
        if not d.get('tatCa'):
            dung = any(not x.endswith('không có trong tam phương tứ chính') for x in dong)
        nhan = ' + '.join(d['sao']) + (' (đủ)' if d.get('tatCa') else ' (ít nhất một)')
        return dung, f"tup {nhan} — tam phương tứ chính của {goc['tenCung']}: " + '; '.join(dong) + _cuoi(dung), _duy_nhat(co)
    if k == 'doi':
        co = _duy_nhat([t for s in d['sao'] for t in b.khop_ten(s, b.doi(goc))])
        dung = bool(co)
        return dung, f"đối {' + '.join(d['sao'])} — cung đối {b.doi(goc)['tenCung']}: " + (f"có {', '.join(co)}" if co else 'không có') + _cuoi(dung), co
    if k == 'donThu':
        chinh = [s['ten'] for s in goc['saoTatCa'] if s['nhom'] == 'chính tinh']
        dung = chinh == d['sao']
        return dung, f"donThu {d['sao'][0]} là chính tinh duy nhất tại {goc['tenCung']}: chính tinh ở cung: {', '.join(chinh) or 'không có'}" + _cuoi(dung), (list(d['sao']) if dung else [])
    if k == 'giap':
        # 夹 = nhóm thứ nhất ở MỘT cung kề, nhóm thứ hai ở cung kề BÊN KIA (thử cả hai chiều). Nhóm đối xứng (魁钺 | 魁钺,
        # 科权禄 | 科权禄) = hai sao KHÁC NHAU của cùng nhóm ở hai bên (sách: "命安在辰宫，魁在卯，钺在巳宫是也").
        ke_ = b.ke(goc)
        cap = None
        for ben_a, ben_b in ((ke_[0], ke_[1]), (ke_[1], ke_[0])):
            t1 = next(((s, ben_a) for s in d['sao'][0] if b.khop_ten(s, ben_a)), None)
            t2 = next(((s, ben_b) for s in d['sao'][1] if b.khop_ten(s, ben_b)), None)
            if t1 and t2:
                cap = (t1, t2)
                break
        dau = f"giáp {' | '.join(' / '.join(x) for x in d['sao'])} quanh {goc['tenCung']}: "
        if cap:
            return True, dau + f"{cap[0][0]} ở {cap[0][1]['tenCung']} (kề); {cap[1][0]} ở {cap[1][1]['tenCung']} (kề)" + _cuoi(True), \
                [cap[0][0], cap[1][0]]
        dong = []
        for nhom in d['sao']:
            tim = [(s_, c['tenCung']) for s_ in nhom for c in ke_ if b.khop_ten(s_, c)]
            if len(nhom) == 1:                  # nhóm một sao: không nhắc lại tên hai lần
                dong.append(f"{nhom[0]} " + ('không ở cung kề' if not tim else f"ở {tim[0][1]} (kề)"))
            else:
                dong.append(f"{' / '.join(nhom)} " + ('không ở cung kề' if not tim else '; '.join(f"{s_} ở {c} (kề)" for s_, c in tim)))
        return False, dau + '; '.join(dong) + _cuoi(False), []
    if k == 'chi':
        dung = goc['chi'] in d['chi']
        return dung, f"chi {goc['tenCung']} ở {goc['chi']}: " + (f"thuộc {', '.join(d['chi'])}" if dung else f"không thuộc {', '.join(d['chi'])}") + _cuoi(dung), []
    if k == 'doSang':
        dong, co = [], []
        dung = True
        for s in d['sao']:
            tim = [(x, b.khop_ten(s, {'saoTatCa': [x]})[0]) for x in goc['saoTatCa'] if b.khop_ten(s, {'saoTatCa': [x]})]
            for x, nhan in tim:
                ok = x.get('doSang') in d['muc']
                dung = dung and ok
                dong.append(f"{nhan} độ sáng {x.get('doSang') or 'không ghi'} ∈ {', '.join(d['muc'])} ({'đúng' if ok else 'sai'})")
                co.append(nhan)
        if not dong:
            dung = False
            dong.append('không sao nào trong danh sách ở ' + goc['tenCung'])
        return dung, f"độ sáng {' + '.join(d['sao'])} tại {goc['tenCung']}: " + '; '.join(dong) + _cuoi(dung), (co if dung else [])
    if k == 'laThan':
        dung = b.than is not None and b.than['chi'] == goc['chi']
        return dung, f"Thân cung tại {goc['tenCung']}: " + (f"Thân cung là {b.than['tenCung']}" if b.than else 'lá số không có Thân cung') + _cuoi(dung), []
    if k == 'motNhom':
        tup = d.get('vi') == 'tup'
        tim = list(dict.fromkeys((t, c['tenCung']) for c in (b.tph(goc) if tup else [goc]) for s in d['sao'] for t in b.khop_ten(s, c)))
        dung = len(tim) == 1
        return dung, f"đúng một trong {' / '.join(d['sao'])} ở {'tam phương tứ chính của ' if tup else ''}{goc['tenCung']}: " \
            + ('; '.join(f"{t} ở {c}" for t, c in tim) if tim else 'không có') + _cuoi(dung), ([tim[0][0]] if dung else [])
    if k == 'loaiSao':
        tup = d['vi'] == 'tup'
        tim = list(dict.fromkeys((t, c['tenCung']) for c in (b.tph(goc) if tup else [goc]) for t in _co_loai(b, d['loai'], c)))
        dung = bool(tim)
        return dung, f"{D['loaiSaoViet'][d['loai']]} ở {'tam phương tứ chính của ' if tup else ''}{goc['tenCung']}: " \
            + ('; '.join(f"{t} ở {c}" for t, c in tim) if tim else 'không có') + _cuoi(dung), [t for t, _ in tim]
    if k in ('khong', 'tatCa', 'batKy'):
        ket = [dg(b, x, goc, ctx) for x in d['ds']]
        if k == 'khong':
            kq_ = all(not x[0] for x in ket)
            return kq_, 'KHÔNG (mọi điều kiện con phải sai): ' + ' · '.join(x[1] for x in ket) + (' ⇒ phủ định đúng' if kq_ else ' ⇒ phủ định sai'), []   # đợt 9: in cả kết luận của CẢ DÒNG
        dung = all(x[0] for x in ket) if k == 'tatCa' else any(x[0] for x in ket)
        nhan = d.get('nhan') or [None] * len(ket)
        return dung, ('đủ tất cả: ' if k == 'tatCa' else 'một trong: ') + ' · '.join((f"[{n}] " if n else '') + x[1] for n, x in zip(nhan, ket)) + _cuoi(dung), \
            _duy_nhat([t for x in ket if x[0] for t in x[2]])
    if k == 'can':                              # bảng luật lưu sẵn tên Việt (CAN() của khung luật)
        dung = b.can_sinh in d['can']
        return dung, f"can năm sinh nhắc: {', '.join(d['can'])} — lá số {b.can_sinh} ({'khớp' if dung else 'không khớp'})", []
    if k == 'chiNamSinh':
        chi_sinh = b.lsv['namCanChi'].split(' ')[1]
        dung = chi_sinh in d['chi']
        return dung, f"chi năm sinh nhắc: {', '.join(d['chi'])} — lá số {chi_sinh} ({'khớp' if dung else 'không khớp'})", []
    if k == 'saoChiVi':
        # đợt 9 — sao ở vị trí vi (trong = cùng cung · tup = tam phương tứ chính · doi = cung đối · ke = kề) của cung đang xét,
        # đứng tại chi ∈ chi (bỏ trống = mọi chi) và [nếu đòi] ở cung 空亡 (日月反背 ở tam phương · 禄马空亡 của hạn)
        can_nam, chi_nam = b.lsv['namCanChi'].split(' ')
        triet_lo, khong_vong = _triet_lo_khong_vong(can_nam)
        tuan = _tuan_khong(can_nam, chi_nam)

        def _kv(chi_, loai_):
            la_triet, la_tuan = chi_ in (triet_lo, khong_vong), chi_ in tuan
            return la_triet if loai_ == 'triet' else la_tuan if loai_ == 'tuan' else la_triet or la_tuan
        vi = d.get('vi', 'trong')
        cac = [b.doi(goc)] if vi == 'doi' else list(b.ke(goc)) if vi == 'ke' else list(b.tph(goc)) if vi == 'tup' else [goc]
        chi, kv = d.get('chi', []), d.get('khongVong')
        tim = []
        for c in cac:
            if (chi and c['chi'] not in chi) or (kv and not _kv(c['chi'], kv)):
                continue
            for st in d['sao']:
                kq_ = b.khop_ten(st, c)
                if kq_:
                    tim.append((kq_[0], c))
        ten_vi = {'doi': 'cung đối', 'ke': 'một trong hai cung kề', 'tup': 'tam phương tứ chính', 'trong': 'cùng cung'}[vi]
        nhan = '截空' if kv == 'triet' else '旬空' if kv == 'tuan' else '截空 hoặc 旬空'
        return (bool(tim), f"{' + '.join(d['sao'])} ở " + ('' if vi == 'trong' else ten_vi + ' của ') + goc['tenCung']
                + (f" tại chi ∈ {', '.join(chi)}" if chi else '')
                + (f" và ở cung 空亡 ({nhan} năm {can_nam}: 截路 {triet_lo}/{khong_vong}, 旬空 {', '.join(tuan)})" if kv else '')
                + ': ' + ('; '.join(f"{t} ở {c['tenCung']} ({c['chi']})" for t, c in tim) if tim else 'không có') + _cuoi(bool(tim)),
                _duy_nhat([t for t, _ in tim]))
    if k == 'khongVong':
        # đợt 9 — 空亡 = 截路空亡 (theo can năm) + 旬空 (theo tuần năm sinh); port của src/tu-vi/dinh-nghia-dot9.ts
        can_nam, chi_nam = b.lsv['namCanChi'].split(' ')
        triet_lo, khong_vong = _triet_lo_khong_vong(can_nam)
        tuan = _tuan_khong(can_nam, chi_nam)
        la_triet = goc['chi'] in (triet_lo, khong_vong)
        la_tuan = goc['chi'] in tuan
        loai = d['loai']
        dung = la_triet if loai == 'triet' else la_tuan if loai == 'tuan' else la_triet or la_tuan
        return dung, (f"空亡 tại {goc['tenCung']} ({goc['chi']}): 截路空亡 năm {can_nam} — Triệt Lộ ở {triet_lo}, Không Vong ở {khong_vong} ({'trúng' if la_triet else 'không trúng'}); "
                      f"旬空 tuần năm {b.lsv['namCanChi']} — {', '.join(tuan)} ({'trúng' if la_tuan else 'không trúng'}); "
                      f"câu đòi {'截空' if loai == 'triet' else '旬空' if loai == 'tuan' else '截空 hoặc 旬空'}") + _cuoi(dung), []
    if k == 'ngayDem':
        chi_gio = CHI[((b.lsv['input']['hour'] + 1) // 2) % 12]
        la_ngay = chi_gio in ('Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân')
        loai = d['loai']
        dung = (loai == 'ngay') == la_ngay
        return dung, (f"sinh ban {'ngày' if la_ngay else 'đêm'}: giờ {chi_gio} ({'Mão–Thân' if la_ngay else 'Dậu–Dần'}); "
                      f"câu đòi {'昼生 (sinh ban ngày)' if loai == 'ngay' else '夜生 (sinh ban đêm)'} ({'khớp' if dung else 'không khớp'})"), []
    if k == 'vongNapAm':
        can_nam, chi_nam = b.lsv['namCanChi'].split(' ')
        ten_na, ngu_hanh, chi_theo_giai_doan = _vong_nap_am(can_nam, chi_nam)
        x = _GIAI_DOAN[chi_theo_giai_doan.index(goc['chi'])] if goc['chi'] in chi_theo_giai_doan else None   # giai đoạn NẰM TẠI chi của cung (đợt 9 sửa: trước đó tra ngược chiều)
        ten_dk = d['ten']
        dung = x in ten_dk
        return dung, (f"vòng nạp âm năm {b.lsv['namCanChi']} ({ten_na} — hành {ngu_hanh}) tại {goc['tenCung']}: {x}" +
                      (f" ∈ {', '.join(ten_dk)}" if dung else f" (câu nêu {', '.join(ten_dk)})") + _cuoi(dung)), ([x] if dung else [])
    if k == 'chiGioSinh':
        chi_gio = CHI[((b.lsv['input']['hour'] + 1) // 2) % 12]      # cùng cách an Văn Xương/Văn Khúc: 23:00–00:59 = Tý …
        dung = chi_gio in d['chi']
        return dung, f"chi giờ sinh nhắc: {', '.join(d['chi'])} — lá số {chi_gio} ({'khớp' if dung else 'không khớp'})", []
    if k == 'lucHop':
        # đợt 9 — nhóm sao ở cung LỤC HỢP với cung đang xét (明禄暗禄: "寅与亥合")
        hop = _chi_luc_hop(goc['chi'])
        c_hop = next(c for c in b.cung if c['chi'] == hop)
        co = _duy_nhat([t for s in d['sao'] for t in b.khop_ten(s, c_hop)])
        dung = bool(co)
        return dung, (f"lục hợp với {goc['tenCung']} ({goc['chi']}–{hop}): " + (f"có {', '.join(co)} ở {c_hop['tenCung']}" if co else 'không có')) + _cuoi(dung), co
    if k == 'laCung':
        # đợt 9 — cung đang xét LÀ một trong các cung đích danh của lá số (Thân: so qua chi Thân cung)
        dung = any(t == goc['tenCung'] or (t == 'Thân' and b.than is not None and b.than['chi'] == goc['chi']) for t in d['cung'])
        return dung, f"cung đang xét {goc['tenCung']} ({goc['chi']}): {'thuộc' if dung else 'không thuộc'} {', '.join(d['cung'])}" + _cuoi(dung), []
    if k == 'saoSinhNapAm':
        # đợt 9 — sao ở cung đang xét có ngũ hành SINH RA ngũ hành nạp âm của năm sinh (绝处逢生: "得金星在巳生水不绝"; 余仿此)
        can_nam, chi_nam = b.lsv['namCanChi'].split(' ')
        ngu_hanh = _vong_nap_am(can_nam, chi_nam)[1]
        hanh_sinh = _HANH_SINH[ngu_hanh]
        co = _duy_nhat([s['ten'] for s in goc['saoTatCa'] if hanh_sinh in _NGU_HANH_SAO.get(s['ten'], [])])
        dung = bool(co)
        return dung, (f"sao hành {hanh_sinh} (sinh hành {ngu_hanh} của nạp âm năm {b.lsv['namCanChi']}) tại {goc['tenCung']}: " + (f"có {', '.join(co)}" if co else 'không có')) + _cuoi(dung), co
    if k == 'saoGiaiDoan':
        # đợt 9 — sao (một trong danh sách) ở cung đang xét, tại đúng cung là đất <giai đoạn> của NGŨ HÀNH CỦA SAO ấy (杀临绝地)
        gdo = d['giaiDoan']
        tim = [(s['ten'], h) for s in goc['saoTatCa'] if s['ten'] in d['sao'] and s['ten'] in _NGU_HANH_SAO for h in _NGU_HANH_SAO[s['ten']]]
        dung = [(t, h, _BANG_NAP_AM[h][_GIAI_DOAN.index(gdo)]) for t, h in tim if _BANG_NAP_AM[h][_GIAI_DOAN.index(gdo)] == goc['chi']]
        if not tim:
            dong_ = [f"không có sao nào trong danh sách (có ngũ hành trong bảng sách) ở {goc['tenCung']}"]
        else:
            dong_ = [f"{t} (hành {h}) → {gdo} ở {_BANG_NAP_AM[h][_GIAI_DOAN.index(gdo)]}{' (trúng)' if (t, h, goc['chi']) in dung else ''}" for t, h in tim]
        co = _duy_nhat([t for t, _, _ in dung])
        return bool(dung), f"đất {gdo} của ngũ hành sao tại {goc['tenCung']} ({goc['chi']}): " + '; '.join(dong_) + _cuoi(bool(dung)), co
    if k == 'gioiTinh':
        dung = b.la_nu == (d['g'] == 'nu')
        return dung, f"giới tính: câu nói {'nữ mệnh' if d['g'] == 'nu' else 'nam mệnh'} — lá số {'nữ' if b.la_nu else 'nam'} ({'khớp' if dung else 'không khớp'})", []
    if k == 'chiVi':
        cac = {'doi': [b.doi(goc)], 'ke': b.ke(goc), 'tup': b.tph(goc)}[d['vi']]
        dung = any(c['chi'] in d['chi'] for c in cac)
        ten_vi = {'doi': 'cung đối', 'ke': 'một trong hai cung kề', 'tup': 'tam phương tứ chính'}[d['vi']]
        return dung, f"chi của {ten_vi} ({', '.join(c['chi'] for c in cac)}) phải thuộc {', '.join(d['chi'])} ({'khớp' if dung else 'không khớp'})", []
    if k == 'vong':
        x = goc['vong'].get(d['vong'])
        dung = x in d['ten']
        return dung, f"vòng {D['vongViet'][d['vong']]} tại {goc['tenCung']}: {x or 'không ghi'}" \
            + (f" ∈ {', '.join(d['ten'])}" if dung else f" (câu nêu {', '.join(d['ten'])})") + _cuoi(dung), ([x] if dung else [])
    if k in ('taiCung', 'taiLoai'):
        dich = _cung_ten(b, d['cung'])
        if dich is None:
            return False, f"cung {d['cung']}: lá số không có cung này → sai", []
        if k == 'taiCung':
            co = _duy_nhat([t for s in d['sao'] for t in b.khop_ten(s, dich)])
            phan = [f"{' + '.join(d['sao'])} ở cung {d['cung']}: " + (f"có {', '.join(co)}" if co else 'không có')]
        else:
            co = _co_loai(b, d['loai'], dich)
            phan = [f"{D['loaiSaoViet'][d['loai']]} ở cung {d['cung']}: " + (f"có {', '.join(co)}" if co else 'không có')]
        dung = bool(co)
        if d.get('chi'):
            ok = dich['chi'] in d['chi']
            dung = dung and ok
            phan.append(f"chi {d['cung']} là {dich['chi']} ({'thuộc' if ok else 'không thuộc'} {', '.join(d['chi'])})")
        if d.get('vi'):
            cac = b.tph(goc) if d['vi'] == 'tup' else [b.doi(goc)]
            ok = any(c['chi'] == dich['chi'] for c in cac)
            dung = dung and ok
            phan.append(f"{d['cung']} {'trong tam phương tứ chính của' if d['vi'] == 'tup' else 'là cung đối của'} {goc['tenCung']} ({'đúng' if ok else 'sai'})")
        return dung, '; '.join(phan) + _cuoi(dung), (co if dung else [])
    # ── điều kiện cần ngữ cảnh năm lưu ──
    if k == 'luuVong':
        tim = [x['chi'] for x in ctx['thaiTue'] if x['ten'] == d['ten']]
        dung = bool(tim) and tim[0] == goc['chi']
        return dung, f"vòng Thái Tuế năm {ctx['nam']}: {d['ten']}" + (f" ở cung chi {tim[0]}" if tim else ' không có trong vòng') + f" — {goc['tenCung']} ở {goc['chi']}" + _cuoi(dung), ([d['ten']] if dung else [])
    if k == 'luuDieu':
        tim = [x['chi'] for x in ctx['luuDieu'] if x['ten'] == d['ten']]
        dung = bool(tim) and tim[0] == goc['chi']
        return dung, f"lưu diệu năm {ctx['nam']}: {d['ten']}" + (f" ở {tim[0]}" if tim else ' không có') + f" — {goc['tenCung']} ở {goc['chi']}" + _cuoi(dung), ([d['ten']] if dung else [])
    if k == 'luuHoa':
        tim = [f"Hóa {d['hoa']} lưu ({s['ten']})" for s in goc['saoTatCa'] if ctx['luuTuHoa'].get(s['ten']) == d['hoa']]
        dung = bool(tim)
        return dung, f"lưu hóa năm {ctx['nam']}: sao ở {goc['tenCung']} mang Hóa {d['hoa']} lưu: " + (f"có {', '.join(tim)}" if tim else 'không có') + _cuoi(dung), tim
    if k == 'laLuuCung':
        tim = [x['chi'] for x in ctx['cacCung'] if x['tenCungLuuNien'] == d['ten']]
        dung = bool(tim) and tim[0] == goc['chi']
        return dung, f"lưu cung năm {ctx['nam']}: {d['ten']}" + (f" ở {tim[0]}" if tim else ' không có') + f" — {goc['tenCung']} ở {goc['chi']}" + _cuoi(dung), []
    if k == 'hanTaiGoc':
        h = ctx.get('daiHan')
        if not h:
            return False, f"năm {ctx['nam']} không có đại hạn (trước năm sinh) → sai", []
        dung = h['chiCung'] == goc['chi']
        return dung, f"đại hạn năm {ctx['nam']}: {h['tenCung']} ({h['chiCung']}) — {goc['tenCung']} ở {goc['chi']}" + _cuoi(dung), []
    if k == 'tieuHanTaiGoc':
        t = ctx.get('tieuHan')
        if not t:
            return False, f"năm {ctx['nam']} không có tiểu hạn (trước năm sinh) → sai", []
        dung = t['chi'] == goc['chi']
        return dung, f"tiểu hạn năm {ctx['nam']}: {t['tenCung']} ({t['chi']}) — {goc['tenCung']} ở {goc['chi']}" + _cuoi(dung), []
    raise KeyError(k)


def danh_gia_luat(b, id_, luat, goc, ctx):
    """Đoạn KHỚP (hoặc None) của câu id_ theo bảng luật `luat` tại `goc`; ctx = ngữ cảnh năm lưu (luật lưu) hoặc None."""
    ten_co = []

    def ket(ds, lay_ten=True):
        kq = [dg(b, x, goc, ctx) for x in ds]
        if lay_ten:
            for x in kq:
                ten_co.extend(x[2])
        return kq

    if luat.get('vong'):                       # câu nhiều vế: vế nào khớp thì áp kết luận vế ấy
        dieu_kien, kl_khop, khop = [], [], False
        for i, v in enumerate(luat['vong'], 1):
            kq = ket(v['dk'], lay_ten=False)
            ok = all(x[0] for x in kq)
            khop = khop or ok
            if ok:                                 # chỉ lấy tên sao của vế KHỚP
                kl_khop += v['kl']
                ten_co.extend(t for x in kq for t in x[2])
            nhan = f" — {v['nhan']}" if v.get('nhan') else ''
            dieu_kien += [f"[vế {i}{nhan}: {'|'.join(v['kl'])}] {x[1]}" for x in kq]
    else:
        kq = ket(luat['dk'])
        khop = all(x[0] for x in kq)
        dieu_kien, kl_khop = [x[1] for x in kq], luat['kl'].split('|')
    if not khop:
        return None
    bien_the = []
    for y in luat['bt']:                       # biến thể: kiểm và in kèm, không làm đổi trạng thái khớp
        kq = ket(y['dk'], lay_ten=False)
        bien_the.append({'moTa': y['moTa'], 'dung': all(x[0] for x in kq) if kq else None, 'ketQua': [x[1] for x in kq]})
    kq = b.doan(id_, b.dien('toHop', {'sao': ', '.join(_duy_nhat(ten_co)) or '|'.join(kl_khop)}), dieu_kien, 'khớp')
    kq.update({'ketLuan': '|'.join(kl_khop), 'bienThe': bien_the})
    if luat.get('ghiChu'):
        kq['ghiChu'] = luat['ghiChu']
    return kq


def _cung_ap(b, luat, c):
    """Luật áp tại cung c: mọi cung, hoặc đúng tenCung, hoặc luật nêu Thân và c là Thân cung (Thân cung giữ tên gốc, chỉ nhận qua cuThan)."""
    return 'MỌI' in luat['cung'] or c['tenCung'] in luat['cung'] or ('Thân' in luat['cung'] and b.than is not None and c['chi'] == b.than['chi'])


def to_hop_luat(b, luu_theo_nam):
    """Đánh giá 225 câu có luật: {'toHop': {cung: [đoạn]}, 'han': {cung: [đoạn]}, 'luu': {năm: {cung: [đoạn]}}, 'dem': số đếm}.
    Luật hạn đánh giá tại mỗi cung (mỗi cung là một đại hạn); luật lưu đánh giá theo từng năm có ngữ cảnh."""
    kq = {'toHop': {}, 'han': {}, 'luu': {}}
    dem = {'kiem': 0, 'khop': 0, 'hanKiem': 0, 'hanKhop': 0, 'luuKiem': 0, 'luuKhop': 0}
    for id_, d in DOAN.items():
        luat = (d.get('phanTich') or {}).get('luat')
        if d['nhom'] != 'G.toHop' or luat is None or luat.get('nd'):
            continue
        if luat['nguCanh'] == 'luu':
            for nam, ctx in luu_theo_nam.items():
                for c in b.cung:
                    if not _cung_ap(b, luat, c):
                        continue
                    dem['luuKiem'] += 1
                    x = danh_gia_luat(b, id_, luat, c, ctx)
                    if x:
                        dem['luuKhop'] += 1
                        kq['luu'].setdefault(str(nam), {}).setdefault(c['tenCung'], []).append(x)
        elif luat['nguCanh'] == 'han':
            for c in b.cung:
                if not _cung_ap(b, luat, c):
                    continue
                dem['hanKiem'] += 1
                x = danh_gia_luat(b, id_, luat, c, None)
                if x:
                    dem['hanKhop'] += 1
                    kq['han'].setdefault(c['tenCung'], []).append(x)
        else:
            for c in b.cung:
                if not _cung_ap(b, luat, c):
                    continue
                dem['kiem'] += 1
                x = danh_gia_luat(b, id_, luat, c, None)
                if x:
                    dem['khop'] += 1
                    kq['toHop'].setdefault(c['tenCung'], []).append(x)
    kq['dem'] = dem
    return kq


# ═══════════ F. Tham khảo theo sao (toàn mục 论诸星同垣 của sao có trong lá số) ═══════════
def tham_khao_sao(b, to_hop, luat_kq=None):
    kq = []
    luat_kq = luat_kq or {'toHop': {}, 'han': {}, 'luu': {}}
    for khoi, neo in D['khoiNeo'].items():
        ds = [i for i in DOAN if DOAN[i].get('tenKhoi') == khoi]
        co = [t for k in neo for c in b.cung for t in b.sao_khop(k, c)] if neo else []
        if neo and not co:
            continue
        doan = []
        for k, i in enumerate(ds, 1):
            p = DOAN[i]['phanTich']
            if p['loai'] == 'cau' and p.get('luat'):
                L = p['luat']
                cho = [c for c, xs in luat_kq['toHop'].items() if any(x['id'] == i for x in xs)]
                han = [c for c, xs in luat_kq['han'].items() if any(x['id'] == i for x in xs)]
                luu = [f'{nam} · {c}' for nam, m in luat_kq['luu'].items() for c, xs in m.items() if any(x['id'] == i for x in xs)]
                if L.get('nd'):
                    text = f"không dò — {L['nd']}"
                elif cho:
                    text = f"câu có luật điều kiện — khớp ở: {', '.join(cho)}"
                elif han:
                    text = f"câu có luật điều kiện (luật hạn) — khớp ở đại hạn: {', '.join(han)}"
                elif luu:
                    text = f"câu có luật điều kiện (luật lưu) — khớp năm/cung: {', '.join(luu)}"
                else:
                    text = 'câu có luật điều kiện — không khớp cung nào' + (' (luật hạn)' if L['nguCanh'] == 'han' else ' (luật lưu)' if L['nguCanh'] == 'luu' else '')
            elif p['loai'] == 'cau':
                cung_khop = [c for c, xs in to_hop.items() if any(x['id'] == i for x in xs)]
                if cung_khop:
                    text = f"câu đơn giản — engine tự ghép ở: {', '.join(cung_khop)}"
                elif p['donGian'] and (len(p.get('token', [])) >= 2 or p['chi'] or p['can']):
                    text = 'câu đơn giản — không ghép được cung nào'
                elif p['donGian']:
                    text = 'câu chỉ nêu một cụm sao, không kèm chi/can — không phải tổ hợp, engine không tự ghép'
                else:
                    text = 'câu có điều kiện engine không kiểm (tham khảo)'
            elif p['loai'] == 'doSang':
                text = 'dòng độ sáng sách ghi (tham khảo)'
            else:
                text = 'dòng tiêu đề mục'
            doan.append(b.doan(i, f"Luận về {DOAN[i]['tenKhoiViet']} — câu {k}/{len(ds)}", [text]))
        kq.append({'tenKhoi': khoi, 'tenKhoiViet': DOAN[ds[0]]['tenKhoiViet'], 'mucViet': DOAN[ds[0]]['tenMucViet'], 'neoPresent': list(dict.fromkeys(co)), 'doan': doan})
    return kq


def chay(lsv, cac_nam, luu_theo_nam=None):
    """luu_theo_nam = {năm (chuỗi): dict luuNien của CLI (--luu-nien N)} — cần cho 7 câu luật lưu; thiếu thì luật lưu không khớp năm nào."""
    b = BoDem(lsv)
    to_hop = to_hop_don_gian(b)
    luat = to_hop_luat(b, luu_theo_nam or {})
    return {
        'menhChi': menh_chi(b),
        'saoOChi': sao_o_chi(b),
        'toHop': to_hop,
        'cachCuc': cach_cuc(b),
        'thamKhao': tham_khao(b),
        'nam': {str(n): nam_theo_chi(b, n) for n in cac_nam},
        'thamKhaoSao': tham_khao_sao(b, to_hop, luat),
        # đợt 8 — bảng luật 论诸星同垣
        'toHopLuat': luat['toHop'],
        'hanLuat': luat['han'],
        'luuLuat': luat['luu'],
        'demLuat': luat['dem'],
        'cachHan': cach_han(b),
    }


def _in_muc(m, v):
    """In một mục kết quả của --xem."""
    if isinstance(v, dict) and m != 'demLuat':
        for k, xs in v.items():
            if isinstance(xs, dict):
                for k2, ys in xs.items():
                    for y in ys:
                        _in_doan(y)
            else:
                for y in xs:
                    _in_doan(y)
    elif m == 'demLuat':
        print(v)
    else:
        for y in v:
            _in_doan(y)


def _in_doan(y):
    if 'doan' in y and 'id' not in y:
        print(f"\n## {y['tenKhoiViet']} — neo: {y['neoPresent']}")
        for z in y['doan']:
            print(f"  [{z['id'][-20:]}] {z['chuDe']} · {z['dieuKien']}")
        return
    print(f"\n[{y['id']}] {y.get('trangThai', '')} {y['chuDe']}")
    if y.get('ghiChu'):
        print('     ghi chú:', y['ghiChu'])
    for dd in y.get('dieuKien', []):
        print('    ', dd)
    for bt in y.get('bienThe', []):
        print('     ' + ('✓' if bt['dung'] else '✗' if bt['dung'] is False else '·'), bt['moTa'], '— ', ' · '.join(bt['ketQua']))


def in_danh_gia(b, id_doan):
    """--danh-gia ID: in TỪNG dòng đánh giá điều kiện của các câu luật có id chứa ID, tại mọi cung luật áp — kể cả câu KHÔNG khớp
    (kết quả bình thường chỉ liệt kê câu khớp). Dùng để soát bảng luật khi một câu không bao giờ khớp lá nào."""
    for id_, d in DOAN.items():
        if id_doan not in id_ or d['nhom'] != 'G.toHop':
            continue
        luat = (d.get('phanTich') or {}).get('luat')
        if luat is None:
            continue
        print(f"\n[#] {id_}\n  câu: {d['phanTich'].get('cau', '')}")
        if luat.get('nd'):
            print('  không dò:', luat['nd'])
            continue
        if luat['nguCanh'] == 'luu':
            print('  luật lưu niên — cần --luu-nien-file để có ngữ cảnh năm')
            continue
        for c in b.cung:
            if not _cung_ap(b, luat, c):
                continue
            ket = [dg_han(b, x, c, None) if luat['nguCanh'] == 'han' else dg(b, x, c, None) for x in luat['dk']]
            if not ket:
                print(f"  {c['tenCung']} ({c['chi']}): không có điều kiện")
                continue
            print(f"  {c['tenCung']} ({c['chi']}): {'KHỚP' if all(x[0] for x in ket) else 'không khớp'}")
            for x in ket:
                print('     ', x[1])


def _nhan_phan_tu(x):
    """Nhãn một phần tử của danh sách kết quả khi in: đoạn đơn có 'id'; khối gom nhiều đoạn có 'doan' (đợt 7 theo khối);
    còn lại (đoạn đợt 7 lấy thẳng từ data, không có 'id') lấy tên có sẵn."""
    if 'id' in x:
        return x['id']
    if 'doan' in x:
        return '## ' + str(x.get('tenKhoiViet') or x.get('tenViet') or x.get('ten') or '?') + f" ({len(x['doan'])})"
    return '~' + str(x.get('idDoan') or x.get('mauChuDe') or list(x.keys())[:4])


def _main():
    # Thân chương trình chạy từ dòng lệnh. Đặt ở dạng hàm và gọi Ở CUỐI FILE: dg_han/cach_han (đợt 8) định nghĩa bên dưới —
    # nếu khối `if __name__` đứng trước chúng thì chạy `python3 oracle.py` sẽ NameError (test vẫn xanh vì import cả module).
    f = sys.argv[1]
    cac_nam = [int(x) for x in (sys.argv[sys.argv.index('--nam') + 1].split(',') if '--nam' in sys.argv else ['2027', '2028'])]
    doc = json.load(open(f, encoding='utf-8'))
    lsv = doc.get('laSo', doc)
    luu_theo_nam = {str(doc['luuNien']['nam']): doc['luuNien']} if doc.get('luuNien') else {}
    # --luu-nien-file F (lặp lại): file JSON khác của CÙNG lá số, chỉ để lấy luuNien của năm khác
    for i, a in enumerate(sys.argv):
        if a == '--luu-nien-file':
            khac = json.load(open(sys.argv[i + 1], encoding='utf-8'))
            assert khac.get('laSo', khac)['namCanChi'] == lsv['namCanChi'] and khac.get('laSo', khac)['input'] == lsv['input'], 'file lưu niên phải cùng lá số'
            luu_theo_nam[str(khac['luuNien']['nam'])] = khac['luuNien']
    kq = chay(lsv, cac_nam, luu_theo_nam)
    if '--out' in sys.argv:
        json.dump(kq, open(sys.argv[sys.argv.index('--out') + 1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for m, v in kq.items():
        if m in ('toHopLuat', 'hanLuat', 'luuLuat', 'demLuat'):
            print(f'== {m}:', v if m == 'demLuat' else {k: [x['id'] for x in xs] for k, xs in v.items()} if m != 'luuLuat' else
                  {n: {k: [x['id'] for x in xs] for k, xs in mm.items()} for n, mm in v.items()})
        elif isinstance(v, dict) and m != 'nam':
            print(f'== {m}:', {k: [_nhan_phan_tu(x) for x in xs] for k, xs in v.items()})
        elif m == 'nam':
            print('== nam:', {k: [_nhan_phan_tu(x) for x in xs] for k, xs in v.items()})
        elif m == 'thamKhaoSao':
            print(f'== {m}: {len(v)} mục ·', [(x['tenKhoiViet'], len(x['doan'])) for x in v])
        else:
            print(f'== {m}: {len(v)} đoạn ·', [(_nhan_phan_tu(x), x.get('trangThai')) for x in v][:40])
    if '--xem' in sys.argv:
        _in_muc(sys.argv[sys.argv.index('--xem') + 1], kq[sys.argv[sys.argv.index('--xem') + 1]])
    if '--danh-gia' in sys.argv:                     # soát từng điều kiện của một câu (kể cả câu không khớp)
        in_danh_gia(BoDem(lsv), sys.argv[sys.argv.index('--danh-gia') + 1])


# ═══════════ I. Đợt 8 — 定杂局: 8 cách của ĐẠI HẠN (cachHanRule), đánh giá tại từng đại hạn ═══════════
def dg_han(b, d, goc, han):
    """dg() + loại riêng của hạn: hanSauTuoi = hạn có năm SAU tuổi n (tuoiKetThuc > n)."""
    if d['k'] == 'hanSauTuoi':
        dung = han['tuoiKetThuc'] > d['tuoi']
        return dung, f"hạn {han['tuoiBatDau']}–{han['tuoiKetThuc']} tuổi có năm sau {d['tuoi']} tuổi: " + (f"có ({han['tuoiKetThuc']} > {d['tuoi']})" if dung else f"không (kết thúc {han['tuoiKetThuc']} ≤ {d['tuoi']})") + _cuoi(dung), []
    return dg(b, d, goc, None)


def cach_han(b):
    """Đúng thứ tự lsv.daiHan; mỗi hạn 8 cách với trạng thái khớp / không khớp / không dò."""
    kq = []
    for han in b.lsv['daiHan']:
        goc = next((c for c in b.cung if c['tenCung'] == han['tenCung']), None)
        doan = []
        for id_, rule in D['cachHanRule'].items():
            d = DOAN[id_]
            assert rule.get('dk') or rule.get('khongDo'), f'cách hạn {id_} phải có dk hoặc khongDo — thiếu cả hai thì all([]) là đúng oan'
            if rule.get('khongDo'):
                doan.append(b.doan(id_, b.dien('cachHan', {'tuoiBatDau': han['tuoiBatDau'], 'tuoiKetThuc': han['tuoiKetThuc'], 'cung': han['tenCung'], 'chi': han['chiCung'],
                                                           'tenViet': d['tenViet'], 'ten': d['ten'], 'dinhNghiaViet': d['dich'].split('\n')[0]}),
                                   [f"không dò: {rule['khongDo']}"], 'không dò'))
                continue
            mo_ta, khop = [], False
            if goc is None:
                mo_ta.append('lá số không có cung này → sai')
            else:
                ket = [dg_han(b, dk, goc, han) for dk in rule['dk']]
                khop = all(x[0] for x in ket)
                mo_ta = [x[1] for x in ket]
            if rule.get('them'):
                mo_ta.append(f"thêm (engine không kiểm): {rule['them']}")
            doan.append(b.doan(id_, b.dien('cachHan', {'tuoiBatDau': han['tuoiBatDau'], 'tuoiKetThuc': han['tuoiKetThuc'], 'cung': han['tenCung'], 'chi': han['chiCung'],
                                                       'tenViet': d['tenViet'], 'ten': d['ten'], 'dinhNghiaViet': d['dich'].split('\n')[0]}), mo_ta,
                               'khớp' if khop else 'không khớp'))
        kq.append({k: han[k] for k in ('chiSo', 'tenCung', 'chiCung', 'tuoiBatDau', 'tuoiKetThuc', 'namBatDau', 'namKetThuc')} | {'doan': doan})
    return kq


if __name__ == '__main__':
    _main()

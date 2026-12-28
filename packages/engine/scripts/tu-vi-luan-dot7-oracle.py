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
def danh_gia_dk(b, d, goc):
    """(đúng, dòng mô tả) của MỘT điều kiện tại cung gốc `goc`."""
    k = d['k']
    if k == 'trong':
        co = [t for s in d['sao'] for t in b.khop_ten(s, goc)]
        dung = all(b.khop_ten(s, goc) for s in d['sao']) if d.get('tatCa') else bool(co)
        nhan = ' + '.join(d['sao']) + (' (đủ)' if d.get('tatCa') else '')
        return dung, f"trong {nhan} tại {goc['tenCung']}: " + (f"có {', '.join(dict.fromkeys(co))}" if co else 'không có') + f" → {'đúng' if dung else 'sai'}"
    if k == 'donThu':
        chinh = [s['ten'] for s in goc['saoTatCa'] if s['nhom'] == 'chính tinh']
        dung = chinh == d['sao']
        return dung, f"donThu {d['sao'][0]} là chính tinh duy nhất tại {goc['tenCung']}: chính tinh ở cung: {', '.join(chinh) or 'không có'} → {'đúng' if dung else 'sai'}"
    if k == 'giap':
        ket_qua, vi = [], []
        dung = True
        for nhom in d['sao']:
            tim = next(((s, c) for s in nhom for c in b.ke(goc) if b.khop_ten(s, c)), None)
            if tim is None:
                ket_qua.append(f"{' / '.join(nhom)} không ở cung kề")
                dung = False
            else:
                ket_qua.append(f"{tim[0]} ở {tim[1]['tenCung']} (kề)")
                vi.append(tim[1]['chi'])
        if dung and len(set(vi)) != 2:
            dung = False
            ket_qua.append('hai nhóm phải ở hai cung kề khác nhau')
        return dung, f"giáp {' | '.join(' / '.join(x) for x in d['sao'])} quanh {goc['tenCung']}: " + '; '.join(ket_qua) + f" → {'đúng' if dung else 'sai'}"
    if k == 'tup':
        dong, dung = [], True
        for s in d['sao']:
            tim = [(t, c['tenCung']) for c in b.tph(goc) for t in b.khop_ten(s, c)]
            if tim:
                dong.append(f"{s} — {', '.join(dict.fromkeys(t for t, _ in tim))} ở {', '.join(dict.fromkeys(c for _, c in tim))}")
            else:
                dong.append(f"{s} — không có trong tam phương tứ chính")
                dung = False
        if not d['tatCa']:
            dung = any(not x.endswith('không có trong tam phương tứ chính') for x in dong)
        nhan = ' + '.join(d['sao']) + (' (đủ)' if d['tatCa'] else ' (ít nhất một)')
        return dung, f"tup {nhan} — tam phương tứ chính của {goc['tenCung']}: " + '; '.join(dong) + f" → {'đúng' if dung else 'sai'}"
    if k == 'doi':
        co = [t for s in d['sao'] for t in b.khop_ten(s, b.doi(goc))]
        dung = bool(co)
        return dung, f"đối {' + '.join(d['sao'])} — cung đối {b.doi(goc)['tenCung']}: " + (f"có {', '.join(co)}" if co else 'không có') + f" → {'đúng' if dung else 'sai'}"
    if k == 'chi':
        dung = goc['chi'] in d['chi']
        return dung, f"chi {goc['tenCung']} ở {goc['chi']}: " + (f"thuộc {', '.join(d['chi'])}" if dung else f"không thuộc {', '.join(d['chi'])}") + f" → {'đúng' if dung else 'sai'}"
    if k == 'doSang':
        # chỉ xét các sao trong danh sách CÓ MẶT ở cung; không sao nào có mặt → sai
        dong = []
        dung = True
        for s in d['sao']:
            tim = [(x, b.khop_ten(s, {'saoTatCa': [x]})[0]) for x in goc['saoTatCa'] if b.khop_ten(s, {'saoTatCa': [x]})]
            if not tim:
                continue
            for x, nhan in tim:
                ok = x.get('doSang') in d['muc']
                dung = dung and ok
                dong.append(f"{nhan} độ sáng {x.get('doSang') or 'không ghi'} ∈ {', '.join(d['muc'])} ({'đúng' if ok else 'sai'})")
        if not dong:
            dung = False
            dong.append('không sao nào trong danh sách ở ' + goc['tenCung'])
        return dung, f"độ sáng {' + '.join(d['sao'])} tại {goc['tenCung']}: " + '; '.join(dong) + f" → {'đúng' if dung else 'sai'}"
    if k == 'laThan':
        dung = b.than is not None and b.than['chi'] == goc['chi']
        return dung, f"Thân cung tại {goc['tenCung']}: " + (f"Thân cung là {b.than['tenCung']}" if b.than else 'lá số không có Thân cung') + f" → {'đúng' if dung else 'sai'}"
    raise KeyError(k)


def cach_cuc(b):
    kq = []
    for id_, rule in D['cachRule'].items():
        d = DOAN[id_]
        if rule.get('khongDo'):
            kq.append(b.doan(id_, f"Cách cục {d['tenViet']} ({d['ten']}) — {d['tenMucViet']}: không dò", [f"không dò: {rule['khongDo']}"], 'không dò'))
            continue
        mo_ta, theo_cung = [], []
        for ten in rule['cung']:
            goc = b.than if ten == 'Thân' else next((c for c in b.cung if c['tenCung'] == ten), None)
            if goc is None:
                theo_cung.append(False)
                mo_ta.append(f"[{ten}] lá số không có cung này → sai")
                continue
            ket = [danh_gia_dk(b, dk, goc) for dk in rule['dk']]
            theo_cung.append(all(x[0] for x in ket))
            mo_ta += [f"[{ten}] {x[1]}" for x in ket]
        khop = any(theo_cung)  # cách ghi ở Mệnh/Thân (身命): MỘT trong các cung thoả là đủ
        if rule.get('them'):
            mo_ta.append(f"thêm (engine không kiểm): {rule['them']}")
        mo_ta += [f"không kiểm được: {x}" for x in rule.get('khongKiem', [])]
        chu_de = b.dien('cachCuc', {'tenViet': d['tenViet'], 'ten': d['ten'], 'muc': d['tenMucViet'], 'dinhNghiaViet': d['dich'].split('\n')[0]})
        tt = 'khớp' if khop else 'không khớp'
        kq.append(b.doan(id_, chu_de, mo_ta, tt))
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


# ═══════════ F. Tham khảo theo sao (toàn mục 论诸星同垣 của sao có trong lá số) ═══════════
def tham_khao_sao(b, to_hop):
    kq = []
    for khoi, neo in D['khoiNeo'].items():
        ds = [i for i in DOAN if DOAN[i].get('tenKhoi') == khoi]
        co = [t for k in neo for c in b.cung for t in b.sao_khop(k, c)] if neo else []
        if neo and not co:
            continue
        doan = []
        for k, i in enumerate(ds, 1):
            p = DOAN[i]['phanTich']
            if p['loai'] == 'cau':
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


def chay(lsv, cac_nam):
    b = BoDem(lsv)
    to_hop = to_hop_don_gian(b)
    return {
        'menhChi': menh_chi(b),
        'saoOChi': sao_o_chi(b),
        'toHop': to_hop,
        'cachCuc': cach_cuc(b),
        'thamKhao': tham_khao(b),
        'nam': {str(n): nam_theo_chi(b, n) for n in cac_nam},
        'thamKhaoSao': tham_khao_sao(b, to_hop),
    }


if __name__ == '__main__':
    f = sys.argv[1]
    cac_nam = [int(x) for x in (sys.argv[sys.argv.index('--nam') + 1].split(',') if '--nam' in sys.argv else ['2027', '2028'])]
    lsv = json.load(open(f, encoding='utf-8'))
    lsv = lsv.get('laSo', lsv)
    kq = chay(lsv, cac_nam)
    if '--out' in sys.argv:
        json.dump(kq, open(sys.argv[sys.argv.index('--out') + 1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for m, v in kq.items():
        if isinstance(v, dict) and m != 'nam':
            print(f'== {m}:', {k: [x['id'] for x in xs] for k, xs in v.items()})
        elif m == 'nam':
            print('== nam:', {k: [x['id'] for x in xs] for k, xs in v.items()})
        elif m == 'thamKhaoSao':
            print(f'== {m}: {len(v)} mục ·', [(x['tenKhoiViet'], len(x['doan'])) for x in v])
        else:
            print(f'== {m}: {len(v)} đoạn ·', [(x['id'], x.get('trangThai')) for x in v][:40])
    if '--xem' in sys.argv:
        muc = sys.argv[sys.argv.index('--xem') + 1]
        v = kq[muc]
        chuoi = [x for xs in (v.values() if isinstance(v, dict) else [v]) for x in (xs if isinstance(xs, list) and (not xs or isinstance(xs[0], dict) and 'id' in xs[0]) else [xs])]
        for x in chuoi:
            if 'doan' in x and 'id' not in x:
                print(f"\n## {x['tenKhoiViet']} — neo: {x['neoPresent']}")
                for y in x['doan']:
                    print(f"  [{y['id'][-20:]}] {y['chuDe']} · {y['dieuKien']}")
                continue
            print(f"\n[{x['id']}] {x.get('trangThai', '')} {x['chuDe']}")
            for dd in x.get('dieuKien', []):
                print('    ', dd)

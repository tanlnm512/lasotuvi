#!/usr/bin/env python3
"""Đợt 8 — BẢNG LUẬT ĐIỀU KIỆN cho 268 câu 论诸星同垣 (卷三) — khung + bộ kiểm phủ (phiên chính GLM-5.4, 28/12/2026).

Mục đích: thay việc "engine không kiểm điều kiện" của đợt 7 bằng một bảng luật do NGƯỜI LẬP (phiên chính đọc từng câu +
phần chú của sách), còn chương trình chỉ KIỂM và sinh ra dữ liệu cho engine đọc.

Mỗi câu 7 chữ phải được PHÂN TÁCH HẾT từng chữ:
  · chữ thuộc token sao / can / chi (theo tach_token của tu-vi-luan-dot7-phan-tich.py);
  · chữ thuộc PHẦN KẾT LUẬN (không phải điều kiện) — liệt kê tường minh trong `kl`;
  · chữ thuộc TỪ ĐIỀU KIỆN (bảng TU dưới) — mỗi từ buộc luật phải có đúng loại predicate (vd '夹' → phải có `giap`).
Chữ nào còn sót → AssertionError. Ngoài ra MỌI token sao/can/chi của câu phải được ít nhất một predicate nhắc tới
(trừ chữ đã gán rõ là lỗi nhận diện của parser qua `bo`). Nhờ vậy không có điều kiện nào của câu bị bỏ qua mà không ai biết.

Bảng luật (do người lập) ở tu-vi-luan-dot7-tohop-bang.py (LUAT). Module này cung cấp:
  · hàm dựng predicate (T, TT, CHI, CAN, GT, DS, GIAP, DONTHU, K, LOAI, VONG, CHIVI, …) — nhận khoá Hán của câu,
    đổi sang tên engine qua anhXaSao rồi mới ghi vào data;
  · kiem_phu(luat, cau) — kiểm phủ từng chữ, từ ↔ predicate, token ↔ predicate;
  · ap_dung(ds, LUAT) — gán x['phanTich']['luat'] cho mọi câu G.toHop; trả về số đếm.
Generator bo-sung-tu-vi-luan-dot7.py gọi ap_dung(ds, LUAT) sau phan_tich(ds).
"""
import importlib.util
import json
import os
import re

GOC = '/Users/tanle/Projects/tu-binh'
D = json.load(open(os.path.join(GOC, 'packages', 'engine', 'data', 'tu-vi', 'luan-giai-dot7.json'), encoding='utf-8'))


def _nap(name, file_name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(GOC, 'packages', 'engine', 'scripts', file_name))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


pt = _nap('pt_dot7', 'tu-vi-luan-dot7-phan-tich.py')
CHI_HAN = list(D['anhXaChi'].values())          # 子…亥
CAN_HAN = list(D['anhXaCan'].values())          # 甲…癸
CHI_VI = list(D['anhXaChi'].keys())
CAN_VI = list(D['anhXaCan'].keys())
DO_SANG = {'庙': ['Miếu'], '旺': ['Vượng'], '地': ['Đắc'], '得地': ['Đắc'], '利': ['Lợi'], '平': ['Bình'], '陷': ['Hãm', 'Bất'], '落陷': ['Hãm'], '落': ['Hãm'], '弱': ['Hãm', 'Bất']}

# ─── từ điều kiện: cụm chữ → loại predicate BẮT BUỘC có trong luật (None = từ vị trí, không bắt buộc) ───
# 'trong2' = phải có ≥ 2 nhóm ở cùng cung (hoặc một nhóm "đủ tất cả"); 'cung' = luật phải giới hạn cung; 'nguCanh' = luật phải là luật hạn/lưu
TU = {
    '同宫': 'trong2', '同度': 'trong2', '同守': 'trong2', '同临': 'trong2', '同位': 'trong2', '同乡': 'trong2', '同垣': 'trong2', '同': 'trong2',
    '并': 'trong2', '俱': 'trong2', '双': 'trong2',
    '会合': 'trong2', '会': 'tup', '相逢': 'tup', '相遇': 'tup', '逢': 'tup', '遇': 'tup', '遭': 'tup', '重逢': 'tup', '重返': 'tup', '迭': 'tup', '凑': 'tup', '合': 'tup',
    '拱照': 'tup', '拱': 'tup', '照': 'tup', '朝': 'tup', '守照': 'tup', '冲': 'tup', '冲破': 'tup', '对': 'tup',     # 冲破 (đợt 9): 《捷览》注 "却被忌来冲破" — sao xung phá trong tam phương tứ chính
    '夹拱': 'giap', '夹': 'giap',
    '居': None, '守': None, '坐': None, '又': None, '星': None, '之': None, '缠': None,
    '长生': 'vong', '临': None, '于': None, '安': None, '立': None, '在': None, '位': None, '独': None, '单': None, '来': None, '加': None, '兼': None,
    '无': 'khong', '不': 'khong', '非': 'khong', '莫': 'khong',
    '庙': 'doSang', '旺': 'doSang', '陷': 'doSang', '入庙': 'doSang', '庙旺': 'doSang', '旺地': 'doSang', '旺宫': 'doSang', '陷宫': 'doSang', '陷地': 'doSang', '弱地': 'doSang',
    '女命': 'gioiTinh', '女人': 'gioiTinh', '女': 'gioiTinh', '男': 'gioiTinh',
    '命': 'cung', '身': 'cung', '迁移': 'cung', '迁': 'cung', '财宅': 'cung', '财帛': 'cung', '财福': 'cung', '财官': 'cung', '官禄': 'cung', '福德': 'cung',
    '疾厄': 'cung', '妻宫': 'cung', '奴仆': 'cung', '财': 'cung', '官': 'cung', '福': 'cung', '幅': 'cung', '幅德': 'cung',   # '幅' = 福 lỗi chữ bản in
    '限': 'nguCanh', '岁': 'nguCanh', '流年': 'nguCanh',
    # đợt 9 — từ điều kiện của định nghĩa có nguồn
    '空亡': 'khongVong', '昼生': 'ngayDem', '夜生': 'ngayDem', '夜时生': 'ngayDem',
    '吉曜': 'loaiSao', '吉星': 'loaiSao', '凶曜': 'loaiSao', '恶曜': 'loaiSao', '正曜': 'loaiSao', '吉': 'loaiSao', '凶': 'loaiSao',
}
CUNG_CUA_TU = {'迁': ['Thiên Di'], '迁移': ['Thiên Di'], '财宅': ['Tài Bạch', 'Điền Trạch'], '财帛': ['Tài Bạch'], '财福': ['Tài Bạch', 'Phúc Đức'], '财官': ['Tài Bạch', 'Quan Lộc'],
               '官禄': ['Quan Lộc'], '福德': ['Phúc Đức'], '疾厄': ['Tật Ách'], '妻宫': ['Phu Thê'], '奴仆': ['Nô Bộc'], '命': ['Mệnh'], '身': ['Thân'],
               '财': ['Tài Bạch'], '官': ['Quan Lộc'], '福': ['Phúc Đức'], '幅': ['Phúc Đức'], '幅德': ['Phúc Đức']}
CUNG_GHEP = {
    'Mệnh': ['Mệnh'], 'Thân': ['Thân'], 'Thân Mệnh': ['Mệnh', 'Thân'], 'Mệnh Di': ['Mệnh', 'Thiên Di'], 'Mệnh Tài': ['Mệnh', 'Tài Bạch'], 'Thân Mệnh Tật': ['Mệnh', 'Thân', 'Tật Ách'], 'Thiên Di': ['Thiên Di'], 'Tài Bạch': ['Tài Bạch'], 'Tài Điền': ['Tài Bạch', 'Điền Trạch'],
    'Tài Phúc': ['Tài Bạch', 'Phúc Đức'], 'Tài Quan': ['Tài Bạch', 'Quan Lộc'], 'Quan Lộc': ['Quan Lộc'], 'Phúc Đức': ['Phúc Đức'],
    'Tật Ách': ['Tật Ách'], 'Tật Ách Mệnh': ['Tật Ách', 'Mệnh'], 'Phu Thê': ['Phu Thê'], 'Nô Bộc': ['Nô Bộc'], 'Điền Trạch': ['Điền Trạch'],
}


def ten_engine(khoa):
    """Khoá Hán → tên engine. '禄' = Lộc Tồn hoặc Hóa Lộc; '诸杀' = 6 sát; '四杀' = 4 sát; '魁钺' → Khôi/Việt; nhóm viết tắt → các khoá cơ sở."""
    if isinstance(khoa, (list, tuple)):
        return [t for k in khoa for t in ten_engine(k)]
    if khoa == '禄':
        return ['Lộc Tồn', 'Hóa Lộc']
    if khoa == '诸杀':
        return [D['anhXaSao'][k][0] for k in pt.LUC_SAT]
    if khoa == '四杀':
        return [D['anhXaSao'][k][0] for k in pt.TU_SAT]
    if khoa in pt.NHOM:
        return [t for k in pt.NHOM[khoa] for t in D['anhXaSao'][k]]
    if khoa in pt.MOT_CHU:
        return [t for k in pt.MOT_CHU[khoa] for t in D['anhXaSao'][k]]
    assert khoa in D['anhXaSao'] and D['anhXaSao'][khoa], f'khoá lạ: {khoa}'
    return list(D['anhXaSao'][khoa])


def _ds(khoa):
    return [k for k in (khoa if isinstance(khoa, (list, tuple)) else [khoa])]


def _gop(kq, an=None, chu=False):
    if an:
        kq['an'] = an
    if chu:
        kq['chu'] = True
    return kq


# ─── hàm dựng predicate (k = loại; oracle Python và bản TS cùng diễn theo `k`) ───
_VI = {'trong': 'trong', 'tup': 'tup', 'doi': 'doi', 'ke': 'ke'}


def T(khoa, vi='trong', tat_ca=False, an=None, chu=False, toiThieu=None):
    """Nhóm sao (một trong; tat_ca=True = đủ tất cả; toiThieu=n = ít nhất n sao) ở: cung đang xét (trong) / tam phương tứ chính (tup) /
    cung đối (doi) / một trong hai cung kề (ke)."""
    ds = [ten_engine(k) for k in _ds(khoa)]
    kq = {'k': _VI[vi], 'sao': [t for x in ds for t in x], '_k': _ds(khoa)}
    if tat_ca:
        kq['tatCa'] = True
    if toiThieu:
        kq['toiThieu'] = toiThieu
    return _gop(kq, an, chu)


def TT(*khoa, vi='trong', an=None, chu=False):
    """Các khoá phải CÙNG có mặt (đủ tất cả)."""
    return T(list(khoa), vi=vi, tat_ca=True, an=an, chu=chu)


def TAT_CA(*ds_dk, nhan=None):
    return {'k': 'tatCa', 'ds': list(ds_dk), **({'nhan': list(nhan)} if nhan else {})}


def BAT_KY(*ds_dk, nhan=None):
    kq = {'k': 'batKy', 'ds': list(ds_dk)}
    if nhan:
        kq['nhan'] = list(nhan)
    return kq


def K(*ds_dk):
    """PHỦ ĐỊNH: điều kiện trong ds phải SAI (nhiều điều kiện = phải sai mọi điều kiện)."""
    return {'k': 'khong', 'ds': list(ds_dk)}


def CHI(chuoi_han, an=None, chu=False):
    return _gop({'k': 'chi', 'chi': [CHI_VI[CHI_HAN.index(c)] for c in chuoi_han.replace('戍', '戌')]}, an, chu)


def GIO(chuoi_han, an=None):
    """Địa chi GIỜ SINH thuộc danh sách (đợt 9: '卯酉' = sinh giờ Mão hoặc Dậu — câu "时逢卯酉")."""
    return _gop({'k': 'chiGioSinh', 'chi': [CHI_VI[CHI_HAN.index(c)] for c in chuoi_han]}, an)


def KHONG_VONG(loai, an=None, chu=False):
    """Đợt 9 — 空亡 tại cung đang xét: triet (截路空亡 theo can năm) · tuan (旬空 theo tuần năm sinh) · caHai (một trong hai).
    Nguồn: 《全書》卷二 安截路空亡诀 / 安旬中空亡诀 (论本生年); 《捷览》"截路最紧，旬空次之"; 注 马遇空亡 kể cả 截空 lẫn 旬空."""
    assert loai in ('triet', 'tuan', 'caHai')
    return _gop({'k': 'khongVong', 'loai': loai}, an, chu)


def NGAY_DEM(loai, an=None, chu=False):
    """Đợt 9 — 昼生 / 夜生: ngay = sinh giờ Mão–Thân, dem = sinh giờ Dậu–Dần (《紫微斗數》續道藏本 "自卯至申六時爲陽爲晝，自酉至寅六時爲陰爲夜")."""
    assert loai in ('ngay', 'dem')
    return _gop({'k': 'ngayDem', 'loai': loai}, an, chu)


def VONG_NAP_AM(*ten, an=None):
    """Đợt 9 — vòng 12 giai đoạn theo NGŨ HÀNH NẠP ÂM năm sinh tại cung đang xét có giai đoạn thuộc danh sách ('Mộ', 'Tuyệt'…)."""
    return _gop({'k': 'vongNapAm', 'ten': list(ten)}, an)


def LUC_HOP(khoa, an=None):
    """Đợt 9 — nhóm sao ở cung LỤC HỢP với cung đang xét (Tý–Sửu, Dần–Hợi, Mão–Tuất, Thìn–Dậu, Tỵ–Thân, Ngọ–Mùi — data/rules/tuong-tac-chi.json).
    《捷览》注 明禄暗禄: "寅与亥合之谓也"; 注 科明禄暗: "天禄居寅，则寅与亥合"."""
    return _gop({'k': 'lucHop', 'sao': ten_engine(khoa), '_k': _ds(khoa)}, an)


def LA_CUNG(*cung, an=None):
    """Đợt 9 — cung đang xét LÀ một trong các cung đích danh của lá số (捷览 注: "与财帛同度，为财库。与官禄同，为官库…迁移同，为破库")."""
    assert cung and all(c in (*CUNG_GHEP, 'Thân') for c in cung), cung
    return _gop({'k': 'laCung', 'cung': list(cung)}, an)


def SINH_NAP_AM(an=None):
    """Đợt 9 — sao ở cung đang xét có ngũ hành SINH RA ngũ hành nạp âm của năm sinh (绝处逢生: "得金星在巳生水不绝"; 捷览 "余仿此")."""
    return _gop({'k': 'saoSinhNapAm'}, an)


def SAO_GIAI_DOAN(khoa, giai_doan, an=None):
    """Đợt 9 — sao ở cung đang xét, tại đúng cung là đất <giai đoạn> của NGŨ HÀNH CỦA SAO ấy (杀临绝地: 七杀 hành Kim, 绝 ở Dần)."""
    return _gop({'k': 'saoGiaiDoan', 'sao': ten_engine(khoa), '_k': _ds(khoa), 'giaiDoan': giai_doan}, an)


def SCV(khoa, chuoi_han=None, vi='tup', khong_vong=None, an=None):
    """Đợt 9 — nhóm sao ở vị trí vi của cung đang xét (trong = cùng cung · tup = tam phương tứ chính · doi = cung đối · ke = kề), đứng tại chi ∈ chuỗi
    (bỏ trống = mọi chi) và, nếu đòi, ở cung 空亡 (khong_vong: triet | tuan | caHai). Dùng cho 日月反背 ở tam phương, 禄马空亡 của hạn."""
    assert vi in ('trong', 'tup', 'doi', 'ke') and khong_vong in (None, 'triet', 'tuan', 'caHai')
    kq = {'k': 'saoChiVi', 'sao': ten_engine(khoa), '_k': _ds(khoa)}
    if vi != 'trong':
        kq['vi'] = vi
    if chuoi_han:
        kq['chi'] = [CHI_VI[CHI_HAN.index(c)] for c in chuoi_han.replace('戍', '戌')]
    if khong_vong:
        kq['khongVong'] = khong_vong
    return _gop(kq, an)


def CHISINH(chuoi_han, an=None):
    """Chi NĂM SINH thuộc danh sách ('申子辰人' = sinh năm Thân/Tý/Thìn)."""
    return _gop({'k': 'chiNamSinh', 'chi': [CHI_VI[CHI_HAN.index(c)] for c in chuoi_han]}, an, True)


def CAN(chuoi_han, an=None, chu=False):
    return _gop({'k': 'can', 'can': [CAN_VI[CAN_HAN.index(c)] for c in chuoi_han]}, an, chu)


def GT(g):
    return {'k': 'gioiTinh', 'g': g}


def DS(cac_muc_han, khoa, an=None):
    """Độ sáng: mọi sao của nhóm CÓ MẶT ở cung phải đạt MỘT trong các mức nêu ('庙旺' → Miếu/Vượng; '陷' → Hãm/Bất)."""
    muc = [m for c in cac_muc_han for m in DO_SANG[c]]
    return _gop({'k': 'doSang', 'sao': ten_engine(khoa), 'muc': list(dict.fromkeys(muc)), '_k': _ds(khoa)}, an)


def GIAP(nhom_a, nhom_b=None, an=None):
    """Hai nhóm ở hai cung kề (mỗi bên một). Một nhóm → cùng một nhóm ở cả hai bên."""
    b = nhom_a if nhom_b is None else nhom_b
    return _gop({'k': 'giap', 'sao': [ten_engine(nhom_a), ten_engine(b)], '_k': _ds(nhom_a) + _ds(b)}, an)


def DONTHU(khoa):
    return {'k': 'donThu', 'sao': ten_engine(khoa), '_k': _ds(khoa)}


def MOT_NHOM(khoa, an=None, vi='trong'):
    """ĐÚNG MỘT sao của nhóm có mặt (vd 'đơn thủ': chỉ Tả hoặc Hữu) — ở cung đang xét (trong) hoặc tam phương tứ chính (tup)."""
    assert vi in ('trong', 'tup')
    return _gop({'k': 'motNhom', 'sao': ten_engine(khoa), '_k': _ds(khoa), **({'vi': vi} if vi != 'trong' else {})}, an)


def LOAI(loai, vi='trong', an=None, chu=False):
    """Loại sao: cat (cát tinh theo chú sách) · sat4 (Kình Đà Hỏa Linh) · sat6 (+ Kiếp Không) · hoaKy (Hóa Kỵ) · hung (sat6 + Hóa Kỵ) ·
    hoaCat (Lộc Quyền Khoa) · chinhTinh (14 chính tinh) · catPhu (đợt 9: cát tinh PHÒ TÁ = Tả Hữu Xương Khúc Khôi Việt + hóa Lộc Quyền Khoa —
    dùng cho "吉曜/吉" của những câu mà đọc rộng thành `cat` thì không bao giờ đúng: xem chungMinh trong bảng luật)."""
    assert loai in ('cat', 'sat4', 'sat6', 'hoaKy', 'hung', 'hoaCat', 'chinhTinh', 'catPhu') and vi in ('trong', 'tup')
    return _gop({'k': 'loaiSao', 'loai': loai, 'vi': vi}, an, chu)


def VONG(vong, ten, an=None):
    """Vòng 12 cung tại cung đang xét: truongSinh (Trường Sinh…) · bacSi (Lực Sĩ, Tướng Quân…) · thaiTue · tuongTinh."""
    return _gop({'k': 'vong', 'vong': vong, 'ten': ten if isinstance(ten, list) else [ten]}, an)


def CHIVI(vi, chuoi_han, an=None, chu=False):
    """Ràng buộc địa chi của một vị trí khác: doi (cung đối) · ke (một trong hai cung kề) · tup (tam phương tứ chính)."""
    return _gop({'k': 'chiVi', 'vi': vi, 'chi': [CHI_VI[CHI_HAN.index(c)] for c in chuoi_han]}, an, chu)


def TAI(cung, khoa, an=None, chi=None, vi=None):
    """Nhóm sao ở một cung ĐÍCH DANH của lá số (Mệnh, Thân, Thiên Di… — tuyệt đối, không tính từ cung đang xét);
    chi = địa chi bắt buộc của cung ấy; vi = vị trí bắt buộc của cung ấy so với cung đang xét (tup = trong tam phương tứ chính, doi = cung đối)."""
    kq = {'k': 'taiCung', 'cung': cung, 'sao': ten_engine(khoa), '_k': _ds(khoa)}
    if chi:
        kq['chi'] = [CHI_VI[CHI_HAN.index(c)] for c in chi.replace('戍', '戌')]
    if vi:
        assert vi in ('tup', 'doi')
        kq['vi'] = vi
    return _gop(kq, an)


def TAI_LOAI(cung, loai):
    """Loại sao ở một cung đích danh của lá số."""
    return {'k': 'taiLoai', 'cung': cung, 'loai': loai}


# ─── lưu niên / hạn ───
def LUVONG(ten, an=None):
    """Sao vòng Thái Tuế của NĂM LƯU đến cung đang xét (Bạch Hổ, Quan Phù, Thái Tuế…)."""
    return _gop({'k': 'luuVong', 'ten': ten}, an)


def LUDIEU(ten, an=None):
    """Lưu diệu của năm lưu ở cung đang xét (Lưu Kình, Lưu Đà…)."""
    return _gop({'k': 'luuDieu', 'ten': ten}, an)


def LUUHOA(hoa):
    """Sao ở cung đang xét mang lưu hóa của năm (Lộc/Quyền/Khoa/Kỵ)."""
    return {'k': 'luuHoa', 'hoa': hoa}


def LUUCUNG(ten):
    return {'k': 'laLuuCung', 'ten': ten}


def HAN_TAI_GOC():
    return {'k': 'hanTaiGoc'}


def TIEU_HAN_TAI_GOC():
    return {'k': 'tieuHanTaiGoc'}


# ═══════════ kiểm phủ từng chữ của câu ═══════════
def _span_token(cau):
    """[(bắt đầu, kết thúc, loai, chuỗi, khoá)] của từng token sao/can/chi trong câu, theo đúng tach_token."""
    vi = []
    pos = 0
    for loai, chu, khoa in pt.tach_token(cau):
        if chu == '':
            if pos < len(cau) and cau[pos] in '星宿':
                pos += 1
            continue
        assert cau.startswith(chu, pos), (cau, chu, pos)
        if loai in ('sao', 'can', 'chi'):
            vi.append((pos, pos + len(chu), loai, chu, list(khoa or [])))
        pos += len(chu)
    assert pos == len(cau), (cau, pos)
    return vi


def _tach_tu(run):
    """Chia một đoạn chữ còn lại thành các từ thuộc bảng TU; trả về danh sách từ hoặc None."""
    n = len(run)
    best = [None] * (n + 1)
    best[0] = []
    for i in range(n):
        if best[i] is None:
            continue
        for t in sorted(TU, key=len, reverse=True):
            if run.startswith(t, i) and best[i + len(t)] is None:
                best[i + len(t)] = best[i] + [t]
    return best[n]


def _danh(da_danh, cau, s, ghi_chu):
    """Đánh dấu các chữ của một chuỗi con (lần xuất hiện chưa được đánh đầu tiên)."""
    for m in re.finditer(re.escape(s), cau):
        if not any(da_danh[m.start():m.start() + len(s)]):
            for i in range(m.start(), m.start() + len(s)):
                da_danh[i] = True
            return
    raise AssertionError(f'{ghi_chu} "{s}" không thấy (hoặc trùng chỗ đã gán) trong câu: {cau}')


def _mo_rong(dk):
    """Mọi predicate lá (k không phải tatCa/batKy/khong)."""
    if dk['k'] in ('tatCa', 'batKy', 'khong'):
        return [y for x in dk['ds'] for y in _mo_rong(x)]
    return [dk]


def kiem_phu(luat, cau):
    """Kiểm luật phủ hết câu. Ném AssertionError kèm chi tiết nếu sót chữ, thiếu predicate cho một từ, hoặc bỏ sót token."""
    da_danh = [False] * len(cau)
    tokens = _span_token(cau)
    for a, b, _l, _c, _k in tokens:
        for i in range(a, b):
            da_danh[i] = True
    for s in luat.get('bo', []):              # chữ parser nhận nhầm thành sao → trả lại cho phần kết luận
        for m in re.finditer(re.escape(s), cau):
            if any(da_danh[m.start():m.start() + len(s)]):
                for i in range(m.start(), m.start() + len(s)):
                    da_danh[i] = False
    for s in luat['kl']:
        _danh(da_danh, cau, s, 'kl')
    ds_dk = luat.get('dk', [])
    bt = luat.get('bt', [])
    for dk in [y for x in bt for y in x['dk']] + ds_dk:
        for dk_l in _mo_rong(dk):
            for s in (dk_l['an'] if isinstance(dk_l.get('an'), list) else ([dk_l['an']] if isinstance(dk_l.get('an'), str) else [])):
                _danh(da_danh, cau, s, 'an')
    con = []
    for i, ch in enumerate(cau):
        if not da_danh[i] and ch not in '，。；：、 ':
            con.append((i, ch))
    doan, dang = [], []
    for i, ch in con:
        if dang and i != dang[-1][0] + 1:
            doan.append(dang)
            dang = []
        dang.append((i, ch))
    if dang:
        doan.append(dang)
    cac_tu = []
    for d in doan:
        run = ''.join(c for _, c in d)
        tach = _tach_tu(run)
        assert tach is not None, f'CHỮ SÓT "{run}" chưa được gán (kl / token / từ điều kiện): {cau}'
        cac_tu += tach
    # ── từ điều kiện ↔ predicate ──
    loai_dk = [x['k'] for x in ds_dk] + [dk['k'] for x in ds_dk for dk in _mo_rong(x)]
    loai_bt = [y['k'] for x in bt for y in x['dk']] + [dk['k'] for x in bt for y in x['dk'] for dk in _mo_rong(y)]
    for t in dict.fromkeys(cac_tu):
        yeu = TU[t]
        if yeu is None:
            continue
        la = [dk for x in ds_dk for dk in _mo_rong(x)]
        if yeu == 'trong2':
            # "X 同 Y": luật phải ghép ≥ 2 điều kiện (hoặc một điều kiện "đủ tất cả" / đơn thủ / giáp)
            ok = (len(la) >= 2 or any(dk.get('tatCa') or dk.get('toiThieu', 0) >= 2 for dk in la) or any(dk['k'] in ('donThu', 'motNhom', 'giap') for dk in la)
                  # "X 同宫" = X cùng cung [tên trong câu]: luật nêu đích danh cung và chỉ có điều kiện cùng cung
                  or (luat.get('cung') not in (None, ['MỌI']) and bool(la) and all(dk['k'] in ('trong', 'donThu', 'motNhom') for dk in la)))
        elif yeu == 'tup':
            ok = any(k in loai_dk for k in ('tup', 'doi', 'loaiSao', 'khong', 'chiVi', 'luuVong', 'luuDieu', 'luuHoa', 'vong',
                                        # đợt 9: gặp một trạng thái CÓ NGUỒN tại cung (không phải sao): 空亡 · ngày/đêm · vòng nạp âm · lục hợp · ngũ hành sao
                                        'khongVong', 'ngayDem', 'vongNapAm', 'lucHop', 'saoSinhNapAm', 'saoGiaiDoan')) or any(dk.get('vi') == 'tup' for dk in la)
        elif yeu == 'giap':
            ok = 'giap' in loai_dk
        elif yeu == 'khong':
            ok = 'khong' in loai_dk
        elif yeu == 'doSang':
            ok = 'doSang' in loai_dk
        elif yeu == 'gioiTinh':
            ok = 'gioiTinh' in loai_dk or 'gioiTinh' in loai_bt
        elif yeu == 'loaiSao':
            ok = {'loaiSao', 'taiLoai'} & set(loai_dk + loai_bt) != set()
        elif yeu == 'cung':
            # '命身'/'身命' = Mệnh HOẶC Thân: với MỖI từ, luật phải xét ở một trong các cung của từ, hoặc có predicate đích danh cung ấy (taiCung/taiLoai)
            abs_ = {dk['cung'] for dk in la if dk['k'] in ('taiCung', 'taiLoai')}
            ok = bool(luat.get('cung')) and all(set(CUNG_CUA_TU[t2]) & (set(luat['cung']) | abs_) for t2 in dict.fromkeys(cac_tu) if TU[t2] == 'cung')
        elif yeu == 'khongVong':
            ok = 'khongVong' in loai_dk
        elif yeu == 'ngayDem':
            ok = 'ngayDem' in loai_dk or 'ngayDem' in loai_bt
        elif yeu == 'nguCanh':
            ok = luat.get('nguCanh') in ('han', 'luu')
        elif yeu == 'vong':
            ok = 'vong' in loai_dk or 'vong' in loai_bt
        else:
            ok = True
        assert ok, f'từ "{t}" cần {yeu} nhưng luật không có: {cau} → {luat}'
    # ── mọi token phải được predicate nhắc tới ──
    def _ten(dk):
        return [t for g in dk.get('sao', []) for t in (g if isinstance(g, list) else [g])]


    da_nhac = {t for x in ds_dk + [y for xx in bt for y in xx['dk']] for dk in _mo_rong(x) for t in _ten(dk)}
    da_nhac_k = {t for x in ds_dk + [y for xx in bt for y in xx['dk']] for dk in _mo_rong(x) for t in dk.get('_k', [])}
    bo = ''.join(luat.get('bo', []))
    theo_chu = dict(luat.get('theoChu', []))          # token mà CHÚ CỦA SÁCH định nghĩa khác parser (vd '杀凑' → 羊铃空劫); giá trị 'BO' = token không áp (đợt 9)
    for a, b, loai, chu, khoa in tokens:
        if chu in bo or (loai == 'chi' and any(c in bo for c in chu)) or (loai == 'can' and any(c in bo for c in chu)):
            continue
        if loai == 'sao' and theo_chu.get(chu) == 'BO':
            continue        # đợt 9: token KHÔNG ÁP — câu nêu cấu hình sao không thể xảy ra theo phép an sao / bản khác chép khác; luật theo chú, lý do trong ghiChu
        if loai == 'sao':
            thieu = [t for k in khoa for t in (theo_chu.get(chu) or pt.NHOM.get(k) or pt.MOT_CHU.get(k) or [k]) for t in ten_engine(t) if t not in da_nhac]
        else:
            key = 'chi' if loai == 'chi' else 'can'
            da_nhac_x = {y for x in ds_dk + [y for xx in bt for y in xx['dk']] for dk in _mo_rong(x) for y in dk.get(key, [])}
            cac = [CAN_VI[CAN_HAN.index(c)] if key == 'can' else CHI_VI[CHI_HAN.index(c)] for c in chu if c in (CAN_HAN if key == 'can' else CHI_HAN)]
            thieu = [] if any(c in da_nhac_x for c in cac) else [chu]
        assert not thieu, f'token "{chu}" ({loai}) không được predicate nào của luật nhắc tới ({thieu}): {cau}'
    return cac_tu


# ═══════════ áp dụng vào data ═══════════
def _goi_dk(dk):
    """Bỏ trường chỉ dùng để kiểm (an, _k)."""
    kq = {k: v for k, v in dk.items() if k not in ('an', '_k')}
    if 'ds' in kq:
        kq['ds'] = [_goi_dk(x) for x in kq['ds']]
    return kq


def ap_dung(ds, LUAT):
    """Gán x['phanTich']['luat']. Trả về dict đếm. Ném AssertionError nếu bảng luật thiếu/thừa câu hoặc kiểm phủ lỗi."""
    dem = {'coLuat': 0, 'khongDo': 0, 'donGian': 0, 'han': 0, 'luu': 0}
    theo_tien_to = {}
    for khoi in dict.fromkeys(x['tenKhoi'] for x in ds if x['nhom'] == 'G.toHop'):
        tien_to = [t for t in LUAT if khoi.startswith(t)]
        assert len(tien_to) == 1, ('tiền tố khoối phải khớp đúng 1 bảng luật', khoi, tien_to)
        theo_tien_to[khoi] = tien_to[0]
    assert set(theo_tien_to.values()) == set(LUAT), ('bảng luật có khoối không nằm trong data', set(LUAT) - set(theo_tien_to.values()))
    for khoi, tien_to in theo_tien_to.items():
        doan = [x for x in ds if x['nhom'] == 'G.toHop' and x['tenKhoi'] == khoi and x['phanTich']['loai'] == 'cau']
        ds_luat = LUAT[tien_to]
        assert len(ds_luat) == len(doan), f'khoối {khoi[:12]}… có {len(doan)} câu nhưng bảng luật ghi {len(ds_luat)} dòng'
        for x, luat in zip(doan, ds_luat):
            if luat.get('donGian'):
                assert x['phanTich'].get('donGian'), (x['id'], 'bảng ghi donGian nhưng parser không xếp đơn giản')
                dem['donGian'] += 1
                continue
            ngu = luat.get('nguCanh')
            if luat.get('nd'):
                dem['khongDo'] += 1
                x['phanTich']['luat'] = {'nd': luat['nd'], 'nguCanh': ngu, 'kl': '|'.join(luat.get('kl', []))}
                if luat.get('chungMinh'):
                    x['phanTich']['luat']['chungMinh'] = luat['chungMinh']
                continue
            luat = dict(luat)
            luat['cung'] = CUNG_GHEP[luat['cung']] if luat.get('cung') != 'MỌI' else ['MỌI']
            luat.setdefault('nguCanh', None)
            luat.setdefault('dk', [])
            luat.setdefault('bt', [])
            if luat.get('vong'):                       # câu nhiều vế, mỗi vế một kết luận: mọi predicate cùng tham gia kiểm phủ
                assert not luat['dk'], 'luật có vong thì không có dk riêng'
                luat['dk'] = [y for v in luat['vong'] for y in v['dk']]
            kiem_phu(luat, x['phanTich']['cau'].replace('戍', '戌'))
            x['phanTich']['luat'] = {
                'cung': luat['cung'], 'nguCanh': ngu, 'dk': [_goi_dk(y) for y in luat['dk']],
                'bt': [{'moTa': y['moTa'], 'dk': [_goi_dk(z) for z in y['dk']]} for y in luat['bt']],
                'kl': '|'.join(k for k in luat['kl'] if k not in luat.get('klThem', [])),
            }
            if luat.get('vong'):
                # vế có klChu: kết luận lấy từ CHÚ của sách (không nằm trong câu) → ghi thay cho kl, kèm cờ để engine/audit biết
                x['phanTich']['luat']['vong'] = [
                    {'kl': ([v['klChu']] if v.get('klChu') else v['kl']), 'dk': [_goi_dk(y) for y in v['dk']], **({'nhan': v['nhan']} if v.get('nhan') else {}), **({'klChu': True} if v.get('klChu') else {})}
                    for v in luat['vong']]
            if luat.get('ghiChu'):
                x['phanTich']['luat']['ghiChu'] = luat['ghiChu']
            if luat.get('chungMinh'):
                x['phanTich']['luat']['chungMinh'] = luat['chungMinh']
            dem['coLuat'] += 1
            if ngu:
                dem[ngu] += 1
    return dem


if __name__ == '__main__':
    r = json.load(open(os.path.join(GOC, 'docs', 'tham-khao', 'tu-vi-luan-co-thu-dot7.json'), encoding='utf-8'))
    ds = [x for x in r['doan'] if x['nhom'] == 'G.toHop']
    bang = _nap('bang_dot7', 'tu-vi-luan-dot7-tohop-bang.py')
    pt.phan_tich([x for x in r['doan']])
    print(ap_dung(r['doan'], bang.LUAT))

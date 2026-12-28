#!/usr/bin/env python3
"""Đợt 7 — BẢNG CÁCH CỤC có cấu trúc + sinh data JSON cho engine (phiên chính GLM-5.4 viết, 28/12/2026).

Mỗi cách của 卷一 (定富局/定贵局/定贫贱局/定杂局 + 论…格) được diễn thành DANH SÁCH ĐIỀU KIỆN cơ học theo đúng câu
định nghĩa của sách; cách nào sách không cho định nghĩa kiểm được ("见前批注" mà bản Wikisource không có chú thích, định nghĩa
dùng Không Vong mà engine không tính, cách của đại hạn…) thì ghi `khongDo` với lý do — engine không đoán.

Điều kiện (mỗi điều kiện phải đúng; `cung` = cung chính được xét, có thể nhiều cung khi sách nói "…宫亦然"):
  {'k': 'trong',  'sao': [tên engine…]}            — cung chính có ÍT NHẤT MỘT sao trong danh sách ('tatCa': True → đủ mọi sao)
  {'k': 'donThu', 'sao': [S]}                        — S là chính tinh DUY NHẤT ở cung chính
  {'k': 'giap',   'sao': [[A…], [B…]]}               — hai nhóm sao nằm ở HAI CUNG KỀ hai bên cung chính (mỗi bên một nhóm, bất kỳ sao nào trong nhóm)
  {'k': 'tup',    'sao': [A, B]}                     — mỗi sao trong danh sách có ở tam phương tứ chính của cung chính ('tatCa': True)
                                                     hoặc ít nhất một sao ('tatCa': False)
  {'k': 'doi',    'sao': [A]}                        — A ở cung ĐỐI của cung chính
  {'k': 'chi',    'chi': [chi engine…]}              — cung chính đứng ở một chi trong danh sách
  {'k': 'doSang', 'sao': [A, B], 'muc': ['Miếu','Vượng']} — mỗi sao (phải ở cung chính) có độ sáng thuộc muc
  {'k': 'laThan'}                                    — cung chính là Thân cung
Tên sao 'Hóa Lộc'/'Hóa Quyền'/'Hóa Khoa'/'Hóa Kỵ' = sao đang mang hóa ấy.
"""
import json
import os

GOC = '/Users/tanle/Projects/tu-binh'
TK = os.path.join(GOC, 'docs', 'tham-khao')

_L = ['Lộc Tồn', 'Hóa Lộc']  # chữ 禄 của sách: Lộc Tồn hoặc Hóa Lộc


def _trong(*sao, tat_ca=False):
    return {'k': 'trong', 'sao': list(sao), **({'tatCa': True} if tat_ca else {})}


def _giap(*sao):
    """Hai nhóm: mỗi nhóm = danh sách tên (bất kỳ sao nào trong nhóm). Truyền 2 chuỗi = mỗi bên một sao."""
    assert len(sao) == 2
    return {'k': 'giap', 'sao': [[x] if isinstance(x, str) else list(x) for x in sao]}


def _tup(*sao, tat_ca=True):
    return {'k': 'tup', 'sao': list(sao), 'tatCa': tat_ca}


def _chi(*chi):
    return {'k': 'chi', 'chi': list(chi)}


def _sang(muc, *sao):
    return {'k': 'doSang', 'sao': list(sao), 'muc': list(muc)}


# ═════════════════ BẢNG CÁCH CỤC (id đoạn trong data đợt 7) ═════════════════
CACH = {
    # ── 定富局 ──
    'kc_phu_01': {'tenViet': 'Tài Ấm giáp Ấn', 'cung': ['Mệnh', 'Điền Trạch'], 'dk': [_trong('Thiên Tướng'), _giap('Vũ Khúc', 'Thiên Lương')]},
    'kc_phu_02': {'tenViet': 'Nhật Nguyệt giáp Tài', 'cung': ['Mệnh', 'Tài Bạch'], 'dk': [_trong('Vũ Khúc'), _giap('Thái Dương', 'Thái Âm')]},
    'kc_phu_03': {'tenViet': 'Tài Lộc giáp Mã', 'cung': ['Mệnh'], 'dk': [_trong('Thiên Mã'), _giap(['Vũ Khúc'], _L)],
                  'them': '逢生旺尤妙 (gặp trường sinh/vượng càng tốt) — engine không kiểm.'},
    'kc_phu_04': {'tenViet': 'Ấn Ấm củng Thân', 'cung': ['Điền Trạch'], 'dk': [{'k': 'laThan'}, _tup('Thiên Lương', 'Thiên Tướng')],
                  'khongKiem': ['Không Vong (勿坐空亡): engine không tính Không Vong']},
    'kc_phu_05': {'tenViet': 'Nhật Nguyệt chiếu Bích', 'cung': ['Điền Trạch'], 'dk': [_trong('Thái Dương', 'Thái Âm', tat_ca=True)],
                  'them': '喜居墓库 (mừng ở mộ khố) — engine không kiểm.'},
    'kc_phu_06': {'tenViet': 'Kim Xán Quang Huy', 'cung': ['Mệnh'], 'dk': [{'k': 'donThu', 'sao': ['Thái Dương']}, _chi('Ngọ')]},
    # ── 定贵局 ──
    'kc_quy_01': {'tenViet': 'Nhật Nguyệt giáp Mệnh', 'cung': ['Mệnh'], 'dk': [_giap('Thái Dương', 'Thái Âm')],
                  'khongKiem': ['Không Vong (不坐空亡)', '本宫有吉星: sách không định nghĩa bộ cát tinh']},
    'kc_quy_02': {'tenViet': 'Nhật xuất Phù Tang', 'cung': ['Mệnh', 'Quan Lộc'], 'dk': [_trong('Thái Dương'), _chi('Mão')]},
    'kc_quy_03': {'tenViet': 'Nguyệt lạc Hợi cung', 'cung': ['Mệnh'], 'dk': [_trong('Thái Âm'), _chi('Hợi')]},
    'kc_quy_04': {'tenViet': 'Nguyệt sinh Thương Hải', 'cung': ['Điền Trạch'], 'dk': [_trong('Thái Âm'), _chi('Tý')]},
    'kc_quy_05': {'tenViet': 'Phụ Bật củng Chủ', 'cung': ['Mệnh'], 'dk': [_trong('Tử Vi'), _tup('Tả Phụ', 'Hữu Bật')],
                  'them': '夹之亦然 (hai sao giáp hai bên cũng tính) — engine chỉ kiểm tam phương tứ chính.'},
    'kc_quy_06': {'tenViet': 'Quân Thần khánh hội', 'cung': ['Mệnh'], 'dk': [_trong('Tử Vi', 'Tả Phụ', 'Hữu Bật', tat_ca=True)],
                  'them': '更会相武阴 (hội thêm Thiên Tướng, Vũ Khúc, Thái Âm càng hay) — engine không kiểm.'},
    'kc_quy_07': {'tenViet': 'Tài Ấn giáp Lộc', 'cung': ['Mệnh', 'Tài Bạch'], 'dk': [_trong(*_L), _giap('Thiên Lương', 'Thiên Tướng')]},
    'kc_quy_09': {'tenViet': 'Tọa quý hướng quý', 'cung': ['Mệnh'], 'dk': [_trong('Thiên Khôi', 'Thiên Việt'), _tup('Thiên Khôi', 'Thiên Việt')]},
    'kc_quy_15': {'tenViet': 'Hình Tù giáp Ấn', 'cung': ['Mệnh', 'Thân'],
                  'dk': [_trong('Thiên Hình', 'Liêm Trinh', tat_ca=True)]},
    'kc_quy_17': {'tenViet': 'Tham Hỏa tương phùng', 'cung': ['Mệnh'],
                  'dk': [_trong('Tham Lang', 'Hỏa Tinh', tat_ca=True), _sang(['Miếu', 'Vượng'], 'Tham Lang', 'Hỏa Tinh')]},
    'kc_quy_18': {'tenViet': 'Vũ Khúc thủ viên', 'cung': ['Mệnh'], 'dk': [_trong('Vũ Khúc'), _chi('Mão')]},
    'kc_quy_22': {'tenViet': 'Quyền Lộc sinh phùng', 'cung': ['Mệnh'],
                  'dk': [_trong('Hóa Quyền', 'Hóa Lộc', tat_ca=True), _sang(['Miếu', 'Vượng'], 'Hóa Quyền', 'Hóa Lộc')]},
    'kc_quy_23': {'tenViet': 'Kình Dương nhập miếu', 'cung': ['Mệnh'], 'dk': [_trong('Kình Dương'), _chi('Thìn', 'Tuất', 'Sửu', 'Mùi')],
                  'them': '遇吉 (gặp cát) — engine không kiểm.'},
    'kc_quy_27': {'tenViet': 'Kim Dư phù giá', 'cung': ['Mệnh'], 'dk': [_trong('Tử Vi'), _giap('Thái Dương', 'Thái Âm')]},
    # ── 定贫贱局 ──
    'kc_ban_05': {'tenViet': 'Tài dữ Tù cừu', 'cung': ['Mệnh', 'Thân'], 'dk': [_trong('Vũ Khúc', 'Liêm Trinh', tat_ca=True)]},
    'kc_ban_06': {'tenViet': 'Nhất sinh cô bần', 'cung': ['Mệnh'], 'dk': [_trong('Phá Quân'), _sang(['Hãm'], 'Phá Quân')]},
    'kc_ban_07': {'tenViet': 'Quân tử tại dã', 'cung': ['Mệnh', 'Thân'],
                  'dk': [_trong('Kình Dương', 'Đà La', 'Hỏa Tinh', 'Linh Tinh'), _sang(['Hãm'], 'Kình Dương', 'Đà La', 'Hỏa Tinh', 'Linh Tinh')]},
    'kc_ban_08': {'tenViet': 'Lưỡng trùng Hoa Cái', 'cung': ['Mệnh'], 'dk': [_trong('Lộc Tồn', 'Hóa Lộc'), _tup('Địa Không', 'Địa Kiếp')],
                  'them': 'Đọc: Lộc Tồn hoặc Hóa Lộc tọa Mệnh, gặp cả Địa Kiếp lẫn Địa Không (两重 = hai lớp Kiếp-Không).'},
    # ── 论…格 (卷一, có câu định nghĩa hoặc định nghĩa lấy từ câu thơ — ghi ở 'them') ──
    'cg_01': {'tenViet': 'Đối diện triều Đẩu cách', 'cung': ['Mệnh'], 'dk': [_chi('Tý', 'Ngọ'), {'k': 'doi', 'sao': ['Lộc Tồn']}],
              'them': '禄有对面在迁移 (Lộc Tồn ở cung đối, tức Thiên Di) — lấy từ câu thơ.'},
    'cg_02': {'tenViet': 'Khoa Quyền Lộc chủ cách', 'cung': ['Mệnh'], 'dk': [_trong('Hóa Lộc', 'Hóa Quyền', tat_ca=True)],
              'them': 'Không có câu định nghĩa; theo câu thơ 禄权…命中逢 (Lộc và Quyền gặp nhau ở Mệnh). Tiêu đề nêu 科权禄 (thêm Hóa Khoa) — engine theo câu thơ.'},
    'cg_03': {'tenViet': 'Tả Hữu triều viên cách', 'cung': ['Mệnh'], 'dk': [_tup('Tả Phụ', 'Hữu Bật')],
              'them': 'Không có câu định nghĩa; lấy từ câu thơ 若在三方禄位兴.'},
    'cg_04': {'tenViet': 'Kiêm văn võ cách', 'cung': ['Mệnh', 'Thân'], 'dk': [_trong('Văn Khúc', 'Vũ Khúc', tat_ca=True)]},
    'cg_05': {'tenViet': 'Văn tinh triều Mệnh cách', 'cung': ['Mệnh'], 'dk': [_trong('Văn Xương', 'Văn Khúc', tat_ca=True)],
              'them': 'Không có câu định nghĩa; lấy từ câu thơ 文昌文曲…值此.'},
    'cg_06': {'tenViet': 'Thạch trung ẩn ngọc cách', 'cung': ['Mệnh'], 'dk': [_chi('Tý', 'Ngọ'), _trong('Cự Môn')]},
    'cg_07': {'tenViet': 'Tham Lang ngộ Hỏa (Hỏa quý cách)', 'cung': ['Mệnh'], 'dk': [_tup('Tham Lang', 'Hỏa Tinh')],
              'them': '三合照身命 — engine lấy tam phương tứ chính của cung Mệnh.'},
}

# cách KHÔNG dò được — lý do ghi nguyên văn
KHONG_DO = {
    **{k: 'Sách chỉ ghi "见前批注"; bản Wikisource không có chú thích ấy.' for k in
       ['kc_quy_11', 'kc_quy_12', 'kc_quy_13', 'kc_quy_14', 'kc_quy_16', 'kc_quy_19', 'kc_quy_20', 'kc_quy_21', 'kc_quy_24', 'kc_quy_25', 'kc_quy_26']},
    'kc_quy_08': 'Định nghĩa 马前有禄印星同宫 không rõ vị trí (mã "trước" là cung nào) — không diễn được.',
    'kc_quy_10': 'Định nghĩa 谓马有刃是也不是居午格 nói mâu thuẫn về cung Ngọ — không diễn được.',
    'kc_ban_01': 'Dùng Không Vong (命坐空亡) — engine không tính Không Vong.',
    'kc_ban_02': 'Dùng Không Vong (禄坐空亡) — engine không tính Không Vong.',
    'kc_ban_03': 'Dùng Không Vong (马落空亡) — engine không tính Không Vong.',
    'kc_ban_04': '日月反背 là khái niệm vị trí chưa được định nghĩa trong data — không diễn được.',
}

# ═════════════ ĐỢT 8 — 定雜局 (卷一 864–871): 8 cách của ĐẠI HẠN, đánh giá tại từng đại hạn (xem cach_han của oracle) ═════════════
# Điều kiện dùng đúng dạng predicate của bảng luật đợt 8 (tu-vi-luan-dot7-tohop-luat.py); thêm một loại riêng của hạn:
#   {'k': 'hanSauTuoi', 'tuoi': 40} — hạn có năm SAU tuổi ấy (tuoiKetThuc > 40); 'vong' = vòng Trường Sinh của cung hạn.
CACH_HAN = {
    'kc_tap_01': {'tenViet': 'Phong Vân tế hội',
                  'dk': [{'k': 'tup', 'sao': list(_L)}, {'k': 'tup', 'sao': ['Thiên Mã']}],   # 二限逢禄马: Lộc Tồn hoặc Hóa Lộc, và Thiên Mã trong tam phương tứ chính của cung hạn
                  'them': '“身命虽弱” (Thân/Mệnh tuy yếu) là vế nhượng bộ — engine không đo mạnh/yếu. “二限” ở đây kiểm ĐẠI HẠN; tiểu hạn theo từng năm lưu.'},
    'kc_tap_04': {'tenViet': 'Y cẩm hoàn hương',
                  'dk': [{'k': 'hanSauTuoi', 'tuoi': 40}, {'k': 'vong', 'vong': 'truongSinh', 'ten': ['Mộ']}],   # 四十后行墓运
                  'them': '“少年不遂” (tuổi trẻ không toại nguyện) là phần mô tả — engine không đo.'},
}
# cách của hạn sách KHÔNG cho tiêu chuẩn cơ học — lý do ghi rõ (engine không tự định nghĩa)
KHONG_DO_HAN = {
    'kc_tap_02': 'Định nghĩa 限破恶星而行吉地 (vượt qua ác tinh mà đi vào đất lành) không có tiêu chuẩn cơ học — engine không tự định nghĩa “đất lành”.',
    'kc_tap_03': 'Dùng Không Vong (禄马空亡) — engine không tính Không Vong.',
    'kc_tap_05': 'Định nghĩa 前限接后限连绵不分 không có tiêu chuẩn cơ học.',
    'kc_tap_06': 'Định nghĩa 一年好一年不好 không có tiêu chuẩn cơ học.',
    'kc_tap_07': '“限前则发限衰不发” — sách không định nghĩa hạn “tiền” / hạn “suy”.',
    'kc_tap_08': '“命衰限好” — sách không định nghĩa Mệnh suy, hạn tốt.',
}


def bang_cach(ds):
    """Kiểm bảng khớp với các đoạn kc_*/cg_* trong data rồi trả về {id: rule} cho cả cách không dò (khongDo: lý do)."""
    ids = {x['id'] for x in ds if x['id'].startswith(('kc_', 'cg_')) and not x['id'].endswith('_t')}
    kq = {}
    for id_ in sorted(ids):
        if id_.startswith('kc_tap_'):          # 定杂局 = cách của đại hạn → xem bang_cach_han
            continue
        if id_ in CACH:
            r = dict(CACH[id_])
            r['id'] = id_
            kq[id_] = r
        else:
            assert id_ in KHONG_DO, f'cách {id_} chưa có trong CACH lẫn KHONG_DO'
            kq[id_] = {'id': id_, 'khongDo': KHONG_DO[id_]}
    assert set(CACH) | set(KHONG_DO) == ids - {i for i in ids if i.startswith('kc_tap_')}, (set(CACH) | set(KHONG_DO) ^ ids)
    return kq


def bang_cach_han(ds):
    """Đợt 8 — 8 cách 定杂局 theo từng đại hạn: {id: rule} (có dk = dò được; khongDo = lý do)."""
    ids = sorted(x['id'] for x in ds if x['id'].startswith('kc_tap_'))
    kq = {}
    for id_ in ids:
        if id_ in CACH_HAN:
            kq[id_] = {'id': id_, **CACH_HAN[id_]}
        else:
            assert id_ in KHONG_DO_HAN, f'cách hạn {id_} chưa có trong CACH_HAN lẫn KHONG_DO_HAN'
            kq[id_] = {'id': id_, 'khongDo': KHONG_DO_HAN[id_]}
    assert set(CACH_HAN) | set(KHONG_DO_HAN) == set(ids), (set(CACH_HAN) | set(KHONG_DO_HAN) ^ set(ids))
    assert [i[-2:] for i in ids] == [f'{n:02d}' for n in range(1, 9)], ids
    return kq


def kiem_khoi(ds):
    """Mỗi tenKhoi của data phải có neo trong KHOI_NEO, và ngược lại."""
    khoi = {x['tenKhoi'] for x in ds if x.get('tenKhoi')}
    assert khoi == set(KHOI_NEO), (khoi ^ set(KHOI_NEO))


MAU_CHU_DE_DOT7 = {
    'menhChiDat': 'Mệnh lập ở cung {chi} — được đất, hợp cách (卷一 十二宫诸星得地合格诀)',
    'menhChiDot': 'Mệnh lập ở cung {chi} — mất đất, phá cách (卷一 十二宫诸星失陷破格诀)',
    'saoOChi': 'Sao {sao} ở cung {chi} ({cung}) — {muc} (卷一)',
    'namChi': 'Lưu niên {nam} ({canChi}, {tuoi} tuổi) — Thái Tuế và tiểu hạn đến cung {chi} ({cung}): {khoi}',
    'cachCuc': 'Cách cục {tenViet} ({ten}) — {muc}: {dinhNghiaViet}',
    'thamKhao': '{muc} ({gioi}) — {tenViet}',
    'toHop': 'Tổ hợp sao {sao} — 论诸星同垣 (卷三)',
    'cachHan': 'Đại hạn {tuoiBatDau}–{tuoiKetThuc} tuổi ({cung}, {chi}) — cách {tenViet} ({ten}): {dinhNghiaViet}',
    'thamKhaoSao': 'Luận về {khoi} — 论诸星同垣 (卷三, tham khảo toàn mục)',
}

KHOI_VIET = {1: 'nhập miếu hóa cát', 2: 'bất nhập miếu hóa hung', 3: 'Thái Tuế sở trị cát hung tinh'}

QUY_UOC_DOT7 = [
    'Đợt 7 dùng các phần CHƯA dùng của 《紫微斗數全書》 (3 bản thảo Wikisource, có revid + sha256): 卷一 十二宫诸星得地合格诀/失陷破格诀, 得地富贵论/失陷贫贱论, 定富局/定贵局/定贫贱局/定杂局, 论…格, 论人…/定富贵贫贱十等论, 斗数骨髓赋/女命骨髓赋; 卷三 论立命行限宫歌 (câu ngũ hành), 论太岁小限星辰庙陷遇十二宫中吉凶, 论诸星同垣. Nguyên văn cắt bằng chương trình; bản dịch là DỊCH THAM KHẢO.',
    'Mọi câu luật được PHÂN TÍCH BẰNG CHƯƠNG TRÌNH trong generator (packages/engine/scripts/tu-vi-luan-dot7-phan-tich.py) thành danh sách khoá sao / can năm sinh / địa chi / phần còn lại (`phanTich` của mỗi đoạn). Engine chỉ đọc kết quả phân tích — không tự đọc câu Hán. Khoá: tên đủ như anhXaSao của đợt 6; "禄" đứng lẻ = Lộc Tồn HOẶC Hóa Lộc; "魁钺" = Thiên Khôi hoặc Thiên Việt; "诸杀" = 6 sát tinh (Kình, Đà, Hỏa, Linh, Kiếp, Không) khi sách nói 加杀/杀曜/凶杀/恶杀; "四杀" = Kình, Đà, Hỏa, Linh (chính sách chú: 四杀羊陀火铃也).',
        'Mệnh: lấy câu "X安命" của 得地合格诀 và 失陷破格诀 theo địa chi của cung Mệnh. Mỗi vế: vị trí từng sao được nhắc (ở Mệnh / tam phương tứ chính của Mệnh kèm tên cung / ngoài tam phương tứ chính kèm tên cung / không có trong lá số); can năm sinh được nhắc so với can năm sinh của lá số. Chỉ đối chiếu để người đọc tự luận, không gắn nhãn khớp/không khớp.',
        'Sao ở chi (得地富贵论/失陷贫贱论): với mỗi cung, một vế được ÁP khi vế nêu đúng địa chi của cung VÀ trong các sao được nhắc có ít nhất một sao đang ở cung ấy; chỉ in các vế áp được, và nếu cung chỉ có một phần số sao của vế thì ghi rõ các sao còn thiếu. Vế kế thừa chi/sao của vế trước (câu thơ nén chữ) được đánh dấu.',
        'Lưu niên: Thái Tuế của năm đến cung nào thì lấy 3 khối của chi ấy trong 论太岁小限…: khối 1 (nhập miếu hóa cát), khối 2 (bất nhập miếu hóa hung), khối 3 (danh sách sao cát/hung của năm). Mỗi vế KHỚP khi cung năm có ít nhất một sao được nhắc VÀ can năm sinh của lá số thuộc danh sách can (vế không nêu sao thì chỉ cần can; không nêu can thì chỉ cần sao); thiếu sao nào thì ghi rõ. Khối 3: báo sao của danh sách cát và danh sách hung đang ở cung năm.',
        'Cách cục: 31 cách có định nghĩa diễn được thành điều kiện cơ học (sao ở cung — một trong hay cả nhóm; sao giáp hai bên = nằm ở hai cung kề, mỗi bên một; tam phương tứ chính; cung đối; địa chi; độ sáng; Thân cung) được dò trên lá số, kết quả khớp/không khớp kèm diễn giải từng điều kiện. Cách ghi ở Mệnh, Thân (身命) chỉ cần MỘT trong hai cung thoả. Điều kiện độ sáng chỉ xét các sao trong danh sách có mặt ở cung. 17 cách khác sách không cho định nghĩa kiểm được ("见前批注" không có trong bản Wikisource, dùng Không Vong mà engine không tính) nên KHÔNG dò và ghi lý do; 8 cách 定杂局 là cách của ĐẠI HẠN, từ đợt 8 đánh giá tại từng đại hạn (xem dưới). Tam phương tứ chính = cung đó + hai cung tam hợp + cung đối.',
        '论诸星同垣: 263 câu có phân tích dạng câu. 21 câu "đơn giản" (chỉ gồm tên sao + động từ + kết luận, không có độ sáng/giới/hạn/cung/động từ vị trí như 夹冲拱朝…, VÀ phần chú của sách không nêu điều kiện nào khác) có từ hai cụm sao trở lên (hoặc một cụm kèm địa chi hoặc can năm sinh) được TỰ GHÉP như đợt 7: cụm đầu câu (một trong các sao của cụm) phải ở cung đang xét, mỗi cụm còn lại phải có ít nhất một sao trong cung đó hoặc tam phương tứ chính; chi và can năm sinh nhắc tới (nếu có) phải khớp. Cụm tắt như 昌曲/左右/羊陀 = "một trong hai"; tên viết đủ như 文昌文曲 = mỗi sao một cụm. Toàn bộ câu của mục sao có trong lá số in ra để tham khảo (câu có luật thì ghi nơi khớp).',
    '斗数骨髓赋 / 女命骨髓赋 (theo giới), 论人…, 十等论, câu ngũ hành: chỉ in ra để tham khảo, kèm đối chiếu "sao được nhắc có ở Mệnh/tam phương tứ chính hay không"; câu ngũ hành đối chiếu ngũ hành của CỤC với địa chi Mệnh theo hướng bát quái (坎 Tý, 离 Ngọ, 震 Mão, 巽 Tỵ–Hợi, 艮 Sửu–Mùi, 兑 Dậu). Engine không lấy câu nào từ các mục này để kết luận.',
    'Đợt 8 — BẢNG LUẬT ĐIỀU KIỆN của 论诸星同垣: 225 câu có điều kiện được diễn thành LUẬT do người lập (đọc từng câu 7 chữ và phần chú của sách — ghi trong phanTich.luat của từng đoạn), còn chương trình KIỂM PHỦ từng chữ của câu: mỗi chữ phải là token sao/can/chi được một điều kiện nhắc tới, phần kết luận được liệt kê tường minh, hoặc từ điều kiện buộc luật phải có đúng loại điều kiện — không câu nào bỏ sót điều kiện mà không ai biết. 17 câu KHÔNG DÒ vì sách không cho định nghĩa kiểm được (sinh ngày hay đêm, 空亡 không rõ là Tuần Không hay Không Vong, 绝地 theo ngũ hành của sao, "见前批注" mà bản in không có chú, chú mâu thuẫn, mộ/bại/tuyệt theo nạp âm mà engine chưa tính) — lý do ghi trong data. Câu nêu tên cung thì luật chỉ xét ở cung ấy (Mệnh/Thân/Thiên Di/Tài Bạch…), câu không nêu thì mọi cung. Khi khớp, engine in từng điều kiện kèm diễn giải và các biến thể ✓/✗.',
    'Ngữ nghĩa điều kiện của bảng luật: trong = sao ở cung đang xét (một trong nhóm; "đủ tất cả" = mọi sao; "ít nhất n" = đủ n sao); tup = trong tam phương tứ chính của cung đang xét (gồm cả cung); đối = ở cung đối; kề = ở một trong hai cung kề; giáp = hai nhóm sao nằm ở hai cung kề, mỗi bên một nhóm; đơn thủ = sao là chính tinh duy nhất ở cung; đúng một = đúng MỘT sao của nhóm có mặt; loại sao = xem danh mục dưới; KHÔNG = mọi điều kiện con đều sai; đủ = mọi điều kiện con đúng; một trong = ít nhất một điều kiện con đúng; can/chi năm sinh = can hoặc chi năm sinh của lá số thuộc danh sách câu nêu; giới tính = giới của lá số; chi vị trí = địa chi của cung đối / một trong hai cung kề / tam phương tứ chính thuộc danh sách; vòng = sao vòng 12 cung (Trường Sinh, Bác Sĩ, Thái Tuế, Tướng Tinh) tại cung; cung đích danh = sao hoặc loại sao ở một cung nêu đích danh của lá số (kèm ràng buộc chi và vị trí so với cung đang xét); vòng Thái Tuế lưu = sao vòng Thái Tuế của năm lưu đến cung; lưu diệu = Lưu Kình/Lưu Đà… của năm lưu ở cung; lưu hóa = sao ở cung mang lưu hóa của năm; lưu cung = cung đang xét là lưu cung nêu tên; hạn tại cung / tiểu hạn tại cung = đại hạn / tiểu hạn của năm lưu đang ở cung. "Hóa Lộc/Quyền/Khoa/Kỵ" = sao đang mang hóa ấy. Độ sáng chỉ xét các sao trong danh sách có mặt ở cung.',
    'Điều kiện bắt buộc so với biến thể: chú của sách nói "方论 / 合格 / 合局 / 入格 / 俱到 / 是也" → điều kiện BẮT BUỘC; chú chỉ mô tả mức độ ("加杀平常", "吉多则美"…) → BIẾN THỂ: engine kiểm và in kèm ✓/✗ nhưng không làm đổi trạng thái khớp. Câu nhiều vế (vd "三夹命凶六夹吉") tách thành các vế: vế nào khớp thì áp kết luận vế ấy.',
    'Danh mục loại sao lấy từ chính 《全書》 (卷三): cát tinh = 15 sao của "六夹" trong mục 命宫 — 紫府 (Tử Vi, Thiên Phủ), 左右 (Tả Phụ, Hữu Bật), 昌曲 (Văn Xương, Văn Khúc), 魁钺 (Thiên Khôi, Thiên Việt), 科权禄 (Hóa Khoa, Hóa Quyền, Hóa Lộc), 日月 (Thái Dương, Thái Âm) — cộng Thiên Tướng ("三方合紫微，天相，天府吉") và Lộc Tồn ("得禄存吉"); tứ sát = Kình Dương, Đà La, Hỏa Tinh, Linh Tinh ("四杀羊陀火铃也"); sát tinh = tứ sát + Địa Kiếp, Địa Không ("杀乃羊铃空劫", "凶杀即羊陀空劫"); hung tinh = sát tinh + Hóa Kỵ; hóa cát = Hóa Lộc, Hóa Quyền, Hóa Khoa; chính tinh = 14 chính tinh. Engine viết cát/hung (吉 → cát, 凶 → hung).',
    'Luật hạn và luật lưu: câu có chữ 限 (hạn) được đánh giá riêng tại MỖI đại hạn (mỗi cung của lá số là một đại hạn 10 năm) và gắn vào đại hạn ấy, không gắn vào luận cung; câu có chữ 岁/流年 (lưu niên) được đánh giá theo từng năm lưu có ngữ cảnh (vòng Thái Tuế, lưu diệu, lưu hóa, lưu cung, đại hạn và tiểu hạn của năm) tại đúng cung của câu.',
    'Đại hạn (đợt 8): (1) các câu có chữ 限 của 论诸星同垣 được đánh giá tại từng đại hạn; (2) 8 cách 定杂局 (卷一) được đánh giá tại TỪNG đại hạn — 2 cách có định nghĩa cơ học: Phong Vân tế hội (二限逢禄马: Lộc Tồn hoặc Hóa Lộc và Thiên Mã ở tam phương tứ chính của cung hạn), Y cẩm hoàn hương (四十后行墓运: hạn có năm sau 40 tuổi và vòng Trường Sinh của cung hạn là Mộ); 6 cách còn lại sách không cho tiêu chuẩn cơ học (破恶星行吉地, 禄马空亡 cần Không Vong, 连绵不分, 一年好一年不好, 限前限衰, 命衰限好) nên KHÔNG dò và ghi lý do. Các vế mô tả (身命虽弱, 少年不遂) engine không đo.',
]


def sinh(ds, nguon, tam_thoi=False):
    kiem_khoi(ds)
    thieu = [x['id'] for x in ds if not x['dich']]
    if thieu and not tam_thoi:
        raise SystemExit(f'CHƯA dịch đủ {len(thieu)} đoạn: {thieu[:12]} …')
    dot6 = json.load(open(os.path.join(GOC, 'packages', 'engine', 'data', 'tu-vi', 'luan-giai.json'), encoding='utf-8'))
    ten_viet = json.load(open(os.path.join(TK, 'tu-vi-luan-ten-viet-dot7.json'), encoding='utf-8'))
    doan = {}
    for x in ds:
        d = {k: x[k] for k in ('nhom', 'ten', 'tenMuc', 'chiNhom', 'chiNam', 'khoi', 'bai', 'loaiCach', 'dinhNghia', 'tenKhoi', 'bienThe', 'nguonTrich', 'dong', 'sha256', 'raw', 'trich', 'dich', 'ghiChu', 'dichGhiChu', 'phanTich') if k in x}
        # tiêu đề tiếng Việt: theo id (tên cách/bài), theo mục, theo khối
        if x['id'] in ten_viet['id']:
            d['tenViet'] = ten_viet['id'][x['id']]
        if x.get('tenMuc') in ten_viet['muc']:
            d['tenMucViet'] = ten_viet['muc'][x['tenMuc']]
        if x.get('tenKhoi') in ten_viet['khoi']:
            d['tenKhoiViet'] = ten_viet['khoi'][x['tenKhoi']]
        assert not any('\u3400' <= c <= '\u9fff' for v in (d.get('tenViet'), d.get('tenMucViet'), d.get('tenKhoiViet')) if v for c in v), x['id']
        doan[x['id']] = d
    # mọi id có tên cách/bài, mọi mục, mọi khối phải có tiêu đề Việt
    thieu_tieu_de = [i for i in doan if (i.startswith(('kc_', 'cg_', 'td_', 'gc_')) and 'tenViet' not in doan[i])] + \
                    [i for i in doan if 'tenMucViet' not in doan[i]] + [i for i in doan if doan[i].get('tenKhoi') and 'tenKhoiViet' not in doan[i]]
    assert not thieu_tieu_de, thieu_tieu_de[:10]
    out = {
        'source': '《紫微斗數全書》 卷一 十二宫诸星得地合格诀 · 失陷破格诀 · 得地富贵论 · 失陷贫贱论 · 定富局/定贵局/定贫贱局/定杂局 · 论…格 · 论人… · 定富贵贫贱十等论 · 斗数骨髓赋 · 女命骨髓赋 · 卷三 论立命行限宫歌 · 论太岁小限星辰庙陷遇十二宫中吉凶 · 论诸星同垣 — '
                  + ' · '.join(f"{v.ten} ({v.url}, revid {v.revid}, bản thảo {v.raw}, truy cập {TRUY_CAP})" for v in nguon.values()),
        'methodFlag': 'DICH-THAM-KHAO',
        'provisional': tam_thoi,
        'note': 'Đợt 7 bổ sung từ các phần chưa dùng của 《全書》. Mỗi đoạn có phanTich = kết quả phân tích câu luật bằng chương trình (khoá sao / can / chi / phần còn lại). '
                'Đợt 8: câu 论诸星同垣 có điều kiện mang phanTich.luat = bảng luật do người lập, đã qua bộ kiểm phủ từng chữ (scripts/tu-vi-luan-dot7-tohop-luat.py). '
                'Engine (src/engine/luan-giai-tu-vi-dot7.ts) chỉ tra theo chi, đối chiếu sự có mặt của sao đã phân tích và đánh giá bảng luật. File nghiên cứu: docs/tham-khao/tu-vi-luan-co-thu-dot7.json.',
        'quyUoc': QUY_UOC_DOT7,
        'nguon': {k: {'ten': v.ten, 'raw': v.raw, 'url': v.url, 'revid': v.revid, 'sha256': v.sha} for k, v in nguon.items()},
        'anhXaSao': dot6['anhXaSao'],
        'anhXaHoa': dot6['anhXaHoa'],
        'anhXaChi': dot6['anhXaChi'],
        'anhXaCung': dot6['anhXaCung'],
        'quaiChi': {'坎': ['Tý'], '离': ['Ngọ'], '震': ['Mão'], '巽': ['Tỵ', 'Hợi'], '艮': ['Sửu', 'Mùi'], '兑': ['Dậu']},
        'mauChuDe': MAU_CHU_DE_DOT7,
        'khoiViet': {str(k): v for k, v in KHOI_VIET.items()},
        'khoiNeo': KHOI_NEO,
        'anhXaCan': ANH_XA_CAN,
        'cachRule': bang_cach(ds),
        'cachHanRule': bang_cach_han(ds),
        'doan': doan,
        'loaiSao': {k: list(v) for k, v in LOAI_SAO.items()},
        'loaiSaoViet': LOAI_SAO_VIET,
        'vongViet': VONG_VIET,
    }
    return out


TRUY_CAP = '28/12/2026'

# ═════════════ ĐỢT 8 — danh mục LOẠI SAO dùng trong bảng luật 论诸星同垣 (tên engine; 'Hóa X' = sao đang mang hóa X) ═════════════
# Căn cứ lấy từ chính 《全書》 (dòng bản thảo 卷三): "六夹是紫府左右昌曲魁钺科权禄日月是也" (631) + "三方合紫微，天相，天府吉" (583)
# + "得禄存吉" (649) → cát tinh; "四杀羊陀火铃也" (302) → tứ sát; "杀乃羊铃空劫" (573), "凶杀即羊陀空劫" → sát tinh.
_CAT = ['Tử Vi', 'Thiên Phủ', 'Thiên Tướng', 'Thái Dương', 'Thái Âm', 'Tả Phụ', 'Hữu Bật', 'Văn Xương', 'Văn Khúc',
        'Thiên Khôi', 'Thiên Việt', 'Lộc Tồn', 'Hóa Lộc', 'Hóa Quyền', 'Hóa Khoa']
_SAT4 = ['Kình Dương', 'Đà La', 'Hỏa Tinh', 'Linh Tinh']
_SAT6 = _SAT4 + ['Địa Kiếp', 'Địa Không']
LOAI_SAO = {
    'cat': _CAT,                 # cát tinh
    'sat4': _SAT4,               # tứ sát
    'sat6': _SAT6,               # sát tinh
    'hoaKy': ['Hóa Kỵ'],         # Hóa Kỵ
    'hung': _SAT6 + ['Hóa Kỵ'],  # hung tinh
    'hoaCat': ['Hóa Lộc', 'Hóa Quyền', 'Hóa Khoa'],  # hóa cát
    'chinhTinh': [],             # 14 chính tinh — theo nhom 'chính tinh' của lá số
}
LOAI_SAO_VIET = {'cat': 'cát tinh', 'sat4': 'tứ sát', 'sat6': 'sát tinh', 'hoaKy': 'Hóa Kỵ', 'hung': 'hung tinh', 'hoaCat': 'hóa cát', 'chinhTinh': 'chính tinh'}
VONG_VIET = {'truongSinh': 'Trường Sinh', 'bacSi': 'Bác Sĩ', 'thaiTue': 'Thái Tuế', 'tuongTinh': 'Tướng Tinh'}

# sao NEO của mỗi mục 论诸星同垣: mục hiện trong "tham khảo theo sao" khi lá số có ít nhất một sao neo ([] = luôn hiện: mục về cung)
KHOI_NEO = {
    '紫微庙丑未午旺寅申卯酉巳亥平子无陷': ['紫微'], '天府庙子丑未寅辰戌旺午酉地卯巳申亥无陷': ['天府'],
    '天相庙子午丑寅申地辰戌巳亥未陷卯酉': ['天相'], '天梁庙子午寅卯辰戌旺丑未地酉陷申巳亥': ['天梁'],
    '天同庙巳亥旺子申陷午': ['天同'], '天机庙子午旺辰酉陷丑未': ['天机'], '太阳庙卯旺寅辰巳午陷子': ['太阳'],
    '太阴庙亥子丑旺寅酉戌陷卯辰巳': ['太阴'], '太阳太阴拱照': ['太阳', '太阴'],
    '文昌庙巳酉丑地申子辰陷寅午戌': ['文昌'], '文曲庙巳酉丑地申子辰陷寅午戌': ['文曲'], '文昌文曲': ['文昌', '文曲'],
    '武曲庙辰戌丑未旺子午平巳亥无失陷': ['武曲'], '贪狠庙辰戌丑未旺子午陷巳亥': ['贪狼'], '廉贞庙寅申利辰戌丑未陷巳亥': ['廉贞'],
    '巨门庙寅申卯酉旺子午巳亥陷辰戌': ['巨门'], '七杀庙辰戌丑未寅申旺子午卯酉平巳亥无陷': ['七杀'], '破军庙子午旺辰戌丑未陷卯酉': ['破军'],
    '擎羊庙辰戌丑未陷子午卯酉': ['擎羊', '陀罗', '火星', '铃星'], '魁钺': ['魁钺'], '左右文昌位至台辅': ['左辅', '右弼'],
    '禄存十二宫中皆入庙': ['禄存'], '天马': ['天马'], '科权禄': ['化科', '化权', '化禄'], '劫空': ['地劫', '天空', '天伤', '天使'],
    '命宫': [], '身宫': [], '纳音': [], '财帛': [], '财宅': [], '财福': [],
}
ANH_XA_CAN = dict(zip(['Giáp', 'Ất', 'Bính', 'Đinh', 'Mậu', 'Kỷ', 'Canh', 'Tân', 'Nhâm', 'Quý'], list('甲乙丙丁戊己庚辛壬癸')))

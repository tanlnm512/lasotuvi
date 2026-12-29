#!/usr/bin/env python3
"""Đợt 7 — BẢNG CÁCH CỤC có cấu trúc + sinh data JSON cho engine (phiên chính GLM-5.4 viết, 28/12/2026; đợt 9 viết lại phần cách không dò).

Mỗi cách của 卷一 (定富局/定贵局/定贫贱局/定杂局 + 论…格) được diễn thành DANH SÁCH ĐIỀU KIỆN cơ học theo đúng câu
định nghĩa của sách; cách nào không có định nghĩa kiểm được (các nguồn mâu thuẫn, cách của hạn không có tiêu chuẩn…) thì ghi `khongDo` với lý do — engine không đoán.

Điều kiện (mỗi điều kiện phải đúng tại MỘT cung trong `cung`; cách ghi ở hai cung "…亦然" thì MỘT trong hai thoả là đủ). Từ đợt 9 engine đánh giá cách bằng
đúng bộ dg() của bảng luật (tu-vi-luan-dot7-tohop-luat.py) nên cách dùng được MỌI loại predicate của bảng luật — dưới đây là các loại cơ bản:
  {'k': 'trong',  'sao': [tên engine…]}            — cung chính có ÍT NHẤT MỘT sao trong danh sách ('tatCa': True → đủ mọi sao)
  {'k': 'donThu', 'sao': [S]}                        — S là chính tinh DUY NHẤT ở cung chính
  {'k': 'giap',   'sao': [[A…], [B…]]}               — hai nhóm sao nằm ở HAI CUNG KỀ hai bên cung chính (mỗi bên một nhóm, bất kỳ sao nào trong nhóm)
  {'k': 'tup',    'sao': [A, B]}                     — mỗi sao trong danh sách có ở tam phương tứ chính của cung chính ('tatCa': True)
                                                     hoặc ít nhất một sao ('tatCa': False)
  {'k': 'doi',    'sao': [A]}                        — A ở cung ĐỐI của cung chính
  {'k': 'chi',    'chi': [chi engine…]}              — cung chính đứng ở một chi trong danh sách
  {'k': 'doSang', 'sao': [A, B], 'muc': ['Miếu','Vượng']} — mỗi sao (phải ở cung chính) có độ sáng thuộc muc
  {'k': 'laThan'}                                    — cung chính là Thân cung
  {'k': 'khongVong', 'loai': 'caHai'}                — cung chính là cung 空亡 (đợt 9: 截路空亡 theo can năm + 旬空 theo tuần năm sinh)
  {'k': 'lucHop', 'sao': […]}                        — sao ở cung LỤC HỢP với cung chính (đợt 9)
  {'k': 'saoChiVi', 'sao': […], 'vi': 'tup', 'chi': […]} — sao ở tam phương tứ chính / đối / kề / cùng cung của cung chính, tại chi nêu (đợt 9)
  {'k': 'taiCung', 'cung': 'Tài Bạch', 'sao': […]}   — sao ở một cung đích danh của lá số (đợt 9)
  {'k': 'tatCa' | 'batKy' | 'khong', 'ds': […]}      — đủ tất cả / một trong / phủ định các điều kiện con
Tên sao 'Hóa Lộc'/'Hóa Quyền'/'Hóa Khoa'/'Hóa Kỵ' = sao đang mang hóa ấy.
Đợt 9 (28/12/2026): 17 cách trước đây "không dò" (见前批注 / Không Vong / 日月反背) nay có định nghĩa CÓ NGUỒN trong 《紫微斗数捷览》
(docs/tham-khao/tu-vi-cach-cuc-nguon-dot9.json); cách có thêm `bt` (biến thể: mức độ theo can năm, thêm sao — kiểm tại cung khớp, in kèm,
không làm đổi trạng thái khớp) và `ghiChu`.
Đợt 12 (29/12/2026): kc_quy_10 (马头带剑) chuyển sang dò được — dị bản CÁT 《新锓希夷陈先生紫微斗数全书》万历刻本 (识典古籍 SDZJ0170, tải ở
docs/tham-khao/raw/nguon-dot12/shidianguji.com) 卷五 诗诀·天同 "同贪羊陀居午位，丙戊镇御边疆" (viết đúng 丙戊; đọc «同贪» = 天同太阴 HOẶC 贪狼,
«羊陀» = một trong 擎羊/陀罗 theo chú 太微赋 — 捷览 卷五 / 福山堂; trước đây ghi "không dò" vì nguồn mâu thuẫn, phần đọc cũ giữ trong nghiên cứu làm lịch sử biến thể);
dị bản HUNG (骨髓赋 "马头带剑，非夭折则主刑伤" — bản in không có chú điều kiện trong layer tải được) ghi `bt`.
Cách không dò: kc_phu_01 / kc_phu_04 (sách định nghĩa ra cấu hình không thể xảy ra
theo phép an sao — kèm chungMinh); kc_ban_05 / kc_quy_07 / kc_quy_27 đọc lại theo nguồn khác và kèm chungMinh của cách đọc nguyên văn.
"""
import importlib.util
import json
import os

GOC = '/Users/tanle/Projects/tu-binh'
TK = os.path.join(GOC, 'docs', 'tham-khao')

_L = ['Lộc Tồn', 'Hóa Lộc']  # chữ 禄 của sách: Lộc Tồn hoặc Hóa Lộc

# đợt 9 — các cách viết bằng bộ dựng predicate của bảng luật (tu-vi-luan-dot7-tohop-luat.py: khoá Hán → tên engine), để dùng được
# khongVong · lucHop · saoChiVi · taiCung · tatCa/batKy…; engine đánh giá cách bằng đúng bộ dg() của bảng luật
_LUAT = importlib.util.spec_from_file_location('luat_dot7_bang_cach', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tu-vi-luan-dot7-tohop-luat.py'))
L = importlib.util.module_from_spec(_LUAT)
_LUAT.loader.exec_module(L)
T, TT, CHI, CAN, GIAP, BAT_KY, TAT_CA, K, LOAI, KHONG_VONG, NGAY_DEM, LUC_HOP, SCV, TAI = (
    L.T, L.TT, L.CHI, L.CAN, L.GIAP, L.BAT_KY, L.TAT_CA, L.K, L.LOAI, L.KHONG_VONG, L.NGAY_DEM, L.LUC_HOP, L.SCV, L.TAI)
# bằng chứng cấu trúc sao (dùng chung với bảng luật câu) — cách nào đọc lại / không dò vì cấu trúc thì ghi kèm, test dựng 12 bộ sắp xếp kiểm lại
_BANG = importlib.util.spec_from_file_location('bang_dot7_cach', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tu-vi-luan-dot7-tohop-bang.py'))
B = importlib.util.module_from_spec(_BANG)
_BANG.loader.exec_module(B)
CM_KHONG_DONG_CUNG, CM_KHONG_KHE, CM_KHONG_CUNG_TUP, CM_KHONG_GIAP, CM_LUON_QUAN_HE = B.CM_KHONG_DONG_CUNG, B.CM_KHONG_KHE, B.CM_KHONG_CUNG_TUP, B.CM_KHONG_GIAP, B.CM_LUON_QUAN_HE


def BT(mo_ta, *dk):
    """Biến thể của cách (như BT của bảng luật): kiểm và in kèm, không làm đổi trạng thái khớp."""
    return {'moTa': mo_ta, 'dk': [y for x in dk for y in (x if isinstance(x, list) else [x])]}


_CK = 'docs/tham-khao/tu-vi-cach-cuc-nguon-dot9.json'      # nghiên cứu R1 đợt 9: định nghĩa 17 cách (mỗi trích dẫn kèm file/dòng bản thảo)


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
# Mỗi cách = danh sách điều kiện `dk` (mọi điều kiện phải đúng tại MỘT cung trong `cung`); `bt` = biến thể (mức độ theo can năm, thêm sao…)
# kiểm tại cung khớp và in kèm; `them` = phần sách nói mà engine không kiểm; `ghiChu` = cách đọc / nguồn.
CACH = {
    # ── 定富局 ──
    'kc_phu_02': {'tenViet': 'Nhật Nguyệt giáp Tài', 'cung': ['Mệnh', 'Tài Bạch'], 'dk': [_trong('Vũ Khúc'), _giap('Thái Dương', 'Thái Âm')]},
    'kc_phu_03': {'tenViet': 'Tài Lộc giáp Mã', 'cung': ['Mệnh'], 'dk': [_trong('Thiên Mã'), _giap(['Vũ Khúc'], _L)],
                  'them': '逢生旺尤妙 (gặp trường sinh/vượng càng tốt) — engine không kiểm.'},
    'kc_phu_05': {'tenViet': 'Nhật Nguyệt chiếu Bích', 'cung': ['Điền Trạch'], 'dk': [_trong('Thái Dương', 'Thái Âm', tat_ca=True)],
                  'them': '喜居墓库 (mừng ở mộ khố) — engine không kiểm.'},
    'kc_phu_06': {'tenViet': 'Kim Xán Quang Huy', 'cung': ['Mệnh'], 'dk': [{'k': 'donThu', 'sao': ['Thái Dương']}, _chi('Ngọ')]},
    # ── 定贵局 ──
    # 日月夹命: "不坐空亡遇逢本宫有吉星是也" — đợt 9 kiểm cả hai vế
    'kc_quy_01': {'tenViet': 'Nhật Nguyệt giáp Mệnh', 'cung': ['Mệnh'], 'dk': [_giap('Thái Dương', 'Thái Âm'), K(KHONG_VONG('caHai')), LOAI('catPhu')],
                  'ghiChu': '不坐空亡 = Mệnh không phải cung 截路空亡 hay 旬空; 本宫有吉星 = Mệnh có cát tinh PHÒ TÁ (Tả Hữu Xương Khúc Khôi Việt, hóa Lộc Quyền Khoa — '
                            'định nghĩa 吉星 của iztro learn-pattern) — đợt 9, trước đó hai vế engine không kiểm'},
    'kc_quy_02': {'tenViet': 'Nhật xuất Phù Tang', 'cung': ['Mệnh', 'Quan Lộc'], 'dk': [_trong('Thái Dương'), _chi('Mão')]},
    'kc_quy_03': {'tenViet': 'Nguyệt lạc Hợi cung', 'cung': ['Mệnh'], 'dk': [_trong('Thái Âm'), _chi('Hợi')]},
    'kc_quy_04': {'tenViet': 'Nguyệt sinh Thương Hải', 'cung': ['Điền Trạch'], 'dk': [_trong('Thái Âm'), _chi('Tý')]},
    'kc_quy_05': {'tenViet': 'Phụ Bật củng Chủ', 'cung': ['Mệnh'], 'dk': [_trong('Tử Vi'), _tup('Tả Phụ', 'Hữu Bật')],
                  'them': '夹之亦然 (hai sao giáp hai bên cũng tính) — engine chỉ kiểm tam phương tứ chính.'},
    'kc_quy_06': {'tenViet': 'Quân Thần khánh hội', 'cung': ['Mệnh'], 'dk': [_trong('Tử Vi', 'Tả Phụ', 'Hữu Bật', tat_ca=True)],
                  'them': '更会相武阴 (hội thêm Thiên Tướng, Vũ Khúc, Thái Âm càng hay) — engine không kiểm.'},
    # 财印夹禄: 《全書》/《捷览》"禄守命梁相来夹，入财官二宫亦然" KHÔNG THỂ xảy ra (天梁 luôn ở cung kế tiếp sau 天相 nên không bao giờ ở hai bên
    # của cùng một cung — chứng minh chungMinh khongGiap); dushu.com chép "禄存守命，武曲、天相来夹（财帛宫亦然）" → engine theo cách đọc này
    'kc_quy_07': {'tenViet': 'Tài Ấn giáp Lộc', 'cung': ['Mệnh', 'Tài Bạch'], 'dk': [T('禄存'), GIAP('武曲', '天相')],
                  'ghiChu': 'Bản Wikisource《全書》và《捷览》chép "梁相来夹" — cấu hình này không thể xảy ra theo phép an sao (天梁 = 天相 + 1 cung). '
                            'Tên cách là 财(武曲)印(天相)夹禄; dushu.com (nian-xi-zhi-xing-xi) chép "禄存守命，武曲、天相来夹（财帛宫亦然）" — engine theo cách đọc này. '
                            '《全書》ghi "入财亦然" (《捷览》: 入财官二宫亦然) — engine kiểm Mệnh và Tài Bạch.'},
    # 禄马佩印: 《捷览》"马前有禄，印星同宫是也"; 印 = 天相 ("又名印星", "化气为印"); 马前 cổ thư không giải thích → đọc theo 墨谷: ba sao cùng cung
    'kc_quy_08': {'tenViet': 'Lộc Mã phối Ấn', 'cung': ['Mệnh'], 'dk': [TAT_CA(T('天马'), T('天相'), T('禄'))],
                  'bt': [BT('iztro dẫn thêm: 不落空亡 (không xem nếu Mệnh ở cung 空亡)', [K(KHONG_VONG('caHai'))])],
                  'them': '"马前" (cung trước 天马) cổ thư không giải thích — engine theo cách đọc của 墨谷: 禄存/化禄, 天马, 天相 cùng ở Mệnh. '
                          'iztro dẫn "天相禄马交驰，不落空亡，更坐生乡，可为贵论" — câu này KHÔNG có trong bản 全書 zh.wikisource.'},
    'kc_quy_09': {'tenViet': 'Tọa quý hướng quý', 'cung': ['Mệnh'], 'dk': [_trong('Thiên Khôi', 'Thiên Việt'), _tup('Thiên Khôi', 'Thiên Việt')]},
    # 马头带剑 — đợt 12 máy hóa dị bản CÁT (trước đây "không dò" vì nguồn mâu thuẫn): 《全書》万历刻本 (识典古籍 SDZJ0170) 卷五 诗诀·天同
    # "同贪羊陀居午位，丙戊镇御边疆" (bản khắc viết đúng 丙戊; 卷三 chép 丙戌 — lỗi in) + chú 太微赋 (捷览 卷五 / 福山堂): "午宫安命，天同太阴或贪狼坐命，
    # 丙戊年生人擎羊同宫，逢之化吉…富贵皆可许也". "同贪" = một trong 天同/贪狼 (天同 không bao giờ cùng cung 贪狼 — câu 卷三 ty_天同…02 của bảng luật
    # kèm chungMinh; 天同 ở 午 thì luôn đi với 太阴); "羊陀" = một trong 擎羊/陀罗 (can 丙|戊 thì 禄存在 巳 → 擎羊 an đúng ở 午; 陀罗 luôn hai cung
    # quanh 禄存 nên không bao giờ ở 午). Dị bản HUNG của 骨髓赋 không có chú điều kiện trong layer tải được → ghi `bt`, không máy hóa.
    'kc_quy_10': {'tenViet': 'Mã đầu đới kiếm (Định quý cục — dị bản CÁT)', 'cung': ['Mệnh'],
                  'dk': [T(['天同', '贪狼']), T('羊陀'), CHI('午'), CAN('丙戊')],
                  'bt': [BT('dị bản HUNG (nguyên văn tham khảo — chưa máy hóa: bản in không có chú điều kiện trong layer tải được): 骨髓赋 "马头带剑，非夭折则主刑伤"'
                            ' — chú 《捷览》: "羊刃在午守命，卯次之，酉又次之，为羊落陷地"')],
                  'ghiChu': 'Đợt 12 — dị bản CÁT: Mệnh ở Ngọ có (Thiên Đồng+Thái Âm HOẶC Tham Lang) + Kình/Đà, can năm Bính|Mậu '
                            '(《全書》万历刻本 SDZJ0170 卷五 诗诀 + chú 太微赋; nghiên cứu: ' + _CK + ' kc_quy_10 — phần đọc "mâu thuẫn không dò" cũ giữ nguyên đó làm lịch sử biến thể).'},
    'kc_quy_15': {'tenViet': 'Hình Tù giáp Ấn', 'cung': ['Mệnh', 'Thân'],
                  'dk': [_trong('Thiên Hình', 'Liêm Trinh', tat_ca=True)]},
    'kc_quy_17': {'tenViet': 'Tham Hỏa tương phùng', 'cung': ['Mệnh'],
                  'dk': [_trong('Tham Lang', 'Hỏa Tinh', tat_ca=True), _sang(['Miếu', 'Vượng'], 'Tham Lang', 'Hỏa Tinh')]},
    'kc_quy_18': {'tenViet': 'Vũ Khúc thủ viên', 'cung': ['Mệnh'], 'dk': [_trong('Vũ Khúc'), _chi('Mão')]},
    'kc_quy_22': {'tenViet': 'Quyền Lộc sinh phùng', 'cung': ['Mệnh'],
                  'dk': [_trong('Hóa Quyền', 'Hóa Lộc', tat_ca=True), _sang(['Miếu', 'Vượng'], 'Hóa Quyền', 'Hóa Lộc')]},
    'kc_quy_23': {'tenViet': 'Kình Dương nhập miếu', 'cung': ['Mệnh'], 'dk': [_trong('Kình Dương'), _chi('Thìn', 'Tuất', 'Sửu', 'Mùi')],
                  'them': '遇吉 (gặp cát) — engine không kiểm.'},
    # 金舆扶驾: 《全書》"紫微守命前后有日月来夹" KHÔNG THỂ xảy ra (太阳 luôn ở cung con của 紫微 — iztro cũng nhận xét; chứng minh chungMinh khongGiap);
    # 《捷览》dòng 2087: "紫微坐命库，则曰金舆扶御辇" → engine theo định nghĩa này (Mệnh ở tứ mộ khố Thìn/Tuất/Sửu/Mùi: "凡辰戌丑未为四墓库")
    'kc_quy_27': {'tenViet': 'Kim Dư phù giá', 'cung': ['Mệnh'], 'dk': [T('紫微'), CHI('辰戌丑未')],
                  'ghiChu': 'Định nghĩa của bản Wikisource ("前后有日月来夹") không thể xảy ra theo phép an sao; 《捷览》cho định nghĩa khác: "紫微坐命库，则曰金舆扶御辇" '
                            '(dòng 2087; 校记: 《文本紫微斗数》作 金舆扶驾) → Mệnh có 紫微 ở tứ mộ khố. iztro đoán nguyên văn là "帝星守命前后有日月来夹" (天府 ở Sửu/Mùi) — engine không dùng phỏng đoán.'},
    # ── 定贵局 — đợt 9: định nghĩa từ chú 《紫微斗数捷览》 ("见前批注" của bản Wikisource nằm ở đó) ──
    # 七杀朝斗: 《捷览》"寅申子午四宫安身命，七杀值之是也。亦要左右魁钺昌曲坐照拱合依此断，或遇吉限尤美，如加杀，不是"
    'kc_quy_11': {'tenViet': 'Thất Sát triều Đẩu', 'cung': ['Mệnh', 'Thân'],
                  'dk': [T('七杀'), CHI('寅申子午'), TAT_CA(T('左右', 'tup'), T('魁钺', 'tup'), T('昌曲', 'tup'), nhan=['左右', '魁钺', '昌曲']), K(T('诸杀', 'tup'))],
                  'them': '"左右魁钺昌曲": engine đòi đủ ba nhóm (mỗi nhóm ít nhất một sao) trong tam phương tứ chính; "如加杀，不是" = không sát tinh. '
                          'Hiện đại chia 朝斗 (Thất Sát ở Thân/Ngọ) và 仰斗 (ở Dần/Tý) — engine không phân. 校记 捷览: bản 清文诚堂《全書》 thêm "寅申子午安命身，值七杀是也".'},
    # 日月并明: 《捷览》"丑宫安命，日巳月酉来朝，为并明，辛乙生人合格，如丙生人主贵，丁生人主富，加杀空忌平常"
    'kc_quy_12': {'tenViet': 'Nhật Nguyệt tịnh minh', 'cung': ['Mệnh'], 'dk': [CHI('丑'), SCV('太阳', '巳'), SCV('太阴', '酉')],
                  'bt': [BT('辛乙生人合格', [CAN('辛乙')]), BT('丙生人主贵', [CAN('丙')]), BT('丁生人主富', [CAN('丁')]),
                         BT('加杀空忌平常 (校记: 加四杀空劫忌)', [BAT_KY(T('诸杀', 'tup'), KHONG_VONG('caHai'), T('化忌', 'tup'), T('空劫', 'tup'))])],
                  'them': 'Chú cổ chỉ nêu Mệnh ở Sửu (天梁 giữ cung), 日 ở Tỵ, 月 ở Dậu chiếu về. Hiện đại thêm dạng "安命在午无正曜，寅宫巨门太阳，子宫天同太阴" '
                          '(墨谷) hoặc chỉ đòi 日月 cùng庙旺 (iztro) — engine theo cổ thư.'},
    # 明珠出海: 《捷览》"未宫安命，日卯月亥来朝，为明珠出海，定主财官双美。如辰日守命，戌月对照，戌月守命，辰日对照，亦主极贵"
    'kc_quy_13': {'tenViet': 'Minh châu xuất hải', 'cung': ['Mệnh'],
                  'dk': [BAT_KY(TAT_CA(CHI('未'), SCV('太阳', '卯'), SCV('太阴', '亥')), TAT_CA(CHI('辰'), T('太阳'), SCV('太阴', '戌', 'doi')),
                                TAT_CA(CHI('戌'), T('太阴'), SCV('太阳', '辰', 'doi')), nhan=['Mệnh Mùi, 日 Mão 月 Hợi', 'Mệnh Thìn, 日 giữ cung, 月 Tuất đối', 'Mệnh Tuất, 月 giữ cung, 日 Thìn đối'])],
                  'them': 'Chỉ 墨谷 đòi Mệnh ở Mùi KHÔNG có chính diệu; iztro, 天机爻 không đòi — engine không đòi.'},
    # 日月同临: 《捷览》"如命安丑宫，日月在未，安命未宫，日月在丑，谓之同临…秘云：日月同临论对宫，丙辛人遇福兴隆"
    'kc_quy_14': {'tenViet': 'Nhật Nguyệt đồng lâm', 'cung': ['Mệnh'], 'dk': [TT('太阳', '太阴'), CHI('丑未')],
                  'bt': [BT('秘云: 丙辛人遇福兴隆', [CAN('丙辛')])]},
    # 科权禄拱: 《捷览》"此为三化，如身命坐守一化，财帛宫官禄宫二化来合，是为三合守照，谓之科权禄拱是也，加吉，位至三公"
    'kc_quy_16': {'tenViet': 'Khoa Quyền Lộc củng', 'cung': ['Mệnh', 'Thân'],
                  'dk': [BAT_KY(*[TAT_CA(T(a), TAI('Tài Bạch', b), TAI('Quan Lộc', c)) for a, b, c in
                                  [('化科', '化权', '化禄'), ('化科', '化禄', '化权'), ('化权', '化科', '化禄'), ('化权', '化禄', '化科'), ('化禄', '化科', '化权'), ('化禄', '化权', '化科')]])],
                  'them': 'Engine kiểm đủ 6 cách xếp 化科/化权/化禄 vào {Mệnh hoặc Thân; Tài Bạch; Quan Lộc} (tên cung TUYỆT ĐỐI của lá số). Hiện đại (三奇加会: ba hóa cùng hội '
                          'tam phương tứ chính) rộng hơn — engine theo cổ thư. "加吉，位至三公" — engine không kiểm.'},
    # 府相朝垣: 《捷览》"如丑安命，巳酉府相来朝，未安命，亥卯府相来朝…甲生人，无杀依此断，如加杀不是"; "惟寅在申，申在寅为朝垣之格，甲庚生人上局，辛乙生人次之"
    'kc_quy_19': {'tenViet': 'Phủ Tướng triều viên', 'cung': ['Mệnh'],
                  'dk': [BAT_KY(TAT_CA(T('天府', 'tup'), T('天相', 'tup')), SCV('天府', '寅申', 'doi'), nhan=['天府 + 天相 ở tam phương tứ chính Mệnh', '天府 ở Dần/Thân chiếu đối Mệnh'])],
                  'bt': [BT('甲庚生人上局，辛乙生人次之', [CAN('甲庚辛乙')]), BT('甲生人，无杀依此断；如加杀不是', [CAN('甲'), K(T('诸杀', 'tup'))])],
                  'them': 'Phạm vi khác nhau: cổ thư chỉ nói tam hợp chiếu; 墨谷 thêm 4 dạng (Mệnh Sửu/Mùi/Mão/Dậu không chính diệu, hoặc 天府/天相 ngồi Mệnh, 廉贞 ở Dần/Thân với 府相 ở Ngọ/Tuất) — '
                          'engine theo ba ví dụ cổ (Sửu, Mùi, Dần↔Thân).'},
    # 紫府朝垣: 《捷览》"如寅安命，午戌紫府来朝，申安命，子辰紫府来朝，是为人君访臣之象，奇格也。更遇流禄巡逢，必然位至公卿"
    'kc_quy_20': {'tenViet': 'Tử Phủ triều viên', 'cung': ['Mệnh'],
                  'dk': [BAT_KY(TAT_CA(CHI('寅'), SCV('紫微', '午'), SCV('天府', '戌')), TAT_CA(CHI('申'), SCV('紫微', '子'), SCV('天府', '辰')),
                                nhan=['Mệnh Dần, 紫微 Ngọ + 天府 Tuất chiếu', 'Mệnh Thân, 紫微 Tý + 天府 Thìn chiếu'])],
                  'them': '"午戌紫府" = 紫微 ở Ngọ và 天府 ở Tuất (hai sao chỉ đồng cung ở Dần/Thân — theo phép an sao). "更遇流禄巡逢，必然位至公卿" — engine không kiểm. '
                          'Hiện đại (墨谷, 天机爻) nới thành nhiều dạng — engine theo cổ thư.'},
    # 文星暗拱: 《捷览》"如命宫有吉，迁移官禄财帛三方有昌曲科星朝拱是也"; 墨谷: "命宫在丑未，文昌与文曲来夹，又为文星暗拱格"
    'kc_quy_21': {'tenViet': 'Văn tinh ám củng', 'cung': ['Mệnh'],
                  'dk': [BAT_KY(TAT_CA(LOAI('catPhu'), BAT_KY(TAI('Thiên Di', ['文昌', '文曲', '化科']), TAI('Quan Lộc', ['文昌', '文曲', '化科']), TAI('Tài Bạch', ['文昌', '文曲', '化科']))),
                                TAT_CA(CHI('丑未'), GIAP('文昌', '文曲')), nhan=['Mệnh có吉, tam phương Thiên Di/Quan Lộc/Tài Bạch có 昌曲/化科 (捷览)', 'Mệnh Sửu/Mùi, 昌曲 giáp (墨谷)'])],
                  'them': '"命宫有吉": 吉 = cát tinh PHÒ TÁ (Tả Hữu Xương Khúc Khôi Việt, hóa Lộc Quyền Khoa). Cổ thư (tam phương chiếu) và 墨谷 (giáp) không thống nhất về "拱" → engine tính cả hai.'},
    # 巨机居卯: 《捷览》"如辛乙生人，安命卯宫，二星守命，更遇昌曲左右，上格。如丙生人次之，丁生人亦主平常"; 卷三: "乙辛己丙至公卿…甲人平常，因甲禄到寅卯宫有擎羊破格"
    'kc_quy_24': {'tenViet': 'Cự Cơ cư Mão', 'cung': ['Mệnh'], 'dk': [TT('巨门', '天机'), CHI('卯')],
                  'bt': [BT('更遇昌曲左右', [T('昌曲'), T('左右')]), BT('辛乙生人: 上格', [CAN('辛乙')]), BT('丙生人次之', [CAN('丙')]),
                         BT('丁生人亦主平常', [CAN('丁')]), BT('甲人平常 (甲禄到寅，卯宫有擎羊破格)', [CAN('甲'), T('擎羊')])],
                  'them': '卷三 chép "乙辛己丙至公卿" (có 己) nhưng chú 捷览 không nhắc 己 — engine không đánh giá riêng năm 己. "巨机在酉不是此格" (các bản hiện đại đồng thuận).'},
    # 明禄暗禄 / 科明暗禄: 《捷览》"甲生人立命亥宫，得化禄坐守，又得寅禄来合，盖寅与亥合之谓也" / "安命亥宫，值科星守命，天禄居寅，则寅与亥合"
    'kc_quy_25': {'tenViet': 'Minh Lộc ám Lộc', 'cung': ['Mệnh'], 'dk': [T('禄'), LUC_HOP('禄')],
                  'them': 'Lục hợp: Tý–Sửu, Dần–Hợi, Mão–Tuất, Thìn–Dậu, Tỵ–Thân, Ngọ–Mùi (data/rules/tuong-tac-chi.json). 墨谷 / iztro đồng thuận.'},
    'kc_quy_26': {'tenViet': 'Khoa minh ám Lộc', 'cung': ['Mệnh'], 'dk': [T('化科'), LUC_HOP('禄存')],
                  'them': 'iztro lưu ý một số trường phái chấp nhận 化禄 thay 禄存 — engine theo cổ thư (天禄 = 禄存).'},
    # ── 定贫贱局 ──
    # 生不逢时 / 禄逢两杀 / 马落空亡: định nghĩa của sách + 《捷览》 chép y nguyên; 空亡 = 截路空亡 (can năm) + 旬空 (tuần năm sinh)
    'kc_ban_01': {'tenViet': 'Sinh bất phùng thời', 'cung': ['Mệnh'], 'dk': [T('廉贞'), KHONG_VONG('caHai')],
                  'them': '墨谷: Mệnh坐空亡 HOẶC chính tinh hãm địa mà tam phương không cát tinh củng chiếu, hoặc空亡 lại gặp廉贞/破军 hãm địa; iztro: 廉贞 + sao 空亡 ở Mệnh '
                          '(có tài liệu tính cả 破军) — engine theo câu của sách.'},
    'kc_ban_02': {'tenViet': 'Lộc phùng lưỡng sát', 'cung': ['Mệnh'], 'dk': [T('禄'), KHONG_VONG('caHai'), BAT_KY(T('空劫'), T('诸杀'))],
                  'them': '"两杀" chưa nguồn nào xác định là hai sao cụ thể — engine kiểm 空亡 + (Địa Không/Địa Kiếp hoặc sát tinh). 墨谷 gộp 天空/地劫 vào 空亡; iztro: 禄存 ở Mệnh 落空亡, '
                          '地空/地劫 xung hội.'},
    'kc_ban_03': {'tenViet': 'Mã lạc Không Vong', 'cung': ['Mệnh'], 'dk': [T('天马'), KHONG_VONG('caHai')],
                  'them': '"虽禄冲会无用" (dù Lộc chiếu hội cũng vô dụng) là vế nhượng bộ — engine không kiểm. 墨谷: 天马 ở Mệnh cùng cung 劫空, đối cung có 禄存, hoặc 禄坐空亡 lại gặp 空劫 sát tinh.'},
    # 日月藏辉: 《捷览》"日月反背，又逢巨暗是也"; "巨门属土化暗星" / "暗乃巨门"
    'kc_ban_04': {'tenViet': 'Nhật Nguyệt tàng huy', 'cung': ['Mệnh'],
                  'dk': [BAT_KY(TAT_CA(SCV('太阳', '戌酉亥子丑'), SCV('太阴', '卯辰巳午未')), TAT_CA(SCV('太阳', '申酉戌亥子'), SCV('太阴', '寅卯辰巳午')),
                                nhan=['日 ở Tuất/Dậu/Hợi/Tý/Sửu, 月 ở Mão/Thìn/Tỵ/Ngọ/Mùi (注 太微赋)', '日 ở Thân/Dậu/Tuất/Hợi/Tý, 月 ở Dần/Mão/Thìn/Tỵ/Ngọ (注 骨髓赋)']),
                         T('巨门', 'tup')],
                  'bt': [BT('墨谷: 日 ở Sửu/Tý/Dậu/Tuất/Hợi giữ Mệnh sinh ban đêm, hoặc 月 ở Mão/Thìn/Tỵ/Ngọ giữ Mệnh sinh ban ngày',
                            [BAT_KY(TAT_CA(T('太阳'), NGAY_DEM('dem')), TAT_CA(T('太阴'), NGAY_DEM('ngay'))), BAT_KY(CHI('子丑酉戌亥'), CHI('卯辰巳午'))])],
                  'them': 'Các chú cổ chép lệch nhau ở cung biên (Sửu / Thân; Tý–Sửu ở bản 福山堂) → engine tính cả hai đọc. "巨暗" = 巨门 ở tam phương tứ chính Mệnh (iztro).'},
    # ── 定贫贱局 (tiếp) ──
    # 财与囚仇: "武贞同守身命" — 武曲 và 廉贞 không bao giờ cùng cung (luôn cách 4 cung: chứng minh chungMinh khongDongCung) → đọc như 墨谷: "二星一守命宫，一守身宫"
    'kc_ban_05': {'tenViet': 'Tài dữ Tù cừu', 'cung': ['Mệnh'],
                  'dk': [BAT_KY(TAT_CA(T('武曲'), TAI('Thân', '廉贞')), TAT_CA(T('廉贞'), TAI('Thân', '武曲')))],
                  'bt': [BT('墨谷: 二星有一化忌加煞 → 定遭暴病、险厄', [BAT_KY(TAT_CA(T('武曲'), T('化忌')), TAT_CA(T('廉贞'), T('化忌')),
                                                                           TAT_CA(TAI('Thân', '廉贞'), TAI('Thân', '化忌')), TAT_CA(TAI('Thân', '武曲'), TAI('Thân', '化忌'))),
                                                                   T('诸杀', 'tup')]),
                         BT('墨谷: 命宫三方四正临庙旺，加会星并得吉化 → 不作此论', [LOAI('catPhu', 'tup'), LOAI('hoaCat', 'tup')])],
                  'ghiChu': '"武贞同守身命": hai sao không thể cùng một cung (theo phép an sao luôn cách 4 cung). 墨谷先生《紫微斗数格局研究》: "二星一守命宫，一守身宫，乃火金相克" — engine theo cách đọc này.'},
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

# cách KHÔNG dò được — lý do ghi nguyên văn (đợt 9: cách sách định nghĩa ra cấu hình KHÔNG THỂ xảy ra theo phép an sao;
# kc_quy_10 đã chuyển sang CACH ở đợt 12 — dị bản CÁT, xem nghiên cứu)
KHONG_DO = {
    'kc_phu_01': ('"相守命武梁来夹" = Thiên Tướng giữ Mệnh, Vũ Khúc và Thiên Lương giáp hai bên — KHÔNG THỂ xảy ra theo phép an sao của chính sách: 天梁 luôn ở cung '
                  'NGAY SAU 天相 (không bao giờ ở bên kia) và 武曲 không bao giờ ở cung kề 天相 (chứng minh chungMinh: khongKhe + sauMotCung — test kiểm trên 12 bộ sắp xếp). '
                  'Không tìm được chú cổ / bản khác định nghĩa lại (dushu.com chỉ có 刑囚夹印).'),
    'kc_phu_04': ('"身临田宅梁相拱冲" = Thân cung ở Điền Trạch, 天梁 天相 củng / xung chiếu — KHÔNG THỂ xảy ra: 天梁 luôn ở cung kế tiếp 天相 nên không cung nào có đồng thời '
                  'hai sao trong tam phương tứ chính (chứng minh chungMinh khongCungTup); hai sao cũng không thể giáp một cung từ hai phía. dushu.com chép "身宫的前面有天梁、天相来冲" — '
                  '"前面" không rõ là cung nào → engine không tự đoán.'),
}

# bằng chứng cấu trúc sao kèm theo cách (test luan-giai-tu-vi-dot9-cau-truc kiểm lại trên 12 bộ sắp xếp chính tinh dựng từ engine)
CHUNG_MINH_CACH = {
    'kc_phu_01': [CM_KHONG_KHE('武曲', '天相'), CM_LUON_QUAN_HE('天相', '天梁', 'sauMotCung'), CM_KHONG_GIAP(['武曲', '天梁'], '天相')],
    'kc_phu_04': [CM_KHONG_CUNG_TUP('天相', '天梁'), CM_LUON_QUAN_HE('天相', '天梁', 'sauMotCung')],
    'kc_quy_07': [CM_KHONG_GIAP(['天相', '天梁']), CM_LUON_QUAN_HE('天相', '天梁', 'sauMotCung')],
    'kc_quy_27': [CM_KHONG_GIAP(['太阳', '太阴'], '紫微')],
    'kc_ban_05': [CM_KHONG_DONG_CUNG('武曲', '廉贞')],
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
    # 禄衰马困: "限逢七杀禄马空亡是也" — đợt 9: 空亡 = 截路空亡 (can năm) / 旬空 (tuần năm sinh)
    'kc_tap_03': {'tenViet': 'Lộc suy Mã khốn',
                  'dk': [T('七杀', 'tup'), SCV('禄', khong_vong='caHai'), SCV('天马', khong_vong='caHai')],   # hạn: có Thất Sát trong tam phương tứ chính; Lộc và Thiên Mã ở tam phương tứ chính của hạn nhưng nằm ở cung 空亡
                  'them': '“禄马空亡” engine đọc: Lộc (Lộc Tồn / Hóa Lộc) và Thiên Mã của tam phương tứ chính cung hạn nằm ở cung 截路空亡 hoặc 旬空. '
                          'Đọc khác (Lộc / Mã của lá số rơi vào空亡 ở bất kỳ cung nào) engine không kiểm.'},
}
# cách của hạn sách KHÔNG cho tiêu chuẩn cơ học — lý do ghi rõ (engine không tự định nghĩa)
KHONG_DO_HAN = {
    'kc_tap_02': 'Định nghĩa 限破恶星而行吉地 (vượt qua ác tinh mà đi vào đất lành) không có tiêu chuẩn cơ học — engine không tự định nghĩa “đất lành”.',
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
            r['dk'] = [L._goi_dk(x) for x in r['dk']]
            assert r['dk'], f'cách {id_} không có điều kiện'
            if r.get('bt'):
                r['bt'] = [{'moTa': y['moTa'], 'dk': [L._goi_dk(z) for z in y['dk']]} for y in r['bt']]
            for ten in r['cung']:
                assert ten in (*L.CUNG_GHEP, 'Thân'), (id_, ten)
            if id_ in CHUNG_MINH_CACH:
                r['chungMinh'] = CHUNG_MINH_CACH[id_]
            kq[id_] = r
        else:
            assert id_ in KHONG_DO, f'cách {id_} chưa có trong CACH lẫn KHONG_DO'
            kq[id_] = {'id': id_, 'khongDo': KHONG_DO[id_], **({'chungMinh': CHUNG_MINH_CACH[id_]} if id_ in CHUNG_MINH_CACH else {})}
    assert set(CACH) | set(KHONG_DO) == ids - {i for i in ids if i.startswith('kc_tap_')}, (set(CACH) | set(KHONG_DO) ^ ids)
    return kq


def bang_cach_han(ds):
    """Đợt 8 — 8 cách 定杂局 theo từng đại hạn: {id: rule} (có dk = dò được; khongDo = lý do)."""
    ids = sorted(x['id'] for x in ds if x['id'].startswith('kc_tap_'))
    kq = {}
    for id_ in ids:
        if id_ in CACH_HAN:
            kq[id_] = {'id': id_, **CACH_HAN[id_], 'dk': [L._goi_dk(x) for x in CACH_HAN[id_]['dk']]}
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
        'Cách cục: 46 cách có định nghĩa diễn được thành điều kiện cơ học (sao ở cung — một trong hay cả nhóm; sao giáp hai bên = nằm ở hai cung kề, mỗi bên một; tam phương tứ chính; cung đối; địa chi; độ sáng; Thân cung; đợt 9 dùng đúng bộ predicate của bảng luật; đợt 12 thêm kc_quy_10 dị bản CÁT) được dò trên lá số, kết quả khớp/không khớp kèm diễn giải từng điều kiện. Cách ghi ở Mệnh, Thân (身命) chỉ cần MỘT trong hai cung thoả. Điều kiện độ sáng chỉ xét các sao trong danh sách có mặt ở cung. 2 cách còn lại sách định nghĩa ra cấu hình KHÔNG THỂ xảy ra theo phép an sao (kc_phu_01 / kc_phu_04 — kèm chungMinh) nên KHÔNG dò và ghi lý do; 8 cách 定杂局 là cách của ĐẠI HẠN, từ đợt 8 đánh giá tại từng đại hạn (xem dưới). Tam phương tứ chính = cung đó + hai cung tam hợp + cung đối.',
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
    # đợt 9 — cát tinh PHÒ TÁ theo định nghĩa 吉星 của iztro (raw/nguon-dot9/iztro.com/learn-pattern.txt: "吉星（左辅、右弼，文昌、文曲，天魁、天钺，化禄、化权、化科）")
    'catPhu': ['Tả Phụ', 'Hữu Bật', 'Văn Xương', 'Văn Khúc', 'Thiên Khôi', 'Thiên Việt', 'Hóa Lộc', 'Hóa Quyền', 'Hóa Khoa'],
}
LOAI_SAO_VIET = {'cat': 'cát tinh', 'sat4': 'tứ sát', 'sat6': 'sát tinh', 'hoaKy': 'Hóa Kỵ', 'hung': 'hung tinh', 'hoaCat': 'hóa cát', 'chinhTinh': 'chính tinh',
                 'catPhu': 'cát tinh phò tá (吉星: Tả Hữu Xương Khúc Khôi Việt, hóa Lộc Quyền Khoa)'}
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

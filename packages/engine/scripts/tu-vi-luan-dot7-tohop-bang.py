#!/usr/bin/env python3
"""Đợt 8 — BẢNG LUẬT (do người lập — phiên chính GLM-5.4 đọc từng câu + chú của sách, 28/12/2026) cho 268 câu 论诸星同垣.

Mỗi dòng ứng MỘT câu 7 chữ của một khoối (theo đúng thứ tự trong data); tu-vi-luan-dot7-tohop-luat.py kiểm từng dòng:
phủ hết chữ của câu, từ điều kiện ↔ predicate, token ↔ predicate. Khoá viết bằng chữ Hán của chính câu để đối chiếu dễ.

Quy ước ngữ nghĩa (ghi vào data → quy ước hiển thị cho người đọc):
  · trong = cùng cung đang xét; tup = tam phương tứ chính (gồm cả cung); doi = cung đối; giap = hai cung kề, mỗi bên một.
  · Câu nêu tên cung (命/身/迁/财宅/官禄/福德/疾厄/妻宫/奴仆…) → chỉ xét ở cung ấy; câu không nêu → mọi cung (giữ quy ước đợt 7).
  · Chú của sách nói "方论 / 合格 / 合局 / 入格 / 俱到" → điều kiện BẮT BUỘC (dk, đánh dấu chu=True); chú mô tả mức độ
    ("加杀平常", "吉多方论"…) → BIẾN THỂ (bt): engine kiểm và in ra nhưng không làm đổi trạng thái khớp.
  · Chữ parser nhận nhầm thành sao (vd '破' của '冲破') trả lại phần kết luận bằng `bo`.
  · nd = câu KHÔNG DÒ, kèm lý do (sách không cho định nghĩa kiểm được).
"""
import importlib.util
import json
import os
import sys

_GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
_spec = importlib.util.spec_from_file_location('luat_dot7', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tu-vi-luan-dot7-tohop-luat.py'))
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)
T, TT, TAT_CA, BAT_KY, K, CHI, CHISINH, CAN, GT, DS, GIAP, DONTHU, MOT_NHOM = L.T, L.TT, L.TAT_CA, L.BAT_KY, L.K, L.CHI, L.CHISINH, L.CAN, L.GT, L.DS, L.GIAP, L.DONTHU, L.MOT_NHOM
LOAI, VONG, CHIVI, TAI, TAI_LOAI = L.LOAI, L.VONG, L.CHIVI, L.TAI, L.TAI_LOAI
LUVONG, LUDIEU, LUUHOA, LUUCUNG, HAN_TAI_GOC, TIEU_HAN_TAI_GOC = L.LUVONG, L.LUDIEU, L.LUUHOA, L.LUUCUNG, L.HAN_TAI_GOC, L.TIEU_HAN_TAI_GOC


def R(kl, dk=(), cung='MỌI', bt=(), nguCanh=None, ghiChu=None, bo=(), theoChu=()):
    return {'kl': kl if isinstance(kl, list) else [kl], 'dk': list(dk), 'cung': cung, 'bt': list(bt), 'nguCanh': nguCanh, 'ghiChu': ghiChu, 'bo': list(bo),
            'theoChu': [list(x) for x in theoChu]}


def ND(ly_do, nguCanh=None, kl=None):
    return {'nd': ly_do, 'nguCanh': nguCanh, 'kl': list(kl) if isinstance(kl, list) else ([kl] if kl else [])}


def V(kl, dk, nhan=None):
    """Một vế của câu nhiều vế: kết luận riêng + điều kiện riêng (+ nhãn tiếng Việt nếu kết luận chỉ là một chữ)."""
    return {'kl': kl if isinstance(kl, list) else [kl], 'dk': list(dk), **({'nhan': nhan} if nhan else {})}


def RV(cung, *vong, bt=(), nguCanh=None, ghiChu=None, bo=(), klThem=()):
    """Câu nhiều vế (vd 三夹命凶六夹吉): vế nào khớp thì áp kết luận vế ấy. klThem = chữ nối giữa các vế (vd 一) chỉ để kiểm phủ."""
    return {'kl': [k for v in vong for k in v['kl']] + list(klThem), 'klThem': list(klThem), 'dk': [], 'vong': list(vong), 'cung': cung, 'bt': list(bt),
            'nguCanh': nguCanh, 'ghiChu': ghiChu, 'bo': list(bo)}


def BT(mo_ta, *dk):
    """Biến thể (chú của sách mô tả mức độ): engine kiểm và in ra nhưng không làm đổi trạng thái khớp."""
    return {'moTa': mo_ta, 'dk': [y for x in dk for y in (x if isinstance(x, list) else [x])]}



DG = {'donGian': True}
ND_NGAY_DEM = "câu đòi '昼生/夜生' (sinh ban ngày hay ban đêm) — sách dùng giờ sinh để chia ngày/đêm nhưng không định nghĩa ngưỡng; engine không tự chọn"
ND_KHONG_VONG = "câu đòi '空亡' — sách không nói rõ là Tuần Không (旬空) hay Không Vong (截路空亡); engine không tự chọn"

LUAT = {
    # ═══ 紫微 ═══
    '紫微': [
        R('至公卿', [T('紫微'), CHI('午'), K(T('刑忌')), CAN('甲丁己')], 'Mệnh', [BT('chú: thêm 天刑/化忌 → người thường', [T('刑忌')])]),          # 紫微居午无刑忌甲丁己命至公卿
        R('最为奇', [T('紫微'), CHI('子午'), T('科权禄', 'tup')], 'MỌI', [BT('chú: 科权禄 ở tam phương chiếu → cách "ngước mặt chầu Đẩu"', [])]),       # 紫微居子午科权禄照最为奇
        R(['宫', '富贵同'], [T('紫微'), CAN('壬甲'), BAT_KY(TAT_CA(GT('nam'), CHI('亥', an='亥')), TAT_CA(GT('nu'), CHI('寅')))], 'MỌI',
          [BT('chú: "同" = như nhau cho nam và nữ', [])]),                                                                                  # 紫微男亥女寅宫壬甲生人富贵同
        DG,                                                                                                                                   # 紫微卯酉劫空四杀多为脱俗之僧
        R(['全依', '之功'], [T('紫微'), T('天府'), T('辅弼', 'tup')], 'MỌI', [BT('chú: 紫府 được 辅弼 cùng cung, hoặc tam phương củng chiếu hội → cả đời phú quý', [])]),   # 紫微天府全依辅弼之功
        R('享幅终身', [T('紫微'), T('天府'), K(T('诸杀', 'tup')), CAN('甲')], 'Mệnh', [BT('chú: 紫府 cùng ở Dần/Thân giữ Mệnh, người "lục Giáp" phú quý', [CHI('寅申')])]),   # 紫微天府同宫无杀凑甲人享幅终身
        R(['垣活', '终身福厚至三公'], [T('紫府'), T('禄', 'tup', an='禄')], 'Mệnh', [BT('chú: Mệnh ở Dần/Thân, thêm sao cát thì tốt', [CHI('寅申'), LOAI('cat', 'tup')])], None, 'theo chú: "命坐寅申再加吉星妙"'),     # 紫府朝垣活禄逢终身福厚至三公
        R('必定出佳公卿器', [T('紫府'), T('日月'), DS('旺地', ['紫微', '天府', '太阳', '太阴'])], 'MỌI',
          [BT('chú: 紫微 Ngọ / 天府 Sửu, không sát加, lại có Hóa Lộc là vậy', [K(T('诸杀', 'tup')), T('化禄', 'tup')])]),                       # 紫府日月居旺地必定出佳公卿器
        R(['更', '富奢翁'], [BAT_KY(T('紫府'), T('武曲')), T('权禄', 'tup')], 'Tài Điền', [BT('chú: được Tả/Hữu, Lộc Tồn cũng vậy', [T('辅弼', 'tup'), T('禄存', 'tup')])]),   # 紫府武曲临财宅更兼权禄富奢翁
        R('一呼百诺居上品', [T('紫微'), T('辅弼')], 'Mệnh', [BT('chú: hoặc ở tam phương thì tốt thứ hai', [T('辅弼', 'tup')]), BT('chú: ở Tài Bạch thì là quan tài phú', [])], None, 'theo chú: câu nói về Mệnh; "在财帛宫则为财赋之官" có câu riêng ở mục 财宅'),   # 紫微辅弼同宫一呼百诺居上品
        R('在巨商', [T('紫府'), T('擎羊')], 'MỌI', [BT('chú: được Vũ Khúc ở Thiên Di thì cát', [T('武曲', 'tup')])]),                                # 紫府擎羊在巨商
        R('贵不可言', [T('紫微'), T('禄'), T('日月', 'tup')], 'MỌI', [BT('chú: 紫微 Lộc Tồn cùng cung, 日月 tam hợp củng chiếu', [])]),             # 紫禄同宫日月照贵不可言
        R('反作桢梓', [T('紫微'), T('七杀'), T('化权')]),                                                                                        # 紫微七杀化权反作桢梓
        R('凶恶胥吏之徒', [T('紫微'), T('破军'), K(T('辅弼', 'tup')), K(LOAI('cat', 'tup'))]),                                                   # 紫微破军无左右无吉曜凶恶胥吏之徒
        R('虽获吉而无道', [T('紫微'), T('权禄'), T('羊陀', 'tup')], 'MỌI', [BT('chú: lòng người không chính', [])]),                              # 紫微权禄遇羊陀虽获吉而无道
        R(['再加', '富贵堪期'], [TT('紫微', '破军'), CHI('辰戌丑未')], 'Mệnh', [BT('vế "再加吉曜": thêm sao cát', [LOAI('cat', 'tup', an='吉曜')])]),      # 紫破命临于辰戍丑未再加吉曜富贵堪期
        R('为至淫男女邪淫', [TT('紫微', '破军'), T('贪狼')]),                                                                                             # 紫破贪狼为至淫男女邪淫
        R('一朝富贵双全', [TT('紫微', '天府'), CHI('巳亥')]),                                                                                             # 紫府同临巳亥一朝富贵双全
        R('为贵格', [GIAP('紫微', '天府')], 'Mệnh'),                                                                                             # 紫府夹命为贵格
        DG,                                                                                                                                   # 紫微昌曲富贵可期
        R('一生曹吏逞英雄', [T('紫微'), T('太阴'), T('杀曜', 'tup')]),                                                                           # 紫微太阴杀曜逢一生曹吏逞英雄
        DG,                                                                                                                                   # 紫微武曲破军会羊陀欺公祸乱
        R('君臣不义', [TT('紫微', '破军'), CHI('辰戌')], 'MỌI', [BT('chú: An Lạc Sơn, mệnh Triệu Cao là vậy', [])]),                                      # 紫破辰戍君臣不义
        R('早遇贤夫信可凭', [T('紫微'), T('太阳'), GT('nu')], 'Mệnh',
          [BT('chú: nữ mệnh 紫微 ở Dần/Ngọ/Thân thì tốt', [CHI('寅午申', chu=True)]), BT('chú: ở đất hãm → người thường', [DS('陷', '紫微')]),
           BT('chú: ở Tý/Dậu và Tỵ/Hợi thêm 四杀 → ngọc đẹp có vết', [CHI('子酉巳亥', chu=True), T('四杀', 'tup')])]),                          # 女命紫微太阳星早遇贤夫信可凭
    ],
    # ═══ 天府 ═══
    '天府': [
        R(['宫', '腰金又且富'], [T('天府'), CHI('戌'), K(T('诸杀', 'tup')), CAN('甲己')], 'MỌI', [BT('chú: thêm 四杀 → có tì vết', [T('四杀', 'tup')])]),   # 天府戌宫无杀凑甲己人腰金又且富
        R('一品之贵', [T('天府'), CHI('午戌'), T('天相', 'tup'), CAN('甲')]),                                                                   # 天府居午戌天相来朝甲人一品之贵
        R('垣千锺食禄', [T('府相', 'tup')], 'Mệnh', [BT('chú: Mệnh ở Dần/Thân, 府相 ở Tài Bạch, Lộc và Quan chầu → thượng cách; cung khác thì thứ hai', [CHI('寅申', chu=True)])]),   # 府相朝垣千锺食禄
        DG,                                                                                                                                   # 天府昌曲左右高第恩荣
        DG,                                                                                                                                   # 天府天相天梁同君臣庆会
        DG,                                                                                                                                   # 天府禄存昌曲巨万之资
        R(['更', '富奢翁'], [T('天府'), T('武曲'), T('权禄', 'tup')], 'Tài Điền', [BT('chú: có Tả/Hữu, Lộc Tồn cũng đẹp', [T('辅弼', 'tup'), T('禄存', 'tup')])]),   # 天府武曲居财宅更兼权禄富奢翁
    ],
    # ═══ 天相 ═══
    '天相': [
        R('多招刑杖难逃', [T('天相'), T('廉贞'), T('擎羊', 'tup')], 'MỌI', [BT('chú: cả đời không đẹp, gặp họa bất ngờ; chỉ hợp tăng đạo', [])]),   # 天相廉贞擎羊来多招刑杖难逃
        R(['之', '缠必当子贵及夫贤'], [T('天相'), GT('nu')], 'Mệnh',
          [BT('chú: nữ mệnh 天相 ở Tý (Kỷ), Ngọ (Giáp), Thìn (Canh) → quý cách', [BAT_KY(TAT_CA(CHI('子'), CAN('己')), TAT_CA(CHI('午'), CAN('甲')), TAT_CA(CHI('辰'), CAN('庚')))])]),   # 天相之星女命缠必当子贵及夫贤
        R('福来临', [T('右弼'), T('天相')], 'MỌI',
          [BT('chú: nữ mệnh 天相 + Hữu Bật: Tý (Quý), Dần (Quý/Kỷ), Thân (Giáp/Canh/Quý) → quý cách', [GT('nu'), BAT_KY(TAT_CA(CHI('子'), CAN('癸')), TAT_CA(CHI('寅'), CAN('己癸')), TAT_CA(CHI('申'), CAN('甲庚癸')))]),
           BT('chú: Sửu/Mùi/Hợi không quý; Tý/Ngọ/Mão/Dậu ít phúc', [BAT_KY(CHI('丑未亥'), CHI('子午卯酉'))])]),                           # 右弼天相福来临
    ],
    # ═══ 天梁 ═══
    '天梁': [
        R('曜女淫贫', [T('天梁'), T('太阴'), GT('nu')], 'Mệnh',
          [BT('chú: 天梁 ở Tỵ/Hợi, 太阴 ở Dần/Thân → dâm đãng', [CHI('巳亥', chu=True)]), BT('chú: không hãm thì y lộc đủ; hãm thì hạ tiện', [DS('陷', '天梁')])]),   # 天梁月曜女淫贫
        R('位官资清显朝堂', [T('天梁'), CHI('午'), CAN('丁己癸', chu=True)], 'MỌI', [], None, 'can theo phần chú của sách ("丁己癸人合格")'),   # 天梁居午位官资清显朝堂
        R('男多浪荡女多淫', [T('梁同'), CHI('巳亥', an='己亥')], 'MỌI', [BT('chú: thêm 天刑/化忌, 四杀 tụ → đa hạ tiện', [T('刑忌', 'tup'), T('四杀', 'tup')])],
          None, 'nguyên văn "己亥" = 巳亥 (lỗi chữ của bản in)'),                                                                         # 梁同己亥男多浪荡女多淫
        R('位至台纲', [T('天梁'), T('文昌'), DS('庙旺', ['天梁', '文昌'])]),                                                                   # 天梁文昌居庙旺位至台纲
        R('平生福寿', [T('天梁'), LOAI('cat', 'tup')], 'MỌI', [BT('chú: ở Ngọ thì rất tốt', [CHI('午', chu=True)])]),                          # 天梁守照吉相逢平生福寿
        R('位一生利业聪明', [T('梁同'), T('机月'), CHI('寅申')], 'MỌI', [BT('chú: "than nhiều" — không luận thêm', [])]),                       # 梁同机月寅申位一生利业聪明
        DG,                                                                                                                                   # 天梁太阳昌禄会胪传第一名
        DG,                                                                                                                                   # 梁武阴铃拟作栋梁之客
        R('却作飘蓬之客', [T('天梁'), CHI('酉', chu=True), T('太阴', 'tup')], 'MỌI', [], None, 'theo chú: 梁 ở Dậu, 月 ở Tỵ'),                # 梁宿太阴却作飘蓬之客
        R('为人飘荡风流', [T('天梁'), T('天马', 'tup')]),                                                                                       # 天梁天马为人飘荡风流
        R('臣商高贾', [T('天梁'), LOAI('cat', 'tup')], 'Thiên Di', [BT('chú: thêm 天刑/化忌 → người thường', [T('刑忌', 'tup')])]),             # 天梁加吉坐迁移臣商高贾
    ],
    # ═══ 天同 ═══
    '天同': [
        R('寿元长', [T('天同'), LOAI('cat', 'tup')]),                                                                                          # 天同会吉寿元长
        R('镇御边疆', [T('天同'), T('贪狼'), T('羊陀', 'tup'), CHI('午'), CAN('丙戊', an='丙戌', chu=True)], 'MỌI', [BT('chú: là cách "đầu ngựa mang tên" (马头带箭): giàu và quý', [])],
          None, 'nguyên văn "丙戌" đọc là 丙戊 (hai can Bính, Mậu — đúng can có Kình Dương ở Ngọ với 天同贪狼, tức cách 马头带箭 theo chú)'),   # 天同贪羊陀居午位丙戌镇御边疆
        R('重技艺羸黄', [T('天同'), T('太阴'), DS('陷', ['天同', '太阴']), T('诸杀', 'tup')]),                                                   # 同月陷宫加杀重技艺羸黄
        R(['宫为反背', '命遇反为佳'], [T('天同'), CHI('戌'), CAN('丁')], 'Mệnh', [], None, 'theo chú: "丁人命遇" (Mệnh gặp)'),                                                                    # 天同戌宫为反背丁人命遇反为佳
        R('必是贤', [T('天同'), GT('nu')], 'Mệnh',
          [BT('chú: người sinh Tý Mệnh ở Dần, sinh Tân Mệnh ở Mão, sinh Đinh Mệnh ở Tuất → nhập cách', [BAT_KY(TAT_CA(CHISINH('子'), CHI('寅', chu=True)), TAT_CA(CAN('辛', chu=True), CHI('卯', chu=True)), TAT_CA(CAN('丁', chu=True), CHI('戌', chu=True)))]),
           BT('chú: người Bính/Tân → trung cát', [BAT_KY(CAN('丙', chu=True), CAN('辛', chu=True))]),
           BT('chú: ở Tỵ/Hợi gặp vận này, hóa cát: đẹp nhưng tất dâm', [CHI('巳亥', chu=True)])]),                                          # 女命天同必是贤
    ],
    # ═══ 天机 ═══
    '天机': [
        R(['善谈兵', '亦为美论'], [TT('天机', '天梁')], 'MỌI', [BT('vế "居戌亦为美论": ở Tuất cũng đẹp (chú: Mạnh Tử có 机梁 ở Thiên Di Tuất)', [CHI('戌')])]),   # 机梁会合善谈兵，居戌亦为美论
        R('富贵慈祥', [T('机梁'), LOAI('cat', 'tup')], 'Mệnh', [BT('chú: thêm 天刑/化忌 → tăng, đạo', [T('刑忌', 'tup')])]),                   # 机梁守命，加吉曜，富贵慈祥
        R('偏宜僧道', [TT('天机', '天梁'), T('劫空', 'tup')], 'Thân Mệnh',
          [BT('chú: 天机 hoặc 天同 ĐƠN THỦ Mệnh/Thân, lại gặp Không Vong', [BAT_KY(DONTHU('天机'), DONTHU('天同'))])], None,
          'luật theo câu; phần chú nói "机同单守…又逢空亡" (đơn thủ + Không Vong)'),                                                            # 机梁同照命身，又逢劫空，偏宜僧道
        R('羽客僧流命所逢', [T('机梁'), T('杀破', 'tup')], 'MỌI', [BT('chú: nếu thêm đế toạ (紫微), Thái Dương → cát', [T('紫微', 'tup'), T('太阳', 'tup')])]),   # 机梁七杀破军冲，羽客僧流命所逢
        R('作吏人', [TT('天机', '太阴', '天同', '天梁'), CHI('寅申', chu=True)], 'Mệnh',
          [BT('chú: thêm cát → không còn là "viên lại"', [LOAI('cat', 'tup')]), BT('chú: không cát không sát → người thường', [K(LOAI('cat', 'tup')), K(T('诸杀', 'tup'))]),
           BT('chú: sát / Không Kiếp / Hóa Kỵ → hạ cách', [T('诸杀', 'tup'), T('化忌', 'tup')])], None, 'địa chi theo chú ("命在寅申方论")'),   # 机月同梁作吏人
        R('暮夜经商无眠睡', [TT('天机', '天梁'), T('贪狼', 'tup'), T('月', 'tup')], 'MỌI', [BT('chú: gặp sao hung → bôn ba', [LOAI('sat6', 'tup')])], None,
          '''chữ "同" ở đây = "cùng" (机梁贪月同机会 = cùng hội họp); parser nhận nhầm thành sao 天同''', ['同']),   # 机梁贪月同机会，暮夜经商无眠睡
        R('狗偷鼠窃', [T('天机'), T('恶杀')]),                                                                                                 # 天机加恶杀同宫，狗偷鼠窃
        R(['宫', '好饮离宗奸狡重'], [T('天机'), CHI('巳酉', an=['酉逢'])], 'MỌI', [], None, 'vế "巳宫酉逢": 天机 ở Tỵ, hoặc gặp ở Dậu'),            # 天机巳宫酉逢，好饮离宗奸狡重
        R('为破格', [T('巨门', an='巨'), DS('陷', '巨门'), T('天机', 'tup')], 'MỌI',
          [BT('chú: nữ mệnh ở Dần/Thân/Mão/Dậu: giàu sang nhưng vẫn dâm hạ; Dần/Thân chiếu → phúc không trọn', [GT('nu'), CHIVI('tup', '寅申卯酉', chu=True)])]),   # 巨陷天机为破格
    ],
    # ═══ 太阳 ═══
    '太阳庙': [
        ND(ND_NGAY_DEM),                                                                                                                      # 日照雷门子辰卯地昼生富贵声扬
        R('皇殿朝班', [T('太阳'), T('文昌')], 'Quan Lộc', [BT('chú: Văn Xương cùng cung cũng vậy', [T('文昌')])]),                             # 太阳文昌在官禄皇殿朝班
        R('为人先勤后懒', [T('太阳', an='日'), DS('落', '太阳', an='落'), CHI('未申')], 'Mệnh'),                                                # 日落未申在命位为人先勤后懒
        DG,                                                                                                                                   # 太阳居午庚辛丁己人富贵双全
        R('是非日有目还伤', [T('太阳'), T('化忌')]),                                                                                             # 太阳化忌是非日有目还伤
        R(['端正', '早配贤夫信可凭'], [T('太阳'), GT('nu')], 'Mệnh', [BT('chú: ở đất hãm → người thường', [DS('陷', '太阳')]),
          BT('chú: ở Mão/Thìn/Tỵ/Ngọ, không sát → giúp chồng, con giỏi', [CHI('卯辰巳午', chu=True), K(T('诸杀', 'tup'))])], None, 'theo chú: "太阳守命"'),   # 女命端正太阳星早配贤夫信可凭
    ],
    # ═══ 太阴 ═══
    '太阴庙': [
        ND(ND_NGAY_DEM),                                                                                                                      # 太阴居子丙丁富贵忠良
        DG,                                                                                                                                   # 太阴武曲禄存同左右相逢富贵翁
        R('蟾宫折桂', [T('太阴'), T('文曲')], 'Phu Thê', [BT('chú: Văn Xương cùng cung cũng vậy', [T('文昌')]), BT('chú: ở Mệnh/Thân → người khéo léo', [])]),   # 太阴同文曲于妻宫蟾宫折桂
        R('必主人离财散', [T('太阴'), T('羊陀', 'tup')]),                                                                                       # 太阴羊陀必主人离财散
        ND("phần chú đòi '夜时生' (sinh giờ đêm) — sách không định nghĩa ngưỡng ngày/đêm; engine không tự chọn"),                               # 月朗天门于亥地登云职掌大权
        R(['曜', '淫贫'], [T('太阴'), T('天梁'), GT('nu')], 'Mệnh',
          [BT('chú: 太阴 ở Dần/Thân/Tỵ → đa dâm nghèo, hoặc làm thiếp', [CHI('寅申巳', chu=True)]),
           BT('chú: 贪狼/文昌/文曲 cùng ở Phu Thê → lấy chồng hiền minh', [TAI('Phu Thê', ['贪狼', '文昌', '文曲'])])]),                     # 月曜天梁女淫贫
    ],
    # ═══ 太阳太阴拱照 ═══
    '太阳太阴': [
        R('宫命步蟾宫', [CHI('丑'), CHIVI('tup', '巳'), CHIVI('tup', '酉'), T('太阳', 'tup'), T('太阴', 'tup')], 'Mệnh', [], None, 'vế "丑宫命": Mệnh ở Sửu, 日 ở Tỵ, 月 ở Dậu'),     # 日巳月酉丑宫命步蟾宫
        R(['安命', '宫多折桂'], [CHI('未'), CHIVI('tup', '卯'), CHIVI('tup', '亥'), T('太阳', vi='tup'), T('太阴', vi='tup')], 'Mệnh'),                              # 日卯月亥安命未宫多折桂
        R(['命安', '侯伯之材'], [CHI('丑'), CHIVI('doi', '未'), TT('太阳', '太阴', vi='doi')], 'Mệnh'),                                                                              # 日月同未命安丑侯伯之材
        R(['居', '三方', '反为凶'], [T('日月'), CHI('丑未', an='末'), K(LOAI('cat', 'tup'))], 'Thân Mệnh', [BT('chú: ở Tý/Ngọ/Thìn/Tuất thì Thân/Mệnh tốt hơn', [CHI('子午辰戌', chu=True)])],
          None, 'nguyên văn "丑末" = 丑未; luật theo câu "命身居…" nhưng phần chú ghi cả "子午辰戌，身命更佳"'),                              # 日月命身居丑末三方无吉反为凶
        R(['不如照合并明'], [T('日月', tat_ca=True)], 'Mệnh', [BT('chú: cát nhiều → cát', [LOAI('cat', 'tup')]), BT('chú: hung nhiều → hung', [LOAI('sat6', 'tup')]), BT('chú: cát ít → cũng không đẹp', [])]),   # 日月守命不如照合并明
        R(['并争耀', '非浅'], [T('太阳'), CHI('辰'), CHIVI('doi', '戌'), T('太阴', 'doi'), T('权禄', 'tup')]),                                                           # 日辰月戌并争耀权禄非浅
        R('不权则富', [GIAP('太阳', '太阴'), LOAI('cat', 'tup')], 'Mệnh Tài', [BT('chú: thêm 羊陀 xung giữ → nên làm tăng', [T('羊陀', 'doi')])],
          None, 'vế "夹命夹财": 日月 giáp Mệnh hoặc giáp Tài Bạch', ['权']),                                                                         # 日月夹命夹财加吉曜不权则富
        R('最嫌反背', [T('太阳'), T('太阴', 'doi'), CHI('戌子', chu=True)], 'MỌI', [BT('chú: nếu ra xa quê lập nghiệp cũng tốt; đừng nhất thiết lấy 反背 mà luận', [])],
          None, '"反背" theo chú: 日 ở Tuất / 月 ở Thìn, hoặc 日 ở Tý / 月 ở Ngọ'),                                                           # 日月最嫌反背
        DG,                                                                                                                                   # 阴阳左右合为佳
        R('劳碌奔波', [T('日月'), DS('陷', ['太阳', '太阴']), T('恶杀', 'tup')]),                                                              # 日月陷宫逢恶杀劳碌奔波
        DG,                                                                                                                                   # 日月羊陀多克亲
        R(['更须', '男多奸盗女多淫'], [T('日月'), T('贪杀', 'tup')]),                                                                          # 日月更须贪杀会男多奸盗女多淫
        ND(ND_KHONG_VONG),                                                                                                                    # 日月疾厄命宫空腰陀目瞽
    ],
    # ═══ 文昌 ═══
    '文昌庙': [
        R('为人多学多能', [T('文昌'), T('武曲', 'tup')], 'Thân Mệnh', [BT('chú: ở bốn mộ (Thìn/Tuất/Sửu/Mùi), Mão/Dậu/Tỵ/Hợi; Mệnh/Thân; tam phương có 科权禄', [BAT_KY(CHI('辰戌丑未卯酉巳亥', chu=True))])], None, 'theo chú: "四墓，卯酉巳亥身命"'),   # 文昌武曲为人多学多能
        R('贾谊年少登科', [T('文昌', an='文'), T('化科', 'tup')], 'MỌI', [BT('chú: xét tam phương', [])]),                                       # 文科拱照贾谊年少登科
        R('位至三台', [T('左辅'), T('文昌', 'tup')]),                                                                                          # 左辅文昌位至三台
        R('文正兼备', [T('文昌'), T('武曲', 'tup')], 'Thân Mệnh', [BT('chú: mệnh Tôn Binh là vậy', [])], None, '"身命": xét cả Mệnh và Thân (mỗi cung một lần)'),   # 文昌武曲于身命文正兼备
    ],
    # ═══ 文曲 ═══
    '文曲庙': [
        R(['垣', '将相之财'], [TT('文曲', '武曲', an='二曲'), DS('庙', ['文曲', '武曲']), T('辅弼', 'tup')], 'MỌI',
          [BT('chú: 文曲 hợp Tý/Ngọ/Dậu; 武曲 hợp bốn mộ (Thìn/Tuất/Sửu/Mùi)', [])], None, '"二曲" = 文曲 và 武曲'),                        # 二曲庙垣逢左右将相之财
        R('宫威名赫奕', [TT('文曲', '武曲', an='二曲'), DS('旺', ['文曲', '武曲'])], 'MỌI',
          [BT('chú: 文曲 ở Tý là nhất, Mão/Dậu thứ hai; 武曲 ở Thìn là nhất, Sửu/Mùi thứ hai', [])], None, '"二曲" = 文曲 và 武曲'),         # 二曲旺宫威名赫奕
        R('限防溺水之忧', [TT('文曲', '武曲', an='二曲'), T('贪狼', 'tup'), CHI('午丑')], 'MỌI', [], 'han', '"二曲" = 文曲 và 武曲; "限" = khi đi hạn đến cung này'),   # 二曲贪狼午丑限防溺水之忧
    ],
    # ═══ 昌曲 ═══
    '文昌文曲': [
        R('最为奇', [GIAP('文昌', '文曲')], 'Mệnh', [BT('chú: cát nhiều mới luận là quý; không quý thì giàu', [LOAI('cat', 'tup')])]),      # 昌曲夹命最为奇
        R(['临于', '时', '近天颜'], [T('昌曲', 'doi'), CHI('卯酉'), CHIVI('doi', '丑未')], 'Mệnh', [BT('chú: ở Mệnh, thêm hóa cát (Lộc/Quyền/Khoa) mới luận', [T('科权禄', 'tup')])],
          None, 'chú: 昌曲 ở cung Mùi, Mệnh ở Sửu (đối cung)'),                                                                      # 昌曲临于丑未时逢卯酉近天颜
        R('临不贵即当大富', [T('昌曲'), CHI('巳亥')]),                                                                                          # 昌曲巳亥临不贵即当大富
        R('谓之玉袖天香', [T('昌曲'), LOAI('cat')], 'Phúc Đức', [BT('chú: thêm 紫微, ở Ngọ thì tốt', [T('紫微', 'tup'), CHI('午', chu=True)])]),   # 昌曲吉星居福德谓之玉袖天香
        R('破虚誉之隆', [T('昌曲'), DS('陷', ['文昌', '文曲']), T('诸杀', 'tup')], 'MỌI', [], None,
          '''chữ "破" của "凶杀破虚誉" là động từ (phá), parser nhận nhầm thành sao 破军; "凶杀即羊陀空劫" theo chú''', ['破']),   # 昌曲陷宫凶杀破虚誉之隆
        R('陷于天伤颜回夭折', [T('昌曲'), DS('陷', ['文昌', '文曲'])], 'MỌI',
          [BT('chú: Mệnh có Kiếp/Không, Kình/Đà; hạn đến Thất Sát, Kình Đà迭并 → mới luận', [T('劫空', 'tup'), T('羊陀', 'tup'), T('七杀', 'tup')])], 'han',
          '''"天伤" ở đây là "bị trời hại" (chết yểu), không phải sao 天伤; ngữ cảnh hạn theo chú ("限至七杀")''', ['天伤']),   # 昌曲陷于天伤颜回夭折
        R('虑投河', [T('昌曲'), CAN('己辛壬'), CHI('辰戌', an='逢')], 'MỌI', [BT('chú: nếu nhập miếu → cát', [DS('庙', ['文昌', '文曲'])]), BT('chú: đại hạn và tiểu hạn cùng đến', [])],
          'han'),                                                                                                                          # 昌曲己辛壬生人限逢辰戌虑投河
        R('遭刑不善且虚夸', [T('昌曲'), T('廉贞', 'tup'), CHI('巳亥')], 'MỌI', [BT('chú: thêm Tham Lang → làm việc trái ngược; ở Tý/Thân: quý, cát nhiều đẹp', [T('贪狼', 'tup'), CHIVI('tup', '子申', chu=True)])]),   # 昌曲廉贞于巳亥遭刑不善且虚夸
        DG,                                                                                                                                   # 昌曲禄存犹为奇特
        R(['临', '破奔波'], [T('昌曲'), T('破军', 'tup'), CHI('寅卯', an='虎兔'), T('擎羊', 'tup'), T('诸杀', 'tup', an='杀')], 'MỌI', [], None,
          '''chú: "虎兔，即寅卯宫是也"; chữ "破" thứ hai ("冲破") là động từ, parser nhận nhầm thành sao 破军''', ['破奔波']),   # 昌曲破军临虎兔杀羊冲破奔波
        R('当生异痣', [T('昌曲'), T('辅弼', 'tup'), T('羊陀', 'tup')]),                                                                       # 昌曲左右会羊陀当生异痣
        R('聪明富贵只多淫', [T('昌曲'), GT('nu')], 'Mệnh', [], None, 'các câu "女命…" khác của mục đều xét ở Mệnh'),                                                                                             # 女人昌曲聪明富贵只多淫
    ],
    # ═══ 武曲 ═══
    '武曲庙': [
        R('垣威名赫奕', [T('武曲'), DS('庙', '武曲')], 'Mệnh', [BT('chú: sinh Thìn/Tuất/Sửu/Mùi, Mệnh ở Thìn/Tuất = tứ mộ; ở Sửu/Mùi thì thứ hai', [BAT_KY(CHI('辰戌', chu=True), CHI('丑未', chu=True))])], None, 'theo chú: "辰戍丑未生人安命在辰戍宫为四墓"'),   # 武曲庙垣威名赫奕
        R('聪明巧艺定无穷', [T('武曲'), T('昌曲', 'tup')], 'MỌI', [BT('chú: hoặc Vũ Khúc với Thiên Tướng cùng cung, gặp 昌曲', [T('天相')])]),   # 武曲相遇昌曲逢聪明巧艺定无穷
        R('交驰发财远郡', [T('武曲'), T('禄', 'tup'), T('天马', 'tup')]),                                                                     # 武曲禄马交驰发财远郡
        R('巨商高贾', [T('武曲')], 'Thiên Di', [BT('chú: cát nhiều mới luận', [LOAI('cat', 'tup')])]),                                        # 武曲迁移巨商高贾
        DG,                                                                                                                                   # 武曲廉贞贪杀便作经商
        R('破祖破家劳碌', [TT('武曲', '破军')], 'MỌI', [], None, '''chữ "破" của "破祖破家" là động từ, parser nhận nhầm thành sao 破军''', ['破祖破家劳碌']),   # 武曲破军破祖破家劳碌
        R('因财持刀', [T('武曲'), T('地劫', 'tup', an='劫杀'), T('诸杀', 'tup'), T('擎羊', 'tup')], 'MỌI', [], None, '"劫杀" = Địa Kiếp và sát tinh'),   # 武曲劫杀会擎羊因财持刀
        R('财赋之官', [T('武曲'), T('魁钺', 'tup'), DS('庙旺', '武曲')]),                                                                      # 武曲魁钺居庙旺财赋之官
        R('位横发资财', [T('武曲'), T('贪狼', 'tup')], 'Tài Điền'),                                                                            # 武曲贪狼财宅位横发资财
        DG,                                                                                                                                   # 武曲贪狼加杀忌技艺之人
        R(['于', '地木压雷惊'], [T('武曲'), T('破廉', 'tup'), CHI('卯')]),                                                                            # 武曲破贞于卯地木压雷惊
        R('宿丧命因财', [T('武曲'), T('羊陀', 'tup'), T('火星', 'tup')]),                                                                       # 武曲羊陀兼火宿丧命因财
        R('星为寡宿', [T('武曲')], 'MỌI', [BT('chú: Hỏa Tinh mềm yếu, vợ giành quyền chồng mới tránh hình khắc; hai cương cứng đối địch → hình khắc sinh ly', [])]),   # 武曲之星为寡宿
    ],
    # ═══ 贪狼 ═══
    '贪狠庙': [
        R('宫豪富家资侯伯贵', [T('贪狼'), T('铃火', 'tup'), CHI('辰戌丑未', an='四墓')], 'MỌI', [BT('chú: Thìn/Tuất tốt, Sửu/Mùi thứ hai; giữ/chiếu đều luận cát', [])]),   # 贪狼遇铃火四墓宫豪富家资侯伯贵
        R('寿元长', [T('贪狼'), DS('庙', '贪狼')]),                                                                                            # 贪狠入庙寿元长
        R('屠宰之人', [T('贪狼'), T('七杀', 'tup'), K(LOAI('cat', 'tup'))]),                                                                    # 贪狼会杀无吉曜屠宰之人
        R('鼠窃狗偷之辈终身不能有为', [T('贪狼'), CHI('子午卯酉')], 'Mệnh', [BT('chú: sinh Thân/Tý/Thìn → Mệnh ở Tý; Dần/Ngọ/Tuất → Mệnh Ngọ; Hợi/Mão/Mùi → Mệnh Mão; Tỵ/Dậu/Sửu → Mệnh Dậu',
             [BAT_KY(TAT_CA(CHISINH('申子辰'), CHI('子', chu=True)), TAT_CA(CHISINH('寅午戌'), CHI('午', chu=True)), TAT_CA(CHISINH('亥卯未'), CHI('卯', chu=True)), TAT_CA(CHISINH('巳酉丑'), CHI('酉', chu=True)))])], None, 'theo chú: "申子辰人命坐子宫…"'),   # 贪狠子午卯酉鼠窃狗偷之辈终身不能有为
        R('寿考永如彭租', [T('贪狼'), LOAI('cat', 'tup'), VONG('truongSinh', 'Trường Sinh')], 'Mệnh', [BT('chú: sinh Dần/Ngọ/Tuất (hỏa): Mệnh ở Dần (mộc) hoặc Thân (kim)', [BAT_KY(TAT_CA(CHISINH('寅午戌'), CHI('寅申', chu=True)))])], None, 'theo chú: "命坐寅木申金"'),   # 贪狼加吉坐长生寿考永如彭租
        R('不为屠户亦遭刑', [T('贪狼'), CHI('巳亥'), T('诸杀', 'tup')], 'MỌI', [BT('chú: hưởng phúc không lâu', [])]),                            # 贪狠巳亥加杀不为屠户亦遭刑
        R('同行晚景边夷神服', [T('贪狼'), T('武曲', 'tup')], 'Mệnh', [BT('chú: ba mươi năm sau phát tài; Vũ Khúc tọa Mệnh/chiếu; Thìn/Tuất tốt, Sửu/Mùi thứ hai', [])], None, '"贪狼同行" = 贪狼 đi cùng 武曲 (chú: "坐命武曲守照"); theo chú: "坐命武曲守照"'),                                                                          # 贪狼同行晚景边夷神服
        R('先贫而后富', [T('贪狼'), T('武曲', 'tup')], 'Mệnh', [BT('chú: Mệnh có 紫微/日月/左右/昌曲, hạn gặp Lộc/Quyền/Khoa → luận quý hiển',
          [T(['紫微', '太阳', '太阴', '左辅', '右弼', '文昌', '文曲'], vi='tup')])], None, 'theo chú: "命有紫微日月左右昌曲"'),                                                        # 贪武先贫而后富
        R('女偷香而男鼠窃', [TT('贪狼', '诸杀')], 'MỌI'),                                                                                       # 贪狼加杀同乡女偷香而男鼠窃
        R('命反不长', [TT('贪狼', '武曲'), K(LOAI('cat', 'tup'))], 'Thân', [BT('chú: Mệnh không cát tinh, Thân có 贪武 → cô nghèo', [])]),        # 贪狼武曲同守身无吉命反不长
        R('贪财无厌作经商', [T('贪狼'), TT('太阴', '七杀', vi='tup'), T('天同', 'tup'), T('机梁', 'tup')], 'MỌI', [], None, '''chữ "贪" của "贪财" là từ thường, parser nhận nhầm thành sao 贪狼''', ['贪财']),                                               # 贪月同杀会机梁贪财无厌作经商。
        R('名为泛水桃花', [T('贪狼'), T('羊陀', 'tup'), CHI('亥子')], 'MỌI', [BT('chú: có cát tinh → cát', [LOAI('cat', 'tup')])]),                # 贪遇羊陀居亥子名为泛水桃花
        R('宫号曰风流彩杖', [TT('贪狼', '陀罗'), CHI('寅')]),                                                                                   # 贪狼陀罗在寅宫号曰风流彩杖
        R('宫为下格', [TT('贪狼', '武曲'), CHI('申'), T('化忌', 'tup', chu=True)], 'MỌI', [], None, 'Hóa Kỵ theo chú ("化忌方论")'),                 # 贪武申宫为下格
        R(['宫', '百工通'], [TT('贪狼', '武曲'), CHI('寅申巳亥辰戌丑未', an='四生四墓'), T('破军', 'tup'), T('化忌', 'tup'), T('七杀', 'tup')]),         # 贪武四生四墓宫破军忌杀百工通
        R('迷恋酒以忘身', [T('贪狼'), T('武曲', 'tup'), T('破军', 'tup'), K(LOAI('cat', 'tup'))], 'MỌI', [BT('chú: hoặc làm thủ nghệ', [])]),      # 贪武破军无吉曜迷恋酒以忘身
        R('男多浪荡女多淫', [TT('贪狼', '廉贞')]),                                                                                              # 贪狼廉贞同度男多浪荡女多淫
        R('多嫉妒', [T('贪狼'), GT('nu')], 'Mệnh', [BT('chú: ở Hợi/Tý gặp 羊陀 → kiểu ghen tuông', [CHI('亥子', chu=True), T('羊陀', 'tup')]),
          BT('chú: gặp Lộc Mã → không đẹp', [T('禄', 'tup'), T('天马', 'tup')])]),                                                           # 女命贪狼多嫉妒
    ],
    # ═══ 廉贞 ═══
    '廉贞庙': [
        R(['宫', '富贵声扬播远名'], [T('廉贞'), CHI('申未'), K(T('诸杀', 'tup'))], 'MỌI', [BT('chú: là cách "xiong tú chầu nguyên"; thêm sát → người thường', [T('诸杀', 'tup')])]),   # 廉贞申未宫无杀富贵声扬播远名
        R(['宫', '公胥无面官人'], [T('廉贞'), CHI('卯酉'), T('诸杀', 'tup')], 'MỌI', [BT('chú: hoặc người khéo thủ nghệ', [])]),                           # 廉贞卯酉宫加杀公胥无面官人
        DG,                                                                                                                                   # 廉贞暗臣曹吏贪婪
        R('作具戎', [T('廉贞'), T('贪杀', 'tup'), T('破军', 'tup'), T('武曲', 'tup')], 'Thiên Di', [BT('chú: e rằng "武曲" là 文曲', [T('文曲', 'tup')])]),   # 廉贞贪杀破军逢武曲迁移作具戎
        R('反为积富之人', [TT('廉贞', '七杀'), DS('庙旺', ['廉贞', '七杀'])], 'MỌI', [BT('chú: Thất Sát ở Ngọ là kỳ cách; ở hãm + Hóa Kỵ → bần tiện tàn tật',
          [BAT_KY(CHI('午', chu=True), TAT_CA(DS('陷', ['廉贞', '七杀']), T('化忌', 'tup')))])]),                                             # 廉贞七杀居庙旺反为积富之人
        R('居陷地自缢投河', [T('廉贞'), T('破军', 'tup'), T('火星', 'tup'), DS('陷', ['廉贞', '破军', '火星'])]),                                # 廉贞破火居陷地自缢投河
        R(['居', '流荡天涯'], [TT('廉贞', '七杀'), CHI('巳亥')]),                                                                                     # 廉贞七杀居巳亥流荡天涯
        R('仲由威猛', [T('廉贞'), DS('庙', '廉贞'), VONG('bacSi', 'Tướng Quân', an='遇将军')], 'Mệnh', [BT('chú: Giáp sinh Mệnh Dậu; Ất → Hợi; Bính/Mậu → Dậu; Đinh/Kỷ → Dần; Canh → Tý; Tân → Mão; Quý → Thân',
             [BAT_KY(TAT_CA(CAN('甲'), CHI('酉', chu=True)), TAT_CA(CAN('乙'), CHI('亥', chu=True)), TAT_CA(CAN('丙戊'), CHI('酉', chu=True)), TAT_CA(CAN('丁己'), CHI('寅', chu=True)),
                    TAT_CA(CAN('庚'), CHI('子', chu=True)), TAT_CA(CAN('辛'), CHI('卯', chu=True)), TAT_CA(CAN('癸'), CHI('申', chu=True)))])], None, '"将军" = sao Tướng Quân của vòng Bác Sĩ; theo chú: "甲生人坐酉，乙生人坐亥…" (Mệnh ở cung ấy)'),                                                                                        # 仲由威猛廉贞入庙遇将军
        R('遭刑戮', [TT('廉贞', '四杀')], 'MỌI', [BT('chú: cùng 羊陀火铃 là vậy; nếu an sao này cùng nhau, tất bị hình戮 cả đời', [])]),           # 廉贞四杀遭刑戮
        ND('''phần chú nói "流年太岁并小限坐宫，又值白虎加临" — trong vòng Thái Tuế, Thái Tuế và Bạch Hổ cách nhau 8 cung nên không thể cùng đến một cung; sách không nói rõ; engine không tự đoán''', 'luu'),   # 廉贞白虎刑杖难逃
        R('死于外道', [T('廉贞'), T('杀破', 'tup')], 'Thiên Di'),                                                                                # 廉贞杀破会迁移死于外道
        R('加纽难逃', [T('廉贞'), T('擎羊', 'tup'), T('诸杀', 'tup')], 'Quan Lộc'),                                                              # 廉贞羊杀居官禄加纽难逃
        R('清白能相守', [T('廉贞')], 'Mệnh', [BT('chú: nữ mệnh Giáp/Kỷ/Canh/Quý Mệnh ở Thân/Dậu/Hợi/Tý; Bính/Tân/Ất/Mậu Mệnh ở Dần/Mão/Tỵ/Ngọ; Thìn/Tuất/Sửu/Mùi → phản bần',
             [GT('nu'), BAT_KY(TAT_CA(CAN('甲己庚癸'), CHI('申酉亥子', chu=True)), TAT_CA(CAN('丙辛乙戊'), CHI('寅卯巳午', chu=True))), CHI('辰戌丑未', chu=True)])], None, 'chữ "相" ở đây = "lẫn nhau" (能相守), không phải sao 天相; theo chú: "女人甲己庚癸安命申酉亥子…"'),                                                                   # 廉贞清白能相守
    ],
    # ═══ 巨门 ═══
    '巨门庙': [
        R(['宫', '先驰名而食禄'], [CHI('申', an='申'), CHIVI('doi', '寅'), T('巨日', 'doi')], 'Mệnh', [], None, '"巨日寅宫立命申": 巨日 ở Dần, Mệnh ở Thân'),                  # 巨日寅宫立命申先驰名而食禄
        R(['命宫', '位食禄驰名'], [TT('巨门', '太阳'), CHI('寅')], 'Mệnh'),                                                                              # 巨日命宫寅位食禄驰名
        R(['宫', '驰名食禄'], [CHI('寅', an='寅'), CHIVI('doi', '申'), T('巨日', 'doi')], 'Mệnh', [], None, '"巨日申宫立命寅": 巨日 ở Thân, Mệnh ở Dần'),                      # 巨日申宫立命寅驰名食禄
        R('石中隐玉福兴隆', [T('巨门'), CHI('子午'), T('科权禄', 'tup')], 'MỌI', [BT('chú: giàu và con quý; Tân/Quý → thượng cách; Đinh/Kỷ → thứ hai; Bính/Mậu → con trai', [BAT_KY(CAN('辛癸'), CAN('丁己'), CAN('丙戊'))])]),   # 巨门子午科权禄石中隐玉福兴隆
        R(['命立', '宫亦妙'], [T('巨日', 'doi'), CHI('申')], 'Mệnh'),                                                                             # 巨日命立申宫亦妙
        R(['宫', '食禄驰名'], [T('巨门'), CHI('亥'), CHIVI('doi', '巳'), T('太阳', 'doi')], 'MỌI', [], None, '"巨在亥宫日在巳": Cự Môn ở Hợi, Thái Dương ở Tỵ (đối cung)'),   # 巨在亥宫日在巳食禄驰名
        R(['宫', '反为不佳'], [T('巨门'), CHI('巳'), CHIVI('doi', '亥'), T('太阳', 'doi')], 'MỌI', [], None, '"巨在巳宫日在亥": Cự Môn ở Tỵ, Thái Dương ở Hợi (đối cung)'),   # 巨在巳宫日在亥反为不佳
        R('亦为奇', [BAT_KY(TAT_CA(T('太阳'), CHI('午', chu=True), T('巨门', 'tup')), TAT_CA(T('巨门'), CHI('戌', chu=True), T('太阳', 'tup')))], 'MỌI',
          [BT('chú: ví dụ 日 ở Ngọ, 巨 ở Tuất; luận nhiều phương; 日 kỵ hãm', [DS('陷', '太阳')])], None, '"巨日拱照": Thái Dương và Cự Môn chiếu nhau (tam hợp)'),   # 巨日拱照亦为奇
        R('至公卿', [TT('巨门', '天机'), CHI('卯'), CAN('乙辛己丙')], 'MỌI', [BT('chú: không quý thì giàu; người Giáp → thường (Lộc ở Dần, Kình ở Mão phá cách)', [CAN('甲')])]),   # 巨机居卯乙辛己丙至公卿
        R(['上', '者纵有财官也不终'], [TT('巨门', '天机'), CHI('酉'), T('科权禄', 'tup', an='化吉')], 'MỌI', [BT('chú: thêm Hóa Kỵ → càng hung', [T('化忌', 'tup')])], None,
          '"化吉" = mang hóa cát (Lộc/Quyền/Khoa)'),                                                                                          # 巨机酉上化吉者纵有财官也不终
        R(['宫', '命遇反为奇'], [T('巨门'), CHI('辰'), T('化忌'), CAN('辛')]),                                                                     # 巨门辰宫化忌辛人命遇反为奇
        R('为下格', [TT('巨门', '天机'), CHI('丑未')]),                                                                                          # 巨机丑未为下格
        R('必生异痣', [T('巨门'), T('陀罗', 'tup')]),                                                                                            # 巨门陀罗必生异痣
        R('羸黄困弱盗而娼', [T('巨门'), T('羊陀', 'tup')], 'Thân Mệnh Tật', [], None, '"身命疾厄": xét ở Mệnh, Thân và Tật Ách (mỗi cung một lần)'),       # 巨门羊陀于身命疾厄羸黄困弱盗而娼
        R('而凶', [T('巨门'), T('四杀', 'tup'), DS('陷', ['巨门', '擎羊', '陀罗', '火星', '铃星'])]),                                            # 巨门四杀陷而凶
        R('防缢死投河', [T('巨门'), T('火星', 'tup'), T('羊陀', 'tup'), LOAI('sat6', 'tup', an='恶曜')]),                                                                        # 巨火擎羊陀逢恶曜防缢死投河
        R(['星', '恶', '死于外道'], [T('巨门'), T('铃火', 'tup')], 'MỌI', [], 'han'),                                                                        # 巨火铃星逢恶限死于外道
        R('为破荡', [TT('巨门', '天机')], 'MỌI', [BT('chú: nữ mệnh 巨机 ở Mão/Dậu: giàu nhưng dâm; ở hãm → hạ tiện', [GT('nu'), CHIVI('tup', '卯酉', chu=True), DS('陷', ['巨门', '天机'])])]),   # 巨宿天机为破荡
    ],
    # ═══ 七杀 ═══
    '七杀庙': [
        R('一生爵禄荣昌', [T('七杀'), CHI('寅申子午')], 'Mệnh', [BT('chú: là cách "Thất Sát chầu Đẩu"', [])], None, 'theo chú: "为七杀朝斗格" (cách của cung Mệnh)'),                                 # 七杀寅申子午一生爵禄荣昌
        DG,                                                                                                                                   # 七杀破军专依羊铃之虐
        R('路上埋尸', [TT('七杀', '廉贞')], 'MỌI', [BT('chú: ở hãm thêm Hóa Kỵ → càng hung', [DS('陷', ['七杀', '廉贞']), T('化忌', 'tup')])]),   # 七杀廉贞同位路上埋尸
        R('宜出外诸般手艺不能精', [TT('七杀', '破军')]),                                                                                         # 七杀破军宜出外诸般手艺不能精
        R(['临', '灾伤'], [T('七杀'), BAT_KY(LUUHOA('Kỵ'), T('刑忌'))], 'Thân Mệnh', [BT('chú: gặp 紫微/天相/禄存 → hóa giải', [T(['紫微', '天相', '禄存'], 'tup')])], 'luu',
          '"流年刑忌": năm lưu có sao mang lưu hóa Kỵ, hoặc 天刑/化忌 sẵn ở cung'),                                                            # 七杀临身命流年刑忌灾伤
        ND('''câu đòi "绝地" (đất Tuyệt của NGŨ HÀNH sao) — sách không cho ngũ hành từng sao nên không tính được vòng trường sinh của sao; engine không tự suy'''),   # 杀临绝地会羊陀颜回夭折
        R('腰陀背曲阵中亡', [T('七杀'), T('四杀', 'tup')], 'MỌI', [BT('chú: Thất Sát với Linh/Hỏa → chết nơi trận; lại có bệnh nguy', [])]),   # 七杀重逢四杀腰陀背曲阵中亡
        DG,                                                                                                                                   # 七杀火羊贪且贱屠宰之人
        R('刑戮灾迍', [T('七杀'), T('羊铃'), LUVONG('Bạch Hổ', an='白虎')], 'MỌI', [], 'luu'),                                                 # 七杀羊铃流年白虎刑戮灾迍
        ND('''câu có chữ "二官符" — sách không giải thích "二" là gì; engine không tự đoán''', 'luu'),                                         # 七杀流羊二官符离乡遭配
        R(['守照', '岁', '限', '生人命安', '擎羊', '西宫主凶亡'], [T('七杀', 'tup'), CHI('卯酉'), CHISINH('午'), LUDIEU('Lưu Kình')], 'Mệnh', [], 'luu',
          '''theo chú: "流年羊刃到命，即七杀重逢" — chữ 羊 trong câu là LƯU Kình; "卯西" = 卯酉''', ['擎羊']),                                   # 七杀守照岁限擎羊午生人命安卯西宫主凶亡
        R('沉吟福不荣', [T('七杀')], 'MỌI', [BT('chú: nam có uy quyền, nữ không chỗ thi triển', [GT('nam'), GT('nu')])]),                       # 七杀沉吟福不荣
        R(['临', '终是夭'], [T('七杀')], 'Thân'),                                                                                               # 七杀临身终是夭
        R('切忌贱无疑', [T('七杀'), MOT_NHOM('七杀'), K(LOAI('chinhTinh')), GT('nu')], 'Phúc Đức', [], None,
          '''nguyên văn "幅德" = 福德 (Phúc Đức); "单居" = một mình giữ cung'''),                                                                # 七杀单居幅德女人切忌贱无疑
    ],
    # ═══ 破军 ═══
    '破军庙': [
        R(['宫', '官资清显至三公'], [T('破军'), CHI('子午'), K(T('诸杀', 'tup'))], 'MỌI', [BT('chú: Giáp/Quý → hợp cách; "丁巳" → thứ hai; "丙戌" → khốn (nguyên văn ghi can-chi không nhất quán)', [])]),   # 破军子午宫无杀官资清显至三公
        R('男多浪荡女多淫', [T('破军'), T('贪狼', 'tup'), T('禄', 'tup'), T('天马', 'tup')]),                                                   # 破军贪狼逢禄马男多浪荡女多淫
        R('同乡水中作冢', [T('破军'), T('巨门', 'tup', an='暗')], 'MỌI', [BT('chú: 破 và 巨 không cùng cung — hoặc chiếu Mệnh, hoặc ở Thiên Di', [])], None,
          '''"暗巨" = 巨门 (sao "tối"); luật dùng tam phương tứ chính theo chú'''),                                                            # 破军暗巨同乡水中作冢
        DG,                                                                                                                                   # 破军火铃奔波劳碌
        R('一曜性难明', [T('破军'), DONTHU('破军')], 'Mệnh', [BT('chú: luận theo nam/nữ mệnh', [GT('nam'), GT('nu')])], None, 'theo chú: "男女命论"'),                         # 破军一曜性难明
        R('位到处乞求', [T('破军', an='破'), VONG('bacSi', ['Đại Hao', 'Tiểu Hao'], an='耗'), T('羊铃', 'tup')], 'Quan Lộc', [BT('chú: 贪狼 ở Tý/Ngọ/Mão/Dậu thì xem chú của 贪狼', [])], None,
          '''"破耗" = 破军 và sao Hao (vòng Bác Sĩ)'''),                                                                                       # 破耗羊铃官禄位到处乞求
    ],
    # ═══ 擎羊 (gồm cả dòng 陀罗, 火星, 铃星) ═══
    '擎羊庙': [
        R('富贵声扬', [T('擎羊'), DS('庙', '擎羊')], 'MỌI', [BT('chú: thêm cát mới luận', [LOAI('cat', 'tup')])]),                             # 擎羊入庙富贵声扬
        R('威权压众', [TT('擎羊', '火星')], 'MỌI', [BT('chú: sinh Thìn/Tuất tốt, Sửu/Mùi thứ hai', [BAT_KY(CHISINH('辰戌'), CHISINH('丑未'))])]),   # 羊火同宫威权压众
        R('腰驼背曲之人', [T('四杀')], 'Thân Mệnh'),                                                                                                    # 羊陀铃火守身命腰驼背曲之人
        R('非夭折而刑伤', [T('擎羊'), CHI('子午卯酉')], 'MỌI', [BT('chú: Ngọ hung nhất, Mão thứ hai, Tý/Dậu lại thứ hai; cách "đầu ngựa mang tên", cát nhiều thì không luận', [])]),   # 擎羊子午卯酉非夭折而刑伤
        R('李广难封', [T('擎羊'), VONG('bacSi', 'Lực Sĩ', an='逢力士')], 'Mệnh', [BT('chú: Giáp sinh Mệnh Mão; Bính → Ngọ; Canh → Dậu; Nhâm → Tý; cát nhiều → thường; thêm sát → hung',
             [BAT_KY(TAT_CA(CAN('甲'), CHI('卯', chu=True)), TAT_CA(CAN('丙'), CHI('午', chu=True)), TAT_CA(CAN('庚'), CHI('酉', chu=True)), TAT_CA(CAN('壬'), CHI('子', chu=True)))])], None, 'theo chú: "甲生人命卯，丙生人命午…"'),   # 擎羊逢力士李广难封
        R('发财凶则忌', [T('四杀'), LOAI('cat', 'tup')], 'MỌI', [BT('vế "凶则忌": gặp hung thì kỵ', [LOAI('sat6', 'tup')])]),                 # 羊陀火铃逢吉发财凶则忌
        R(['坐', '灾伤'], [TT('擎羊', '铃星'), LUVONG('Bạch Hổ', an='白虎')], 'Mệnh', [BT('chú: Bạch Hổ của năm lưu lại đến cung Mệnh', [])], 'luu'),   # 羊铃坐命流年白虎灾伤
        R(['宫', '凶'], [T('擎羊', 'doi'), CHIVI('doi', '酉'), CAN('庚'), BAT_KY(LUDIEU('Lưu Kình'), LUDIEU('Lưu Đà'))], 'Mệnh', [BT('chú: cung khác cũng kỵ; Mệnh có 羊陀; lưu năm gặp 羊陀 = 迭并', [T('羊陀', 'tup')])],
          'luu', '"对守在酉宫": Kình giữ cung đối (Dậu), Mệnh ở Mão; "岁迭羊陀" = lưu năm Kình/Đà迭并'),                                       # 擎羊对守在酉宫岁迭羊陀庚命凶
        R('为败局', [T('化忌'), GIAP('擎羊', '陀罗')], 'Mệnh', [BT('chú: ví dụ Mệnh ở Thân có sao Kỵ, Kình ở Dậu, Đà ở Mùi giáp; Mệnh và năm lưu → hung; đơn thủ Lộc Tồn không cát tinh cùng cung cũng có họa', [])], None, 'theo chú: "假如安命在申宫，又逢忌星…"'),   # 羊陀夹忌为败局
        R('破面字斑痕', [T('羊陀'), T('铃星', an='铃')], 'MỌI', [], 'luu', '"流年铃破": lưu năm gặp Linh Tinh phá tướng; chữ 破 là động từ, parser nhận nhầm thành sao 破军', ['破']),   # 羊陀流年铃破面字斑痕
        R('为下格', [TT('擎羊', '火星')]),                                                                                                       # 擎羊火星为下格
        R('西施倾殒身', [T('擎羊'), LUDIEU('Lưu Kình')], 'MỌI', [BT('chú: hạn và năm lưu gặp lại nhau', [HAN_TAI_GOC()])], 'luu', '"重逢流羊": Kình sẵn ở cung + LƯU Kình của năm lưu đến'),   # 擎羊重逢流羊西施倾殒身
        R('非夭折而刑伤', [T('陀罗'), CHI('巳亥寅申')], 'MỌI', [BT('chú: tôi thử thấy nhiều người xa quê lập nghiệp ở ngoài cũng tốt; chủ có vẻ bị phá tướng', [])]),   # 陀罗巳亥寅申非夭折而刑伤
        DG,                                                                                                                                   # 火铃相遇名振诸邦
        R('为败局', [GIAP('火星', '铃星')], 'Mệnh', [BT('chú: cát nhiều còn được; kỵ giáp Hóa Kỵ; đi hạn/lưu năm đến nơi ấy… (nguyên văn chú không rõ)', [])]),   # 火铃夹命为败局
        R('宫亦为福论', [T('火铃'), DS('旺', ['火星', '铃星'])]),                                                                                 # 火铃旺宫亦为福论
        R('为下格', [T('擎羊'), T('铃火', 'tup')], 'MỌI', [BT('chú: nữ mệnh miếu/vượng còn được; hãm → hạ tiện, nghèo, yểu',
          [GT('nu'), BAT_KY(DS('庙旺', ['擎羊', '火星', '铃星']), DS('陷', ['擎羊', '火星', '铃星']))])]),                                     # 擎羊火铃为下格
    ],
    # ═══ 魁钺 ═══
    '魁钺': [
        R('为奇格', [GIAP('魁钺', '魁钺')], 'Mệnh'),                                                                                                  # 魁钺夹命为奇格
        R('多折桂', [T('魁钺')], 'Thân Mệnh', [BT('chú: có cát mới luận; ở Mệnh/Thân là nhất; tam phương kém hơn', [LOAI('cat', 'tup'), T('魁钺', 'tup')])]),                           # 魁钺命身多折桂
        R(['扶', '台辅贵'], [T('魁钺'), T('昌曲'), T('禄存'), K(BAT_KY(T('天刑', 'tup', an='刑'), T('七杀', 'tup')))], 'Thân Mệnh', [], None, 'chú: "命身妙，三方次"; "刑杀" sách không định nghĩa ở đây — luật đọc theo đúng token (天刑 và 七杀 ở tam phương tứ chính); dòng kế tiếp chú "杀乃羊铃空劫"; theo chú: "命身妙，三方次"'),   # 魁钺昌曲禄存扶刑杀无冲台辅贵
        R('痼疾尤多', [T('魁钺'), T(['擎羊', '铃星', '地劫', '天空'], 'tup')], 'MỌI', [], None, 'theo chú của sách: "杀乃羊铃空劫" (parser gộp 杀凑 = 6 sát)', (),
          [['杀凑', ['擎羊', '铃星', '地劫', '天空']]]),                                                                                                                   # 魁钺重逢杀凑痼疾尤多
        R('辅星为福寿', [T('魁钺')], 'Mệnh', [], None, '"辅星" = sao giúp (chú: "二星在命"), không phải sao 左辅; parser nhận nhầm thành 左辅; theo chú: "二星在命，诸宫福寿双全"', ['辅星']),                     # 魁钺辅星为福寿
    ],
    # ═══ 左右 ═══
    '左右文昌位至台辅': [
        R('为贵格', [GIAP('左辅', '右弼')], 'Mệnh'),                                                                                                                         # 左右夹命为贵格
        R('终身福厚', [TT('左辅', '右弼')], 'Mệnh Di', [BT('chú: ở tam phương thì thứ hai', [TT('左辅', '右弼', vi='tup')])]),                                                    # 右弼左辅终身福厚
        R('披罗衣紫', [T('左右')], 'Mệnh', [], None, '''"左右同宫" = Tả hoặc Hữu cùng cung Mệnh (ví dụ của chú: "辰戌宫安命，正月七月生者" chỉ có một trong hai sao); "三方勿论" = không xét tam phương'''),   # 左右同宫披罗衣紫
        R('宫离宗庶出', [BAT_KY(TAT_CA(MOT_NHOM('左右', an='单守'), K(LOAI('chinhTinh'))), MOT_NHOM('左右', vi='tup', an='照'))], 'Mệnh',
          [BT('chú: tam phương hợp 紫微/天相/天府 thì cát', [T(['紫微', '天相', '天府'], 'tup')])], None, '''"单守" = một mình Tả (hoặc Hữu) giữ Mệnh và Mệnh không có chính diệu (chú: "身命无正曜是也"); "照" = ở tam phương tứ chính chiếu tới'''),   # 左右单守照命宫离宗庶出
        RV('MỌI', V(['遭刑盗'], [T('左右'), T('廉贞'), T('擎羊')], nhan='Tả/Hữu với Liêm Trinh, Kình Dương'), V(['当生暗痣'], [T('左右'), T('昌曲'), T('羊陀', 'tup')], nhan='Tả/Hữu với Xương/Khúc gặp Kình/Đà'),
           ghiChu='câu hai vế (ngăn bằng "一"): vế nào khớp thì áp kết luận vế ấy', klThem=['一']),                                                                                     # 左右贞羊遭刑盗一左右昌曲逢羊陀当生暗痣
        R('衣禄丰盈', [BAT_KY(T('左右'), GIAP('左辅', '右弼'), T('左右', 'tup'))], 'Tài Quan', [], None, '''"夹拱" = Tả/Hữu giáp cung Tài hoặc Quan, hoặc ở tam phương tứ chính củng; cũng tính cùng ở cung (xem chú câu cùng chữ ở mục 财帛)'''),   # 左右财官兼夹拱衣禄丰盈
        R('为福寿', [T(['左右', '魁钺'], toiThieu=3)], 'Mệnh', [BT('chú: nữ mệnh gặp thì vượng chồng, lợi con', [GT('nu')])], None, '''theo chú: "三星在命论宫" = ít nhất BA trong bốn sao Tả Phụ, Hữu Bật, Thiên Khôi, Thiên Việt ở Mệnh'''),   # 左右魁钺为福寿
        R('福来临', [T('右弼'), T('天相')], 'MỌI',
          [BT('chú: nữ mệnh 天相 + Hữu Bật: Tý (Quý), Dần (Quý/Kỷ), Thân (Giáp/Canh/Quý) → quý cách', [GT('nu'), BAT_KY(TAT_CA(CHI('子'), CAN('癸')), TAT_CA(CHI('寅'), CAN('己癸')), TAT_CA(CHI('申'), CAN('甲庚癸')))]),
           BT('chú: Sửu/Mùi/Hợi không quý; Tý/Ngọ/Mão/Dậu ít phúc', [BAT_KY(CHI('丑未亥'), CHI('子午卯酉'))])]),                           # 右弼天相福来临 (lặp lại câu ở mục 天相)
    ],
    # ═══ 禄存 ═══
    '禄存十二': [
        R('积玉堆金', [T('禄存')], 'Tài Điền', [BT('chú: ở Mệnh mới đáng mừng; có Hóa Lộc, hoặc cùng Hóa Khoa/Hóa Quyền thì càng hay', [T('化禄'), T(['化科', '化权'])])]),   # 禄存守于财宅积玉堆金
        R('利禄宜', [TAI('Thiên Di', '禄存', an='迁移', chi='子午', vi='tup')], 'Thân Mệnh', [], None,
          '''"禄存子午位迁移": Lộc Tồn ở Tý/Ngọ tại cung Thiên Di; Thân hoặc Mệnh gặp (Thiên Di nằm trong tam phương tứ chính của cung đang xét)''', ['利禄']),   # 禄存子午位迁移身命逢之利禄宜
        ND('''sách ghi cách này "见前批注" (xem chú trước) nhưng bản in không có chú định nghĩa; "Lộc sáng / Lộc tối" không tự suy''', None, '明禄暗禄位至公卿'),   # 明禄暗禄位至公卿
        R('终身富贵', [TT('禄存', '化禄', vi='tup', an=['双禄', '重返'])], 'MỌI', [], None, '''"双禄" = Lộc Tồn và Hóa Lộc; "重返" = hội nhau trong tam phương tứ chính (gồm cả cùng cung)'''),   # 双禄重返终身富贵
        ND('''sách không nói sao nào là "xung phá" của Lộc; các chỗ khác trong sách dùng 冲破 với nhiều nhóm sao khác nhau (巨门羊陀 / 火忌 / 四杀 / 耗杀) — engine không tự chọn''', None, '禄逢冲破吉也成凶'),   # 禄逢冲破吉也成凶
        R('吕后专权', [TT('禄存', '化禄', an='双禄')], 'Mệnh', [BT('vế "吕后": nữ mệnh chuyên quyền', [GT('nu')])], None, '''"双禄" = Lộc Tồn và Hóa Lộc cùng ở Mệnh'''),   # 双禄守命吕后专权
        R('厚重多衣禄', [T('禄存')], 'MỌI', [BT('chú: nữ mệnh gả chồng, rể nhập tự thì vượng tài', [GT('nu')])], None, '''"衣禄" = lợi lộc; chữ 禄 là từ thường, parser nhận nhầm thành sao''', ['衣禄']),   # 禄存厚重多衣禄
    ],
    # ═══ 天马 ═══
    '天马': [
        DG,                                                                                                                                   # 禄马最喜交驰
        R('富贵还当封赠', [T('天马'), CHI('寅申巳亥', an='四生')], 'Phu Thê', [], None, '''"四生" = tứ sinh: Dần, Thân, Tỵ, Hợi'''),                                                  # 天马四生妻宫富贵还当封赠
        ND(ND_KHONG_VONG, None, '马遇空亡终身奔走'),                                                                                       # 马遇空亡终身奔走
    ],
    # ═══ 科权禄 ═══
    '科权禄': [
        R('富贵双全', [TT('化科', '化权', '化禄', vi='tup')], 'MỌI', [BT('chú: Lộc Tồn cũng là Lộc; Lộc hội Lộc Tồn thì phú quý hội đủ', [T('禄存', 'tup')]),
          BT('chú: tam phương thì cát kém hơn; hung nhiều thì chẳng đẹp', [LOAI('sat6', 'tup')])]),                                                      # 科权禄合富贵双全
        R('威权压众相王朝', [TT('化禄', '化权', vi='tup'), LOAI('cat', 'tup')], 'Mệnh', [], None, '''"禄权" = đủ cả Hóa Lộc và Hóa Quyền'''),                                     # 禄权命逢合吉威权压众相王朝
        R('双美', [TT('化权', '化禄', vi='tup')], 'Tài Quan', [BT('chú: tam phương cát càng nhiều càng cát', [LOAI('cat', 'tup')]), BT('chú: hung sát tụ họp thì chẳng đẹp', [LOAI('sat6', 'tup')])], None,
          '''"权禄" = đủ cả Hóa Quyền và Hóa Lộc; "重逢" = hội nhau trong tam phương tứ chính'''),                                                 # 权禄重逢财官双美
        R('登庸甲第', [T('化科'), T('化权', 'tup')], 'Mệnh', [BT('chú: hoặc Quyền hoặc Lộc đủ cả thì càng đẹp', [T(['化权', '化禄'], 'tup')])]),                        # 科命权朝登庸甲第
        R('夫子文章冠世', [TAI('Thiên Di', '化禄', an='迁移', chi='子午', vi='tup')], 'Mệnh',
          [BT('chú: Mệnh có Thái Dương cùng Hóa Lộc ở Ngọ thì hợp cách', [TT('太阳', '化禄'), CHI('午', chu=True)]), BT('chú: cung khác còn phải xem cát hung của Khoa/Quyền/Lộc đến', [T('科权禄', 'tup')]),
           BT('chú: ví dụ Mệnh ở Tý, Lộc ở Hợi, Quyền ở Sửu → giáp quý', [GIAP('化禄', '化权'), CHI('子', chu=True)])], None,
          '''"化禄子午位迁移": Hóa Lộc ở Tý/Ngọ tại cung Thiên Di (đối cung Mệnh); "夫子" = nhà nho, chàng trai (kết luận)'''),                    # 化禄子午位迁移，夫子文章冠世
        R('虚誉之隆', [TT('化权', '化禄', vi='tup', an='重逢'), T('诸杀', 'tup')], 'MỌI', [], None, '''"权禄" = đủ cả Hóa Quyền và Hóa Lộc; "杀凑" = sát tinh họp lại'''),          # 权禄重逢杀凑虚誉之隆
        R(['名', '苗而不秀'], [T('化科', an='科'), BAT_KY(DS('陷', '化科', an='陷'), T(['擎羊', '陀罗', '地劫', '天空'], 'tup', an='凶神'))], 'MỌI', [], None,
          '''theo chú: "化科陷地，或又加羊陀劫空" → "凶神" = Hóa Khoa ở đất hãm HOẶC thêm 羊陀劫空'''),                                             # 科名陷于凶神苗而不秀
        R('发不主财', [T('禄', an='禄'), DS('弱', ['禄存', '化禄'], an=['弱地', '主'])], 'MỌI', [], None, '''"禄主" = Lộc Tồn hoặc Hóa Lộc; "弱地" = đất yếu (độ sáng hãm/đắc địa không)'''),   # 禄主缠于弱地发不主财
        R('处世荣华', [TT('化权', '化禄')], 'Tài Phúc', [], None, '''"权禄" = đủ cả Hóa Quyền và Hóa Lộc'''),                                                       # 权禄守财福之位处世荣华
        R('纵然官贵也奔波', [TT('化权', '化禄'), LOAI('cat')], 'Nô Bộc', [], None, '''"权禄" = đủ cả Hóa Quyền và Hóa Lộc; "官贵" (quan quý) là kết luận, không phải cung'''),      # 权禄吉星奴仆位纵然官贵也奔波
    ],
    # ═══ 劫空 (gồm cả dòng 天伤) ═══
    '劫空': [
        R('为败局', [GIAP('地劫', '天空')], 'Mệnh', [BT('chú: hạn đi đến cũng hung; giáp Hóa Kỵ cũng hung — cô độc, nghèo, hình thương', [T('化忌', vi='ke')])]),                     # 劫空夹命为败局
        R('楚王丧国绿珠亡', [T('劫空')], 'MỌI', [], 'han', '''"临限" = khi hạn đi đến cung này (mỗi cung một lần)'''),                                                             # 劫空临限楚王丧国绿珠亡
        R(['生处', '犹如半天折翅'], [T('劫空')], 'Mệnh', [], None, '"生处" (nơi sinh) đọc là cung Mệnh — cách đọc tự nhiên nhất; sách không chú'),                                         # 生处劫空犹如半天折翅
        R('之乡生来贫贱', [T('劫空')], 'Tài Phúc', [], None, 'nguyên văn "财幅" = 财福 (Tài Bạch, Phúc Đức)'),                                                                       # 劫空临财幅之乡生来贫贱
        R('仲尼绝粮邓通亡', [T('天伤'), LOAI('sat6', an='恶曜')], 'MỌI', [], None, '''"加恶曜" = thêm sát tinh (羊陀火铃空劫) cùng cung'''),                                   # 天伤加恶曜仲尼绝粮邓通亡
    ],
    # ═══ 命宫 ═══
    '命宫': [
        RV('Mệnh', V(['三', '凶'], [BAT_KY(GIAP('地劫', '天空'), GIAP('火星', '铃星'), GIAP('擎羊', '陀罗'))], nhan='ba nhóm giáp hung'),
           V(['六'], [BAT_KY(GIAP('紫微', '天府'), GIAP('左辅', '右弼'), GIAP('文昌', '文曲'), GIAP('魁钺', '魁钺'), GIAP(['化科', '化权', '化禄'], ['化科', '化权', '化禄']), GIAP('太阳', '太阴'))], nhan='sáu nhóm giáp cát'),
           bt=[BT('chú: hung nhiều cát ít → dẫu cát cũng hung', [LOAI('sat6', 'tup', chu=True)]), BT('chú: cát nhiều hung ít → dẫu hung cũng cát', [LOAI('cat', 'tup', chu=True)]),
               BT('chú: Thân, Mệnh và tam phương lại xét miếu vượng', [])],
           ghiChu='theo chú: ba nhóm giáp hung = 劫空 / 火铃 / 羊陀; sáu nhóm giáp cát = 紫府 / 左右 / 昌曲 / 魁钺 / 科权禄 / 日月'),                    # 三夹命凶六夹吉
        R('二姓延生', [K(LOAI('chinhTinh'))], 'Mệnh'),                                                                                                                     # 命无正曜二姓延生
        R('松柏清秀以难凋', [LOAI('cat', 'tup')], 'Thân Mệnh', [BT('chú: Thái Tuế và đại, tiểu hạn bất lợi thì rốt cuộc thành hung (không kiểm ở đây)', [])], None, 'theo chú: "身命[宫]有吉星"'),   # 命逢吉曜松柏清秀以难凋
        R('柳绿桃红而易谢', [LOAI('sat6', 'tup')], 'MỌI', [BT('chú: sao của cung vượng thì vẫn phát; hung tinh ở đất hãm thì ắt hung', [])], 'han', '''"限逢" = khi hạn đi đến cung này'''),   # 限逢凶曜柳绿桃红而易谢
        ND('''câu tổng quát về Mệnh "vững" và vận "nâng đỡ" — sách không định nghĩa cách đo Mệnh mạnh/yếu; chú chỉ cho ví dụ (Mệnh, hạn bình thường mà tam phương có cát tinh)''', None, '命实运生如旱苗而得雨'),   # 命实运生如旱苗而得雨
        ND('''câu tổng quát về Mệnh "suy" và vận "yếu" — sách không định nghĩa cách đo (chú: Mệnh tọa đất hãm với Hóa Kỵ, Thái Tuế và hạn gặp ác diệu)''', None, '命衰运弱如嫩草而遭霜'),   # 命衰运弱如嫩草而遭霜
        ND('''vế "官杀重" (Quan, Sát nặng) — sách không định nghĩa; engine không tự đoán''', None, '命有吉星官杀重纵有财官也辛苦'),                                                      # 命有吉星官杀重纵有财官也辛苦
    ],
    # ═══ 身宫 ═══
    '身宫': [
        RV('Thân', V(['三', '凶'], [BAT_KY(GIAP('地劫', '天空'), GIAP('火星', '铃星'), GIAP('擎羊', '陀罗'), T('化忌', vi='ke'))], nhan='ba nhóm giáp hung (+ Hóa Kỵ ở cung kề, theo chú)'),
           V(['六'], [BAT_KY(GIAP('紫微', '天府'), GIAP('左辅', '右弼'), GIAP('文昌', '文曲'), GIAP('魁钺', '魁钺'), GIAP(['化科', '化权', '化禄'], ['化科', '化权', '化禄']), GIAP('太阳', '太阴'))], nhan='sáu nhóm giáp cát'),
           bt=[BT('chú: sáu nhóm quý giáp, gặp cát thì rất hay', [LOAI('cat', 'tup', chu=True)])],
           ghiChu='theo chú mục 命宫 (ba/sáu nhóm giáp) và chú ở đây (thêm "夹忌": Hóa Kỵ ở cung kề)'),                                            # 三夹身凶六夹吉
        R('富贵双全', [LOAI('cat', 'tup', an='命'), TAI_LOAI('Thân', 'cat')], 'Mệnh', [], None, '''"身命俱吉": Mệnh (đang xét) và Thân đều có cát tinh'''),                           # 身命俱吉富贵双全
        R('亦为美论', [TAI_LOAI('Thân', 'cat'), TAI_LOAI('Mệnh', 'hung')], 'Mệnh', [], None, '''"身吉命凶": Thân có cát tinh, Mệnh có hung tinh (sát tinh hoặc Hóa Kỵ)'''),        # 身吉命凶亦为美论
        ND('''vế "命弱身强" — sách không định nghĩa cách đo mạnh/yếu của Mệnh và Thân''', None, '命弱身强财源不聚'),                                                                 # 命弱身强财源不聚
    ],
    # ═══ 纳音 ═══
    '纳音': [
        ND('''câu đòi MỘ (khố) theo NGŨ HÀNH NẠP ÂM của năm sinh — engine chưa tính vòng 12 stage của nạp âm; sách chỉ cho ví dụ ("水生人墓辰")''', None, '纳音墓库看何宫'),   # 纳音墓库看何宫
        ND('''câu đòi đất BẠI theo ngũ hành nạp âm của năm sinh — engine chưa tính; chú của sách không rõ ("水土长生见甲申，乃金星为水宫之主")''', None, '生逢败地发也虚花'),   # 生逢败地发也虚花
        ND('''câu đòi đất TUYỆT theo ngũ hành nạp âm của năm sinh và sao Kim tại cung — engine chưa tính vòng 12 stage của nạp âm''', None, '绝处逢生花而不败'),                       # 绝处逢生花而不败
    ],
    # ═══ 财帛 ═══
    '财帛': [
        R('不贵则富', [GIAP('太阳', '太阴'), LOAI('cat', 'tup', an='吉曜')], 'Tài Bạch', [], None, '''chú: Tài Bạch ở Mùi có Thiên Phủ giữ, 日 ở Ngọ, 月 ở Thân giáp cung Tài'''),          # 日月夹财加吉曜不贵则富
        R('衣禄丰隆', [BAT_KY(T('左右'), GIAP('左辅', '右弼'), T('左右', 'tup'))], 'Tài Quan', [], None, '''"夹拱" = Tả/Hữu giáp Tài hoặc Quan, hoặc ở tam phương tứ chính củng; cũng tính cùng ở cung (chú: "左右同财帛宫")'''),   # 左右财官兼夹拱衣禄丰隆
    ],
    # ═══ 财宅 ═══
    '财宅': [
        R('多为财赋之官', [T('紫微'), T('辅弼')], 'MỌI', [BT('chú (mục 紫微): ở tam phương thì cát thứ hai; ở Tài Bạch thì là quan tài phú', [T('紫微', 'tup'), T('辅弼', 'tup')])]),   # 紫微辅弼多为财赋之官
        R('多居财赋之任', [T(['武曲', '太阴'])], 'Tài Bạch', [], None, 'theo chú: KHÔNG phải Vũ Khúc và Thái Âm cùng cung; Tài Bạch gặp Vũ Khúc HOẶC Thái Âm'),                       # 武曲太阴多居财赋之任
        R(['更', '富奢翁'], [BAT_KY(T('紫府'), T('武曲')), T('权禄', 'tup')], 'Tài Bạch', [], None, '''"紫府武曲居财帛": 紫微/Thiên Phủ hoặc Vũ Khúc ở Tài Bạch (ba sao không thể cùng một cung); "权禄" = một trong hai hoặc cả'''),   # 紫府武曲居财帛更兼权禄富奢翁
        R('横发资财', [T('武曲'), T('贪狼', 'tup')], 'Tài Điền', [BT('chú: kỵ Không Vong (sách không nói Tuần Không hay Không Vong)', [])]),                                       # 武曲贪狼财宅横发资财
        R('堆金积玉', [T('禄存')], 'Tài Điền'),                                                                                                                             # 禄存守于财宅堆金积玉
    ],
    # ═══ 财福 ═══
    '财福': [
        R('出世荣华', [TT('化权', '化禄')], 'Tài Phúc', [], None, '''"权禄" = đủ cả Hóa Quyền và Hóa Lộc'''),                                                       # 权禄守财福之位出世荣华
        R('之乡生来贫贱', [T('劫空')], 'Tài Phúc'),                                                                                                                        # 劫空临财福之乡生来贫贱
    ],
}


if __name__ == '__main__':
    # kiểm từng khoối đã lập: python3 -I packages/engine/scripts/tu-vi-luan-dot7-tohop-bang.py
    r = json.load(open(os.path.join(_GOC, 'docs', 'tham-khao', 'tu-vi-luan-co-thu-dot7.json'), encoding='utf-8'))
    ds = [x for x in r['doan'] if x['nhom'] == 'G.toHop']
    L.pt.phan_tich([x for x in r['doan']])
    ok, loi = 0, 0
    for tien_to in LUAT:
        con = [x for x in ds if x['tenKhoi'].startswith(tien_to)]
        try:
            dem = L.ap_dung(con, {tien_to: LUAT[tien_to]})
            ok += 1
            print(f'OK   {tien_to:10s}', {k: v for k, v in dem.items() if v})
        except AssertionError as e:
            loi += 1
            print(f'LỖI  {tien_to:10s}', str(e)[:420])
    print(f'\n{ok} khoối OK · {loi} khoối lỗi')

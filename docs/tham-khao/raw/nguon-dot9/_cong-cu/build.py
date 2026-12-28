#!/usr/bin/env python3
# Đợt 9 — R1: dựng docs/tham-khao/tu-vi-cach-cuc-nguon-dot9.json từ các file raw đã lưu trong docs/tham-khao/raw/nguon-dot9/.
# MỌI chữ Hán trong "trich" / "nguyenVanSach" đều do CHƯƠNG TRÌNH CẮT từ file raw (theo số dòng + mỏ neo đầu/cuối);
# chữ Hán gõ tay chỉ có ở mỏ neo (rất ngắn) và nếu mỏ không khớp thì script DỪNG. Dữ liệu raw là dữ liệu không tin cậy: chỉ ĐỌC.
# Chạy: python3 -I -B build.py [đường-dẫn-đích]   (mặc định ghi thẳng docs/tham-khao/tu-vi-cach-cuc-nguon-dot9.json)
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _log  # noqa: E402

TK = _log.TK
RA = 'raw/nguon-dot9/'
# ───────── file raw (relative so với docs/tham-khao) ─────────
JL = RA + 'shixingji.club/ziweidoushujielan.txt'            # 《紫微斗数捷览》 (bản điểm hiệu 心一堂 của 明刊本) — 拾星集
QS1 = RA + 'zh.wikisource.org/zi-wei-dou-shu-quan-shu-juan-1.wiki.txt'
QS2 = RA + 'zh.wikisource.org/zi-wei-dou-shu-quan-shu-juan-2.wiki.txt'
QS3 = RA + 'zh.wikisource.org/zi-wei-dou-shu-quan-shu-juan-3.wiki.txt'
FG = RA + 'www.fushantang.com/dau-so-cach-cuc-q1019.txt'     # 福山堂《斗數格局》 (= 墨谷先生《紫微斗数格局研究》)
FT = RA + 'www.fushantang.com/tai-ve-phu-chu-giai-q1011.txt'  # 福山堂《太微賦》kèm chú
FL = RA + 'www.fushantang.com/luan-menh-yao-quyet-q1013.txt'  # 福山堂《論命要訣》
ZW = RA + 'ziweicn.com/ziwei-jingcheng-071-khong-vong.txt'    # 《紫微斗数精成》空亡
ZP = RA + 'www.ziweishuyuan.com/place-way-581.txt'            # 紫微取象派 排盘第三步
ZQ = RA + 'www.ziweishuyuan.com/ziwei-complete-works-450.txt'  # 紫微取象派 全书批命-七杀
IZ = RA + 'iztro.com/learn-pattern.txt'                       # iztro 紫微研习社 格局
SJ = RA + 'shenjige.cn/geju-yanjiu-heji.txt'                  # 神机阁 墨谷先生 格局研究 (bản giản thể, cùng văn bản với FG)
TJ = RA + 'wiki.tianjiyao.com/pattern-combinations.txt'       # 天机爻 Wiki
AL = RA + 'andylifemap.com/ri-yue-tong-lin-ge.txt'
DS = RA + 'www.dushu.com/nian-xi-zhi-xing-xi.txt'             # 读书网 年系支星系
URL = {
    JL: 'https://shixingji.club/public/ziweidoushujielan',
    QS1: 'https://zh.wikisource.org/wiki/紫微斗數全書/卷一',
    QS2: 'https://zh.wikisource.org/wiki/紫微斗數全書/卷二',
    QS3: 'https://zh.wikisource.org/wiki/紫微斗數全書/卷三',
    FG: 'http://www.fushantang.com/4000/03/q1019.html',
    FT: 'http://www.fushantang.com/4000/03/q1011.html',
    FL: 'http://www.fushantang.com/4000/03/q1013.html',
    ZW: 'https://www.ziweicn.com/s/ziweidoushujingcheng/071.html',
    ZP: 'https://www.ziweishuyuan.com/ziwei-place/place-way/581.html',
    ZQ: 'https://www.ziweishuyuan.com/textbook/ziwei-complete-works/450.html',
    IZ: 'https://iztro.com/learn/pattern',
    SJ: 'https://www.shenjige.cn/details/tZ9EC5c3P.html',
    TJ: 'https://wiki.tianjiyao.com/ziwei/pattern-combinations.html',
    AL: 'https://andylifemap.com/ri-yue-tong-lin-ge/',
    DS: 'https://www.dushu.com/guoxue/105521/1146635.html',
}
REVID = {QS1: 13706661, QS2: 1963110, QS3: 2268626}

_cache = {}


def dong(rel, n):
    if rel not in _cache:
        _cache[rel] = open(os.path.join(TK, rel), encoding='utf-8').read().split('\n')
    return _cache[rel][n - 1]


def cat(rel, n, dau='', cuoi=''):
    """Cắt chuỗi con NGUYÊN VĂN của dòng n: từ lần đầu `dau` xuất hiện tới hết `cuoi` (lần đầu sau đó)."""
    l = dong(rel, n)
    i = l.find(dau) if dau else 0
    if i < 0:
        raise SystemExit(f'mỏ đầu không thấy ở {rel}:{n}: {dau!r}')
    k = len(l)
    if cuoi:
        j = l.find(cuoi, i)
        if j < 0:
            raise SystemExit(f'mỏ cuối không thấy ở {rel}:{n}: {cuoi!r}')
        k = j + len(cuoi)
    s = l[i:k].strip()
    if not s:
        raise SystemExit(f'trích rỗng {rel}:{n}')
    return s


CO, HD = 'co-thu', 'hien-dai'


def N(ten, f, n, ghi_chu='', dau='', cuoi='', cap=CO):
    return {'ten': ten, 'trich': cat(f, n, dau, cuoi), 'file': f, 'dong': n, 'url': URL[f], 'cap': cap, 'ghiChu': ghi_chu}


def xuat(q):
    """Một nguồn theo đúng trường của hợp đồng (+ ghiChu ghép tên nguồn vào đầu)."""
    return {'trich': q['trich'], 'file': q['file'], 'dong': q['dong'], 'url': q['url'], 'cap': q['cap'],
            'ghiChu': (q['ten'] + ' · ' if q['ten'] else '') + q['ghiChu']}


# ───────── tên nguồn + ghi chú chung ─────────
T_JL3 = '《紫微斗数捷览》卷三·（四）定富局 (gồm cả mục định贵局)'
T_JLZ = '《紫微斗数捷览》卷三·（二）斗数骨髓赋注解'
T_JL5 = '《太微赋并注解》— 捷览 卷五'
T_FG = '墨谷先生《紫微斗数格局研究》(bản chép trên 福山堂 q1019)'
T_FT = '《太微賦》kèm chú (福山堂 q1011)'
T_IZ = 'iztro 紫微研习社《紫微斗数格局：组合条件与解读》'
T_DS = '读书网《年系支星系》'
T_ZW = '《紫微斗数精成》空亡（诸星落命宫参断）'
T_ZP = '紫微取象派《排盘第三步》'
G_JL = 'Cổ thư: 明万历九年刻本, bản điểm hiệu của 心一堂 đăng trên 拾星集 (chữ trong [ ] là của ban điểm hiệu)'
G_JL5 = 'Cổ thư: trang ghi rõ 卷五 «据《文本斗数全书》、《连本斗数全集》而增补», trong đó có 《太微赋并注解》'
G_FG = 'Trang hiện đại chép văn bản cách cục của 墨谷先生 (bản giản thể cùng văn bản: shenjige.cn)'
G_FT = 'Chú «假如…» của trang TRÙNG chữ với 《太微赋并注解》 trong 捷览 卷五 (nhiều khả năng là cổ chú) nhưng TRANG KHÔNG GHI NGUỒN nên xếp hien-dai'
G_FT_AN = 'Đoạn «按：» là chú HIỆN ĐẠI của người chép trang (không rõ tác giả)'
G_QS = 'Cổ thư 《紫微斗数全書》 bản wikitext zh.wikisource (revid xem _fetch-log.txt)'
G_IZ = 'Trang hiện đại (thư viện iztro, tác giả SylarLong)'
G_ZW = 'Sách hiện đại 《紫微斗数精成》 đăng trên 紫微斗数学堂'
G_ZS = 'Trang hiện đại 紫微取象派 (刘韫龄)'
G_TJ = 'Trang hiện đại 天机爻 Wiki'
G_SJ = 'Cùng văn bản với 福山堂 q1019 (bản giản thể, một dòng gộp nhiều câu)'
G_DS = 'Trang hiện đại chép nguyên văn sách (bản giản thể, viết tắt)'
G_FL = 'Trang hiện đại chép cổ văn + chú trong ngoặc (không ghi nguồn)'
G_HD = 'Trang hiện đại'
G_CHECK = '校记 HIỆN ĐẠI của ban điểm hiệu, dẫn đọc bản 清文诚堂《全書》'

# ═════════════════════════════ 17 CÁCH CỤC ═════════════════════════════
CACH = [
    dict(id='kc_ban_01', tenHan='生不逢时', dongSach=852, dinhNghia=(
        'Sách chỉ nói «Mệnh ngồi 空亡, gặp 廉贞»; 《捷览》 chép y nguyên, không chú thêm. '
        'Hiện đại: 墨谷 nói Mệnh ngồi 空亡 HOẶC chính tinh hãm địa mà tam phương không cát tinh củng chiếu, hoặc 空亡 lại gặp 廉贞/破军 hãm địa; '
        'iztro nói điều kiện duy nhất là 廉贞 + sao 空亡 ở Mệnh (có tài liệu tính cả 破军). '
        '«空亡» ở đây: cổ thư dùng tên này cho 截路空亡 (正空/傍空 theo can NĂM SINH) và 旬空 (theo 旬 của NĂM SINH) — xem mục «khongVong»; '
        'bản hiện đại 墨谷/iztro dùng «空亡» chung (墨谷 ở cách 禄逢两煞 liệt kê 旬空、截空、天空、地劫). '
        'Đủ để máy kiểm phần «廉贞 ở Mệnh»; phần «空亡» phải chọn định nghĩa (xem khongVong).'),
        nguon=[
            N('《紫微斗数捷览》卷三·（四）定贫贱局', JL, 2975, G_JL),
            N(T_FG, FG, 843, G_FG, cap=HD),
            N(T_IZ, IZ, 664, G_IZ, cap=HD),
            N(T_DS, DS, 261, G_DS, cap=HD),
        ]),
    dict(id='kc_ban_02', tenHan='禄逢两杀', dongSach=853, dinhNghia=(
        'Sách: «禄 ngồi 空亡 lại gặp 空劫 sát tinh»; 《捷览》 chép y nguyên. «禄» là gì: 墨谷 nói rõ «禄存 ở Mệnh HOẶC 化禄 ở Mệnh»; iztro nói «禄存 ở Mệnh»; '
        'cổ thư chỉ viết «禄». «空亡»: 墨谷 liệt kê «旬空、截空、天空、地劫» cùng ở Mệnh; iztro nói «落空亡, gặp 地空/地劫冲会». '
        'Tức cách = [禄存 hoặc 化禄] ở Mệnh + sao 空亡 (旬空/截空; bản hiện đại gộp thêm 天空/地劫) + 空劫/sát tinh. '
        'Chưa nguồn nào xác định «两杀» là hai sao cụ thể.'),
        nguon=[
            N('《紫微斗数捷览》卷三·（四）定贫贱局', JL, 2979, G_JL),
            N(T_FG, FG, 847, G_FG, cap=HD),
            N(T_IZ, IZ, 1116, G_IZ, cap=HD),
            N(T_DS, DS, 306, G_DS, cap=HD),
            N(T_ZW, ZW, 11, G_ZW + ' — câu này nối với định nghĩa «天空、截空、旬空均属空亡星» (dòng 7, xem khongVong)', cap=HD),
        ]),
    dict(id='kc_ban_03', tenHan='马落空亡', dongSach=854, dinhNghia=(
        'Sách: «Mã đã rơi vào 空亡 thì dù 禄 xung hội cũng vô dụng, chủ bôn ba»; 《捷览》: «马既空，虽禄冲无用，主一世奔驰». '
        '«空亡» là gì — cổ chú trả lời rõ nhất: chú 《太微赋》 (có trong 捷览 卷五 và bản 福山堂) lấy ví dụ «甲年生人: 截路空亡 正空 ở 申, 旁空 ở 酉; '
        'ở 申 an Mệnh có 天马 cùng cung → là 马遇空亡; … lại như an Mệnh ở 寅申巳亥 gặp 六甲空亡 (旬空) ở đó, cũng là». '
        '《捷览》 luận 天马: «逢空亡，谓之死亡马»; 《全書》: 天马 «逢空亡谓之死马、亡马», «极忌截路空亡». '
        'Tức: 天马 ở Mệnh gặp 截路空亡 hoặc 旬空 (đều tính theo NĂM SINH, xem khongVong). '
        'Hiện đại: 墨谷 nói «天马 ở Mệnh cùng cung với 劫空, đối cung có 禄存, hoặc 禄坐空亡 lại gặp 空劫 sát tinh» (gộp cả 地空地劫).'),
        nguon=[
            N('《紫微斗数捷览》卷三·（四）定贫贱局', JL, 2983, G_JL),
            N('《紫微斗数捷览》卷四·（二）天马星论', JL, 3855, G_JL, '逢空亡，谓之死亡马', '居绝地，谓之死马'),
            N(T_JL5 + ' — câu phú', JL, 4163, G_JL5, '马遇空亡', '终身奔走。'),
            N(T_JL5 + ' — chú «假如»', JL, 4167, G_JL5),
            N(T_FT + ' — câu phú', FT, 21, G_FT, cap=HD),
            N(T_FT + ' — chú «假如»', FT, 23, G_FT, cap=HD),
            N(T_FT + ' — «按»', FT, 25, G_FT_AN, cap=HD),
            N('《紫微斗数全書》卷一 (zh.wikisource) 诸星问答论·天马', QS1, 419, G_QS, '逢空亡谓之死马、亡马', '居绝死谓之死马；'),
            N('《紫微斗数全書》卷二 (zh.wikisource) 天马', QS2, 1228, G_QS),
            N(T_FG, FG, 829, G_FG, cap=HD),
            N('福山堂《論命要訣》天马', FL, 879, G_FL, cap=HD),
            N('福山堂《論命要訣》天马', FL, 883, G_FL, cap=HD),
        ]),
    dict(id='kc_ban_04', tenHan='日月藏辉', dongSach=855, dinhNghia=(
        'Sách: «日月反背 lại gặp 巨暗». «巨暗» = 巨门: 《捷览》 «巨门属土化暗星», «暗曜指巨门», «忌乃陀罗，暗乃巨门». '
        '«日月反背» — cổ chú《太微赋》: «日在 戌酉亥子丑, 月在 卯辰巳午未 đều là 反背» (捷览 卷五; bản 福山堂 chép «日在酉戌亥子丑»); '
        'chú 骨髓赋 trong 捷览: «太阳在申酉戌亥子，太阴在寅卯辰巳午» — ba chỗ LỆCH NHAU nhau ở biên cung (太阳: 申 / 戌 / 酉; 太阴: 寅 / 卯). '
        'Hiện đại: 墨谷 thêm điều kiện sáng/tối («太阳在酉戌亥子宫坐命，夜晚生人；或太阴在卯辰巳午宫坐命，白天生人»); iztro: 日月反背 + «三方四正内出现了巨门星». '
        'Đủ để máy kiểm phần «gặp 巨门»; phạm vi cung của 反背 phải chọn một trong các đọc ở trên.'),
        nguon=[
            N('《紫微斗数捷览》卷三·（四）定贫贱局', JL, 2987, G_JL),
            N(T_JLZ + ' — «日月最嫌反背，乃为失辉»', JL, 2525, G_JL),
            N(T_JL5 + ' — chú «假如»', JL, 4179, G_JL5, cuoi='皆为反背，仍看上弦下弦。'),
            N(T_FT + ' — chú «假如»', FT, 43, G_FT, cuoi='皆為反背。', cap=HD),
            N('《紫微斗数捷览》卷二·（一）辨诸星十二宫庙陷诀', JL, 893, G_JL, '巨门属土化暗星'),
            N('《紫微斗数捷览》卷五', JL, 4253, G_JL5, '暗曜指巨门', '亦同上断。'),
            N('《紫微斗数捷览》卷五', JL, 4295, G_JL5, '忌乃陀罗', '暗乃巨门。'),
            N(T_FT + ' — chú «假如» (忌暗同居)', FT, 223, G_FT, '暗乃指巨門也', cap=HD),
            N(T_FG, FG, 851, G_FG, cap=HD),
            N(T_IZ, IZ, 425, G_IZ, cuoi='但是在《紫微斗数全书》中，只有前者符合条件：', cap=HD),
            N(T_DS, DS, 241, G_DS, cap=HD),
        ]),
    dict(id='kc_quy_08', tenHan='禄马佩印', dongSach=828, dinhNghia=(
        'Sách: «马前有禄印星同宫» (hợp đồng viết 禄马配印; sách in 禄马佩印). 《捷览》 chép «马前有禄，印星同宫是也» (thêm dấu phẩy: «Mã có 禄 ở trước, sao Ấn cùng cung»). '
        '«印» = 天相: 《捷览》 «天相：南斗正曜，又名印星», «天相属水化印星», «天相…化气为印» — tức 天相, không phải 化科/化权. '
        '«禄» = 禄存 hoặc 化禄 (墨谷: «禄存或化禄»). «马前» nghĩa gì: cổ thư không giải thích; 墨谷 đọc là cả ba sao cùng cung: «禄存/化禄 与 天马、天相 同宫庙旺守命». '
        'Để máy kiểm (theo 墨谷): 天马 + 天相 + (禄存 hoặc 化禄) cùng ở Mệnh. iztro dẫn thêm câu «天相禄马交驰，不落空亡，更坐生乡，可为贵论» (KHÔNG thấy trong bản 全書 zh.wikisource).'),
        nguon=[
            N(T_JL3, JL, 2863, G_JL),
            N('《紫微斗数捷览》卷一·（一）紫微斗数总括', JL, 123, G_JL, '天相：南斗正曜', '又名印星。'),
            N('《紫微斗数捷览》卷二·（一）辨诸星十二宫庙陷诀', JL, 899, G_JL, '天相属水化印星'),
            N('《紫微斗数捷览》卷四·（一）天相星论', JL, 3599, G_JL, '天相，南斗司禄之星', '化气为印'),
            N(T_FG, FG, 514, G_FG, cap=HD),
            N(T_IZ, IZ, 1008, G_IZ, cap=HD),
        ]),
    dict(id='kc_quy_10', tenHan='马头带剑', dongSach=830, dinhNghia=(
        'Sách (bản zh.wikisource): «谓马有刃是也不是居午格» — câu bị coi là lúng túng. 《捷览》 (明刊本) chép «谓马前有刃是也，不是刃居午» và校记: '
        '«《文本斗数全书》作[谓马有刃是也，不是居午格]» → «居午» nói về 刃 (擎羊) ở 午, và mục định贵局 KHẲNG ĐỊNH cách này KHÔNG phải «刃居午». '
        '«刃» = 擎羊/羊刃 (các bản đều dùng 羊刃, 擎羊). «居午» = cung 午 (墨谷: «蓋午爲馬，擎羊爲箭» — 午 là cung ngựa). '
        'CÁC NGUỒN KHÁC NHAU: (1) 《捷览》 注 太微赋 «马头带剑，非夭折则主刑伤»: «羊刃在午守命，卯次之，酉又次之，为羊落陷地» = cách HÙNG; '
        '(2) chú 《太微赋》 «马头带箭，镇卫边疆»: «午宫安命, 天同贪狼 (bản 福山堂: 天同太阴 hoặc 贪狼) + 擎羊, 丙戊年生人» = cách CÁT; '
        '(3) 墨谷 tách hai tên: 馬頭帶箭 (cát: 天同太阴/贪狼 ở 午 + 擎羊, 丙戊) và 馬頭帶劍 (hung: «命在午, 擎羊单守»); '
        '(4) iztro: 擎羊 với 天同太阴 ở 午 (mượn sao cũng tính), «马» là cung 午. '
        'KHÔNG có định nghĩa duy nhất; đọc cổ nhất «马前有刃» chưa nguồn nào diễn thành cung xác định → xem thêm khongTimThay.'),
        nguon=[
            N(T_JL3, JL, 2871, G_JL),
            N(T_JL3 + ' — 校记 ④', JL, 2873, G_CHECK, cap=HD),
            N(T_JLZ + ' — «马头带剑，非夭折则主刑伤»', JL, 2431, G_JL),
            N(T_JLZ + ' — chú', JL, 2433, G_JL),
            N(T_JL5 + ' — câu phú', JL, 4209, G_JL5, '马头带箭', '镇卫边疆。'),
            N(T_JL5 + ' — chú «假如»', JL, 4211, G_JL5),
            N(T_FT + ' — chú «假如»', FT, 91, G_FT, cap=HD),
            N(T_FG + ' — 馬頭帶箭格', FG, 242, G_FG, cap=HD),
            N(T_FG + ' — 馬頭帶箭格', FG, 244, G_FG, cap=HD),
            N(T_FG + ' — 馬頭帶劍格 (mục cách HÙNG)', FG, 721, G_FG, cuoi='亦主有災。', cap=HD),
            N(T_IZ, IZ, 1042, G_IZ, cap=HD),
            N('神机阁《紫微斗数格局研究》— 马头带剑格', SJ, 610, G_SJ, cuoi='亦主有灾。', cap=HD),
        ]),
    dict(id='kc_quy_11', tenHan='七杀朝斗', dongSach=831, dinhNghia=(
        'Sách định贵局 ghi «见前批注»; phần chú «ở trước» nay còn ở 《捷览》: «寅申子午四宫安身命，七杀值之是也。亦要左右魁钺昌曲坐照拱合…如加杀，不是»; '
        '校记 của 捷览: bản 清文诚堂《全書》 thêm «寅申子午安命身，值七杀是也». 《全書》卷三: «七杀寅申子午一生爵禄荣昌 为七杀朝斗格». '
        'Tức: 七杀 an Mệnh (hoặc Thân) ở 寅/申/子/午 + 左右/魁钺/昌曲 củng chiếu, không gặp sát. '
        'Hiện đại: 墨谷 «七杀在申、午坐命为朝斗，在寅、子坐命为仰斗»; iztro nói có thuyết ngược (寅申 = 朝斗, 子午 = 仰斗); '
        '紫微取象派 thêm trường hợp «紫府同宫在寅申, 七杀 ở 天移» (tức 七杀 xung chiếu Mệnh).'),
        nguon=[
            N(T_JL3, JL, 2877, G_JL),
            N(T_JL3 + ' — 校记 ⑤', JL, 2879, G_CHECK, cap=HD),
            N(T_JLZ + ' — «七杀朝斗，爵禄荣昌»', JL, 2163, G_JL),
            N(T_JLZ + ' — chú', JL, 2165, G_JL),
            N('《紫微斗数全書》卷三 (zh.wikisource) 十二宫诸星得地合格诀', QS3, 513, G_QS),
            N(T_FG, FG, 231, G_FG, cuoi='“仰斗”。', cap=HD),
            N(T_IZ, IZ, 851, G_IZ, dau='它指的是', cap=HD),
            N(T_IZ, IZ, 858, G_IZ, cap=HD),
            N('紫微取象派《紫微斗数全书批命-七杀》', ZQ, 19, G_ZS, cuoi='列入七杀朝斗。', cap=HD),
            N('天机爻 Wiki', TJ, 72, G_TJ, dau='七杀朝斗格', cuoi='主大器晚成；', cap=HD),
        ]),
    dict(id='kc_quy_12', tenHan='日月并明', dongSach=832, dinhNghia=(
        'Sách định贵局 ghi «见前批注» (bảng của dự án ghi 日月净明; sách in 日月并明). Chú «ở trước» ở 《捷览》: «丑宫安命，日巳月酉来朝，为并明，辛乙生人合格，如丙生人主贵，丁生人主富，加杀空忌平常». '
        'Tức cách cổ: 天梁 ở 丑 an Mệnh, 太阳 ở 巳, 太阴 ở 酉 chiếu về. Hiện đại: 墨谷 thêm dạng 2 «安命在午无正曜，寅宫巨门太阳，子宫天同太阴»; '
        'iztro nới thành «太阳 và 太阴 cùng 庙/旺» (bất kỳ ở Mệnh hay tam phương tứ chính); 天机爻: dạng cổ + «mệnh ở 未 (trống) được 日卯月亥 chiếu» (tức trùng 明珠出海). '
        'Nguồn KHÁC NHAU về phạm vi: cổ thư hẹp (天梁 ở 丑), hiện đại rộng.'),
        nguon=[
            N(T_JL3, JL, 2883, G_JL),
            N(T_JL3 + ' — 校记 ⑥', JL, 2885, G_CHECK + ' («丑官» là lỗi chữ của 丑宫)', cap=HD),
            N(T_JLZ + ' — «日月并明，佐九重于尧殿»', JL, 2233, G_JL),
            N(T_FG, FG, 189, G_FG, cap=HD),
            N(T_FG, FG, 191, G_FG, cap=HD),
            N(T_IZ, IZ, 317, G_IZ, cuoi='就构成了日月并明格', cap=HD),
            N(T_IZ, IZ, 339, G_IZ, cuoi='都应该算日月并明格。', cap=HD),
            N('天机爻 Wiki', TJ, 100, G_TJ, cap=HD),
        ]),
    dict(id='kc_quy_13', tenHan='明珠出海', dongSach=833, dinhNghia=(
        'Sách định贵局 ghi «见前批注». Chú «ở trước» ở 《捷览》: «未宫安命，日卯月亥来朝，为明珠出海，定主财官双美». '
        'Tức: an Mệnh ở 未, 太阳 ở 卯, 太阴 ở 亥 (hai cung tài/quan chiếu về Mệnh). Hiện đại: 墨谷 «安命在未无正曜，卯宫太阳天梁、亥宫太阴入庙旺合照命宫» (+ các cát tinh); '
        'iztro «命宫在未宫,太阳星坐卯宫,太阴星坐亥宫»; 天机爻 «安命在未宫…三方四正吉星会照». '
        'Chỉ 墨谷 yêu cầu Mệnh ở 未 KHÔNG có chính diệu; iztro và 天机爻 (dòng 104) không nêu điều kiện trống cung.'),
        nguon=[
            N(T_JL3, JL, 2889, G_JL),
            N(T_JL3 + ' — 校记 ⑦', JL, 2891, G_CHECK, cap=HD),
            N(T_JLZ + ' — «三合明珠生旺地，稳步蟾宫»', JL, 2241, G_JL, cuoi='亦主极贵。'),
            N(T_FG, FG, 171, G_FG, cap=HD),
            N(T_IZ, IZ, 581, G_IZ, cap=HD),
            N('天机爻 Wiki', TJ, 104, G_TJ, cap=HD),
        ]),
    dict(id='kc_quy_14', tenHan='日月同临', dongSach=834, dinhNghia=(
        'Sách định贵局 ghi «见前批注»; 太微赋 (卷一): «日月同临官居侯伯». Chú «ở trước» ở 《捷览》: «如命安丑宫，日月在未，安命未宫，日月在丑，谓之同临». '
        'Tức 太阳太阴 đồng cung ở 丑 hoặc 未, an Mệnh ở cung đó. Hiện đại: 墨谷 «安命丑宫，日月在未宫；安命未宫，日月在丑宫»; '
        'iztro/andylifemap: 太阳太阴 đồng cung chỉ xảy ra ở 丑 và 未. Các nguồn ĐỒNG THUẬN.'),
        nguon=[
            N(T_JL3, JL, 2895, G_JL),
            N(T_JL3 + ' — 校记 ⑧', JL, 2897, G_CHECK, cap=HD),
            N(T_JLZ + ' — «日月同临，官居侯伯»', JL, 2193, G_JL),
            N('《紫微斗数全書》卷一 (zh.wikisource) 太微赋', QS1, 553, G_QS),
            N(T_FG + ' — 二曜同臨格 (= 日月同臨)', FG, 524, G_FG, cap=HD),
            N(T_IZ, IZ, 286, G_IZ, cap=HD),
            N('andylifemap《日月同臨格》', AL, 21, G_HD, cap=HD),
        ]),
    dict(id='kc_quy_16', tenHan='科权禄拱', dongSach=836, dinhNghia=(
        'Sách định贵局 ghi «见前批注»; 太微赋: «科权禄拱名誉昭彰». Chú «ở trước» ở 《捷览》: «此为三化，如身命坐守一化，财帛宫官禄宫二化来合，是为三合守照，谓之科权禄拱是也». '
        'Tức: trong 化科/化权/化禄, Mệnh (hoặc Thân) giữ MỘT hóa, hai hóa còn lại ở Tài Bạch và Quan Lộc (tam hợp chiếu). '
        'Hiện đại: 墨谷/iztro gọi là 三奇加会 «三化曜会于命宫三方四正» (rộng hơn: không cần phân biệt cung nào trong tam phương).'),
        nguon=[
            N(T_JL3, JL, 2905, G_JL),
            N(T_JL3 + ' — 校记 ①', JL, 2907, G_CHECK, cap=HD),
            N(T_JLZ + ' — «科权禄拱，文誉昭彰»', JL, 2179, G_JL),
            N(T_JLZ + ' — chú', JL, 2181, G_JL),
            N('《紫微斗数全書》卷一 (zh.wikisource) 太微赋', QS1, 552, G_QS),
            N(T_FG + ' — 三奇加会格', FG, 268, G_FG, cuoi='便爲三奇加會格。', cap=HD),
            N(T_IZ + ' — 三奇加会', IZ, 965, G_IZ, cuoi='在命宫三方四正内集齐这三吉化。', cap=HD),
        ]),
    dict(id='kc_quy_19', tenHan='府相朝垣', dongSach=839, dinhNghia=(
        'Sách định贵局 ghi «见前批注»; 卷三: «命寅申，府相在财帛宫，禄官朝者，上格别宫次之». Chú «ở trước» ở 《捷览》: (a) «三合照临，更遇本宫吉多，身命无败，是为府相朝垣之格»; '
        '(b) chú «天府天相，乃为衣禄之神»: «如丑安命，巳酉府相来朝，未安命，亥卯府相来朝»; (c) chú «府相朝垣命必荣»: «惟寅在申，申在寅为朝垣之格». '
        'Tức: 天府 và 天相 ở hai cung tam hợp chiếu về Mệnh; nguồn cổ cho ví dụ Mệnh 丑 (府相 ở 巳/酉), Mệnh 未 (亥/卯), Mệnh 寅 ↔ 申. '
        'Hiện đại: 墨谷 liệt kê 4 dạng (Mệnh 丑/未/卯/酉 không chính diệu; hoặc 天府 hay 天相 ngồi Mệnh; hoặc 廉贞 ở 寅/申 với 府相 ở 午/戌 (子/辰)); '
        'iztro «命无主星，天府居官禄、天相居财帛». Phạm vi KHÁC NHAU: cổ thư chỉ nói «tam hợp chiếu»; 墨谷 thêm cả trường hợp 府 hoặc 相 ngồi Mệnh.'),
        nguon=[
            N(T_JL3, JL, 2919, G_JL),
            N(T_JL3 + ' — 校记 ②', JL, 2921, G_CHECK, cap=HD),
            N(T_JLZ + ' — «府相同来会命宫，全家食禄»', JL, 2237, G_JL),
            N(T_JLZ + ' — «天府天相，乃为衣禄之神»', JL, 2153, G_JL),
            N(T_JLZ + ' — «禄存重厚多衣食，府相朝垣命必荣»', JL, 2615, G_JL, '惟寅在申', '辛乙生人次之'),
            N('《紫微斗数全書》卷三 (zh.wikisource) 十二宫诸星得地合格诀', QS3, 329, G_QS),
            N(T_FG, FG, 105, G_FG, cuoi='則破格。', cap=HD),
            N(T_FG, FG, 107, G_FG, cap=HD),
            N(T_FG, FG, 109, G_FG, cap=HD),
            N(T_FG, FG, 111, G_FG, cap=HD),
            N(T_IZ, IZ, 699, G_IZ, cap=HD),
            N('天机爻 Wiki', TJ, 94, G_TJ, cuoi='最重契约信用、风控守成与组织管理', cap=HD),
        ]),
    dict(id='kc_quy_20', tenHan='紫府朝垣', dongSach=840, dinhNghia=(
        'Sách định贵局 ghi «见前批注»; 卷三: «紫府朝垣活禄逢终身福厚至三公 命坐寅申再加吉星妙». Chú «ở trước» ở 《捷览》: «如寅安命，午戌紫府来朝，申安命，子辰紫府来朝». '
        'Tức: Mệnh ở 寅, 紫府 ở 午 và 戌 chiếu về; hoặc Mệnh ở 申, 紫府 ở 子 và 辰 chiếu về (《捷览》 chú khác: «紫府同宫…如寅申二宫安命，值紫府同居» — 紫府 đồng cung ở 寅/申). '
        'Hiện đại: 墨谷 nới thành 4 dạng («紫微、天府于庙旺之地合照命垣»: 武曲天相 ở 寅/申; 廉贞 ở 寅/申; 廉贞天相 ở 子/午; 天相 ở 丑/未 — tức 紫府 KHÔNG nhất thiết đồng cung); '
        '天机爻 «紫微、天府分居三合宫位朝拱命宫». Phạm vi KHÁC NHAU: cổ thư hẹp, hiện đại rộng.'),
        nguon=[
            N(T_JL3, JL, 2925, G_JL),
            N(T_JL3 + ' — 校记 ③', JL, 2927, G_CHECK, cap=HD),
            N(T_JLZ + ' — «紫府朝垣，食禄万钟»', JL, 2225, G_JL),
            N(T_JLZ + ' — «紫府同宫，终身福厚»', JL, 2169, G_JL),
            N('《紫微斗数全書》卷三 (zh.wikisource) 十二宫诸星得地合格诀', QS3, 305, G_QS),
            N(T_FG, FG, 75, G_FG, cuoi='此格有四：', cap=HD),
            N(T_FG, FG, 77, G_FG, cap=HD),
            N(T_FG, FG, 83, G_FG, cuoi='三合天府及對宮有紫微。', cap=HD),
            N('天机爻 Wiki', TJ, 92, G_TJ, cuoi='官禄武曲天府朝拱）', cap=HD),
        ]),
    dict(id='kc_quy_21', tenHan='文星暗拱', dongSach=841, dinhNghia=(
        'Sách định贵局 ghi «见前批注»; 太微赋: «文星暗拱贾谊允矣登科». Chú «ở trước» ở 《捷览》: «如命宫有吉，迁移官禄财帛三方有昌曲科星朝拱是也» — '
        'tức Mệnh có cát tinh, và 文昌/文曲 hoặc 化科 ở Thiên Di/Quan Lộc/Tài Bạch chiếu về. '
        'Hiện đại KHÁC: 墨谷 «命宫在丑未，文昌与文曲来夹，又为文星暗拱格» (昌曲 GIÁP Mệnh); iztro nói cả hai («通常指…夹照…也有流派…三方会照»). '
        'Nguồn cổ (捷览) và 墨谷 không thống nhất về «拱» = tam phương chiếu hay giáp.'),
        nguon=[
            N(T_JL3, JL, 2931, G_JL),
            N(T_JL3 + ' — 校记 ④', JL, 2933, G_CHECK, cap=HD),
            N(T_JLZ + ' — «文星暗拱，贾谊允矣登科»', JL, 2297, G_JL),
            N('《紫微斗数全書》卷一 (zh.wikisource) 太微赋', QS1, 566, G_QS),
            N(T_FG, FG, 454, G_FG, cuoi='凡昌曲夾命者多主貴', cap=HD),
            N(T_IZ, IZ, 1154, G_IZ, cap=HD),
        ]),
    dict(id='kc_quy_24', tenHan='巨机居卯', dongSach=844, dinhNghia=(
        'Sách định贵局 ghi «见前批注»; 卷三: «巨机居卯乙辛己丙至公卿 不贵即富，甲人平常…因甲禄到寅卯宫有擎羊破格». Chú «ở trước» ở 《捷览》: '
        '«如辛乙生人，安命卯宫，二星守命，更遇昌曲左右，上格。如丙生人次之，丁生人亦主平常». '
        'Tức: 巨门+天机 đồng cung ở 卯, an Mệnh ở đó; năm 乙/辛 thượng cách (sách chép 乙辛己丙; chú 捷览 không nhắc 己), thêm 昌曲/左右; năm 甲 hạ cách vì 擎羊 ở 卯 (甲禄 ở 寅). '
        'Hiện đại: 墨谷/iztro đồng thuận «巨机在卯宫坐命», «巨机在酉不是此格».'),
        nguon=[
            N(T_JL3, JL, 2945, G_JL),
            N(T_JL3 + ' — 校记 ⑤', JL, 2947, G_CHECK, cap=HD),
            N(T_JLZ + ' — «巨机同宫，公卿之位»', JL, 2197, G_JL),
            N('《紫微斗数全書》卷三 (zh.wikisource) 十二宫诸星得地合格诀', QS3, 500, G_QS),
            N(T_FG + ' — 巨機同臨格', FG, 252, G_FG, cuoi='巨機在酉宮守命不是此格。', cap=HD),
            N(T_IZ, IZ, 278, G_IZ, cuoi='指的是天机星和巨门星在卯宫同宫。', cap=HD),
        ]),
    dict(id='kc_quy_25', tenHan='明禄暗禄', dongSach=845, dinhNghia=(
        'Sách định贵局 ghi «见前批注»; 太微赋: «明禄暗禄位至公卿», «明禄暗禄锦上添花». Chú «ở trước» ở 《捷览》: «如甲生人立命亥宫，得化禄坐守，又得寅禄来合，盖寅与亥合之谓也». '
        '«暗禄» = 禄存 (hoặc 化禄) ở cung LỤC HỢP với Mệnh (ví dụ cổ: 寅 hợp 亥), tức cung «ngầm hợp» chứ không phải tam hợp/đối xung; «明禄» = 禄 (禄存 hoặc 化禄) ở Mệnh. '
        'Ví dụ cổ: năm 甲, Mệnh 亥 có 化禄 (墨谷: 廉贞), 寅 có 禄存, 寅亥 lục hợp. '
        'Hiện đại: 墨谷 «命宫有化禄(或禄存)，而暗合宫有禄存(或化禄)» và liệt kê đủ 10 năm (dòng 598–616 của cùng file); iztro đồng thuận.'),
        nguon=[
            N(T_JL3, JL, 2951, G_JL),
            N(T_JL3 + ' — 校记 ⑥', JL, 2953, G_CHECK, cap=HD),
            N(T_JLZ + ' — «明禄暗禄，锦上添花»', JL, 2497, G_JL),
            N('《紫微斗数全書》卷三 (zh.wikisource) 十二宫诸星得地合格诀', QS3, 593, G_QS),
            N('《紫微斗数全書》卷一 (zh.wikisource) 太微赋', QS1, 594, G_QS),
            N(T_FG, FG, 594, G_FG, cap=HD),
            N(T_FG + ' — ví dụ năm 甲', FG, 598, G_FG, cap=HD),
            N(T_IZ, IZ, 999, G_IZ, cap=HD),
        ]),
    dict(id='kc_quy_26', tenHan='科明暗禄', dongSach=846, dinhNghia=(
        'Sách định贵局 ghi «见前批注» (in 科明暗禄); 太微赋: «科明禄暗位列三台» (捷览 cũng viết 科明禄暗). Chú «ở trước» ở 《捷览》: '
        '«如甲生人，安命亥宫，值科星守命，天禄居寅，则寅与亥合，故曰科明禄暗». Tức «科明» = 化科 ở Mệnh; «暗禄» = 禄存 («天禄») ở cung lục hợp với Mệnh. '
        'Ví dụ: năm 甲, Mệnh 亥 có 化科 (墨谷: 武曲), 寅 có 禄存. Hiện đại: 墨谷 «化科守命宫，命宫之暗合宫有禄存» (liệt kê 10 năm); iztro đồng thuận, có lưu ý một số trường phái chấp nhận 化禄 thay 禄存.'),
        nguon=[
            N(T_JL3 + ' (捷览 viết 科明禄暗)', JL, 2957, G_JL),
            N(T_JL3 + ' — 校记 ⑦', JL, 2959, G_CHECK, cap=HD),
            N(T_JLZ + ' — «科明禄暗，位列三台»', JL, 2187, G_JL),
            N(T_JLZ + ' — chú', JL, 2189, G_JL),
            N('《紫微斗数全書》卷一 (zh.wikisource) 太微赋', QS1, 553, G_QS),
            N(T_FG, FG, 624, G_FG, cap=HD),
            N(T_FG + ' — ví dụ năm 甲', FG, 626, G_FG, cap=HD),
            N(T_IZ, IZ, 1174, G_IZ, cuoi='部分流派也接受暗合宫为化禄', cap=HD),
        ]),
]

for c in CACH:
    c['nguyenVanSach'] = cat(QS1, c['dongSach'])
    c['nguon'] = [xuat(q) for q in c['nguon']]

# ═════════════════════════════ VIỆC 2 — 空亡 ═════════════════════════════
KV = [
    N('《紫微斗数全書》卷二 安截路空亡诀', QS2, 164, G_QS),
    N('《紫微斗数全書》卷二 安截路空亡诀', QS2, 166, G_QS),
    N('《紫微斗数全書》卷二 安旬中空亡诀', QS2, 168, G_QS),
    N('《紫微斗数全書》卷二 安旬中空亡诀', QS2, 170, G_QS),
    N('《紫微斗数全書》卷二 安旬中空亡诀', QS2, 171, G_QS),
    N('《紫微斗数全書》卷三 看命之法 («先看身命…»)', QS3, 7, G_QS),
    N('《紫微斗数全書》卷一 诸星问答论·天马', QS1, 419, G_QS, '逢空亡谓之死马、亡马', '居绝死谓之死马；'),
    N('《紫微斗数全書》卷二 天空星论', QS2, 1199, G_QS, '天空乃空亡之神'),
    N('《紫微斗数全書》卷二 天马', QS2, 1228, G_QS),
    N('《紫微斗数全書》卷二 (天机/截路空亡)', QS2, 1269, G_QS, '但嫌截路空亡', '亦畏忌天空。'),
    N('《紫微斗数捷览》卷一·（五）定旬中空亡诀', JL, 439, G_JL),
    N('《紫微斗数捷览》卷一·（五）定旬中空亡诀', JL, 441, G_JL),
    N('《紫微斗数捷览》卷一·（五）定旬中空亡诀 — chú', JL, 443, G_JL),
    N('《紫微斗数捷览》卷一·（五）定截路空亡诀', JL, 447, G_JL),
    N('《紫微斗数捷览》卷一·（五）定截路空亡诀', JL, 449, G_JL),
    N('《紫微斗数捷览》卷一·（五）定截路空亡诀 — chú', JL, 451, G_JL),
    N('《紫微斗数捷览》卷一·（五）安天空星诀 — chú', JL, 433, G_JL),
    N('《紫微斗数捷览》卷二·（二）看命捷法 第四条', JL, 1063, G_JL, '先看身命坐生旺墓库之乡不落空亡', '须以正藏地空为紧'),
    N('《紫微斗数捷览》卷二·（二）命坐空亡论', JL, 1089, G_JL),
    N('《紫微斗数捷览》卷二·（二）空亡五行制化论', JL, 1093, G_JL, cuoi='或依五局看亦通。'),
    N(T_JL5 + ' — câu phú', JL, 4163, G_JL5, '马遇空亡', '终身奔走。'),
    N(T_JL5 + ' — chú «假如»', JL, 4167, G_JL5),
    N(T_JL5 + ' — «倘居空亡»', JL, 4183, G_JL5),
    N(T_JL5 + ' — «先看身命禄马不落空亡»', JL, 4449, G_JL5, cuoi='旬空次之。'),
    N(T_JL5 + ' — «撮要六问断»', JL, 4469, G_JL5, cuoi='旬空次之。'),
    N(T_FT + ' — câu phú «馬遇空亡»', FT, 21, G_FT, cap=HD),
    N(T_FT + ' — chú «假如»', FT, 23, G_FT, cap=HD),
    N(T_FT + ' — «按：» (空亡 = 截空、旬空、劫空)', FT, 25, G_FT_AN, cap=HD),
    N(T_FT + ' — câu phú «空亡定要得用»', FT, 53, G_FT, cap=HD),
    N(T_FT + ' — «按：» (空亡 có mấy loại)', FT, 57, G_FT_AN, cap=HD),
    N(T_ZW, ZW, 7, G_ZW, cap=HD),
    N(T_ZW, ZW, 9, G_ZW, cap=HD),
    N(T_ZW, ZW, 11, G_ZW, cap=HD),
    N(T_ZP + ' 安截路空亡诀', ZP, 41, G_ZS, cap=HD),
    N(T_ZP + ' 安截路空亡诀', ZP, 43, G_ZS, cap=HD),
    N(T_ZP + ' 安旬中空亡诀', ZP, 55, G_ZS, cap=HD),
    N(T_ZP + ' 安旬中空亡诀', ZP, 57, G_ZS, cap=HD),
    N(T_ZP + ' 安旬中空亡诀', ZP, 61, G_ZS, cap=HD),
    N('福山堂《論命要訣》天马', FL, 879, G_FL, cap=HD),
    N('福山堂《論命要訣》天马', FL, 883, G_FL, cap=HD),
]
KHONG_VONG = {
    'tomTat': (
        'Trong Tử Vi, «空亡» là TÊN CHUNG của các sao «rỗng»: (1) 截路空亡 (截空) — an theo CAN NĂM SINH (甲己→申酉, 乙庚→午未, 丙辛→辰巳, 丁壬→寅卯, 戊癸→子丑), '
        'chia 正空/傍空 (《捷览》: 甲年生 正空 ở 申, 傍空 ở 酉; 己年生 ngược lại); '
        '(2) 旬中空亡 (旬空) — an theo 旬 của GIÁP NĂM SINH (甲子旬→戌亥 … 甲寅旬→子丑); '
        '(3) sao 天空 («驾前一位» = một cung trước 太岁) và 地空/地劫 là các sao «không» khác. '
        '《全書》卷三: «看身安命禄马不落空亡天空截空最紧，旬空次之» — trong 空亡 thì 天空/截空 gắt hơn, 旬空 nhẹ hơn (《捷览》 viết «截路最紧，旬空次之»). '
        'Chú cổ 《太微赋》 giải thích «马遇空亡» bằng chính 截路空亡 (ví dụ 甲年 正空 ở 申) VÀ «六甲空亡» (旬空) — nên «空亡» trong 定贫贱局 (命坐空亡 / 禄坐空亡 / 马落空亡) được cổ thư hiểu là 截空 + 旬空, '
        'đều tính theo NĂM SINH (《全書》: «论本生年» cho cả hai 口诀), không theo ngày sinh. 《捷览》 có hẳn «〇命坐空亡论»: «身命值此，惟僧道宜之，俗人不利，惟有截路空亡为紧，禄马最忌临之». '
        'Chú hiện đại (福山堂): «空亡，指截空、旬空、劫空是也»; «空亡有幾種，有天空地劫，有截路空亡，有旬中空亡». 《紫微斗数精成》: «天空、截空、旬空均属空亡星…一般只论正空». '
        'Hai thuật phân 正空: 《捷览》 theo can (甲正 ở 申, 己正 ở 酉); 《精成》 theo dương/âm năm sinh + dương/âm cung. '
        'LƯU Ý: hợp đồng ghi «sách không có 口诀 an 旬空» là chưa đúng — 《全書》卷二 có «安旬中空亡诀 论本生年» (dòng 168–172 bản zh.wikisource). '
        'Trong các nguồn đã tra, KHÔNG thấy nơi nào tính 空亡 Tử Vi theo NGÀY sinh.'),
    'nguon': [xuat(q) for q in KV],
}

# ═════════════════════════════ KHÔNG TÌM THẤY / CHƯA ĐỦ ═════════════════════════════
KHONG_TIM_THAY = [
    {'id': 'kc_quy_10', 'ghiChu': (
        'CÓ nguồn cơ học nhưng KHÔNG THỐNG NHẤT (đã ghi đủ ở «cach»): định贵局 «马头带剑» cổ nhất (全書/捷览) chỉ nói «马(前)有刃» và «不是刃居午»; '
        'các bản hiện đại cho 2–3 cấu hình khác nhau (擎羊 đơn thủ ở 午 = hung; 天同太阴/贪狼 + 擎羊 ở 午, năm 丙戊 = cát). Chưa chọn được định nghĩa duy nhất để máy kiểm.'),
     'daTra': [
        'truy vấn: 紫微斗数 "禄马佩印" "禄马配印" "马头带剑" "马头带箭" 格局 擎羊 天相',
        'https://www.shenjige.cn/details/tZ9EC5c3P.html (đã lưu: shenjige.cn/geju-yanjiu-heji.txt)',
        'http://www.fushantang.com/4000/03/q1019.html (đã lưu) · http://www.fushantang.com/4000/03/q1011.html (đã lưu)',
        'https://iztro.com/learn/pattern (đã lưu) · https://shixingji.club/public/ziweidoushujielan (đã lưu)',
        'https://zhuanlan.zhihu.com/p/1891162642434995262 《太微赋》注解 — HTTP 403, không tải được',
        'https://zhuanlan.zhihu.com/p/619714594 (chỉ thấy trong kết quả tìm kiếm, không tải vì site trả 403)',
        'https://www.ziweicn.com/ziweigeju/3098.html · https://www.shenjige.cn/details/tZ9EC5c3P.html (kết quả tìm kiếm; trang ziweicn 3098 không tải)',
        '王亭之《谈紫微斗数》 (PDF trên ks3-cn-beijing.ksyun.com — không tải)',
    ]},
    {'id': 'kc_ban_04', 'ghiChu': (
        '«巨暗» = 巨门 đã chắc (có trích). Phần «日月反背» CÓ định nghĩa cơ học nhưng phạm vi cung LỆCH NHAU giữa các bản: 太阳 戌–丑 (捷览 卷五) / 申–子 (chú 骨髓赋 捷览) / 酉–丑 (福山堂); '
        '太阴 卯–未 / 寅–午 / 卯–未. Chưa chọn được; ghi nhận để phiên chính quyết.'),
     'daTra': [
        'truy vấn: 紫微斗数 日月反背 日月藏辉 格局 定义',
        'https://shixingji.club/public/ziweidoushujielan (đã lưu) · http://www.fushantang.com/4000/03/q1011.html (đã lưu) · https://iztro.com/learn/pattern (đã lưu)',
    ]},
    {'id': 'kc_quy_21', 'ghiChu': (
        'CÓ định nghĩa cổ (《捷览》: 昌曲/科星 ở 天移-Quan-Lộc-Tài chiếu về) nhưng 墨谷 đọc là 昌曲 GIÁP Mệnh (丑未); iztro nói cả hai thuyết. Chưa thống nhất «拱» = tam hợp chiếu hay giáp.'),
     'daTra': [
        'truy vấn: 紫微斗数 "文星暗拱" "科权禄拱" 格局 解释 昌曲 辅弼',
        'https://shixingji.club/public/ziweidoushujielan (đã lưu) · http://www.fushantang.com/4000/03/q1019.html (đã lưu) · https://iztro.com/learn/pattern (đã lưu)',
    ]},
    {'id': 'ban-toan-thu-co-chu-giang', 'ghiChu': (
        'KHÔNG tìm được bản in/ảnh/chép của 《紫微斗数全書》 còn nguyên phần «批注» mà 定贵局 nói «见前批注». Thay thế: 《紫微斗数捷览》 (明刊本, bản điểm hiệu của 心一堂) giữ «见前注解» + '
        '校记 dẫn «斗数骨髓赋注解» — tức phần chú ấy nằm ở cuối sách (骨髓赋注解), có lẽ bị mất khi in 全書. Không thể kiểm chứng «có lẽ» này.'),
     'daTra': [
        'truy vấn: 紫微斗数全书 注释 "七杀朝斗" "日月并明" "明珠出海" 批注 定贵局',
        'truy vấn: "十八飞星策天紫微斗数全集" 在线阅读 全文 明珠出海 OR 七杀朝斗 OR 文星暗拱',
        'truy vấn: 紫微斗数捷览 明代 全文 "明珠出海" "日月同临" "文星暗拱" 注释',
        'zh.wikisource API list=search (5 truy vấn, kết quả lưu ở zh.wikisource.org/_ws-search-results-2026-12-28.txt): chỉ có 《紫微斗数全書》; không có 捷览/全集',
        'https://ctext.org/wiki.pl?if=gb&res=979714&remap=gb (紫微斗数 全书 trên ctext) — HTTP 403 «Access unavailable», chặn theo vị trí, không cố vượt',
        'https://www.scribd.com/document/811764980/ · /1008782139/ · /613502294/ · /1105443328/ · /947548430/ · /758571491/ (bản chép/ảnh 全書, 令东来 注本) — Scribd cần đăng nhập, không tải',
        'https://m.guwendao.net/guwen/bookv_f2f14a0a416d.aspx (古文岛 安截路空亡诀, chỉ thấy trong kết quả tìm kiếm, không tải)',
    ]},
    {'id': 'chan-trang-403', 'ghiChu': 'Các trang bị chặn (403) — ghi lại, không cố vượt.',
     'daTra': [
        'https://ctext.org/wiki.pl?if=gb&res=979714&remap=gb — HTTP 403',
        'https://zhuanlan.zhihu.com/p/1891162642434995262 — HTTP 403',
    ]},
    {'id': 'trang-da-xem-khong-dung', 'ghiChu': 'Đã tải, xem, không trích (nội dung không thêm gì hoặc chỉ là mục lục); đã xoá file và dòng log tương ứng.',
     'daTra': [
        'https://aixuanji.cn/posts/category/metaphysics/ziwei-xuanji (mục lục chuyên mục 全书精读, không có nội dung cách cục)',
        'http://www.fushantang.com/4000/03/q1020.html (看命之論斷 — không nói 空亡 ngoài một câu liệt kê 截空、旬空、空、劫)',
    ]},
]

# url đúng như trong _fetch-log.txt (với 全書 là url API) để chương trình kiểm đối chiếu được
URL_LOG = {}
for _l in open(_log.LOG, encoding='utf-8').read().split('\n'):
    _p = _l.split('\t')
    if len(_p) >= 2 and _p[1].startswith('file='):
        URL_LOG[_p[1][5:]] = _p[0][4:]
DANH_MUC = []
for f, u in URL.items():
    if f not in URL_LOG:
        raise SystemExit(f'file {f} chưa có dòng log')
    d = {'file': f, 'url': u, 'urlLog': URL_LOG[f]}
    if f == JL:
        d.update(cap=CO, moTa='《紫微斗数捷览》 明万历九年金陵书坊王氏洛川刊本, 心一堂术数古籍整理编校小组点校 (2015/2025) — trang 拾星集 (canonical https://shixingji.club/library/ziweidoushujielan); bản điểm hiệu HIỆN ĐẠI đăng trên web, chưa đối chiếu ảnh gốc')
    elif f in REVID:
        d.update(cap=CO, moTa=f'《紫微斗数全書》 wikitext zh.wikisource, revid {REVID[f]}', revid=REVID[f])
    else:
        d.update(cap=HD, moTa={
            FG: '福山堂《斗數格局》: văn bản cách cục của 墨谷先生 (Phần体; cùng văn bản với shenjige.cn/geju-yanjiu-heji.txt của 墨谷先生, 2024)',
            FT: '福山堂《太微賦》kèm chú «假如…» (trùng 《太微赋并注解》 trong 捷览 卷五) + chú «按» hiện đại',
            FL: '福山堂《論命要訣》 (chép cổ văn theo từng sao)',
            ZW: '《紫微斗数精成》«空亡（诸星落命宫参断）» trên 紫微斗数学堂',
            ZP: '紫微取象派 (刘韫龄) «排盘第三步 安其余星曜(三)»',
            ZQ: '紫微取象派 (刘韫龄) «紫微斗数全书批命-七杀»',
            IZ: 'iztro 紫微研习社 «紫微斗数格局：组合条件与解读» (tác giả SylarLong)',
            SJ: '神机阁 «紫微斗数格局研究（全篇合集）» — 墨谷先生, 2024-07-05 (bản giản thể)',
            TJ: '天机爻 Wiki «紫微格局组合怎么看：吉凶格与破格速查»',
            AL: 'andylifemap «日月同臨格» (2025-12-03)',
            DS: '读书网 «紫微斗数学习的心路历程 - 年系支星系» (trang sách)',
        }[f])
    DANH_MUC.append(d)

KET_QUA = {
    '_ghiChu': (
        'Nghiên cứu đợt 9 (R1) — định nghĩa 17 cách cục + nghĩa 空亡; mọi trich là chuỗi con nguyên văn (sau khi bỏ khoảng trắng) của file raw tương ứng, ở đúng số dòng; '
        'chữ Hán trong trich do _cong-cu/build.py cắt bằng chương trình. cap: co-thu = cổ thư (捷览, 全書); hien-dai = trang/sách hiện đại. '
        'Mục «cach» = 17 cách theo hợp đồng; «khongVong» = việc 2 (nghĩa 空亡); «khongTimThay» = chỗ chưa đủ/không thống nhất/trang bị chặn; «_danhMucNguon» = danh mục trang đã dùng. '
        'Ghi chú: 《捷览》 là bản điểm hiệu hiện đại của một bản 明刊本 đăng trên web (chưa đối chiếu ảnh); các dòng «校记» (①②…) của 捷览 là của ban điểm hiệu nên xếp hien-dai.'),
    'cach': [{'id': c['id'], 'tenHan': c['tenHan'], 'nguyenVanSach': c['nguyenVanSach'], 'dinhNghia': c['dinhNghia'], 'nguon': c['nguon']} for c in CACH],
    'khongVong': KHONG_VONG,
    'khongTimThay': KHONG_TIM_THAY,
    '_danhMucNguon': DANH_MUC,
}

if __name__ == '__main__':
    dich = sys.argv[1] if len(sys.argv) > 1 else os.path.join(TK, 'tu-vi-cach-cuc-nguon-dot9.json')
    s = json.dumps(KET_QUA, ensure_ascii=False, indent=1) + '\n'
    cu = open(dich, encoding='utf-8').read() if os.path.isfile(dich) else None
    with open(dich, 'w', encoding='utf-8') as f:
        f.write(s)
    n_trich = sum(len(c['nguon']) for c in CACH) + len(KV)
    print(f'ghi {dich} · {len(CACH)} cách · {n_trich} trích · {"GIỐNG bản cũ" if cu == s else ("KHÁC bản cũ" if cu else "tạo mới")} · {len(s):,} ký tự')

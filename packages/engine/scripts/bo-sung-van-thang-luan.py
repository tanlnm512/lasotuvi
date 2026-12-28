#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LUẬN VẬN THÁNG của một năm xem (đợt 10, 28/12/2026) — sinh data/rules/van-thang-luan.json.

Mỗi đoạn cổ thư ghi {file, dong, trich} theo BẢNG TRÍCH NGUỒN đã kiểm máy (đợt 10 · W1 —
25 bản ghi {file, dong, trich, noidung, chamDiem}); chương trình ASSERT `re.sub(r'\\s+','',trich)`
là chuỗi con của NỐI ĐÚNG CÁC DÒNG `dong` trong file raw (bỏ mọi khoảng trắng) và ghi sha256
từng file raw. KHÔNG gõ tay file data — sửa nguồn thì sửa bảng trích rồi chạy lại.

Nguồn: docs/tham-khao/raw/than-sat-co-thu* — 《三命通會》卷二/卷三 (bản giản thể), 卷十/卷十二
(四庫全書本), 《淵海子平》, 《五行精紀》, 《神峰通考》. Nguyên văn cổ thư nói về VẬN/DẠI VẬN;
data MƯỢN áp cho THÁNG của năm xem → quy tắc mượn đều loai:heuristic, hai quy tắc data
(thập thần, dụng thần) tái dùng bảng đợt 5 (van-nam-luan.json).

Chạy:  python3 -I packages/engine/scripts/bo-sung-van-thang-luan.py
"""
import hashlib
import json
import os
import re
import sys

GOC = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
TK = os.path.join(GOC, 'docs', 'tham-khao')
F_DATA = os.path.join(GOC, 'packages', 'engine', 'data', 'rules', 'van-thang-luan.json')
NGAY = '28/12/2026'

# (mã, tên sách, raw)
SACH = {
    'tmth2': ('《三命通會》卷二', 'raw/than-sat-co-thu/01-tam-minh-thong-hoi-quan-2.wiki.txt'),
    'tmth3': ('《三命通會》卷三', 'raw/than-sat-co-thu/01-tam-minh-thong-hoi-quan-3.wiki.txt'),
    'tmth10': ('《三命通會》卷十 (四庫全書本)', 'raw/than-sat-co-thu/01-tam-minh-thong-hoi-quan-10.wiki.txt'),
    'tmth12': ('《三命通會》卷十二 (四庫全書本)', 'raw/than-sat-co-thu/01-tam-minh-thong-hoi-quan-12.wiki.txt'),
    'uhsp': ('《淵海子平》', 'raw/than-sat-co-thu/02-uyen-hai-tu-binh.wiki.txt'),
    'wxtj': ('《五行精紀》', 'raw/than-sat-co-thu-web/02-ngu-hanh-tinh-ky.wiki.txt'),
    'sftk': ('《神峰通考》', 'raw/than-sat-co-thu-web/01-than-phong-thong-khao.wiki.txt'),
}
# URL/revid đã lưu ở đợt 5 cho 4 raw trùng sách; các 卷 còn lại của 《三命通會》 chỉ dẫn bản thảo (không có revid đã lưu)
NGUON_WEB = {
    'raw/than-sat-co-thu/01-tam-minh-thong-hoi-quan-2.wiki.txt': 'https://zh.wikisource.org/wiki/三命通會/卷二, revid 2292392',
    'raw/than-sat-co-thu/02-uyen-hai-tu-binh.wiki.txt': 'https://zh.wikisource.org/wiki/淵海子平, revid 2593607',
    'raw/than-sat-co-thu-web/02-ngu-hanh-tinh-ky.wiki.txt': 'https://zh.wikisource.org/wiki/五行精紀, revid 10494296',
    'raw/than-sat-co-thu-web/01-than-phong-thong-khao.wiki.txt': 'https://zh.wikisource.org/wiki/神峰通考, revid 1378606',
}

# (id, mã sách, "dong" ghi trong data, trich NGUYÊN VĂN (chép đúng bảng trích nguồn đã kiểm máy), ten mục, dich THAM KHẢO)
CO_THU = [
    ('634', 'tmth2', '634-636',
     '行运以生月为运元，最怕行运与太岁冲克，若岁运冲月必祸；若岁运与日相对，谓之返吟，岁运压日，谓之伏吟，二者不利六亲，非横破财，不为吉兆。',
     '論大運',
     'Hành vận lấy trụ tháng sinh làm 运元 (gốc của vận), điều sợ nhất là vận/năm xung khắc trụ tháng: '
     'năm-vận xung trụ tháng tất sinh họa; năm-vận đối chiều với trụ ngày gọi là phản ngâm, năm-vận đè lên ngày '
     'gọi là phục ngâm; hai điều ấy bất lợi cho lục thân, tổn tài ngoài ý muốn, không phải điềm lành.'),
    ('539', 'tmth2', '539-541',
     '起于丁丑，必自十二月生日后，实经历过二十有一之日，月运方移宫，是越三岁九月之内，方是甲子十二月生，行一岁奇九月之大运也。',
     '論大運',
     'Vận khởi từ Đinh Sửu: phải đếm từ ngày sinh tháng Sửu, trải đủ hai mươi mốt ngày thì vận tháng mới dời cung — '
     'mốc giao vận tính theo tháng (đoạn này nói về phép đếm số ngày giao vận, không dùng cho quy tắc nào).'),
    ('q10-10', 'tmth10', '10',
     '忌年與時衝月支日支自衝不妨大運及嵗君來衝月支則禍',
     '論月支',
     'Kỵ năm và giờ xung chi tháng; chi ngày tự xung thì không sao; đại vận cùng tuế quân đến xung chi tháng thì họa.'),
    ('q10-11', 'tmth10', '11',
     '人命以當生之月為運元最怕大運並嵗君來衝為禍以當生官星為禄元最怕衝壞',
     '論月支',
     'Mệnh người lấy tháng sinh làm 运元, sợ nhất là đại vận cùng tuế quân cùng đến xung — gây họa; '
     'lấy quan tinh lúc sinh làm 禄元, sợ nhất là bị xung phá.'),
    ('404', 'tmth12', '404',
     '年衝月令離祖成家日被提衝',
     '四言',
     'Năm xung nguyệt lệnh thì ly tổ lập nghiệp nhà cửa; ngày bị 提 (trụ tháng) xung.'),
    ('477', 'tmth12', '477',
     '提綱刑衝尅父母日時對衝妻子屯',
     '四言',
     'Trụ tháng (提綱) bị hình xung thì khắc cha mẹ; ngày-giờ đối xung thì vợ con lận đận.'),
    ('479a', 'tmth12', '479',
     '提綱有用　最怕刑衝　衝運則緩　衝用則㐫',
     '四言',
     'Trụ tháng (提綱) có dùng thì kỵ nhất hình xung: xung vào vận thì chỉ chậm, xung vào dùng thần thì hung.'),
    ('479b', 'tmth12', '479',
     '癸日寅提　壬日亥日　莫犯提綱　禍福難推',
     '四言',
     'Ngày Quý lấy tháng Dần làm 提, ngày Nhâm lấy 亥 làm 提 (nguyên văn chép “壬日亥日”) — chớ phạm trụ tháng, '
     'phúc họa khó mà đoán.'),
    ('152', 'uhsp', '152',
     '月令者，天元也，今运就月上起，譬之树苗，树之见苗，则知名；月之用神，则知其格，故谓交运如同接木。',
     '論大運',
     'Nguyệt lệnh là thiên nguyên; vận nay khởi lên từ tháng — ví như cây con: thấy mầm thì biết cây; '
     'dụng thần ở tháng thì biết được cách, nên nói giao vận như ghép cây.'),
    ('4385', 'uhsp', '4385',
     '莫犯提綱，禍福別推。提綱有用，最忌刑沖。沖運則吉，沖用則凶。',
     '四言獨步',
     'Chớ phạm trụ tháng thì phúc họa khác đều khó đoán; trụ tháng có dùng thì kỵ nhất hình xung: '
     'xung vào vận thì lành, xung vào dùng thần thì hung.'),
    ('4473', 'uhsp', '4473',
     '提綱有用，最怕刑沖，沖運則緩，沖用則凶。',
     '四言獨步 (bản khác)',
     'Trụ tháng (提綱) có dùng thì sợ nhất hình xung: xung vào vận thì chỉ chậm lại, xung vào dùng thần thì hung.'),
    ('8295', 'wxtj', '8295',
     '又以月參初限，日參中限，時參末限，月則主源，不可衝破。',
     '論大運',
     'Lại lấy tháng tham cho hạn đầu, ngày cho hạn giữa, giờ cho hạn cuối: tháng là mạch nguồn (主源), không được xung phá.'),
    ('8297', 'wxtj', '8297',
     '更以逐宮消息，最忌太歲小運衝擊，如根基有此，災福至本宮，其災福立應，在年內三合月，並太歲輦路月分之上。',
     '論大運',
     'Lại xét từng cung: kỵ nhất tuế quân, tiểu vận đến xung đập; gốc rễ có vậy thì họa phúc đến ngay cung ấy, '
     'ứng trong các tháng tam hợp của năm và các tháng 輦路 của tuế — nền cho việc luận năm theo từng tháng.'),
    ('8413', 'wxtj', '8413',
     '運至當生胎月上者，主有祖宗舊事動搖也',
     '論歲運',
     'Vận đi đến đúng cung tháng (thai) lúc sinh thì chủ việc cũ của tổ tiên xáo trộn.'),
    ('8421', 'wxtj', '8421',
     '（五）謂大運至生月，小運至胎月，假令癸醜三月生，大運至辰，小運至未，是也。',
     '論厄會',
     '(Thứ năm) Đại vận đến đúng tháng sinh, tiểu vận đến đúng tháng thai — ví người sinh tháng Sửu năm Quý: '
     'đại vận đến Thìn, tiểu vận đến Mùi (một trong chín hội ách nạn).'),
    ('8485', 'wxtj', '8485',
     '得月令氣象牢固，有氣無衝破廢脫，則歲運雖有刑、克、衝、戰、殺神撃搏，雖災必解，而輕。若根本不牢，月令廢脫，則歲運雖有些小神殺沖撃，便至十分之災也。',
     '論歲運',
     'Nguyệt lệnh vững chắc, có khí, không xung phá thoái nhược thì dù năm-vận có hình khắc xung chiến, sát thần dập vần, '
     'họa cũng giải được và nhẹ; gốc không vững, nguyệt lệnh thoái nhược thì xung nhẹ cũng thành đại họa.'),
    ('8487', 'wxtj', '8487',
     '凡行運太歲與當生日、時上下合者，定發。及遇當生月中秀氣，補全造化者，尤緊。',
     '論歲運',
     'Phàm vận/tuế hợp thượng-hạ với ngày-giờ sinh thì tất phát; gặp chỗ tú khí của tháng sinh mà bổ khuyết '
     'tạo hóa thì càng chặt chẽ.'),
    ('8529', 'wxtj', '8529',
     '又須當每以至福者，運之三合處為有吉之月。至禍者，運之四衝處為有兇月。',
     '論歲運',
     'Còn phải biết: chỗ đến phúc là các tháng tam hợp của vận — là tháng có lộc; chỗ đến họa là các tháng tứ xung '
     'của vận — là tháng có họa.'),
    ('7079', 'wxtj', '7079',
     '災有五期者，以三元祿馬五處，遇死絕之地者，是也，一說以大歲、月建、日辰、大小運五處，皆來期會兇殺，刑克本命，斯亦謂之災有五期。',
     '論災',
     'Họa có năm kỳ: thuyết lấy lộc-mã của tam nguyên rơi vào đất tử tuyệt; một thuyết lấy Thái Tuế, nguyệt kiến, '
     'ngày, đại-tiểu vận — năm nơi cùng hội hung sát, hình khắc bản mệnh — gọi là họa có năm kỳ.'),
    ('5510', 'wxtj', '5510',
     '凡举人了当年大要太岁与月建相和作福，其馀甲戊庚乙丙丁之类，皆不定也，只以行年太岁与本生月建参而推之',
     '論行年',
     'Về việc thi đỗ năm ấy: điều chính là tuế năm hòa với nguyệt kiến làm phúc; các thứ Giáp-Mậu-Canh, '
     'Ất-Bính-Đinh đều không chắc — chỉ lấy tuế hành năm đối chiếu nguyệt kiến mà xét.'),
    ('7973', 'wxtj', '7973',
     '假令癸亥水命人，四月生即無壽，以戊癸年，四月建丁巳，納音屬土，土能克水，是生月克命也。',
     '論壽',
     'Ví người mệnh Thủy Quý Hợi sinh tháng Tỵ là vô thọ: năm Mậu-Quý thì tháng Tỵ dựng Đinh Tỵ, na âm thuộc Thổ, '
     'Thổ khắc Thủy — tháng sinh khắc mệnh.'),
    ('8391', 'wxtj', '8391',
     '假令丁亥人忌壬癸，丁壬之年，正月建壬寅，二月建癸卯，若是男逆行，不能過癸卯也。',
     '論十不過一',
     'Ví người Đinh Hợi kỵ Nhâm-Quý: năm Đinh-Nhâm thì tháng 1 dựng Nhâm Dần, tháng 2 dựng Quý Mão; '
     'nam nghịch hành thì không qua nổi Quý Mão (cơ chế dựng can tháng để đếm vận).'),
    ('5893', 'sftk', '5893',
     '年冲月令。离祖成家。日被提冲。弦断再续。时日对冲。伤妻克子。日通月气。得祖安身。',
     '繼善篇',
     'Năm xung nguyệt lệnh thì rời tổ lập nghiệp; ngày bị 提 xung thì dây đàn đứt rồi mới nối; giờ-ngày đối xung thì '
     'tổn vợ hại con; ngày thông khí của tháng thì được tổ nghiệp an thân.'),
    ('3675', 'sftk', '3675',
     '后运行辛丑除通判，入庚子运，庚金克甲木，又是午月，冲破甲子，乃天中杀，即空亡，夹贵不住，走了贵人，一旦坏了',
     '命例',
     'Ví mệnh thực: sau chạy vận Tân Sửu được bổ Thông phán; vào vận Canh Tý — Canh Kim khắc Giáp Mộc, lại đúng tháng Ngọ '
     'xung phá Giáp Tý, là Thiên Trung sát (tức Không Vong), kẹp quý không giữ nổi, quý nhân bỏ đi, một sớm hỏng cả '
     '(mẫu vận + tháng cùng phá nhật trụ).'),
    ('1001-1004', 'tmth3', '1001-1004',
     '正月起甲，二月乙，三月戊，四月丙，五月丁，六月己，七月庚，八月辛，九月戊，十月壬，十一月癸，十二月巳，逐月旺干加临，日时带两重者，凶',
     '戟鋒煞',
     'Giác Phong sát (戟鋒煞): tháng 1 vượng Giáp, tháng 2 Ất, tháng 3 Mậu, tháng 4 Bính, tháng 5 Đinh, tháng 6 Kỷ, '
     'tháng 7 Canh, tháng 8 Tân, tháng 9 Mậu, tháng 10 Nhâm, tháng 11 Quý, tháng 12 Tỵ — can vượng từng tháng gia lâm; '
     'trụ ngày-giờ mang trùng hai lần thì hung.'),
]
assert len(CO_THU) == 25, len(CO_THU)
assert len({r[0] for r in CO_THU}) == 25, 'trùng id trích'

KHONG_TRANG = re.compile(r'\s+')
THAM_SO = re.compile(r'\{([a-zA-Z0-9]+)\}')


def chuan(s):
    """Bỏ mọi khoảng trắng (kể cả dấu cách toàn chiều rộng \u3000) — cùng cách so của đợt 5."""
    return KHONG_TRANG.sub('', s)


def dong_raw(raw, so):
    """Dòng 1-based của bản thảo."""
    cac_dong = open(os.path.join(TK, raw), encoding='utf-8').read().split('\n')
    if not 1 <= so <= len(cac_dong):
        sys.exit(f'LỖI: {raw} không có dòng {so} (tổng {len(cac_dong)} dòng)')
    return cac_dong[so - 1]


def kiem_trich():
    """Kiểm từng trích: nối ĐÚNG các dòng `dong` (khoảng `a-b` hoặc dòng lẻ) phải chứa trích (đã bỏ khoảng trắng).
    Trả về dict coThu + dict file → sha256."""
    sha_theo_file = {}

    def sha(raw):
        if raw not in sha_theo_file:
            duong = os.path.join(TK, raw)
            sha_theo_file[raw] = hashlib.sha256(open(duong, 'rb').read()).hexdigest()
        return sha_theo_file[raw]

    co_thu = {}
    loi = []
    for id_, ma_sach, dong, trich, chuong, dich in CO_THU:
        ten, raw = SACH[ma_sach]
        if '-' in dong:
            a, b = dong.split('-')
            cac_so = range(int(a), int(b) + 1)
        else:
            cac_so = [int(dong)]
        noi = ''.join(dong_raw(raw, so) for so in cac_so)
        if chuan(trich) not in chuan(noi):
            loi.append(f'{id_} ({raw}, dòng {dong}): trích KHÔNG nằm trong nối các dòng đã ghi')
            continue
        web = NGUON_WEB.get(raw)
        truy = f'{ten}: {web}, ' if web else f'{ten} '
        file_tuyet_doi = f'docs/tham-khao/{raw}'
        nguon = (f'{truy}(bản thảo: {raw}, dòng {dong}; sha256 {sha(raw)[:12]}; trích nguồn đã kiểm máy đợt 10, {NGAY}). '
                 f'Trích: 「{trich}」')
        co_thu[id_] = {
            'ten': f'{ten} · {chuong}',
            'nguon': nguon,
            'dong': dong,
            'trich': trich,
            'dich': dich,
            'file': file_tuyet_doi,
            'sha256': sha(raw),
        }
    if loi:
        sys.exit('CHƯA GHI DATA — trích lệch dòng:\n  ' + '\n  '.join(loi))
    return co_thu, sha_theo_file


# ═════════════════════ QUY ƯỚC PHƯƠNG PHÁP (ghi nguyên vào data) ═════════════════════
QUY_UOC = [
    'Trụ tháng của NĂM XEM = trụ thứ 5 tạm thời: can theo ngũ hổ tốc từ can năm xem (data/rules/ngu-ho-don.json), '
    'chi chạy Dần…Sửu, ranh giới là 12 TIẾT (Lập Xuân(N) → Tiểu Hàn(N+1)) tính bằng lunar-typescript '
    '(cùng nguồn tiết khí engine đã dùng, mốc UTC+8 — không khẳng định phút chính xác).',
    'Quan hệ xung/hợp/tam hợp/lục hại/lục hình lấy từ data/rules/tuong-tac-chi.json + tuong-tac-can.json (có nguồn).',
    'Nguyên văn cổ thư nói về VẬN/DẠI VẬN; áp tương tự cho THÁNG của năm xem là mượn — mỗi quy tắc mượn đều loai:heuristic. '
    'Hai quy tắc còn lại (thập thần của can tháng, dụng thần) là data: tái dùng bảng đợt 5 của van-nam-luan.json.',
]

BANG_FENG = {
    '正月': '甲', '二月': '乙', '三月': '戊', '四月': '丙', '五月': '丁', '六月': '己',
    '七月': '庚', '八月': '辛', '九月': '戊', '十月': '壬', '十一月': '癸', '十二月': '巳',
}


def quy_tac():
    """9 quy tắc — id, tên, loai, tone, coThu, chuDe, params, vanBan (mỗi quy tắc phát MỘT đoạn/tháng)."""
    return [
        {
            'id': 'thangTamHopNam', 'ten': 'Chi tháng cùng bộ tam hợp với chi năm xem',
            'loai': 'heuristic', 'tone': 'cat', 'coThu': ['8529', '8297'],
            'chuDe': 'Tháng {thang} ({canChi}) — tam hợp với năm {canChiNam}',
            'params': ['thang', 'canChi', 'chiThang', 'chiNam', 'canChiNam', 'boTamHop', 'hoaTamHop'],
            'vanBan': 'Chi tháng {chiThang} cùng bộ tam hợp {boTamHop} (hóa {hoaTamHop}) với chi năm xem {chiNam} — '
                      'tháng {thang} là một trong hai tháng tam hợp của năm. 《五行精紀》 chép: chỗ đến phúc là các tháng '
                      'tam hợp của vận — tháng ấy có lộc; lại nói họa phúc đến ngay cung gốc, ứng trên các tháng tam hợp '
                      'trong năm. Quy tắc heuristic: nguyên văn nói về vận tam hợp, mượn áp cho chi tháng của năm xem; '
                      'chi tháng + chi năm mới có hai phần của bộ (chưa cộng đủ ba chi).',
        },
        {
            'id': 'thangXungNam', 'ten': 'Chi tháng xung chi năm xem',
            'loai': 'heuristic', 'tone': 'hung', 'coThu': ['8529', '8297'],
            'chuDe': 'Tháng {thang} ({canChi}) — xung năm {canChiNam}',
            'params': ['thang', 'canChi', 'chiThang', 'chiNam', 'canChiNam'],
            'vanBan': 'Chi tháng {chiThang} lục xung chi năm xem {chiNam} — tháng {thang} là tháng tứ xung của năm. '
                      '《五行精紀》 chép: chỗ đến họa là các tháng tứ xung của vận — tháng ấy có họa; sách cũng kỵ nhất '
                      'tuế quân, tiểu vận xung đập vào cung gốc. Quy tắc heuristic: nguyên văn nói về vận tứ xung, '
                      'mượn áp cho chi tháng của năm xem.',
        },
        {
            'id': 'thangHoaNam', 'ten': 'Chi tháng lục hợp chi năm xem',
            'loai': 'heuristic', 'tone': 'cat', 'coThu': ['5510'],
            'chuDe': 'Tháng {thang} ({canChi}) — hòa với năm {canChiNam}',
            'params': ['thang', 'canChi', 'chiThang', 'chiNam', 'canChiNam', 'hoaLucHop'],
            'vanBan': 'Chi tháng {chiThang} lục hợp chi năm xem {chiNam} (hóa {hoaLucHop}) — tháng {thang} hòa với tuế. '
                      '《五行精紀》 chép: điều chính của năm ấy là tuế hòa với nguyệt kiến làm phúc (太岁与月建相和作福), '
                      'chỉ lấy tuế hành năm đối chiếu nguyệt kiến mà xét. Quy tắc heuristic: mượn quan hệ tuế–nguyệt kiến '
                      'ấy áp cho chi tháng của năm xem với chi năm.',
        },
        {
            'id': 'thangTrungThangSinh', 'ten': 'Chi tháng xem trùng chi trụ tháng sinh',
            'loai': 'heuristic', 'tone': 'trung', 'coThu': ['8413', '8295'],
            'chuDe': 'Tháng {thang} ({canChi}) — trùng trụ tháng sinh',
            'params': ['thang', 'canChi', 'chiThang', 'chiThangSinh'],
            'vanBan': 'Chi tháng xem {chiThang} TRÙNG chi trụ tháng sinh ({chiThangSinh}) — phục ngâm vào trụ tháng gốc. '
                      '《五行精紀》 chép: vận đến đúng cung tháng (thai) lúc sinh thì việc cũ của tổ tiên xáo trộn; và '
                      'tháng là mạch nguồn, không được xung phá. Quy tắc heuristic: mượn câu vận-trùng-tháng áp cho '
                      'tháng của năm xem — đây là tháng phải dò xét chuyện gốc rễ.',
        },
        {
            'id': 'thangXungThangSinh', 'ten': 'Chi tháng xem xung chi trụ tháng sinh',
            'loai': 'heuristic', 'tone': 'hung', 'coThu': ['634', 'q10-10', 'q10-11'],
            'chuDe': 'Tháng {thang} ({canChi}) — xung trụ tháng sinh',
            'params': ['thang', 'canChi', 'chiThang', 'chiThangSinh'],
            'vanBan': 'Chi tháng xem {chiThang} lục xung chi trụ tháng sinh ({chiThangSinh}) — phản ngâm vào trụ tháng. '
                      '《三命通會》 chép: trụ tháng sinh là 运元 (gốc vận), sợ nhất vận cùng năm xung khắc — năm-vận xung '
                      'trụ tháng tất sinh họa; lại kỵ đại vận cùng tuế quân đến xung chi tháng. Quy tắc heuristic: '
                      'nguyên văn nói về vận/năm xung trụ tháng, mượn áp cho tháng của năm xem xung trụ tháng sinh.',
        },
        {
            'id': 'thangXungNgaySinh', 'ten': 'Chi tháng xem xung chi trụ ngày sinh',
            'loai': 'heuristic', 'tone': 'hung', 'coThu': ['634', '5893'],
            'chuDe': 'Tháng {thang} ({canChi}) — xung trụ ngày sinh',
            'params': ['thang', 'canChi', 'chiThang', 'chiNgaySinh'],
            'vanBan': 'Chi tháng xem {chiThang} lục xung chi trụ ngày sinh ({chiNgaySinh}) — 《三命通會》 đặt trụ tháng '
                      'sinh làm 运元, kỵ xung khắc; 《神峰通考》 chép: ngày bị 提 (trụ tháng) xung thì dây đàn đứt rồi '
                      'mới nối lại. Quy tắc heuristic: hai câu vốn nói về xung giữa năm-vận với trụ gốc, mượn áp cho '
                      'tháng xem xung chi ngày.',
        },
        {
            'id': 'jcFengShaThang', 'ten': 'Giác Phong sát theo can vượng từng tháng (戟鋒煞)',
            'loai': 'heuristic', 'tone': 'hung', 'coThu': ['1001-1004'],
            'chuDe': 'Tháng {thang} ({canChi}) — Giác Phong sát ({vuongCan})',
            'params': ['thang', 'canChi', 'vuongCan', 'viTriGap'],
            'vanBan': '《三命通會》 chép Giác Phong sát (戟鋒煞): can vượng từng tháng gia lâm — tháng {thang} vượng '
                      '{vuongCan} — trụ ngày-giờ mang trùng thì hung. Tứ trụ gốc có {viTriGap} trùng can vượng của '
                      'tháng xem này. Quy tắc heuristic: mượn bảng cổ tính theo tháng của năm xem.',
            'bang': dict(BANG_FENG),
            'ghiChu': 'Bảng chép đúng nguyên văn, kể cả tháng 12 ghi 巳 (chữ chi, không phải can Kỷ): so can ngày/giờ '
                      'với giá trị bảng thì tháng 12 không bao giờ trùng — giữ nguyên chữ để trung thành với nguyên bản.',
        },
        {
            'id': 'thapThangThang', 'ten': 'Thập thần của can tháng so với nhật can',
            'loai': 'data', 'tone': 'trung', 'coThu': [],
            'chuDe': 'Tháng {thang} ({canChi}) — can tháng mang {thapThan}',
            'params': ['thang', 'canChi', 'canThang', 'nhatCan', 'thapThan', 'yNghia'],
            'vanBan': 'Can tháng {canThang} so với nhật can {nhatCan} mang {thapThan} — {yNghia}. Tháng {thang} được '
                      'tính như một trụ thứ 5 tạm thời (thập thần của can tháng so với nhật can — cùng phép đợt 5).',
            'ghiChu': 'Bảng thập thần + ý nghĩa tái dùng data đợt 5 (van-nam-luan.json — quyUoc "Trụ vận / trụ năm được '
                      'tính như một trụ thứ 5…: thập thần của can so với nhật can" + thap-than-y-nghia.json), có nguồn, '
                      'không mượn heuristic.',
        },
        {
            'id': 'dungThanThang', 'ten': 'Hành tháng so với dụng thần',
            'loai': 'data', 'tone': 'trung', 'coThu': [],
            'chuDe': 'Tháng {thang} ({canChi}) — dụng thần {dungThan}',
            'params': ['thang', 'canChi', 'tenTietDau', 'dungThan', 'hanh', 'quanHe', 'hanhChi', 'quanHeChi'],
            'vanBan': 'Dụng thần mệnh là {dungThan}. Tháng {canChi} (mở bằng tiết {tenTietDau}): can tháng hành {hanh} '
                      '{quanHe} dụng thần; chi tháng hành {hanhChi} {quanHeChi} dụng thần — ghi cả hai để đối chiếu, '
                      'không thay nhận xét dụng thần đã tính ở phần luận gốc. (Quy tắc data: phân loại trợ/khắc từ bảng '
                      'ngũ hành tương sinh-khắc của can-chi.json, cùng phép dụng thần engine đã dùng cho trụ vận ở '
                      'van-nam-luan.json đợt 5.)',
            'ghiChu': 'Trợ/khắc tính theo quan hệ hành với dụng thần: cùng hành hoặc sinh ra dụng thần là trợ; khắc vào '
                      'dụng thần là khắc; bị dụng thần khắc là bị khắc; còn lại trung tính — cùng phép dungThanQuanHe '
                      'của đợt 5.',
        },
    ]


def kiem_quy_tac(quyTac, co_thu):
    """Kiểm khuôn: tham số {…} nằm trong params, heuristic nhắc chữ heuristic, coThu tồn tại, bảng đủ 12 tháng."""
    loi = []
    id_dung = {'thangTamHopNam', 'thangXungNam', 'thangHoaNam', 'thangTrungThangSinh', 'thangXungThangSinh',
               'thangXungNgaySinh', 'jcFengShaThang', 'thapThangThang', 'dungThanThang'}
    if {q['id'] for q in quyTac} != id_dung:
        loi.append(f'thiếu/thừa quy tắc: {sorted({q["id"] for q in quyTac} ^ id_dung)}')
    for q in quyTac:
        for mau, ten_mau in [(q['chuDe'], 'chuDe'), (q['vanBan'], 'vanBan')]:
            thua = set(THAM_SO.findall(mau)) - set(q['params'])
            if thua:
                loi.append(f'{q["id"]}/{ten_mau}: tham số ngoài danh sách {sorted(thua)}')
            if '"' in mau:
                loi.append(f'{q["id"]}/{ten_mau}: chứa dấu nháy kép thô')
        if set(THAM_SO.findall(q['vanBan'])) == set() and q['params']:
            pass  # params có thể gồm cả tham số chỉ dùng ở chuDe
        if q['loai'] == 'heuristic' and 'heuristic' not in q['vanBan'].lower():
            loi.append(f'{q["id"]}: quy tắc heuristic mà vanBan không nhắc heuristic')
        if q['id'] == 'jcFengShaThang':
            if q.get('bang') != BANG_FENG:
                loi.append('jcFengShaThang: bảng can vượng 12 tháng lệch nguyên văn')
        for c in q['coThu']:
            if c not in co_thu:
                loi.append(f'{q["id"]}: không có đoạn cổ thư {c}')
    return loi


def main():
    co_thu, sha_theo_file = kiem_trich()
    qt = quy_tac()
    loi = kiem_quy_tac(qt, co_thu)
    if loi:
        sys.exit('CHƯA GHI DATA — còn lỗi:\n  ' + '\n  '.join(loi))
    out = {
        'source': 'Luận VẬN THÁNG của một năm xem — trích từ cổ thư Wikisource (URL + revid ghi ở từng bản ghi `nguon`): 《三命通會》 (https://zh.wikisource.org/wiki/三命通會/卷二), 《淵海子平》 (https://zh.wikisource.org/wiki/淵海子平), 《五行精紀》 (https://zh.wikisource.org/wiki/五行精紀), 《神峰通考》 (https://zh.wikisource.org/wiki/神峰通考) (raw/than-sat-co-thu*, '
                  'đã kiểm dòng: mỗi `trich` do scripts/bo-sung-van-thang-luan.py assert là chuỗi con của nối đúng các dòng '
                  'ghi trong `dong` + sha256 từng file raw — 25 bản ghi trích nguồn đợt 10 · W1). Nguyên văn cổ thư nói về '
                  'VẬN/DẠI VẬN; data MƯỢN áp cho THÁNG của năm xem (xem methodFlag). Sinh kèm module '
                  'src/engine/luan-giai-van-thang.ts (đợt 10, ' + NGAY + ').',
        'methodFlag': 'METHOD-HEURISTIC ở các quy tắc mượn nguyên văn nói về VẬN áp cho THÁNG — ghi rõ ở từng quy tắc '
                      '(mọi quyTac có loai = heuristic); quyTac thapThangThang + dungThanThang là data (tái dùng bảng đợt 5).',
        'quyUoc': QUY_UOC,
        'coThu': co_thu,
        'quyTac': qt,
        'nguon': {f'docs/tham-khao/{raw}': sha for raw, sha in sha_theo_file.items()},
    }
    with open(F_DATA, 'w', encoding='utf-8') as f:
        f.write(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
    print(f'ghi {os.path.relpath(F_DATA, GOC)}: {len(co_thu)} đoạn cổ thư (25 trích đã assert theo dòng), '
          f'{len(qt)} quy tắc, {len(sha_theo_file)} file raw ghi sha256.')


if __name__ == '__main__':
    main()

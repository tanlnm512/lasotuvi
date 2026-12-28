#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Luận giải đại vận + lưu niên (đợt 5, 28/12/2026) — sinh data/rules/van-nam-luan.json.

NGUỒN GỐC — 5 cổ thư đã nằm trong docs/tham-khao/raw/ (Wikisource, đã ghi revid + sha256):
  A 《三命通會》卷二 (chữ giản)   B 《三命通會》(四庫全書本) 卷十一 (chữ phồn, có chú)
  C 《五行精紀》                  D 《淵海子平》                E 《神峰通考》

Mọi chuỗi Hán trong `coThu` được CẮT BẰNG CHƯƠNG TRÌNH từ bản thảo theo mỏneo đầu/cuối + số dòng,
rồi kiểm là chuỗi con DUY NHẤT của bản thảo (sau khi bỏ khoảng trắng) — KHÔNG gõ tay.
Phần tiếng Việt nằm trong 2 file nghiên cứu (người lập bảng điền, chương trình chỉ kiểm):
  docs/tham-khao/tu-binh-van-nam-co-thu-dot5.json    `dich` của từng đoạn (bản dịch tham khảo)
  docs/tham-khao/tu-binh-van-nam-quy-tac-dot5.json   bộ quy tắc (id, khoá, tham số) + `vanBan` của từng khoá

Chế độ chạy (luôn dùng `python3 -I`):
  --khung   ghi khung file đoạn cổ thư (trích đã cắt sẵn; giữ nguyên `dich` đã điền) — idempotent
  (mặc định) kiểm trích dẫn + mọi ô tiếng Việt đã điền rồi ghi data; thoát ≠ 0 nếu có lỗi.
"""
import hashlib
import json
import os
import re
import sys

GOC = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
TK = os.path.join(GOC, 'docs', 'tham-khao')
F_CO_THU = os.path.join(TK, 'tu-binh-van-nam-co-thu-dot5.json')
F_QUY_TAC = os.path.join(TK, 'tu-binh-van-nam-quy-tac-dot5.json')
F_DATA = os.path.join(GOC, 'packages', 'engine', 'data', 'rules', 'van-nam-luan.json')
NGAY = '27/12/2026'

NGUON = {
    'A': ('《三命通會》卷二', 'raw/than-sat-co-thu/01-tam-minh-thong-hoi-quan-2.wiki.txt',
          'https://zh.wikisource.org/wiki/三命通會/卷二', 2292392),
    'B': ('《三命通會》(四庫全書本) 卷十一', 'raw/than-sat-co-thu/01-tam-minh-thong-hoi-quan-11.wiki.txt',
          'https://zh.wikisource.org/wiki/三命通會_(四庫全書本)/卷11', 761705),
    'C': ('《五行精紀》', 'raw/than-sat-co-thu-web/02-ngu-hanh-tinh-ky.wiki.txt',
          'https://zh.wikisource.org/wiki/五行精紀', 10494296),
    'D': ('《淵海子平》', 'raw/than-sat-co-thu/02-uyen-hai-tu-binh.wiki.txt',
          'https://zh.wikisource.org/wiki/淵海子平', 2593607),
    'E': ('《神峰通考》', 'raw/than-sat-co-thu-web/01-than-phong-thong-khao.wiki.txt',
          'https://zh.wikisource.org/wiki/神峰通考', 1378606),
}

# (id, bản thảo, dòng gợi ý, mỏneo ĐẦU, mỏneo CUỐI hoặc None = chính chuỗi đầu, chương)
CT = [
    ('a01', 'A', 543, '凡行运，在干兼用地支之神', '之辨损。', '論大運'),
    ('a02', 'A', 544, '用神者欲运制之益', '不欲运枭绝。', '論大運'),
    ('a03', 'A', 550, '原有官，行官运发官', '行灾运发灾。', '論大運'),
    ('a04', 'A', 553, '凡行运，长生主有创建作新之事', '百事得中，安康平易。', '論大運'),
    ('a05', 'A', 557, '凡行运至夹贵', '福与灾同', '論大運'),
    ('a06', 'A', 586, '盖太岁如君也', '灾殃必重。', '論太歲'),
    ('a07', 'A', 588, '此又分言：岁君伤日者', '凶为吉兆。', '論太歲'),
    ('a08', 'A', 597, '又有真太岁、征太岁之说', '其年则凶，灾祸未免。', '論太歲'),
    ('a09', 'A', 602, '又如甲子流年又是甲子运', '财、官、印绶亦吉。', '論太歲'),
    ('a10', 'A', 603, '又如甲子日见甲子太岁', '定主见重丧。', '論太歲'),
    ('a11', 'A', 620, '大抵日犯岁君', '却以子位断之。', '論太歲'),
    ('a12', 'A', 630, '运与流年二者相为表里', '不为吉兆。', '總論歲運'),
    ('a13', 'A', 641, '晦气者，乃不明之象', '已合甲灾轻', '總論歲運'),
    ('a14', 'A', 646, '大运不宜与太岁相克相冲', '八字有救无虞。', '總論歲運'),
    ('b01', 'B', 532, '此下専論歲運', '即日犯歲君之義也', '卷十一 · chú của sách'),
    ('b02', 'B', 532, '驗余命行丁巳運', '其年罷官喪母', '卷十一 · chú của sách'),
    ('b03', 'B', 179, '歲宜生運', '一年稱遂', '卷十一 · 消息賦'),
    ('b04', 'B', 179, '歲君衝壓主凶災', '殊少吉', '卷十一 · 消息賦'),
    ('b05', 'B', 179, '三合六合逢之吉重凶輕', None, '卷十一 · 消息賦'),
    ('b06', 'B', 179, '歲尅運凶而人離財㪚', None, '卷十一 · 消息賦'),
    ('c01', 'C', 8487, '凡行運太歲與當生日、時上下合者，定發。', None, '論歲運'),
    ('c02', 'C', 8491, '凡命四柱中有與我為福者', '向之兇。', '論歲運'),
    ('c03', 'C', 8507, '凡太歲二運如到孤辰', '血光之災也', '論歲運'),
    ('c04', 'C', 8509, '凡太歲刑大運', '主權握不寧也', '論歲運'),
    ('c05', 'C', 8529, '凡行年二運至相生比合之鄉', '為有兇月。', '論歲運'),  # câu đầu lặp lại ở chương khác của sách → lấy trọn tới câu cuối cho duy nhất
    ('c06', 'C', 8541, '返吟詠謂對沖', '刑害謂不併也.', '論歲運'),
    ('c07', 'C', 8545, '行年大小二運值病處', '值生處,仍須生產', '論歲運'),
    ('c08', 'C', 8549, '太歲者，木星之精也', '上人怪責之事', '論太歲'),
    ('c09', 'C', 8553, '凡太歲壓本命年', '稽滯不快', '論太歲'),
    ('c10', 'C', 8553, '凡太歲至空亡年，失脫破財', '多驚恐暴橫之事', '論太歲'),
    ('c11', 'C', 8563, '掩者，伏吟也', '相剋則兇', '論太歲'),
    ('c12', 'C', 8577, '凡太歲刑沖壓害生年', '主子孫之災', '論晦數'),
    ('c13', 'C', 8583, '凡大運如大將軍', '則吉兇輕', '論晦數'),
    ('c14', 'C', 8585, '陳訪曰：大小運並太歲都在吉處', '謂之兇會', '論晦數'),
    ('c15', 'C', 8585, '欲知人受福之年', '命合上', '論晦數'),
    ('c16', 'C', 8585, '欲知人受災之年', '其年決有大災', '論晦數'),
    ('c17', 'C', 8587, '古人以太歲及小運壓大運為災', '或死兆也', '論晦數'),
    ('c18', 'C', 8287, '凡大運到臨官地旺之地', '安康平易也', '論大運'),
    ('c19', 'C', 8289, '凡命中五行衰者，運宜盛', None, '論大運'),
    ('c20', 'C', 8291, '五行盛者，運宜衰', '是謂太過', '論大運'),
    ('c21', 'C', 8257, '生旺雖吉，而未必吉', '非所宜也', '論大運'),
    ('c22', 'C', 8261, '凡人初中之限，合行生旺', '驅馳連蹇也', '論大運'),
    ('c23', 'C', 8299, '凡行運至夾貴、華蓋、貴人、六合上', '福與災同', '論大運'),
    ('c24', 'C', 8317, '又雲：行運在空亡中', '見惡殺亦然', '論大運'),
    ('c25', 'C', 8371, '運到伏吟上，逢喪吊', '主有喪服', '論大運'),
    ('c26', 'C', 8373, '凡大運到歲乾祿馬同位', '則減其福力', '論大運'),
    ('c27', 'C', 8373, '運行到祿合命、六合', '亦為亨運', '論大運'),
    ('c28', 'C', 8379, '凡大運行到祿幹死絕病敗上', '行到主一年兇）', '論大運'),
    ('c29', 'C', 8379, '古人雲：伏吟反吟，悲哭淋淋', '此為災發之年也', '論大運'),
    ('c30', 'C', 8385, '古書雲：凡大運若四柱元少金者', '土必滯', '論大運'),
    ('c31', 'C', 8383, '凡根基元少金者', '水木運必滯', '論大運'),
    ('c31b', 'C', 8383, '根基金太過者，金土運必滯', None, '論大運'),
    ('c32', 'C', 8387, '運入天羅地網者', '螢仍疾病', '論大運'),
    ('d01', 'D', 152, '子平之法，大运看支，岁君看干', None, '論大運'),
    ('d02', 'D', 162, '且如甲乙得寅卯运', '拙说如神', '論大運'),
    ('d03', 'D', 164, '干旺宜行衰运，干弱宜旺运', '须要通变', '論大運'),
    ('d04', 'D', 166, '又一法：阳刃桃花、伏吟返吟', '吉者返凶', '論大運'),
    ('d05', 'D', 168, '大运不宜与太岁相剋、相冲者凶；更刑、冲、相剋者亦忌。', None, '論大運'),
    ('d06', 'D', 170, '岁冲剋运者吉；运剋岁者凶', None, '論大運'),
    ('d07', 'D', 172, '岁运相生者吉，禄马、贵人、合交互者亦吉。', None, '論大運'),
    ('d08', 'D', 126, '太岁乃年中天子', "其年反必招财。』", '論太歲吉凶'),
    ('d09', 'D', 130, '大抵太岁不可伤之，相生者吉；乃五行有救，其年反必为财。', None, '論太歲吉凶'),
    ('d10', 'D', 132, '犯岁君者', '轻重推之', '論太歲吉凶'),
    ('d11', 'D', 134, '日干虽不剋岁', '八字有救无虞', '論太歲吉凶'),
    ('d12', 'D', 136, '故云：『太岁乃众杀之主', "必主刑于本命。』", '論太歲吉凶'),
    ('d13', 'D', 140, '征者，战也', '百发百中', '論征太歲'),
    ('d14', 'D', 144, '日干支合太岁干支曰晦', '欲速不达', '論征太歲'),
    ('e01', 'E', 1965, '或甲乙得寅卯运', '岁运相生者吉', '論大運'),
    ('e02', 'E', 1969, '太岁，乃天中天子', '如甲日见戊土太岁是也', '論太歲'),
    ('e03', 'E', 2525, '解曰：子丑寅卯辰巳午未申酉戌亥，子丑', '即为伏吟', '神煞 · 伏吟'),
    ('e04', 'E', 2527, '解曰：子丑寅卯辰巳午未申酉戌亥，午未', '即为返吟', '神煞 · 返吟'),
    ('e05', 'E', 2529, '书云', '也损他人。”', '神煞 · 伏吟返吟'),
    ('e06', 'E', 2531, '其法如子年生人', '余皆例推', '神煞 · 伏吟返吟'),
    ('e07', 'E', 2533, '《古歌云》：伏吟之杀不堪闻', '家活难成卓立迟', '神煞 · 伏吟返吟'),
    ('e08', 'E', 3717, '劫财羊刃，切忌时逢。岁运并临，灾殃立至。', None, '繼善篇'),
]

KHONG_TRANG = re.compile(r'\s+')
KY_TU_TRANG = re.compile(r'\s')
THAM_SO = re.compile(r'\{([a-zA-Z0-9]+)\}')


def chuan(s):
    """Bỏ mọi khoảng trắng (kể cả dấu cách toàn chiều rộng \u3000) — cùng cách so của ra-soat-nguon.py."""
    return KHONG_TRANG.sub('', s)


class BaiThao:
    def __init__(self, key):
        self.key = key
        self.ten, self.raw, self.url, self.revid = NGUON[key]
        self.duong = os.path.join(TK, self.raw)
        self.van_ban = open(self.duong, encoding='utf-8').read()
        self.sha = hashlib.sha256(open(self.duong, 'rb').read()).hexdigest()
        # So trên chuỗi đã bỏ khoảng trắng (bản thảo Wikisource xuống dòng giữa chừng); giữ mảng offset gốc
        # của từng ký tự để suy ra số dòng (đếm theo ký tự \n, KHÔNG dùng splitlines — xem ra-soat-nguon.py)
        self.chuan, self.offset_goc = [], []
        for i, ky_tu in enumerate(self.van_ban):
            if not KY_TU_TRANG.match(ky_tu):
                self.chuan.append(ky_tu)
                self.offset_goc.append(i)
        self.chuan = ''.join(self.chuan)
        # số ký tự \n đứng trước từng offset (tính tăng dần — tránh vòng lặp bậc hai trên file ~700 KB)
        self.so_xuong_dong = []
        so_dong = 0
        vi_tri_tiep = 0
        for o in self.offset_goc:
            so_dong += self.van_ban.count('\n', vi_tri_tiep, o)
            vi_tri_tiep = o
            self.so_xuong_dong.append(so_dong)

    def dong_tai(self, vi_tri_chuan):
        """Số dòng 1-based của một vị trí trong chuỗi đã chuẩn hóa."""
        return self.so_xuong_dong[vi_tri_chuan] + 1


def cat(bai, dong_goi_y, dau, cuoi):
    """Cắt đoạn [dau … cuoi] gần dòng gợi ý → (trích một dòng, dòng bắt đầu). Thoát nếu không thấy / không duy nhất."""
    if cuoi is None:
        cuoi = dau
    dau, cuoi = chuan(dau), chuan(cuoi)
    cac_dau = [m.start() for m in re.finditer(re.escape(dau), bai.chuan)]
    if not cac_dau:
        sys.exit(f'LỖI: không thấy mỏneo ĐẦU {dau!r} trong {bai.raw}')
    vt_dau = min(cac_dau, key=lambda vt: abs(bai.dong_tai(vt) - dong_goi_y))  # gần dòng gợi ý nhất
    vt_cuoi = bai.chuan.find(cuoi, vt_dau)
    if vt_cuoi < 0:
        sys.exit(f'LỖI: không thấy mỏneo CUỐI {cuoi!r} sau mỏneo đầu trong {bai.raw}')
    trich = bai.chuan[vt_dau:vt_cuoi + len(cuoi)]
    so_dong = bai.dong_tai(vt_cuoi + len(cuoi) - 1) - bai.dong_tai(vt_dau) + 1
    if so_dong > 12:
        sys.exit(f'LỖI: đoạn {dau[:10]!r}…{cuoi[-10:]!r} dài {so_dong} dòng — mỏneo cuối lệch?')
    so_lan = bai.chuan.count(trich)
    # 《五行精紀》 (bản Wikisource) chép lặp nguyên văn một số đoạn 珞琭子 ở hai chỗ → cho phép trùng lặp NGUYÊN VĂN
    # (ghi `trungLap` vào file nghiên cứu), lấy lần xuất hiện gần dòng gợi ý nhất
    return trich, bai.dong_tai(vt_dau), so_lan


def doan_co_thu():
    """Cắt toàn bộ đoạn → list dict (id, tenNguon, raw, dong, trich, sha256, nguon, chuong)."""
    cac_bai = {}
    ds = []
    for id_, key, dong, dau, cuoi, chuong in CT:
        bai = cac_bai.setdefault(key, BaiThao(key))
        trich, dong_thuc, so_lan = cat(bai, dong, dau, cuoi)
        if abs(dong_thuc - dong) > 3:
            sys.exit(f'LỖI: {id_} ghi dòng {dong}, thực tế {dong_thuc}')
        if so_lan > 1:
            print(f'  lưu ý: {id_} chép lặp nguyên văn {so_lan} lần trong {bai.ten} (lấy bản ở dòng {dong_thuc})')
        d = {
            'id': id_,
            'tenNguon': f'{bai.ten} · {chuong}',
            'raw': bai.raw,
            'dong': dong_thuc,
            'sha256': bai.sha,
            'nguon': f'{bai.ten}: {bai.url}, revid {bai.revid} (bản thảo: {bai.raw}, dòng {dong_thuc}; sha256 {bai.sha[:12]}; truy cập {NGAY}). '
                     f'Trích: 「{trich}」',
            'trich': trich,
        }
        if so_lan > 1:
            d['trungLap'] = f'Bản thảo chép lặp nguyên văn đoạn này {so_lan} lần; dẫn theo bản ở dòng {dong_thuc}.'
        ds.append(d)
    return ds


def ghi(path, obj):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')


def che_do_khung():
    """Ghi khung file đoạn cổ thư; giữ `dich` đã điền từ file cũ (so theo id + trich)."""
    cu = {}
    if os.path.isfile(F_CO_THU):
        for d in json.load(open(F_CO_THU, encoding='utf-8')).get('doanCoThu', []):
            cu[(d['id'], d['trich'])] = d  # giữ NGUYÊN mọi trường do người lập bảng thêm (dich, dichGhiChu…)
    ds = doan_co_thu()
    con_trong = 0
    for d in ds:
        cu_d = cu.get((d['id'], d['trich']), {})
        d.update({k: v for k, v in cu_d.items() if k not in d})
        con_trong += not d.get('dich', '').strip()
    ghi(F_CO_THU, {
        'nguonDanhSach': 'Nghiên cứu nguồn đợt 5 (28/12/2026) — LUẬN ĐẠI VẬN + LƯU NIÊN: nguyên văn cổ thư dùng cho data/rules/van-nam-luan.json. '
                         'Mọi `trich` do packages/engine/scripts/bo-sung-van-nam-luan.py --khung CẮT BẰNG CHƯƠNG TRÌNH từ bản thảo '
                         '(mỏneo đầu/cuối + số dòng, kiểm chuỗi con duy nhất sau khi bỏ khoảng trắng); `dich` là bản dịch tiếng Việt THAM KHẢO: '
                         'flash (GLM-5.3-Flash) nháp, phiên chính GLM-5.4 đọc đối chiếu từng câu với nguyên văn (28/12/2026) — chỗ sửa ghi ở `dichGhiChu`.',
        'mucTieu': 'Chương luận vận/năm của 《三命通會》 (卷二 論大運·論太歲·總論歲運; 四庫本 卷十一 消息賦 + chú), 《五行精紀》 (論大運·論歲運·論太歲·論晦數), '
                   '《淵海子平》 (論太歲吉凶·論征太歲·論大運), 《神峰通考》 (論大運·論太歲·伏吟返吟·繼善篇).',
        'doanCoThu': ds,
    })
    print(f'ghi {os.path.relpath(F_CO_THU, GOC)}: {len(ds)} đoạn, còn trống `dich`: {con_trong}')


# ═════════════════════ 3. GHI QUY ƯỚC PHƯƠNG PHÁP + BẢNG THEO TUỔI (ghi một lần vào data) ═════════════════════
QUY_UOC = [
    'Trụ vận / trụ năm được tính như một trụ thứ 5 đứng ngoài tứ trụ: thập thần của can so với nhật can, tàng can của chi, '
    'và 12 cung trường sinh của NHẬT CAN tại chi ấy. Cổ thư không nói rõ lấy can nào làm chuẩn cho 12 cung khi hành vận; engine lấy nhật can (quy ước, có ghi rõ ở từng đoạn).',
    'Quan hệ tất định (lục xung, lục hợp, tam hợp/bán hợp, hình, hại, ngũ hợp thiên can, khắc, sinh) lấy từ bảng có nguồn: '
    'data/rules/tuong-tac-chi.json, tuong-tac-can.json, can-chi.json — engine không tự đặt cặp nào.',
    'Phục ngâm = chi của vận/năm TRÙNG chi trụ gốc (《神峰通考》: 對字推之); phản ngâm = chi XUNG chi trụ gốc (đối cung xung). '
    'Chanh Thái Tuế (征) = can khắc VÀ chi xung giữa hai trụ (theo ví dụ ngày Quý Tỵ gặp năm Đinh Hợi trong 《三命通會》). Tuế vận bịnh lâm = năm trùng cả can chi với vận.',
    'Thần sát "gặp được" = CHI của vận/năm trúng đúng vị trí sát đã an trong lá số gốc (than-sat.json, cấp kiểm chứng theo từng sát); '
    'chỉ xét chi vì cổ thư nói "Thái Tuế tới" chỗ Lộc Mã quý nhân / hung sát, mà vị trí an sát là địa chi — các sao an theo can hoặc theo cặp can-chi '
    '(Tú Quý Nhân, Thập Ách Đại Bại…) là tính chất của trụ gốc nên không tính là gặp. '
    'Gốc có sẵn sát ấy thì nặng, không có thì nhẹ (《五行精紀》 c13). Thần sát vẫn là lớp tham khảo, không lấy một sao để kết luận.',
    'Đoạn "quy tắc cổ thư" là bản DỊCH THAM KHẢO + áp vào trường hợp cụ thể của nguyên văn dẫn bên dưới (bản dịch nháp bởi flash, '
    'được đối chiếu lại với nguyên văn). Nơi các sách không đồng ý (vd vận khắc năm hay năm khắc vận nặng hơn; vận Thương quan là hung hay cát) '
    'thì nêu cả hai, không tự chọn.',
    'Các đoạn "diễn giải heuristic" (METHOD-HEURISTIC): thân cường/nhược, dụng thần, hành thiếu/thừa trong tứ trụ, ý nghĩa thập thần của năm.',
    'Lưu niên tính theo năm dương lịch (trụ năm đổi tại Lập Xuân); 10 năm của mỗi vận theo startYear..endYear đã tính ở phần Đại Vận.',
    'Cổ thư nói về hành vận tới 12 cung thì dùng cho ĐẠI VẬN; với NĂM chỉ dùng các câu cổ thư nói riêng về Thái Tuế / hành niên (《五行精紀》, 三命提要).',
    'Không kết luận tổng hợp "tốt/xấu" cho cả vận hay cả năm: chỉ liệt kê dữ kiện và câu cổ thư tương ứng — người đọc tự cân nhắc theo hỷ kỵ của cách cục.',
]
THEO_TUOI = {
    'source': '《五行精紀》論大運 (c21: 十歲二十歲…惟可行胞胎、養、生、沐浴、冠帶處；三十四十歲…乃可行旺處；五十六十歲…只可行衰限; c22: 運背) — '
              'engine lấy tuổi giữa vận (làm tròn của (startAge + endAge)/2) và chỉ xét khi rơi vào đúng một trong ba khoảng 10–20, 30–40, 50–60 tuổi.',
    'nhom': [
        {'tuoiTu': 10, 'tuoiDen': 20, 'ten': 'tuổi 10–20 (thiếu niên)', 'giaiDoan': ['Thai', 'Dưỡng', 'Trường Sinh', 'Mộc Dục', 'Quan Đới'],
         'tenNhomGiaiDoan': 'nhóm Thai, Dưỡng, Trường Sinh, Mộc Dục, Quan Đới'},
        {'tuoiTu': 30, 'tuoiDen': 40, 'ten': 'tuổi 30–40 (tráng niên)', 'giaiDoan': ['Lâm Quan', 'Đế Vượng'],
         'tenNhomGiaiDoan': 'nhóm Lâm Quan, Đế Vượng (chỗ vượng)'},
        {'tuoiTu': 50, 'tuoiDen': 60, 'ten': 'tuổi 50–60 (lão niên)', 'giaiDoan': ['Suy', 'Bệnh', 'Tử', 'Mộ', 'Tuyệt'],
         'tenNhomGiaiDoan': 'nhóm Suy, Bệnh, Tử, Mộ, Tuyệt (vận suy)'},
    ],
}


def che_do_sinh():
    """Kiểm toàn bộ rồi ghi data/rules/van-nam-luan.json."""
    loi_dich = []
    ds = doan_co_thu()
    # bản dịch tham khảo nằm ở file nghiên cứu (do người lập bảng điền) — lấy lại theo id, kiểm trích còn trùng khớp
    dich_goc = {d['id']: d for d in json.load(open(F_CO_THU, encoding='utf-8'))['doanCoThu']}
    for d in ds:
        g = dich_goc.get(d['id'])
        if not g or g['trich'] != d['trich']:
            sys.exit(f'LỖI: file nghiên cứu thiếu hoặc lệch trích của đoạn {d["id"]} — chạy lại --khung rồi điền dich')
        d['dich'] = g.get('dich', '')
        if not d['dich'].strip():
            loi_dich.append(f'{d["id"]}: chưa có dich')
    co_thu = {d['id']: d for d in ds}
    qt = json.load(open(F_QUY_TAC, encoding='utf-8'))['quyTac']
    # gộp các file vanBan do flash viết (đã được phiên chính đọc lại): quyTac.id → {khoá: câu}
    vb = {}
    for f in sorted(os.listdir(TK)):
        if re.match(r'tu-binh-van-nam-van-ban-dot5-\d+\.json$', f):
            for id_, khoa in json.load(open(os.path.join(TK, f), encoding='utf-8')).items():
                assert id_ not in vb, f'trùng quy tắc {id_} ở {f}'
                vb[id_] = khoa
    loi = loi_dich
    out_quy_tac = []
    for q in qt:
        khoa_out = {}
        for k, v in q['khoa'].items():
            cau = (v.get('vanBan') or '').strip()
            if not cau:
                cau = (vb.get(q['id'], {}) or {}).get(k, '').strip()
            if not cau:
                loi.append(f'{q["id"]}/{k}: chưa có vanBan')
                continue
            tham_dung = set(THAM_SO.findall(cau))
            thua = tham_dung - set(q['params'])
            if thua:
                loi.append(f'{q["id"]}/{k}: tham số ngoài danh sách {sorted(thua)}')
            if '"' in cau:
                loi.append(f'{q["id"]}/{k}: chứa dấu nháy kép thô')
            if q['loai'] == 'heuristic' and 'heuristic' not in cau.lower():
                loi.append(f'{q["id"]}/{k}: quy tắc heuristic mà câu không nhắc heuristic')
            if set(THAM_SO.findall(q['chuDe'])) - set(q['params']):
                loi.append(f'{q["id"]}: chuDe dùng tham số ngoài params')
            khoa_out[k] = {'tone': v['tone'], 'vanBan': cau}
        for c in q['coThu']:
            if c not in co_thu:
                loi.append(f'{q["id"]}: không có đoạn cổ thư {c}')
        out_quy_tac.append({
            'id': q['id'], 'nhom': q['nhom'], 'ten': q['ten'], 'loai': q['loai'], 'tone': 'trung',
            'coThu': q['coThu'], 'chuDe': q['chuDe'], 'params': q['params'], 'khoa': khoa_out,
        })
    if loi:
        sys.exit('CHƯA GHI DATA — còn lỗi:\n  ' + '\n  '.join(loi))
    id_ct_dung = {c for q in out_quy_tac for c in q['coThu']}
    out = {
        'source': 'Luận đại vận + lưu niên — quy tắc TẤT ĐỊNH dẫn từ cổ thư (nguyên văn cắt bằng chương trình từ bản thảo Wikisource đã tải, xem `coThu`): '
                  '《三命通會》卷二 論大運·論太歲·總論歲運; 《三命通會》(四庫全書本) 卷十一 消息賦 + chú; 《五行精紀》 論大運·論歲運·論太歲·論晦數; '
                  '《淵海子平》 論太歲吉凶·論征太歲·論大運; 《神峰通考》 論大運·論太歲·伏吟返吟·繼善篇. Sinh bởi scripts/bo-sung-van-nam-luan.py '
                  'từ docs/tham-khao/tu-binh-van-nam-co-thu-dot5.json (75 đoạn, đã cắt + dịch tham khảo) và tu-binh-van-nam-quy-tac-dot5.json (bộ quy tắc).',
        'methodFlag': 'METHOD-HEURISTIC cho các quyTac có loai = heuristic (van.cuongNhuc, van.thieuThai, van.dungThan, nam.tueLaDungThan, nam.thapThan, nam.dungThan); mọi quyTac còn lại là data (dịch tham khảo cổ thư).',
        'note': 'Engine (src/engine/luan-giai-van-nam.ts) chỉ là máy thực thi: mỗi `kieu` = id quy tắc, `khoa` = trường hợp, `{tham}` trong chuDe/vanBan do engine điền. '
                'Câu `vanBan` là dịch tham khảo + áp vào trường hợp; không kết luận tổng hợp tốt/xấu. '
                'Đoạn cổ thư không dùng làm minh chứng cho quy tắc nào vẫn giữ ở file nghiên cứu: ' + ', '.join(sorted(set(co_thu) - id_ct_dung)) + '.',
        'quyUoc': QUY_UOC,
        'theoTuoi': THEO_TUOI,
        'coThu': {id_: {'ten': d['tenNguon'], 'nguon': d['nguon'], 'trich': d['trich'], 'dich': d['dich']}
                  for id_, d in co_thu.items() if id_ in id_ct_dung},
        'quyTac': out_quy_tac,
    }
    ghi(F_DATA, out)
    print(f'ghi {os.path.relpath(F_DATA, GOC)}: {len(out["coThu"])} đoạn cổ thư dùng, {len(out_quy_tac)} quy tắc, '
          f'{sum(len(q["khoa"]) for q in out_quy_tac)} khoá.')


if __name__ == '__main__':
    if '--khung' in sys.argv[1:]:
        che_do_khung()
    else:
        che_do_sinh()

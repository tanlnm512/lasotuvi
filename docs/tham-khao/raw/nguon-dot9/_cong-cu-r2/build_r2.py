#!/usr/bin/env python3
"""Đợt 9 R2 — dựng docs/tham-khao/tu-vi-nguon-dot9-r2.json.
MỌI trích dẫn đều được cắt/so bằng chương trình với file raw (bỏ khoảng trắng, NFC); `dong` = số dòng 1-based của ký tự đầu.
Chạy: python3 -I -B build_r2.py <gốc repo> <file đích>"""
import sys, os, re, json, unicodedata

ROOT = sys.argv[1]
DST = sys.argv[2]
TK = 'docs/tham-khao/'
_cache = {}


def _load(rel):
    if rel not in _cache:
        raw = open(os.path.join(ROOT, rel), encoding='utf-8', errors='replace').read()
        s, offs = [], []
        for ln, line in enumerate(raw.split('\n'), 1):
            for ch in unicodedata.normalize('NFC', line):
                if ch.isspace() or ch in '\u3000\u00a0':
                    continue
                s.append(ch); offs.append(ln)
        _cache[rel] = (''.join(s), offs)
    return _cache[rel]


def Q(rel, text, lo=None, hi=None):
    """Trả về dict(trich, file, dong) sau khi assert: text (bỏ khoảng trắng) là chuỗi con NGUYÊN VĂN của file rel; dòng đầu nằm trong [lo,hi] nếu cho."""
    s, offs = _load(rel)
    t = re.sub(r'\s+', '', unicodedata.normalize('NFC', text))
    assert t, rel
    pos = [m.start() for m in re.finditer(re.escape(t), s)]
    assert pos, f'KHÔNG thấy trong {rel}: {text[:40]}…'
    if lo is not None:
        pos = [p for p in pos if lo <= offs[p] <= (hi or lo)]
    assert pos, f'Thấy nhưng sai khoảng dòng {lo}-{hi} trong {rel}: {text[:40]}…'
    assert len(pos) == 1, f'Ấn định nhiều chỗ ({len(pos)}) trong {rel}: {text[:40]}… → mọi dòng {[offs[p] for p in pos]}'
    return dict(trich=text, file=rel, dong=offs[pos[0]])


def N(rel, text, url, cap, ghi_chu, lo=None, hi=None):
    q = Q(rel, text, lo, hi)
    q.update(url=url, cap=cap, ghiChu=ghi_chu)
    return q


# ───────── file & URL ─────────
WS = TK + 'raw/tu-vi-co-thu/zi-wei-dou-shu.wiki.txt'                       # 紫微斗數 續道藏本, zh.wikisource revid 11135824
U_WS = 'https://zh.wikisource.org/wiki/紫微斗數'
KR = TK + 'raw/nguon-dot9/raw.githubusercontent.com/KR5h0055_000.txt'      # Kanripo KR5h0055 (底本 正統道藏・涵芬樓版 HFL, 2015)
U_KR = 'https://raw.githubusercontent.com/kanripo/KR5h0055/master/KR5h0055_000.txt'
KR_URL = 'https://github.com/kanripo/KR5h0055'
CT1 = TK + 'raw/nguon-dot9/ctcwri.org/CH0856-1-ziwei-doushu-juan1.big5.txt'
CT2 = TK + 'raw/nguon-dot9/ctcwri.org/CH0856-2-ziwei-doushu-juan2.big5.txt'
B = 'http://ctcwri.org/CTCW-CMTS/CMT08%E7%BA%8C%E9%81%93%E8%97%8F/CNDZ08-ALL/CH0856%E7%B4%AB%E5%BE%AE%E6%96%97%E6%95%B8/'
U_CT1 = B + 'CH0856-1%E7%B4%AB%E5%BE%AE%E6%96%97%E6%95%B8%E5%8D%B7%E4%B8%80.htm'
U_CT2 = B + 'CH0856-2%E7%B4%AB%E5%BE%AE%E6%96%97%E6%95%B8%E5%8D%B7%E4%BA%8C.htm'
RT = TK + 'raw/nguon-dot9/10return.com/dao-xudaozang-2061-ziwei-doushu.txt'
U_RT = 'https://10return.com/chinese-classic-library/pages/dao-xudaozang-2061.html'
ZG = TK + 'raw/than-sat-dot3/01-truong-qua-tinh-to.wiki.txt'
U_ZG = 'https://zh.wikisource.org/wiki/張果星宗'
ZM = TK + 'raw/than-sat-dot3/08-tinh-minh-tong-quat-skqs.wiki.txt'
U_ZM = 'https://zh.wikisource.org/wiki/星命總括_(四庫全書本)'
SF = TK + 'raw/than-sat-co-thu-web/01-than-phong-thong-khao.wiki.txt'
U_SF = 'https://zh.wikisource.org/wiki/神峰通考'
JJ = TK + 'raw/than-sat-co-thu-web/02-ngu-hanh-tinh-ky.wiki.txt'
U_JJ = 'https://zh.wikisource.org/wiki/五行精紀'
TS596 = TK + 'raw/than-sat-co-thu-web/03-do-thu-trung-nghe-thuat-dien-q596.render.txt'
U_TS596 = 'https://zh.wikisource.org/wiki/欽定古今圖書集成/博物彙編/藝術典/第596卷'
XZ = TK + 'raw/than-sat-co-thu-web/05-tuyen-trach-ky-yeu-thuong-bien.wiki.txt'
U_XZ = 'https://zh.wikisource.org/wiki/選擇宗要/上編'
SM2 = TK + 'raw/than-sat-co-thu/01-tam-minh-thong-hoi-quan-2.wiki.txt'
U_SM2 = 'https://zh.wikisource.org/wiki/三命通會/卷二'
SM3 = TK + 'raw/than-sat-co-thu/01-tam-minh-thong-hoi-quan-3.wiki.txt'
U_SM3 = 'https://zh.wikisource.org/wiki/三命通會/卷三'
QS1 = TK + 'raw/tu-vi-co-thu/zi-wei-dou-shu-quan-shu-juan-1.wiki.txt'
U_QS1 = 'https://zh.wikisource.org/wiki/紫微斗數全書/卷一'
QS2 = TK + 'raw/tu-vi-co-thu/zi-wei-dou-shu-quan-shu-juan-2.wiki.txt'
U_QS2 = 'https://zh.wikisource.org/wiki/紫微斗數全書/卷二'
QS3 = TK + 'raw/tu-vi-co-thu/zi-wei-dou-shu-quan-shu-juan-3.wiki.txt'
U_QS3 = 'https://zh.wikisource.org/wiki/紫微斗數全書/卷三'
FS = TK + 'raw/nguon-dot4/fushantang.com/1012c-j3010-lun-mingli-shensha.big5.txt'
U_FS = 'http://www.fushantang.com/1012/1012c/j3010.html'
GM1 = TK + 'raw/nguon-dot4/tuvilyso.net/tu-vi-giang-minh-tap1.pdftotext.txt'
U_GM1 = 'http://tuvilyso.net/forum/upload/files/soida/2004-08-02_225045_Tu_Vi_Giang_Minh_-_Tap1.pdf'
GM2 = TK + 'raw/nguon-dot4/tuvilyso.net/tu-vi-giang-minh-tap2.pdftotext.txt'
U_GM2 = 'http://tuvilyso.net/forum/upload/files/soida/2004-08-02_230502_Tu_Vi_Giang_Minh_-_Tap2.pdf'
HV2 = TK + 'raw/tu-vi-giao-trinh/hocvienlyso.org/chuong-4-an-sao-la-so-tu-vi-phan-2.txt'
U_HV2 = 'https://hocvienlyso.org/chuong-4-an-sao-la-so-tu-vi-phan-2.html'
TV15 = TK + 'raw/tu-vi-giao-trinh/tuvisaigon.vn/tu-hoc-tu-vi-bai-15-cac-bo-sao-khac.txt'
U_TV15 = 'https://tuvisaigon.vn/tu-hoc-tu-vi-bai-15-cac-bo-sao-khac.html'
TVTS = TK + 'raw/tu-vi-giao-trinh/tuvisaigon.vn/vong-truong-sinh-trong-tu-vi-dau-so.txt'
U_TVTS = 'https://tuvisaigon.vn/vong-truong-sinh-trong-tu-vi-dau-so.html'
CB = TK + 'raw/nguon-dot9/www.cnblogs.com/xiongwei-p9817484-taiyang-xing.txt'
U_CB = 'https://www.cnblogs.com/xiongwei/p/9817484.html'
TD = TK + 'raw/nguon-dot9/tuvisaigon.vn/tu-hoc-tu-vi-sao-thai-duong.txt'
U_TD = 'https://tuvisaigon.vn/tu-hoc-tu-vi-sao-thai-duong.html'
HL = TK + 'raw/nguon-dot9/wanlihonghu.com/shier-changsheng.txt'
U_HL = 'https://wanlihonghu.com/十二长生'
HC = TK + 'raw/nguon-dot9/huyencobattu.com/tru-canh-ty-tai-cung-truong-sinh.txt'
U_HC = 'https://huyencobattu.com/kienthuc/cach-luan/tru-canh-ty-tai-cung-truong-sinh-trong-vong-truong-sinh-nghia-la-gi'
DMX = TK + 'raw/nguon-dot9/www.dienmayxanh.com/vong-trang-sinh-trong-tu-vi-1604111.txt'
U_DMX = 'https://www.dienmayxanh.com/kinh-nghiem-hay/vong-trang-sinh-trong-tu-vi-1604111'
BK = TK + 'raw/nguon-dot9/baike.baidu.com/sheng-wang-si-jue-biao-2594552.txt'
U_BK = 'https://baike.baidu.com/item/生旺死绝表/2594552'
IMG = TK + 'raw/nguon-dot9/upload.wikimedia.org/'
U_167 = 'https://upload.wikimedia.org/wikipedia/commons/4/46/NLC892-411999007380-139580_%E7%BA%8C%E9%81%93%E8%97%8F_%E7%AC%AC167%E5%86%8A.pdf'
U_168 = 'https://upload.wikimedia.org/wikipedia/commons/4/41/NLC892-411999007380-139581_%E7%BA%8C%E9%81%93%E8%97%8F_%E7%AC%AC168%E5%86%8A.pdf'
GHI_ANH = 'Ảnh scan 《續道藏》冊167/168 (bản in 明 do 中國國家圖書館藏, phát hành trên Wikimedia Commons, public domain; ctext gọi là 第1114–1115冊): '

CO, HD = 'co-thu', 'hien-dai'

# ════════════════════════════ Việc 1 — 昼生 / 夜生 ════════════════════════════
ngay_dem = [
    dict(xacDinh='《紫微斗數》續道藏本: 晝 = 6 giờ 卯→申 (Mão, Thìn, Tỵ, Ngọ, Mùi, Thân); 夜 = 6 giờ 酉→寅 (Dậu, Tuất, Hợi, Tý, Sửu, Dần).',
         nguon=N(WS, '一日之間，自卯至申六時爲陽爲晝，自酉至寅六時爲陰爲夜。', U_WS, CO,
                 'Bản wikisource đang có (revid 11135824), 太乙金井局陰陽玄妙論. ' + GHI_ANH + IMG + 'NLC-xu-daozang-168-p005-200dpi.jpg (冊168 tr.5) đọc bằng mắt: "自卯至申六時為陽為晝自酉至寅六皆為陰為夜" — đúng chỗ in "六皆" (bản chữ ghi 六時).')),
    dict(xacDinh='Cùng bản (dòng trên), đoạn kế: sinh ở 陰宮 thì kỵ 昼生, ở 陽宮 thì kỵ 夜生; "晝夜相半" (giờ ranh giới) phải giảm phúc thọ.',
         nguon=N(WS, '凡人生寓陰宮，可忌晝生；生寓陽宮，可忌夜生；二位一時。又憎晝夜相半，時有上下不同，皆須臧福臧算。', U_WS, CO,
                 GHI_ANH + IMG + 'NLC-xu-daozang-168-p005-200dpi.jpg: bản in là "又憎晝夜相半皆有上下不同皆須減福減筭" (皆有 / 減福減筭) — wikisource ghi "時有 / 臧福臧算", Kanripo (HFL) ghi "時有 / 減福減筭".')),
    dict(xacDinh='Cùng bản, 骨肉三局賦: các đồ theo giờ dán nhãn 陽/陰 — 卯傳屬陽, 辰時陽 … 申時陽; 酉時屬陰, 戌時陰 … 寅時陰 (cùng ngưỡng 卯–申 / 酉–寅).',
         nguon=N(WS, '所有諸星條款，時辰刻數，鬧時於後。卯傳屬陽', U_WS, CO,
                 'Nhãn giờ ngay sau đó trong file: "辰時陽" (dòng 1507), 巳 1517, 午 1527, 未 1537, 申 1547, "酉時屬陰" 1557, 戌時陰 1567, 亥 1577, 子 1587, 丑 1597, 寅時陰 1607. ' + GHI_ANH + 'tương ứng 冊168 tr.7–11 (ảnh p007…p011): mỗi giờ là một ĐỒ 3 cột 7/7/4 sao, các bản chữ đã "làm phẳng" thành 3 dòng — xem _README-anh-NLC.txt.')),
    dict(xacDinh='Bản chép Kanripo (漢籍リポジトリ KR5h0055, theo 正統道藏・涵芬樓版 HFL): giống hệt — 卯→申 爲晝, 酉→寅 爲夜.',
         nguon=N(KR, '時爲陽爲晝自酉至寅六時爲隂爲夜', U_KR, CO,
                 'Kanripo KR5h0055 (WITNESS HFL, SOURCE 正統道藏 三家本 1988; DZID DZ1485), dong 1204; dòng trước: "地受氣濁者矣一日之間自卯至申六". Chép 「隂」 thay 「陰」.')),
    dict(xacDinh='Bản chép 道教學術資訊網站 (ctcwri.org, CH0856 紫微斗數 卷二): giống wikisource.',
         nguon=N(CT2, '一日之間，自卯至申六時為陽為晝，自酉至寅六時為陰為夜。', U_CT2, CO,
                 'Cùng hệ chữ với wikisource/中華道藏 (dùng 為, 같 cách câu). Còn một bản cùng hệ: ' + RT + ' dòng 1461 (10return.com, ghi 「經名：紫微鬥數。撰人不詳。三卷。底本出處：《萬曆續道藏》。」).')),
    dict(xacDinh='《張果星宗》通微賦: 日喜晝 — 卯時→申時 sinh là tốt; 月愛夜生 — 酉時→寅時 là đẹp (cùng ngưỡng 卯–申 / 酉–寅).',
         nguon=N(ZG, '太阳乐昼，自卯以至于申。日喜于昼，自卯时以至申时生者佳。月魄逢宵，终寅而始于酉。月爱夜生，自酉时以至于寅时者为美。', U_ZG, CO,
                 'Zh.wikisource 張果星宗 revid 1378614 (kho than-sat-dot3, có sẵn). Là sách 七政四余, không phải Tử Vi — dùng làm đối chiếu cổ.')),
    dict(xacDinh='《張果星宗》 (thứ bậc "升"): 日在東方 hợp 寅、卯、辰、巳、午、未時 sinh; 月在西方 hợp 申、酉、戌、亥、子、丑時 sinh — NGƯỠNG KHÁC (寅–未 / 申–丑), lệch 1 giờ so với 卯–申.',
         nguon=N(ZG, '升者日在东方，宜寅、卯、辰、巳、午、未时生人；月在西方，喜申、酉、戌、亥、子、丑时生人。', U_ZG, CO,
                 'Cùng sách, đoạn trước (dòng 867) còn ghi lệ thường về âm dương can: "以甲、丙、戊、庚、壬生人为阳，以乙、丁、己、辛、癸生人为阴" — trái với câu "甲丙戊庚王屬陰" của bản 道藏 紫微斗數 (xem daoTangDoiChieu (a)).')),
    dict(xacDinh='《星命總括》(四庫本): 天盤 卯→申 = "當天一路" (trên trời), 酉→寅 = "入地六宫" — tức 日 ở trên trời từ 卯 đến 申 (cùng ngưỡng 卯–申).',
         nguon=N(ZM, '天盤自卯至申謂之當天一路自酉至寅謂之入地六宫', U_ZM, CO,
                 'Zh.wikisource 星命總括 (四庫全書本) revid 631349, nằm trong chú nhỏ {{SK notes|…}}. Cùng dòng còn: "太陽須在旦以前在天盤上自卯至申六宫謂之登天".')),
    dict(xacDinh='Hiện đại (fushantang.com, 論命理神煞, dẫn 果老星宗): 天乙 陽貴 "喜晝生（自寅時至申時）", 玉堂 陰貴 "喜夜生（自申時至寅時）" — NGƯỠNG KHÁC (寅–申 / 申–寅), khác cả trích 《張果星宗》 phía trên.',
         nguon=N(FS, '果老星宗以天乙為陽貴，喜晝生（自寅時至申時），玉堂為陰貴，喜夜生（自申時至寅時）。', U_FS, HD,
                 'Kho có sẵn nguon-dot4 (tải 2026-12-27). Trang web hiện đại, không phải cổ thư; cách dẫn "自寅時至申時" không khớp hai chỗ trong 《張果星宗》 wikisource (卯–申 và 寅–未).')),
    dict(xacDinh='Tử Vi Giảng Minh (VN, tập 1): hai khoảng theo giờ — Dương: Mão → Thân; Âm: Dậu → Dần (cùng ngưỡng 卯–申 / 酉–寅).',
         nguon=N(GM1, 'Dương: từ Mão đến Thân - Âm: từ Dậu đến Dần', U_GM1, HD,
                 'PDF tuvilyso.net (kho nguon-dot4, pdftotext), dòng 1697–1698: hai khoảng Dương/Âm theo giờ (in trong bảng, dòng liền nhau).')),
    dict(xacDinh='Tử Vi Giảng Minh (VN, tập 2): "các cung chỉ giờ ban ngày (từ Dần đến Thân)" — NGƯỠNG KHÁC (Dần–Thân) cho Tam Hoá; "Nhật ở từ Dần đến Mùi, Nguyệt ở từ Thân đến Sửu" — ngưỡng khác nữa (Dần–Mùi / Thân–Sửu) cho Nhật/Nguyệt.',
         nguon=N(GM2, 'Tam Hoá phải đóng ở các cung chỉ giờ ban ngày (từ Dần đến Thân) mới đắc lợi; nếu đóng ở các cung ban đêm, tức là áo gấm đi đêm', U_GM2, HD,
                 'Dòng 1163–1164. Cùng sách dòng 478: "Nhật ở từ Dần đến Mùi, Nguyệt ở từ Thân đến Sửu, đó chỉ là yếu tố phụ. Yếu tố chính là Nhật phải ở cung Dương; Nguyệt phải ở cung Âm." (xem mục kế).')),
    dict(xacDinh='Tử Vi Giảng Minh (VN, tập 2): Nhật ở Dần→Mùi, Nguyệt ở Thân→Sửu chỉ là yếu tố phụ; chính là Nhật ở cung Dương, Nguyệt ở cung Âm.',
         nguon=N(GM2, 'Nhật ở từ Dần đến Mùi, Nguyệt ở từ Thân đến Sửu, đó chỉ là yếu tố phụ. Yếu tố chính là Nhật phải ở cung Dương; Nguyệt phải ở cung Âm.', U_GM2, HD,
                 'Dòng 478. Là cách nói về vị trí ĐỊA BÀN (cung), không phải giờ sinh — ghi lại để thấy cùng một tác giả dùng nhiều cách chia khác nhau.')),
    dict(xacDinh='Giáo trình Tự học Tử Vi (Minh Tuệ, tuvisaigon.vn, bài "Sao Thái Dương"): sinh ban ngày = giờ Mão, Thìn, Tỵ, Ngọ, Mùi, Thân; sinh buổi tối = giờ Dậu, Tuất, Hợi, Tý, Sửu, Dần (cùng ngưỡng 卯–申 / 酉–寅).',
         nguon=N(TD, 'Nếu sinh vào ban ngày (giờ Mão Thìn Tị Ngọ Mùi Thân), Thái Dương mặc dù tại hãm cung tọa Mệnh không luận là hung; nếu sinh tại buổi tối (giờ Dậu Tuất Hợi Tý Sửu Dần)', U_TD, HD,
                 'Trang đăng 2017-12-01 (meta article:published_time), tác giả meta "Minh Tuệ" — cùng bộ với kho tu-vi-giao-trinh (phái Nam).')),
    dict(xacDinh='Hiện đại Trung Quốc (令東來, cnblogs "紫薇斗数—第十二节、太阳星"): "以寅卯辰巳午未六个时辰出生算白天，以申酉戌亥子丑六个时辰出生算夜晚" — NGƯỠNG KHÁC (寅–未 / 申–丑) cho Tử Vi.',
         nguon=N(CB, '一般说来，以寅卯辰巳午未六个时辰出生算白天，以申酉戌亥子丑六个时辰出生算夜晚。太阳喜白天生人，不喜夜晚生人', U_CB, HD,
                 'Cùng trang (dòng 41) còn nhắc các phái chia theo THỜI TIẾT / MÙA sinh (không nêu ngưỡng giờ): "港台的一些老师还认为，凡是太阳坐命的人，不仅要看昼生、夜生，还要看出生当日的天气如何…还有一些人认为，太阳守命的人，需要看出生的季节" — tác giả bài này cho là không cần.')),
    dict(xacDinh='《紫微斗數全書》: chỉ DÙNG 昼生/夜生, KHÔNG định nghĩa — "日照雷门子辰卯地昼生富贵声扬", "太阴居子丙丁富贵忠良 夜生人合局", "夜生陷日生庙旺", "日生最怕太阴临，夜生最怕太阳照".',
         nguon=N(QS3, '日照雷门子辰卯地昼生富贵声扬', U_QS3, CO,
                 'Cùng file dòng 386: "太阴居子丙丁富贵忠良  夜生人合局。"; 卷二 dòng 628 "夜生陷日生庙旺", dòng 1377 "日生最怕太阴临，夜生最怕太阳照", dòng 1628 "只以人之本生时，日生者主父存，夜生者主母在". Đã rà toàn bộ 3 quyển: không có câu nào định nghĩa 昼/夜 theo giờ chi.')),
]

# ════════════════════════════ Việc 2 — vòng 12 giai đoạn theo ngũ hành (nạp âm) ════════════════════════════
nap_am = [
    dict(xacDinh='《神峰通考》(bảng 四生/四敗/四官/四庫/四絕 theo NGŨ HÀNH): 土 đi cùng 水 — 水土長生居申, 敗在酉, 臨官在亥, 庫居辰, 絕在巳. (火: 生寅 敗卯 官巳 庫戌 絕亥; 金: 生巳 敗午 官申 庫丑 絕寅; 木: 生亥 敗子 官寅 庫未 絕申.)',
         nguon=N(SF, '四生 火生在寅，金生在巳，水土长生居申，木生在亥。四败 火败在卯，金败在午，水土败在酉，木败在子。四官 火官在巳，金官在申，水土临官在亥，木官在寅。四库 火库居戌，金库居丑，水土库居辰，木库居未。四绝 火绝在亥，金绝在寅，水土绝在巳，木绝在申。', U_SF, CO,
                 'Zh.wikisource 神峰通考 revid 1378606 (kho than-sat-co-thu-web, có sẵn). Câu kế: "右以上五行，长生、沐浴、败、官、库、绝等例，在阳顺阴逆图中考出". Bảng 5 hành (không 10 can) → đúng loại cần cho nạp âm.')),
    dict(xacDinh='《張果星宗》"五行長生例、以生年納音所取" — bảng 12 giai đoạn theo 5 hành, 土 gộp với 水: 土水 = 申酉戌亥子丑寅卯辰巳午未 ↔ 長生(申) 沐浴(酉) 冠帶(戌) 臨官(亥) 帝旺(子) 衰(丑) 病(寅) 死(卯) 墓(辰) 絕(巳) 胎(午) 養(未).',
         nguon=N(ZG, '五行长生例、以生年纳音所取', U_ZG, CO,
                 'Dòng 880–886 (nội dung bảng): "生败冠官旺衰病死墓绝胎养 / 木： 亥子丑寅卯辰巳午未申酉戌。/ 火： 寅卯辰巳午未申酉戌亥子丑。/ 土水：申酉戌亥子丑寅卯辰巳午未。/ 金： 巳午未申酉戌亥子丑寅卯辰。" → 墓 của 土 = 辰, 絕 = 巳, 長生 = 申. Đây là bảng nêu rõ "theo nạp âm năm sinh" — khớp cách dùng nạp âm trong 《全書》.')),
    dict(xacDinh='《五行精紀》: "水土俱生申" là thuyết 陰陽家; "土生巳" là thuyết Y gia; 土 có THỂ (sinh ở 巳) và DỤNG (sinh ở 申) — (chú của 李虛中書).',
         nguon=N(JJ, '既曰「水土俱生申」，又曰「土生巳」，何也？水土生申，陰陽家之說也，土生於巳，醫家之說也，蓋五行之中，惟土分體用，厚德載物，居中不用者，土之體也；散在四維，如旺四季一十八日，土之用也。體生於巳，乘父母之祿，用生於申，繼父母之位而生也。（李虛中書）', U_JJ, CO,
                 'Zh.wikisource 五行精紀 revid 10494296 (kho có sẵn). Nói rõ trong MỆNH LÝ (âm dương gia) thì 水土 cùng sinh ở 申.')),
    dict(xacDinh='《三命通會》四 (圖書集成 藝術典 596): mệnh lý lấy "水土生申"; 土 sinh ở 寅 là theo nghĩa "隨母得家"; "獨土長生於寅，又生於申，一物而有兩生".',
         nguon=N(TS596, '或曰：五行長生，有母而後有子，歸母成孕之說也。獨土一行分體用，厚德載物，居中不動者，土之體也。散於四維，各旺四季，土之用也。體生於巳，乘父母之祿；用生於申，維父母之位。故水土生申。陰陽家之說，土生於巳，醫家之說。考《五星書》，申為陰陽宮，故水土俱生申坤位，水土原不相離，而土隨水源之說，亦為有理。四行有一生，獨土長生於寅，又生於申，一物而有兩生', U_TS596, CO,
                 '欽定古今圖書集成·博物彙編·藝術典·第五百九十六卷 "星命部彙考三十二 三命通會四〈論天干陰陽生死〉" revid 1942559 (kho có sẵn). Đoạn trước (cùng file) phê bình 《擬土歌》: "後人妄作《擬土歌》，有「戊己當絕在巳懷」之句，以「戊生申酉，沐浴戌冠帶」，陰陽間隔，謬戾甚矣" — tức phái theo 10 CAN thì 戊 sinh 寅. Bản 三命通會/卷二 trên wikisource KHÔNG có đoạn 擬土歌 này (đã rà).')),
    dict(xacDinh='《三命通會》卷二 論天干陰陽生子 (theo THIÊN CAN, 陽順陰逆): 戊土 sinh ở 寅, chết ở 酉 ("土隨火娘"); 己土 sinh ở 酉, chết ở 寅 — đây là cách dùng cho CAN, không phải cho nạp âm.',
         nguon=N(SM2, '阳火者，丙火也，丙生于寅，寅属艮，艮为山，山为刚土，即戊土也，赖丙火而生焉。至于酉地，酉属兑，金耗盗戊土之气，乃金盛土虚，母衰子旺，又金击石碎，岂能延寿？故戊土生于寅而死于酉。', U_SM2, CO,
                 '三命通會/卷二 (kho than-sat-co-thu, có sẵn; revid trong file .wiki.json cùng tên). Cùng quyển còn hai chỗ theo ngũ hành/nạp âm: "申宫水土长生之地" (dòng 166) và "戊土生于寅，寅中有火，戊土生焉…土旺于四季，火土有如母子相生，所以戊随丙临官归禄巳".')),
    dict(xacDinh='《三命通會》卷三 論學堂詞館 (theo NGŨ HÀNH của năm, dùng cho nạp âm): "水土长生申，临官亥" (木 亥/寅, 火 寅/巳, 金 巳/申).',
         nguon=N(SM3, '水土长生申，临官亥，丙丁壬癸人得之；木长生亥，临官寅，戊己人得之；火长生寅，临官巳，庚辛人得之', U_SM3, CO,
                 'Cùng quyển đầu đoạn: "长生乃学堂之正位，如金命见辛巳，金长生在巳；辛巳，纳音又属金是也" → cách tính theo nạp âm.')),
    dict(xacDinh='《選擇宗要/上編》: 四生 — 火生在寅, 金生在巳, 水土生申, 木生在亥; 四庫 — 火庫戌, 金庫丑, 水土庫辰, 木庫未 (土 đi cùng 水).',
         nguon=N(XZ, '火生在寅。金生在巳。水土生申。木生在亥。', U_XZ, CO,
                 'Zh.wikisource 選擇宗要/上編 revid 2413814 (kho có sẵn). Cùng dòng (sau "==四庫"): "火庫在戌。金庫在丑。水土庫辰。木庫在未。" và "==四旺": "火旺在午。金旺在酉。水土旺子。木旺在卯。"')),
    dict(xacDinh='Chính 《紫微斗數全書》 dùng theo 水土同宮: "巳為水土所絕之地" (卷一), "年纳音水土长生见甲申" và "水土绝在巳" (卷三 mục 纳音).',
         nguon=N(QS3, '如年纳音水土长生见甲申，乃金星为水宫之主，若安命在酉败地又逢羊陀忌耗七杀同不美。', U_QS3, CO,
                 'Cùng mục dòng 648 "如水生人墓辰遇财官或禄存尤妙", dòng 650 "如水土绝在巳安命在巳为绝地却得金星在巳生水不绝方为得禄"; 卷一 dòng 104 "巳午乃火位，巳為水土所絕之地". → 全書 lấy 土 = 水: 長生申, 败酉, 墓辰, 絕巳.')),
    dict(xacDinh='Giáo trình Tự học Tử Vi (hocvienlyso.org, Chương 4): "Thủy Thổ sinh Thân" (Kim Tị, Mộc Hợi, Hỏa Dần) — an vòng Trường Sinh theo ngũ hành CỤC (nạp âm).',
         nguon=N(HV2, 'Nguyên Văn:Kim sinh Tị.Mộc sinh Hợi.Hỏa sinh Dần.Thủy Thổ sinh Thân.', U_HV2, HD,
                 'Kho tu-vi-giao-trinh có sẵn (tải 2026-12-27). Cùng file dòng 773: "An Trường Sinh Thập Nhị Thần dựa theo ngũ hành, kim ở cung Tị, mộc ở cung Hợi, thủy thổ ở cung Thân, hỏa ở cung Dần."')),
    dict(xacDinh='Tuvisaigon (bài 15): "Thủy nhị Cục và Thổ Ngũ Cục khởi Trường Sinh tại Thân" — Thổ cục dùng chung vị trí với Thủy cục.',
         nguon=N(TV15, 'Thủy nhị Cục và Thổ Ngũ Cục khởi Trường Sinh tại Thân', U_TV15, HD,
                 'Kho tu-vi-giao-trinh có sẵn (bản sao tại tuvisaigon.vn của bài Minh Tuệ).')),
    dict(xacDinh='Tuvisaigon "Vòng Trường sinh": Trường Sinh luôn an ở Tứ Sinh Dần–Thân–Tỵ–Hợi "căn cứ vào ngũ hành nạp âm của cục"; Thủy khởi tại Thân, Mộc Hợi, Hỏa Dần, Kim Tỵ (không nhắc Thổ riêng).',
         nguon=N(TVTS, 'Trường Sinh luôn luôn được an tại Tứ Sinh là Dần Thân Tỵ Hợi căn cứ vào ngũ hành nạp âm của cục', U_TVTS, HD,
                 'Kho tu-vi-giao-trinh có sẵn. Cùng dòng 161: "Thủy khởi Trường Sinh tại Thân, Mộc khởi tại Hợi, Hỏa khởi tại Dần, Kim khởi tại Tỵ" — trang này không nêu Thổ.')),
    dict(xacDinh='Hiện đại (dienmayxanh.com): bảng khởi Trường Sinh theo cục — Thủy nhị cục: Thân; Thổ ngũ cục: Thân; Mộc tam cục: Hợi; Kim tứ cục: Tỵ; Hỏa lục cục: Dần.',
         nguon=N(DMX, '| Khởi Trường Sinh | Thủy nhị và Thổ ngũ cục: Thân; Mộc tam cục: Hợi; Kim tứ cục: Tỵ; Hỏa lục cục: Dần |', U_DMX, HD,
                 'Cùng trang dòng 119: "Lỗi 2: quên rằng Thổ ngũ cục dùng chung vị trí Thân với Thủy nhị cục."')),
    dict(xacDinh='Hiện đại VN (huyencobattu.com): nạp âm Thổ có HAI trường phái — Hỏa Thổ đồng hành: Thổ Trường Sinh tại Dần; Thủy Thổ đồng hành: Thổ Trường Sinh tại Thân.',
         nguon=N(HC, 'Nếu luận Nạp Âm Thổ theo trường phái Hỏa Thổ đồng hành: Thổ Trường Sinh tại Dần.', U_HC, HD,
                 'Cùng file dòng 65: "Nếu luận Nạp Âm Thổ theo trường phái Thủy Thổ đồng hành: Thổ Trường Sinh tại Thân."')),
    dict(xacDinh='Hiện đại TQ (wanlihonghu.com "十二长生"): 天干 thì 火土同宮 (戊土 với 丙火 cùng長生 ở 寅); 地支/五行 thì 水土同宮 (土和水長生 ở 申, 帝旺子, 墓辰); "四柱八字中，多用火土同宫，六爻中多用水土同宫"; tranh luận từ cổ đến nay.',
         nguon=N(HL, '需要注意的是水和土的十二长生都是一样的，长生在申，帝旺在子，入墓在辰。', U_HL, HD,
                 'Cùng file: dòng 106 "这个问题，古代至今仍然有很多争议，不过，在实际运用中，四柱八字中，多用火土同宫，六爻中多用水土同宫"; dòng 112 "辰戌丑未土与亥子水长生同在申，沐浴在酉，冠带在戌"; dòng 110 "戊土与丙火长生同在寅，己土与丁火长生同在酉".')),
    dict(xacDinh='Baidu Baike "生旺死绝表" (bảng 10 CAN): 戊 長生 寅 (theo 丙), 己 長生 酉 (theo 丁) — "土随火娘"; dẫn 《五行大義》: "土虽有寄王于火乡，生于巳，葬于辰".',
         nguon=N(BK, '| 长生 | 亥 | 寅 | 寅 | 巳 | 申 | 午 | 酉 | 酉 | 子 | 卯 |', U_BK, HD,
                 'Cột: 甲乙丙丁戊己庚辛壬癸 → 戊=寅, 己=酉 (火土同宮 theo can). Cùng file dòng 247: "中央戊己土本无独立十二长生之位，因丙丁火为戊己土之母，故“土随火娘”，戊土随丙火，己土随丁火"; dòng 165 (dẫn 《五行书》): "土虽有寄王于火乡，生于巳，葬于辰".')),
]

# ════════════════════════════ Việc 3 — đối chiếu bản Đạo Tạng ════════════════════════════
def line(rel, n):
    return open(os.path.join(ROOT, rel), encoding='utf-8', errors='replace').read().split('\n')[n - 1].strip()


def doi_chieu(muc, ws_lines, other_rel, other_lines, url, ghi_chu, cap=CO):
    ws_txt = ' '.join(line(WS, n) for n in ws_lines)
    ot_txt = ' '.join(line(other_rel, n) for n in other_lines)
    return dict(muc=muc, banDangCo=Q(WS, ws_txt, lo=min(ws_lines), hi=max(ws_lines))['trich'], banKhac=ot_txt,
                nguon=N(other_rel, ot_txt, url, cap, ghi_chu, lo=min(other_lines), hi=max(other_lines)))


def L(rel, n1, n2=None):
    """Các dòng n1..n2 của file (mặc định 1 dòng), bỏ ký hiệu ¶ và khoảng trắng 2 đầu, nối bằng ' / ' — dùng trong ghiChu."""
    ls = open(os.path.join(ROOT, rel), encoding='utf-8', errors='replace').read().split('\n')
    return ' / '.join(ls[n - 1].replace('¶', '').strip() for n in range(n1, (n2 or n1) + 1))


GHI_HE = 'Bản ctcwri.org (giải mã big5, file .big5.txt) — CÙNG HỆ chữ với wikisource (trùng cả các chỗ lạ), không phải nhân chứng độc lập.'
GHI_KR = 'Bản Kanripo KR5h0055 (theo 涵芬樓版) — nhân chứng ĐỘC LẬP với wikisource. Trích là 1 dòng Kanripo (mỗi dòng kết thúc bằng ¶ nên chỉ trích trong một dòng).'
def K(n1, n2=None):
    return L(KR, n1, n2)


dao_tang = [
    doi_chieu('(a) 起紫微例', [227, 229], CT1, [243, 245], U_CT1,
              GHI_HE + ' Kanripo dòng 261–265: "' + K(261, 265) + '" (viết "假如" liền — wikisource ngắt "假。如" là cách đọc dấu câu của người chép; nghĩa: mỗi cung an 1 ngôi sao. Giả sử người sinh năm Dần…). ẢNH NLC 冊167 tr.29–30 (' + IMG + 'NLC-xu-daozang-167-p029-200dpi.jpg, p030): "…安紫逆 / 數一宮安一星假如人命寅年生從未 / 一起子順數至酉起紫逆布虛貴印倣 / 此" — giống Kanripo.'),
    dict(muc='(a) 起紫微例 — dòng Kanripo', banDangCo=Q(WS, line(WS, 229))['trich'], banKhac=line(KR, 261) + ' ' + line(KR, 262),
         nguon=N(KR, line(KR, 261) + ' ' + line(KR, 262), U_KR, CO, lo=261, hi=262,
                 ghi_chu=GHI_KR + ' Trich giữ nguyên ký hiệu ¶ cuối dòng của file Kanripo. Dòng 264–266 (sau dấu trang <pb:…013a>): "' + K(264, 266) + '".')),
    doi_chieu('(a) 起天杖例', [231, 233, 235], CT1, [247, 249, 251], U_CT1,
              GHI_HE + ' Kanripo dòng 267–270: "' + K(267, 270) + '" — giống hệt. ẢNH NLC 冊167 tr.30 (' + IMG + 'NLC-xu-daozang-167-p030-200dpi.jpg): "假如正月生人在子上安杖亥上安異戌 / 上安毛酉上安刃倣此" — giống.'),
    doi_chieu('(a) 起天刑例', [237, 239], CT1, [253, 255], U_CT1,
              GHI_HE + ' Kanripo dòng 272–275: "' + K(272, 275) + '" — giống. ẢNH NLC 冊167 tr.30–31 (p030, p031): "凢起天刑從酉上起正月順數至本人生 / 月安天刑" — giống.'),
    doi_chieu('(a) 起天哭例', [241, 243], CT1, [257, 259], U_CT1,
              GHI_HE + ' Kanripo dòng 276–278: "' + K(276, 278) + '" — giống. ẢNH NLC 冊167 tr.31 (p031): "凢起天哭與本人生年相合安哭子與丑 / 合如子年生人丑上安哭" — giống.'),
    doi_chieu('(a) 安命例', [245, 247], CT1, [261, 263], U_CT1,
              GHI_HE + ' Kanripo dòng 279–281: "' + K(279, 281) + '" — giống wikisource (cả chữ 仗). ẢNH NLC 冊167 tr.31 (p031) đọc: "凢從杖星順數本人生時是印時則從子 / 上起申順數至未逢卯便是命官" — bản in là 杖 (không phải 仗). Câu này khó hiểu ở MỌI bản ("本人生時是印時則從子上起申順數至未逢卯") — có thể đã hư ngay trong bản in; KHÔNG diễn giải.'),
    doi_chieu('(a) 安身例', [249, 251], CT1, [265, 267], U_CT1,
              GHI_HE + ' Kanripo dòng 282–286: "' + K(282, 286) + '" — giống.'),
    doi_chieu('(a) 起大限例', [253, 255], CT1, [269, 271], U_CT1,
              GHI_HE + ' Kanripo dòng 288–290: "' + K(288, 290) + '" — giống (隂 = 陰). ẢNH NLC 冊167 tr.32 (' + IMG + 'NLC-xu-daozang-167-p032-200dpi.jpg): "陽男陰女從命宮順數十年行一宮陰 / 男陽女從申宮逆數十年行一宮" — bản in là 申宮 (không phải 命宮). KHÔNG có tuổi bắt đầu đại hạn.'),
    doi_chieu('(a) 起小運例', [257, 259], CT1, [273, 275], U_CT1,
              GHI_HE + ' Kanripo dòng 291–293: "' + K(291, 293) + '" — giống (cả chỗ đứt "命宮身，數"). ẢNH NLC 冊167 tr.32 (p032): "陽男陰女從申宮逆數一年一宮陰男 / 陽女從命宮身數一年一宮" — giống bản in. KHÔNG có tuổi bắt đầu tiểu vận.'),
    doi_chieu('(a) 十乾所屬陰陽', [261, 263], CT1, [277, 279], U_CT1,
              GHI_HE + ' (ctcwri ghi tiêu đề "十干", wikisource "十乾"). Kanripo dòng 294–296: "' + K(294, 296) + '" — giống wikisource. ẢNH NLC 冊167 tr.32 (' + IMG + 'NLC-xu-daozang-167-p032-200dpi.jpg) đã soi 330 dpi: bản in 明萬曆刻本 ghi rõ "甲丙戊庚王屬陰 / 乙丁己辛癸屬陽" → KHÔNG phải lỗi chép của wikisource; chữ "王" (không phải 壬) và vế đảo âm dương đều có trong bản in. Lệ thường thì 甲丙戊庚壬 là DƯƠNG (ví dụ 張果星宗: "' + Q(ZG, '故昼生忌阳刃，夜生忌阴刃，以甲、丙、戊、庚、壬生人为阳，以乙、丁、己、辛、癸生人为阴')['trich'] + '"), nên câu này hoặc là lỗi khắc của bản in, hoặc có ý khác — nguồn không cho phép kết luận.'),
    dict(muc='(a) 十乾所屬陰陽 — dòng Kanripo', banDangCo=Q(WS, line(WS, 263))['trich'], banKhac=K(295),
         nguon=N(KR, K(295), U_KR, CO, GHI_KR + ' Kanripo chép "王" (không phải 壬), "隂" = 陰.')),
    doi_chieu('(b) 四星分宮 — 天姚', [197, 199], CT1, [213, 215], U_CT1,
              GHI_HE + ' Kanripo dòng 242–244: "' + K(242, 244) + '" — Kanripo chép 且 (chữ trong ngoặc là CHÚ NHỎ in liền trong bản in); ẢNH NLC 冊167 tr.28 (' + IMG + 'NLC-xu-daozang-167-p028-200dpi.jpg) soi 400 dpi: "天姚在" + chú nhỏ "丑順行" → bản in NLC là 丑 (Kanripo, theo bản 涵芬樓, chép 且 — hoặc khác bản, hoặc lỗi chép Kanripo: KHÔNG CHẮC). Cách an 天姚: ở 丑, ĐI THUẬN, "數至生月" (đếm tới tháng sinh) — xem mục kế.'),
    doi_chieu('(b) 四星分宮 — câu khẩu quyết "刑酉姚丑皆順行，數至生月是其星"', [223], CT1, [239], U_CT1,
              GHI_HE + ' Kanripo dòng 258: "' + K(258) + '"; 10return dòng 265 giống. ẢNH NLC 冊167 tr.29 (p029): "刑酉姚丑皆順行 數至生月是其星" — giống. → 天姚: khởi tại 丑, thuận hành, đếm tới tháng sinh (cùng quy tắc với 天刑 ở 酉: "' + line(WS, 239) + '"). Bản Đạo Tạng KHÔNG có câu riêng "起天姚例".'),
    doi_chieu('(c) 大限/小運 — 運限定論 (thêm về tiểu hạn)', [1471, 1473], CT1, [1435, 1437], U_CT1,
              GHI_HE + ' Kanripo dòng 1147–1150: "' + K(1147, 1150) + '" — giống. TÓM TẮT (c) cho bản Đạo Tạng: 大限 10 năm 1 cung (陽男陰女 từ 命宮 thuận; 陰男陽女 từ 申宮 nghịch); 小運 1 năm 1 cung (陽男陰女 từ 申宮 nghịch; 陰男陽女 từ 命宮); KHÔNG bản nào (wikisource, ctcwri, 10return, Kanripo, ảnh NLC 冊167/168) ghi TUỔI BẮT ĐẦU đại hạn hay tiểu vận — đã rà "歲|起限" lân cận "大限|小運|小限" trong Kanripo: chỉ có các dòng này.'),
    doi_chieu('(c) 論大小限 (bài ca ngay sau 十乾所屬陰陽)', [265, 267, 269], CT1, [281, 283, 285], U_CT1,
              GHI_HE + ' Chỉ là hai câu thơ, không nêu tuổi khởi hạn.'),
    doi_chieu('(d) 太乙金井局 — câu định nghĩa 昼/夜', [1493], CT2, [37], U_CT2,
              GHI_HE + ' Kanripo dòng 1203–1204: "' + K(1203, 1204) + '". ẢNH NLC 冊168 tr.5 (' + IMG + 'NLC-xu-daozang-168-p005-200dpi.jpg): "…一日之間自卯至申六 / 時為陽為晝自酉至寅六皆為陰為夜" — bản in "六皆" (các bản chữ: 六時).'),
    doi_chieu('(d) 太乙金井局 — đoạn kỵ 昼生/夜生', [1495], CT2, [39], U_CT2,
              GHI_HE + ' Kanripo dòng 1205–1209: "' + K(1205, 1209) + '". ẢNH NLC 冊168 tr.5 (p005): "凡人生寓陰宮可忌晝生生寓陽宮可忌 / 夜生二位一時又憎晝夜相半皆有上 / 下不同皆須減福減筭倘若陰陽混襍" → bản in + Kanripo: 減福減筭; wikisource: 臧福臧算. Bản in: 皆有 (wikisource/Kanripo: 時有).'),
    doi_chieu('(d) 骨肉三局賦 — mở đầu + đồ 卯 + đồ 辰 (dạng chữ)', [1499, 1501, 1503, 1507, 1509, 1511, 1513], CT2, [41, 43, 45, 47, 49, 51, 53], U_CT2,
              GHI_HE + ' 10return dòng 1465–1475 giống (viết liền không có khoảng cách). Kanripo dòng 1213–1230: "' + K(1213, 1221) + ' … / ' + K(1223, 1230) + '" (獨攄 — wikisource 獨據; 峕 = 時; chữ trong ngoặc là chú nhỏ). Ý NGHĨA CÁC "BẢNG": ẢNH NLC 冊168 tr.7–11 (' + IMG + 'NLC-xu-daozang-168-p007…p011-200dpi.jpg) cho thấy đây là các ĐỒ (biểu đồ) theo giờ, mỗi đồ 3 CỘT 7+7+4 = 18 sao, nhãn "卯(小字:傳屬)陽", "辰時陽", "巳皆陽" … "寅皆陰"; đồ 卯 ghi kèm ngũ hành từng sao; các bản chữ "làm phẳng" mỗi đồ thành 3 dòng 7/7/4. Đã soi 500 dpi: "祥" (đồ 辰, tr.7) và "得" (đồ 酉, tr.9) CÓ TRONG BẢN IN. Nguyên văn KHÔNG giải thích 3 cột nghĩa là gì; các ký hiệu nhỏ ở góc đồ chưa giải nghĩa được — ghi "không tìm thấy" (xem khongTimThay).'),
    doi_chieu('(d) ○ 分貧雷貴貧棧 (nguyên văn, chữ có vẻ hư) — 12 sao chủ gì, ngay sau các đồ', [1617, 1619], CT2, [134, 136], U_CT2,
              GHI_HE + ' Kanripo dòng 1279–1282: "' + K(1279, 1282) + '" — chữ trong ngoặc là CHÚ NHỎ của bản in; wikisource/中華道藏 đã xả thành chữ to ("文昌主貴。天虛主貧。…"). ẢNH NLC 冊168 tr.12 (' + IMG + 'NLC-xu-daozang-168-p012-200dpi.jpg) đúng như Kanripo (chú nhỏ).'),
    doi_chieu('(d) 上局貴命', [1621], CT2, [139], U_CT2,
              GHI_HE + ' Kanripo dòng 1280–1287 giống; ẢNH NLC 冊168 tr.12 (p012) đọc được nguyên văn: "' + K(1280, 1286) + ' …" — đúng chỗ "十二時中分為百刻".'),
    doi_chieu('(d) 陰升陽降 + bộ đồ thứ hai (酉屬陰 … 寅時陰)', [1623, 1627, 1629, 1631, 1633], CT2, [141, 143, 145, 147, 149], U_CT2,
              GHI_HE + ' Sau 上局 là BỘ ĐỒ THỨ HAI, ĐỦ 12 GIỜ theo thứ tự 酉屬陰 → 戌陰 → 亥陰 → 子陰 → 丑陰 → 寅陰 → 卯陽 → 辰陽 → 巳陽 → 午陽 → 未陽 → 申陽 (wikisource dòng 1627–1743), rồi mới đến 中局/下局; thứ tự 3 dòng của CÙNG một giờ khác bộ thứ nhất (vd 辰: bộ 1 "文 福 祥 印 壽 杖 庫 / 姚 紫 紅 異 毛 虛 貫 / 刑 刃 哭 貴", bộ 2 "庫 姚 紫 文 福 祿 印 / 壽 杖 刃 哭 貴 紅 異 / 毛 虛 貫 刑"). ẢNH NLC 冊168 tr.15 (đã xem tạm, KHÔNG render vào repo) thấy nhãn "寅陰", "卯陽" — khớp. Nguyên văn không nói hai bộ khác nhau thế nào.'),
    doi_chieu('(d) 中局貴命', [1747], CT2, [239], U_CT2,
              GHI_HE + ' Kanripo dòng 1344–1351: "' + K(1344, 1351) + '" — giống. Xếp hạng: 中局中貴 = 殷富之命.'),
    doi_chieu('(d) 下局貴命', [1749], CT2, [241], U_CT2,
              GHI_HE + ' Kanripo dòng 1352–1356: "' + K(1352, 1356) + '" — giống.'),
    doi_chieu('(d) 不入局常人之命', [1751], CT2, [243], U_CT2,
              GHI_HE + ' Kanripo dòng 1357–1361: "' + K(1357, 1361) + '" — giống. → "入局" = đứng vào một trong ba bậc 上/中/下局 (tức có quý), "不入局" là người thường.'),
]

khong_tim_thay = [
    dict(muc='(d) Ý nghĩa 3 cột (7/7/4 sao) của các đồ theo giờ trong 骨肉三局賦; cách xếp sao 上局/中局/下局 theo đồ',
         daTra=['Nguyên văn 4 bản chữ (wikisource, ctcwri, 10return, Kanripo) + ảnh NLC 冊168 tr.5–12: chỉ có định nghĩa 上局/中局/下局貴命 theo vị trí 善星/惡星 đối với 身命/三日宮/輔印 (trích ở daoTangDoiChieu (d)), KHÔNG có câu nào nối 3 cột của đồ với 上/中/下局.',
                'WebSearch: "骨肉三局赋" OR "太乙金井局" 紫微斗数 道藏 解释 时辰 刻数 上局 中局 下局 贵命',
                'https://www.xinyi.hk/goods-5489.html (mục lục 黄家骋《增补道藏紫微斗数》 có mục "十二時辰（陽時）分星/分星列表/（陰時）分星" — CHỈ thấy qua kết quả tìm kiếm, KHÔNG tải, KHÔNG dùng làm nguồn)',
                'https://www.asklingshu.com/classics/books/zw_liangxr_taiyi_jinjing (mục lục 梁湘润《术天机·太乙金井紫微斗数》 — chỉ thấy qua tìm kiếm, không tải)',
                'https://archive.org/details/20210924_20210924_0626 (梁湘润, epub + djvu.txt) — đã tải thử 2026-12-28: chữ OCR loạn, KHÔNG dùng, đã xoá file',
                'https://archive.org/details/daoist-canon-daozang-zhengtong (影印 正統道藏, 36 PDF; daozang-36_djvu.txt đã tải thử: OCR loạn, đã xoá)']),
    dict(muc='(c) Tuổi bắt đầu đại hạn / tiểu vận trong 《紫微斗數》道藏本',
         daTra=['Rà 4 bản chữ: gần "大限|小運|小限|大運" chỉ có 起大限例, 起小運例, 論大小限, 運限定論 — không có số tuổi. Kết luận: bản này KHÔNG ghi tuổi khởi hạn (khác 全書: khởi hạn theo cục 2/3/4/5/6 tuổi — không thuộc phạm vi, không trích).']),
    dict(muc='Ảnh gốc (scan) của ctext.org — 《正統道藏》本《紫微斗數》(圖書館) và bản wiki 紫微斗數卷一',
         daTra=['https://ctext.org/wiki.pl?if=gb&res=979714 — HTTP 403 (2026-12-28, UA trình duyệt; lần 27/12/2026 cũng 403)',
                'https://ctext.org/wiki.pl?if=gb&chapter=729141 (chỉ thấy qua tìm kiếm: nội dung giống hệt wikisource, cùng "甲丙戊庚王屬陰")',
                'https://ctext.org/library.pl?if=gb&res=85160 (影印 第1114～1115冊 — không tải được)']),
    dict(muc='Ảnh 冊169 (卷之三 紫微斗數) và các trang 中局/下局 của 冊168',
         daTra=['https://commons.wikimedia.org/wiki/File:NLC892-411999007380-139582_續道藏_第169冊.pdf (14,9 MB — KHÔNG tải; chỉ lấy metadata)',
                '冊168: chỉ render tr.5–12; 中局貴命/下局貴命 ở các trang sau chưa render (đã đối chiếu bằng Kanripo + ctcwri).']),
    dict(muc='Nguồn hiện đại TRUNG QUỐC nói riêng cho Tử Vi với ngưỡng 卯–申 / 酉–寅 (để đối trọng với 令東來 寅–未)',
         daTra=['WebSearch: 紫微斗数 "昼生" "夜生" "卯、辰、巳、午、未、申" OR "卯时至申时" OR "卯时到申时" 白天 晚上 出生 — không ra trang nào nêu nguyên văn ngưỡng 卯–申 cho Tử Vi (chỉ ra cnblogs 令東來 với 寅–未).',
                'WebSearch: 紫微斗数全书 增补 "昼生" "夜生" 时辰 "寅时" OR "卯时" 白天 "未时" OR "申时" 界定 注释 — không tìm thấy bản chú nào của 全書 định nghĩa.',
                'Nguồn 卯–申 hiện đại tìm được là TIẾNG VIỆT (tuvisaigon.vn, trích ở ngayDem).']),
    dict(muc='Nguồn chia 昼/夜 theo GIỜ ĐỒNG HỒ hoặc theo MÙA (có ngưỡng cụ thể)',
         daTra=['Chỉ thấy cnblogs (dòng 41) NHẮC rằng có thầy chia theo thời tiết / mùa sinh nhưng không nêu ngưỡng — không có nguồn nêu con số.']),
    dict(muc='Các bản chép khác của 道藏本 chưa lấy được',
         daTra=['https://hksh.site/cclassic/culture/taoism/8xu_dao_cang.txt (toàn 續道藏 1 file; chứng chỉ SSL tự ký — không tải)',
                'https://www.shidianguji.com/book/DZ1485 (影印+chữ; cần đăng nhập)',
                'https://www.scribd.com/document/1101564473/ (《道藏紫微斗數》PDF — không tải được)']),
]

out = {
    '_ghiChu': ('Nghiên cứu đợt 9 R2 — ngày/đêm, vòng nạp âm, bản Đạo Tạng đối chiếu; mọi trich nằm nguyên văn trong file raw tương ứng (sau khi bỏ khoảng trắng, NFC); '
                '`dong` = số dòng 1-based của ký tự đầu trich; mọi trich/banDangCo/banKhac được cắt và SO bằng chương trình với file raw (script build_r2.py). '
                'Nguồn cổ có sẵn trong kho thì dẫn file/dòng, không tải lại. Ảnh scan = dữ liệu, phần "đọc bằng mắt" ghi rõ ở ghiChu và trong raw/nguon-dot9/upload.wikimedia.org/_README-anh-NLC.txt. '
                'LƯU Ý: thư mục raw/nguon-dot9/ được DÙNG CHUNG với nhiệm vụ R1 cùng đợt (log của R2: _fetch-log-r2.txt; các file của R2 nằm ở 10return.com/, raw.githubusercontent.com/, ctcwri.org/, upload.wikimedia.org/, www.cnblogs.com/, wanlihonghu.com/, huyencobattu.com/, www.dienmayxanh.com/, baike.baidu.com/, tuvisaigon.vn/tu-hoc-tu-vi-sao-thai-duong.*).'),
    'ngayDem': ngay_dem,
    'napAm': nap_am,
    'daoTangDoiChieu': dao_tang,
    'khongTimThay': khong_tim_thay,
}
with open(DST, 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
    f.write('\n')
print('OK →', DST, '| ngayDem', len(ngay_dem), '| napAm', len(nap_am), '| daoTangDoiChieu', len(dao_tang), '| khongTimThay', len(khong_tim_thay))

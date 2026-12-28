#!/usr/bin/env python3
"""
SINH data/rules/than-sat.json TỪ CÁC NGUỒN ĐÃ ĐỐI CHIẾU
Chạy: python3 -I packages/engine/scripts/sinh-than-sat.py

Bảng thần sát của engine được GHÉP từ các nguồn, không gõ lại tay:
  1. docs/tham-khao/than-sat-co-thu.json —口诀/bảng trích từ 《三命通會》《淵海子平》 trên zh.wikisource
     (mỗi chuỗi nguyên văn trong đó đã được đối chiếu máy móc với wikitext thô; kèm revid). Script lấy THẲNG
     giá trị `bangTra` và một câu `khoQuyet` chứa từ khóa cho trước → trích dẫn trong trường nguồn luôn là
     nguyên văn đã kiểm.
  2. docs/tham-khao/than-sat-vn-nghien-cuu.json — bảng tra tiếng Việt (nghiên cứu 26–27/12/2026, 170 nguồn,
     bằng chứng lưu ở docs/tham-khao/raw/than-sat-vn/). Dùng để (a) SO MÁY với bảng cổ thư — kết quả so được
     ghi thẳng vào trường bienThe ("So với nguồn Việt: khớp n/n" hoặc các chỗ lệch); (b) nạp những sao chỉ có
     ở nguồn Việt, ghi rõ 1 nguồn hay ≥2 nguồn.
  3. Bảng kaigold.vn (25/12/2026) cho Văn Xương thể phổ biến, Thiên Y và 8 tháng Thiên Đức cổ thư không nêu thẳng.
Mỗi thần sát ghi `capDo` (5 mức, xem CAP_*). Chạy lại script sau khi cập nhật file nghiên cứu để sinh lại JSON.
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))  # scripts/ → engine/ → packages/ → gốc dự án
F_CO_THU = os.path.join(ROOT, 'docs', 'tham-khao', 'than-sat-co-thu.json')
F_KE = os.path.join(ROOT, 'docs', 'tham-khao', 'than-sat-vn-nghien-cuu.json')
F_OUT = os.path.join(ROOT, 'packages', 'engine', 'data', 'rules', 'than-sat.json')

CO_THU = json.load(open(F_CO_THU, encoding='utf-8'))
CH = {c['id']: c for c in CO_THU['chuong']}
VN = json.load(open(F_KE, encoding='utf-8')) if os.path.exists(F_KE) else None

CAN = ['Giáp', 'Ất', 'Bính', 'Đinh', 'Mậu', 'Kỷ', 'Canh', 'Tân', 'Nhâm', 'Quý']
CHI = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi']
TAM_HOP = [['Dần', 'Ngọ', 'Tuất'], ['Thân', 'Tý', 'Thìn'], ['Tỵ', 'Dậu', 'Sửu'], ['Hợi', 'Mão', 'Mùi']]
BON_MUA = [['Hợi', 'Tý', 'Sửu'], ['Dần', 'Mão', 'Thìn'], ['Tỵ', 'Ngọ', 'Mùi'], ['Thân', 'Dậu', 'Tuất']]
TU_XUNG = [['Tý', 'Ngọ', 'Mão', 'Dậu'], ['Dần', 'Thân', 'Tỵ', 'Hợi'], ['Thìn', 'Tuất', 'Sửu', 'Mùi']]


def bt(cid, key):
    """Giá trị bảng của mục cid (đã được đối chiếu máy móc ở bước nghiên cứu)."""
    b = CH[cid].get('bangTra') or {}
    if key not in b:
        raise SystemExit(f'LỖI: mục {cid} không có bangTra.{key}')
    return b[key]


def trich(cid, chuoi):
    """Một câu nguyên văn của mục cid có chứa `chuoi` (để dẫn nguồn)."""
    for k in CH[cid].get('khoQuyet') or []:
        if chuoi in k:
            return k
    raise SystemExit(f'LỖI: mục {cid} không có câu nào chứa "{chuoi}"')


def trich_phu(cid, chuoi):
    """Một câu nguyên văn trong nguonPhu (đoạn bổ sung) của mục cid có chứa `chuoi`."""
    for np_ in CH[cid].get('nguonPhu') or []:
        for k in np_.get('khoQuyet') or []:
            if chuoi in k:
                return k
    raise SystemExit(f'LỖI: nguonPhu của mục {cid} không có câu nào chứa "{chuoi}"')


def nguon_co_thu(cid, chuoi):
    c = CH[cid]
    return f"《{'淵海子平' if c['tenTrang'].startswith('淵海') else '三命通會'}》 {c['tenHan']} — zh.wikisource \"{c['tenTrang']}\" revid {c['revid']} (bản thảo: docs/tham-khao/raw/than-sat-co-thu/). Trích: 「{trich(cid, chuoi)}」"


CO_THU_WEB = {x['id']: x for x in ((VN or {}).get('coThuTuWeb') or [])}


def nguon_co_thu_web(cid, chuoi):
    """Dẫn một câu cổ thư lấy thêm từ Wikisource ở đợt 2 (khóa coThuTuWeb của file nghiên cứu Việt; câu là chuỗi con đã kiểm của file raw)."""
    x = CO_THU_WEB[cid]
    q = next((k for k in x.get('khoQuyet') or [] if chuoi in k), None)
    if q is None:
        raise SystemExit(f'LỖI: coThuTuWeb {cid} không có câu chứa "{chuoi}"')
    return (f"{x['tenTrang']} — zh.wikisource {x['url']} revid {x['revid']} (bản thảo: docs/tham-khao/{x['tapTinRaw']}, dòng {x['dong']}; truy cập {x.get('truyCap', '?')}). "
            f"Trích: 「{q}」")


def nguon_truc(ten_trang, revid, chuong, chuoi):
    """Dẫn thẳng một đoạn đã đọc trong wikitext (dùng khi mục chưa nằm trong file nghiên cứu)."""
    return f"《三命通會》 {chuong} — zh.wikisource \"{ten_trang}\" revid {revid} (bản thảo: docs/tham-khao/raw/than-sat-co-thu/). Trích: 「{chuoi}」"


def theo_nhom_can(b):
    kq = {}
    for nhom, gt in b.items():
        for c in nhom.split(' '):
            if c in CAN:
                kq[c] = gt
    return kq


def chi_don(b):
    return {re.sub(r'[（(].*$', '', k).strip(): v for k, v in b.items()}


def chi_thang(b):
    """Bảng theo chi THÁNG: bỏ mọi khóa không phải chi (vd khóa chú thích "ghiChu")."""
    return {k: v for k, v in chi_don(b).items() if k in CHI}


NGU_HOP_CAN = {'Giáp': 'Kỷ', 'Kỷ': 'Giáp', 'Ất': 'Canh', 'Canh': 'Ất', 'Bính': 'Tân', 'Tân': 'Bính',
               'Đinh': 'Nhâm', 'Nhâm': 'Đinh', 'Mậu': 'Quý', 'Quý': 'Mậu'}
LUC_HOP_CHI = {'Tý': 'Sửu', 'Sửu': 'Tý', 'Dần': 'Hợi', 'Hợi': 'Dần', 'Mão': 'Tuất', 'Tuất': 'Mão',
               'Thìn': 'Dậu', 'Dậu': 'Thìn', 'Tỵ': 'Thân', 'Thân': 'Tỵ', 'Ngọ': 'Mùi', 'Mùi': 'Ngọ'}
MUA = {'Xuân': ['Dần', 'Mão', 'Thìn'], 'Hạ': ['Tỵ', 'Ngọ', 'Mùi'], 'Thu': ['Thân', 'Dậu', 'Tuất'], 'Đông': ['Hợi', 'Tý', 'Sửu']}

# Thiên Đức: cổ thư nêu thẳng 4 tháng đầu (正月丁, 二月坤=Thân, 三月壬, 四月辛) + "余照此";
# 8 tháng còn lại theo dòng chữ kaigold.vn "Thiên đức quý nhân" (tháng ngọ thấy hợi, tháng mùi thấy giáp…).
THIEN_DUC = {'Dần': 'Đinh', 'Mão': 'Thân', 'Thìn': 'Nhâm', 'Tỵ': 'Tân', 'Ngọ': 'Hợi', 'Mùi': 'Giáp',
             'Thân': 'Quý', 'Dậu': 'Dần', 'Tuất': 'Bính', 'Hợi': 'Ất', 'Tý': 'Tỵ', 'Sửu': 'Canh'}
# Thiên Đức hợp = can ngũ hợp (Thiên Đức là can) hoặc chi lục hợp (Thiên Đức là chi: 坤=Thân ↔ 巽=Tỵ, 乾=Hợi ↔ 艮=Dần)
THIEN_DUC_HOP = {m: (NGU_HOP_CAN[v] if v in CAN else LUC_HOP_CHI[v]) for m, v in THIEN_DUC.items()}
# Thái Cực Quý Nhân đọc từ 論太極貴: 甲乙→子午, 丙丁→卯酉, 庚辛→寅亥, 壬癸→(申)巳, 戊己→申 + 辰戌丑未
THAI_CUC = {'Giáp': ['Tý', 'Ngọ'], 'Ất': ['Tý', 'Ngọ'], 'Bính': ['Mão', 'Dậu'], 'Đinh': ['Mão', 'Dậu'],
            'Mậu': ['Thân', 'Thìn', 'Tuất', 'Sửu', 'Mùi'], 'Kỷ': ['Thân', 'Thìn', 'Tuất', 'Sửu', 'Mùi'],
            'Canh': ['Dần', 'Hợi'], 'Tân': ['Dần', 'Hợi'], 'Nhâm': ['Thân', 'Tỵ'], 'Quý': ['Thân', 'Tỵ']}

# Hai bảng phổ biến CHỈ có ở nguồn Việt (kaigold.vn đăng dạng ảnh, chép lại ngày 25/12/2026) — không có trong cổ thư
VAN_XUONG_PHO_BIEN = {'Giáp': 'Tỵ', 'Ất': 'Ngọ', 'Bính': 'Thân', 'Mậu': 'Thân', 'Đinh': 'Dậu', 'Kỷ': 'Dậu',
                      'Canh': 'Hợi', 'Tân': 'Tý', 'Nhâm': 'Dần', 'Quý': 'Mão'}
THIEN_Y = {'Tý': 'Hợi', 'Sửu': 'Tý', 'Dần': 'Sửu', 'Mão': 'Dần', 'Thìn': 'Mão', 'Tỵ': 'Thìn',
           'Ngọ': 'Tỵ', 'Mùi': 'Ngọ', 'Thân': 'Mùi', 'Dậu': 'Thân', 'Tuất': 'Dậu', 'Hợi': 'Tuất'}

# Học Đường / Từ Quán — 《三命通會》論學堂詞館: ngũ hành NẠP ÂM của trụ năm → chi trường sinh (Học Đường) / lâm quan (Từ Quán)
# của hành đó. Nguyên văn: 「金长生巳，临官申…水土长生申，临官亥…木长生亥，临官寅…火长生寅，临官巳」.
HOC_DUONG = {'Kim': 'Tỵ', 'Mộc': 'Hợi', 'Thủy': 'Thân', 'Thổ': 'Thân', 'Hỏa': 'Dần'}
TU_QUAN = {'Kim': 'Thân', 'Mộc': 'Dần', 'Thủy': 'Hợi', 'Thổ': 'Hợi', 'Hỏa': 'Tỵ'}
# Chính Ấn (thần sát 正印) — 「金命见乙丑，木癸未，火甲戌，水土壬辰、丙辰」
CHINH_AN = {'Kim': ['Ất Sửu'], 'Mộc': ['Quý Mùi'], 'Hỏa': ['Giáp Tuất'], 'Thủy': ['Nhâm Thìn', 'Bính Thìn'], 'Thổ': ['Nhâm Thìn', 'Bính Thìn']}
# Thiên Hình Sát — 「子丑人乙时，寅人庚时，卯辰人辛时，巳人壬时，午未人癸时，甲人丙时，酉戌人丁时，亥人戊时」 (甲 = OCR của 申)
THIEN_HINH = {'Tý': 'Ất', 'Sửu': 'Ất', 'Dần': 'Canh', 'Mão': 'Tân', 'Thìn': 'Tân', 'Tỵ': 'Nhâm',
              'Ngọ': 'Quý', 'Mùi': 'Quý', 'Thân': 'Bính', 'Dậu': 'Đinh', 'Tuất': 'Đinh', 'Hợi': 'Mậu'}

# Tam Kỳ: 3 can liền nhau × 3 bộ — khóa là tên bộ tiếng Việt, giá trị kèm nguyên văn Hán
TEN_BO_KY = {'乙丙丁': '天上三奇 (Thiên Kỳ)', '甲戊庚': '地下三奇 (Địa Kỳ)', '辛壬癸': '人中三奇 (Nhân Kỳ, tức Tam Đài)'}
TAM_KY = [k.split(' ') + [TEN_BO_KY[v['nguyenVan']]] for k, v in bt('tamKi', 'boBaCan').items()]
if sorted(len(b) for b in TAM_KY) != [4, 4, 4]:
    raise SystemExit('LỖI: bảng Tam Kỳ không đủ 3 bộ × (3 can + tên)')

# Thập Ác Đại Bại theo quy tắc 「六甲旬中十个日值禄人空亡」: Lộc của can ngày rơi vào Không Vong của tuần chứa ngày
_BANG_KV = chi_don(bt('khongVong', 'khongVongTheoTuan'))
_LOC = bt('thapCanLoc', 'locTheoCan')


def _khong_vong_ngay(can, chi):
    return _BANG_KV[f'Giáp {CHI[(CHI.index(chi) - CAN.index(can)) % 12]}']


THAP_AC_DAI_BAI = [f'{CAN[i % 10]} {CHI[i % 12]}' for i in range(60) if _LOC[CAN[i % 10]] in _khong_vong_ngay(CAN[i % 10], CHI[i % 12])]


def VN_Y(k):
    """Ý nghĩa lấy nguyên văn trường yNghia của file nghiên cứu Việt (sat không có cổ thư)."""
    eid = k[len('vn_y_'):]
    for nhom in ('thanSat', 'ngoai'):
        e = vn_muc(eid, nhom)
        if e:
            return f"{e['yNghia']} (nguồn Việt: {', '.join(sorted({host(n['url']) for n in e['nguon']}))})"
    raise SystemExit(f'LỖI: không có yNghia cho {eid}')


S = []


# ───────────────────── lớp đối chiếu nguồn Việt ─────────────────────
CAP_K = 'cổ thư + nguồn Việt (khớp)'
CAP_L = 'cổ thư + nguồn Việt (có chỗ lệch)'
CAP_C = 'chỉ cổ thư'
CAP_V2 = 'chỉ nguồn Việt (≥2 nguồn)'
CAP_V1 = 'chỉ nguồn Việt (1 nguồn)'
CAP_M = 'nguồn hiện đại ≥2 (chưa có cổ thư)'  # đợt 4b: ≥2 nguồn hiện đại (Việt/Trung) đồng thuận nhưng chưa thấy cổ thư nào có bảng
NHOM_VN = {'thanSat': 'thanSat', 'ngoai': 'themNgoaiDanhSach'}


def vn_muc(eid, nhom='thanSat'):
    if not VN:
        return None
    return VN[NHOM_VN[nhom]].get(eid)


def vn_ma(eid, *duong, nhom='thanSat'):
    """Giá trị bảng `ma` của một mục nghiên cứu Việt (đi theo `duong` nếu lồng nhau)."""
    e = vn_muc(eid, nhom)
    if e is None:
        return None
    v = e['ma']
    for k in duong:
        v = v[k]
    return v


def vn_nguon(eid, nhom='thanSat'):
    e = vn_muc(eid, nhom)
    if not e:
        return []
    return [f"{n['ten']} ({host(n['url'])}, truy cập {n.get('truyCap', '?')})" for n in e['nguon']]


def host(url):
    return re.sub(r'^www\.', '', re.sub(r'^https?://([^/]+).*$', r'\1', url))


def vn_ghi_chu(eid, nhom='thanSat'):
    e = vn_muc(eid, nhom)
    if not e:
        return None
    goc = f"docs/tham-khao/than-sat-vn-nghien-cuu.json → {eid}"
    return f"Đối chiếu nguồn Việt ({len(e['nguon'])} nguồn; {goc}): {e['doiChieu']}" + (' Còn thiếu: ' + ' '.join(e['conThieu']) if e.get('conThieu') else '')


def hop_chu(*phan):
    return '\n'.join(x for x in phan if x)


def theo_nhom_chi(b, con=None):
    """Khóa nhóm chi ("Dần Ngọ Tuất") → từng chi (bỏ khóa không phải chi, vd "ghiChu"); `con` lấy một trường con của giá trị."""
    kq = {}
    for nhom, gt in b.items():
        for c in nhom.split(' '):
            if c in CHI:
                kq[c] = gt[con] if con else gt
    return kq


def ds_(v):
    return sorted(v) if isinstance(v, list) else [v]


def so_voi(ten, cua_engine, cua_viet):
    """So hai bảng {khóa: giá trị hoặc danh sách} → chuỗi kết quả ghi vào bienThe (so MÁY, không kết luận tay)."""
    if cua_viet is None:
        return None
    kq = [k for k in cua_engine if ds_(cua_engine[k]) == ds_(cua_viet.get(k))]
    lech = [f"{k}: cổ thư {cua_engine[k]} / nguồn Việt {cua_viet.get(k)}" for k in cua_engine if k not in kq]
    thieu = [k for k in cua_viet if k not in cua_engine]
    return f"So máy với nguồn Việt: khớp {len(kq)}/{len(cua_engine)}" + (f"; LỆCH — {'; '.join(lech)}" if lech else '') + (f"; nguồn Việt có thêm khóa {thieu}" if thieu else '')


def chi_trong(chuoi):
    return [c for c in CHI if c in chuoi]


def them(id_, ten, tenHan, loai, quy_tac, y_nghia, nguon, bien_the=None, cap=None, vn_id=None, vn_nhom='thanSat'):
    if cap is None:
        cap = cap_do(nguon['kiemChung'])
    if vn_id:
        nguon['viet'] = list(nguon.get('viet') or []) + vn_nguon(vn_id, vn_nhom)
        bien_the = hop_chu(bien_the, vn_ghi_chu(vn_id, vn_nhom))
    nguon['capDo'] = cap
    d = {'id': id_, 'ten': ten, 'tenHan': tenHan, 'loai': loai, 'quyTac': quy_tac, 'yNghia': y_nghia, 'nguon': nguon}
    if bien_the:
        d['bienThe'] = bien_the
    S.append(d)
    return d


def cap_do(kc):
    """Mức mặc định khi không ghi `cap` tay: bảng cổ thư đã khớp nguồn Việt / chỉ cổ thư / chỉ nguồn Việt."""
    if kc.startswith('CHỈ nguồn Việt'):
        return CAP_V1
    return CAP_K if ('khớp' in kc and 'SAI' not in kc and 'sai' not in kc) else CAP_C


# ══════════════════════════ CÁT THẦN ══════════════════════════
them('thienAtQuyNhan', 'Thiên Ất Quý Nhân', '天乙貴人', 'cat',
     {'kieu': 'canTraBang', 'tru': ['nien', 'nhat'], 'bang': theo_nhom_can(bt('thienAtQuyNhan', 'chinh'))},
     'Sao quý nhất — "所至之处，一切凶煞隐然而避": thông minh, gặp hung hóa cát (tóm tắt từ cổ thư).',
     {'coThu': nguon_co_thu('thienAtQuyNhan', '甲戊庚'),
      'viet': ['kaigold.vn "Thiên ất quý nhân" (bảng ảnh, 25/12/2026): bản đầu ghi Canh → Dần Ngọ là SAI; sửa theo cổ thư 27/12/2026'],
      'kiemChung': 'cổ thư (các lời giải trong chương đồng nhất) — nguồn Việt kaigold sai ở can Canh; cặp chi nguồn Việt sonchu (天魁天鉞) trùng bảng cổ thư'},
     'Còn cách chia quý nhân ngày/đêm theo mùa (「不若只以寅申分阴阳，冬至后用阳贵，夏至后阴贵」) — bản Wikisource không cho bảng âm quý; engine dùng bảng chính.',
     cap=CAP_L)
them('thienDuc', 'Thiên Đức', '天德', 'cat',
     {'kieu': 'thangChiTraBang', 'chiKhiCo': True, 'bang': THIEN_DUC},
     'Đức của tháng sinh — "凡人得之，一生安逸，不犯刑，不逢盗"; với nữ mệnh thường là vợ người quý (tóm tắt).',
     {'coThu': nguon_co_thu('thienDuc', '天德合，如正月丁与壬合'),
      'viet': ['kaigold.vn "Thiên đức quý nhân" (dòng chữ): đủ 12 tháng — khớp 5 nguồn Việt nghiên cứu 26–27/12/2026'],
      'kiemChung': 'cổ thư nêu thẳng 4 tháng đầu (正月丁, 二月坤, 三月壬, 四月辛) + kaigold & 5 nguồn Việt đủ 12 tháng'},
     hop_chu(so_voi('Thiên Đức', THIEN_DUC, vn_ma('thienDucQuyNhan')),
            '4 tháng cổ thư ghi vị trí QUÁI (二月坤, 五月乾, 八月艮, 十一月巽) — engine theo dòng chữ kaigold + 5 nguồn Việt: Mão→Thân, Ngọ→Hợi, Dậu→Dần, Tý→Tỵ (坤=申, 乾=亥, 艮=寅, 巽=巳).'),
     cap=CAP_K, vn_id='thienDucQuyNhan')
them('thienDucHop', 'Thiên Đức Hợp', '天德合', 'cat',
     {'kieu': 'thangChiTraBang', 'chiKhiCo': True, 'bang': THIEN_DUC_HOP},
     'Can/chi hợp của Thiên Đức — "五行相契之辰", cùng ý cứu giải (tóm tắt).',
     {'coThu': nguon_co_thu('thienDuc', '天德合，如正月丁与壬合'),
      'viet': [], 'kiemChung': 'cổ thư nêu 4 tháng đầu + "余照此"; 8 tháng còn lại suy theo đúng phép ngũ hợp/lục hợp (tất định); 2 nguồn Việt trạch nhật khớp'},
     so_voi('Thiên Đức Hợp', THIEN_DUC_HOP, vn_ma('thienDucHop', 'A_chi_ptm', nhom='ngoai')) + ' (ptm lệch tháng Thân: ghi Tuất; lichngaytot ghi Mậu như engine)',
     cap=CAP_K, vn_id='thienDucHop', vn_nhom='ngoai')
them('nguyetDuc', 'Nguyệt Đức', '月德', 'cat',
     {'kieu': 'thangChiTraBang', 'chiKhiCo': True, 'bang': chi_don(bt('nguyetDuc', 'nguyetDucTheoThang'))},
     'Đức của tam hợp tháng — "贵神在位，诸煞伏藏；二德扶持，众凶解散" (tóm tắt).',
     {'coThu': nguon_co_thu('nguyetDuc', '月德者，乃三合所照之方'),
      'viet': [], 'kiemChung': 'cổ thư (nguyên văn nêu đủ 4 nhóm tam hợp) + 6 nguồn Việt khớp'},
     so_voi('Nguyệt Đức', chi_don(bt('nguyetDuc', 'nguyetDucTheoThang')), theo_nhom_chi(vn_ma('nguyetDucQuyNhan'))),
     cap=CAP_K, vn_id='nguyetDucQuyNhan')
them('nguyetDucHop', 'Nguyệt Đức Hợp', '月德合', 'cat',
     {'kieu': 'thangChiTraBang', 'chiKhiCo': True, 'bang': chi_thang(bt('nguyetDuc', 'nguyetDucHop'))},
     'Can ngũ hợp của Nguyệt Đức — cùng ý nghĩa cứu giải (tóm tắt).',
     {'coThu': nguon_co_thu('nguyetDuc', '月备合，如正月丙与辛合'),
      'viet': [], 'kiemChung': 'cổ thư nêu 4 tháng đầu + "余照此"; 8 tháng sau suy theo ngũ hợp (tất định); 2 nguồn Việt trạch nhật khớp'},
     so_voi('Nguyệt Đức Hợp', chi_thang(bt('nguyetDuc', 'nguyetDucHop')), vn_ma('nguyetDucHop', nhom='ngoai')),
     cap=CAP_K, vn_id='nguyetDucHop', vn_nhom='ngoai')
them('nguyetKhong', 'Nguyệt Không', '月空', 'cat',
     {'kieu': 'thangChiTraBang', 'chiKhiCo': True, 'bang': theo_nhom_chi(bt('nguyetDuc', 'nguyetKhong'))},
     '"有月空，如寅午戌月壬…" — can của khoảng trống lành theo tháng (tóm tắt).',
     {'coThu': nguon_co_thu('nguyetDuc', '有月空，如寅午戌月壬'), 'viet': [], 'kiemChung': 'cổ thư (đủ 4 nhóm tháng)'},
     None, cap=CAP_C)
them('thienXa', 'Thiên Xạ', '天赦日', 'cat',
     {'kieu': 'thangMuaNgay', 'bang': {c: bt('nguyetDuc', 'thienXaNhat')[f'mùa {m}'] for m, ds in MUA.items() for c in ds}},
     'Ngày xá tội của bốn mùa — "乃四时专气，生育万物，宥罪赦过" (tóm tắt).',
     {'coThu': nguon_co_thu('nguyetDuc', '有天赦日，春戊寅，夏甲午，秋戊申，冬甲子'),
      'viet': [], 'kiemChung': 'cổ thư (đủ 4 mùa) + 3 nguồn Việt khớp'},
     so_voi('Thiên Xạ', {c: bt('nguyetDuc', 'thienXaNhat')[f'mùa {m}'] for m, ds in MUA.items() for c in ds},
            {c: v for k, v in vn_ma('thienXa', nhom='ngoai').items() for c in chi_trong(k)}),
     cap=CAP_K, vn_id='thienXa', vn_nhom='ngoai')
them('thienHy', 'Thiên Hỷ (Thiên Hỷ Thần)', '天喜', 'cat',
     {'kieu': 'thangChiTraBang', 'chiKhiCo': True, 'bang': {c: bt('nguyetDuc', 'thienHyThan')[f'mùa {m}'] for m, ds in MUA.items() for c in ds}},
     '"此外又有天喜神，春戊，夏丑，秋辰、冬未，遇者主欢欣" — gặp can Mậu (xuân), chi Sửu (hạ), chi Thìn (thu), chi Mùi (đông) trong tứ trụ.',
     {'coThu': nguon_co_thu('nguyetDuc', '此外又有天喜神，春戊，夏丑，秋辰') + ' ‖ ' + nguon_co_thu_web('B-thienHy-nguHanhTinhKy-quangLuc', '春戌夏醜逢天喜') + ' ‖ ' + nguon_co_thu_web('B-thienHy-tanDuc-tanViet-tamMinhThongHoi-q599', '春戌夏丑'),
      'viet': [], 'kiemChung': 'cổ thư DỊ BẢN ở mùa xuân: bản Wikisource 《三命通會》卷三 chép 「春戊」 (can), còn 《五行精紀》q.13 (trích 廣錄) và bản 《圖書集成》q.599 chép 「春戌」 (chi); nguồn Việt định nghĩa KHÁC (chi năm −3 hoặc bảng trạch nhật)'},
     hop_chu('Nguồn Việt tính Thiên Hỷ theo chi năm (ptm: Tý→Dậu, Sửu→Thân… tức chi tuổi −3; lichngaytot + 2 bảng trạch nhật ptm: tháng → chi ngày, khớp nhau 12/12 nhưng lệch 1 cung với ptm bát tự) — KHÁC phép cổ thư; engine theo cổ thư bản Wikisource.',
             'DỊ BẢN cổ thư: 2 nguồn (五行精紀, 圖書集成 q.599) viết 「春戌」 = gặp chi TUẤT mùa xuân; 1 nguồn (Wikisource 卷三) viết 「春戊」 = gặp can MẬU. Engine theo bản Wikisource (bản đang dùng cho cả chương); 3 mùa còn lại (丑/辰/未) giống nhau ở mọi bản.'),
     cap=CAP_L, vn_id='thienHy', vn_nhom='ngoai')
them('ducQuyNhan', 'Đức Quý Nhân (Đức)', '德', 'cat',
     {'kieu': 'thangChiTraBang', 'chiKhiCo': True, 'bang': theo_nhom_chi(bt('ducTuu', 'ducTheoThang'))},
     '"德者，阴阳解凶之神" — "凡人命中得此德秀，无破冲克压者，赋性聪明，温厚和气" (tóm tắt).',
     {'coThu': nguon_co_thu('ducTuu', '故寅午戌月，丙丁为德，戊癸为秀'), 'viet': [], 'kiemChung': 'cổ thư + 3 nguồn Việt (bảng lophoctutru khớp 4/4 nhóm)'},
     so_voi('Đức Quý Nhân', theo_nhom_chi(bt('ducTuu', 'ducTheoThang')),
            theo_nhom_chi(vn_ma('ducTuQuyNhan', nhom='ngoai'), 'Đức quý nhân')),
     cap=CAP_K, vn_id='ducTuQuyNhan', vn_nhom='ngoai')
them('tuQuyNhan', 'Tú Quý Nhân (Tú)', '秀', 'cat',
     {'kieu': 'thangChiTraBang', 'chiKhiCo': True, 'bang': theo_nhom_chi(bt('ducTuu', 'tuyTheoThang'))},
     '"秀者，天地清秀之气，四时当旺之神" — cùng chương 論德秀 (tóm tắt).',
     {'coThu': nguon_co_thu('ducTuu', '故寅午戌月，丙丁为德，戊癸为秀'), 'viet': [], 'kiemChung': 'cổ thư + 3 nguồn Việt (bảng lophoctutru khớp 4/4 nhóm)'},
     so_voi('Tú Quý Nhân', theo_nhom_chi(bt('ducTuu', 'tuyTheoThang')),
            theo_nhom_chi(vn_ma('ducTuQuyNhan', nhom='ngoai'), 'Tú quý nhân')),
     cap=CAP_K, vn_id='ducTuQuyNhan', vn_nhom='ngoai')
them('tamKi', 'Tam Kỳ Quý Nhân', '三奇', 'cat',
     {'kieu': 'canBa', 'bo': TAM_KY},
     'Ba can quý đứng liền nhau trong tứ trụ — "奇为贵也"; thuận bố là tốt (tóm tắt).',
     {'coThu': nguon_co_thu('tamKi', '三奇要顺布，不欲倒乱'),
      'viet': [], 'kiemChung': 'cổ thư + 4 nguồn Việt: 3 BỘ CAN khớp; lệch TÊN gọi thiên/địa kỳ'},
     'Tên gọi lệch: cổ thư 乙丙丁 = 天上三奇, 甲戊庚 = 地之奇 (có thuyết cũng gọi 天上三奇), 辛壬癸 = 人间三奇; nguồn Việt (Thiệu Vĩ Hoa) gọi ngược: Giáp-Mậu-Canh = "Thiên kỳ", Ất-Bính-Đinh = "Địa kỳ", Nhâm-Quý-Tân = "Nhân kỳ". Engine dùng tên cổ thư; kết quả tính (3 bộ can) giống nhau.',
     cap=CAP_K, vn_id='tamKyQuyNhan')
them('thaiCucQuyNhan', 'Thái Cực Quý Nhân', '太極貴', 'cat',
     {'kieu': 'canTraBang', 'tru': ['nien', 'nhat'], 'chiKhiCo': True, 'bang': THAI_CUC},
     '"造化始终相保，乃曰太极贵" — có đầu có cuối, được vị trí sinh – mút của五行 (tóm tắt).',
     {'coThu': nguon_co_thu('thaiCucQuyNhan', '甲乙木先造乎子'),
      'viet': [], 'kiemChung': 'cổ thư; 4 nguồn Việt khớp 8 can, lệch Mậu/Kỷ (nguồn Việt không có Thân)'},
     so_voi('Thái Cực Quý Nhân', THAI_CUC, vn_ma('thaiCucQuyNhan')) + ' — cổ thư 「戊己，土也，喜生乎申，得辰戌丑未为正库」 → Mậu/Kỷ có cả Thân; engine theo cổ thư. (Ảnh 02 phongthuysu ghi Nhâm/Quý → Tý, Thân — 2 nguồn khác: Tỵ, Thân.)',
     cap=CAP_L, vn_id='thaiCucQuyNhan')
them('vanXuongQuy', 'Văn Xương Quý', '文昌貴', 'cat',
     {'kieu': 'canTraBang', 'tru': ['nien', 'nhat'], 'chiKhiCo': True, 'bang': bt('vanXuong', 'vanXuongQuy')},
     'Quý nhân chủ văn học (theo khổ口诀 cuối 論太極貴).',
     {'coThu': nguon_co_thu('vanXuong', '有文昌贵，甲乙蛇口乙猪头'),
      'viet': [], 'kiemChung': 'cổ thư (bảng KHÁC Văn Xương phổ biến — xem thần sát "Văn Xương")'},
     None, cap=CAP_C)
them('vanTinhQuy', 'Văn Tinh Quý', '文星貴', 'cat',
     {'kieu': 'canTraBang', 'tru': ['nien', 'nhat'], 'chiKhiCo': True,
      'bang': chi_don({k: v for k, v in bt('vanXuong', 'vanTinhQuy').items()})},
     'Sao văn chương (khổ口诀 "有文星贵").',
     {'coThu': nguon_co_thu('vanXuong', '有文星贵'),
      'viet': [], 'kiemChung': 'cổ thư; câu 「庚逢戌狗逢虎」 thiếu can — bản nghiên cứu điền Nhâm cho Dần (ghi chú)'},
     None, cap=CAP_C)
them('thienAnQuy', 'Thiên Ấn Quý', '天印貴', 'cat',
     {'kieu': 'canTraBang', 'tru': ['nien', 'nhat'], 'chiKhiCo': True, 'bang': bt('vanXuong', 'thienAnQuy')},
     '"此号天印贵，荣达受皇封" (tóm tắt).',
     {'coThu': nguon_co_thu('vanXuong', '有天印贵'),
      'viet': [], 'kiemChung': 'cổ thư (đủ 10 can)'},
     None, cap=CAP_C)
them('thienPhucQuy', 'Thiên Phúc Quý Nhân', '天福貴人', 'cat',
     {'kieu': 'canTraBang', 'tru': ['nien'], 'chiKhiCo': True, 'bang': bt('thienPhuc', 'thienPhucTheoCan')},
     '"有官有禄，莫非天福" — Lộc của chính quan (tóm tắt).',
     {'coThu': nguon_co_thu('thienPhuc', '甲生人以辛为官，辛禄在酉'),
      'viet': [], 'kiemChung': 'cổ thư nêu thẳng Giáp, Ất; 8 can còn lại suy theo đúng phép (Lộc của chính quan)'},
     None, cap=CAP_C)
them('hocDuong', 'Học Đường', '學堂', 'cat',
     {'kieu': 'napAmNamTraBang', 'chiKhiCo': True, 'bang': HOC_DUONG},
     '"夫学堂者，如人读书之在学堂…长生乃学堂之正位，如金命见辛巳，金长生在巳；辛巳，纳音又属金是也…余以类推" — theo NGŨ HÀNH NẠP ÂM của trụ năm, gặp chi trường sinh của hành đó trong tứ trụ.',
     {'coThu': nguon_co_thu('hocDuongTuQuan', '长生乃学堂之正位'), 'viet': [], 'kiemChung': 'cổ thư + 4 nguồn Việt khớp 5/5 hành'},
     so_voi('Học Đường', HOC_DUONG, vn_ma('hocDuong', nhom='ngoai')) + '. Biến thể 「学堂会禄」 (còn gọi 官贵学堂) lấy theo CAN NGÀY — trường sinh/lâm quan của hành QUAN (khắc ngày can): Giáp/Ất → Tỵ/Thân, Bính/Đinh & Nhâm/Quý → Thân/Hợi, Mậu/Kỷ → Hợi/Dần, Canh/Tân → Dần/Tỵ; engine dùng phép nạp âm mở đầu chương. "Chính ngôi" (ngày có nạp âm cùng hành, vd Kim 见辛巳): các nguồn chép lệch nhau — không tính.',
     cap=CAP_K, vn_id='hocDuong', vn_nhom='ngoai')
them('tuQuan', 'Từ Quán', '詞館', 'cat',
     {'kieu': 'napAmNamTraBang', 'chiKhiCo': True, 'bang': TU_QUAN},
     '"临官乃词馆正位，如金命壬申，金临官在申；壬申，纳音又属金是也" — theo ngũ hành nạp âm của trụ năm, gặp chi lâm quan của hành đó.',
     {'coThu': nguon_co_thu('hocDuongTuQuan', '临官乃词馆正位'), 'viet': [], 'kiemChung': 'cổ thư (phép nạp âm); nguồn Việt dùng bảng KHÁC theo can năm/ngày'},
     'Bảng nguồn Việt (đôngquang + lophoctutru khớp 10/10, theo Thiệu Vĩ Hoa — tra theo CAN NĂM hoặc CAN NGÀY, gặp cặp can-chi): Giáp→Canh Dần, Ất→Tân Hợi, Bính→Ất Tỵ, Đinh→Mậu Ngọ, Mậu→Đinh Tỵ, Kỷ→Canh Ngọ, Canh→Nhâm Thân, Tân→Quý Dậu, Nhâm→Quý Hợi, Quý→Nhâm Tuất (ảnh 08 phongthuysu ghi Ất Tý, Đinh Tý cho Bính, Mậu). Đây là phép KHÁC phép cổ thư — engine theo cổ thư (nạp âm), bảng theo can lưu ở đây để tham khảo.',
     cap=CAP_C, vn_id='tuQuan', vn_nhom='ngoai')
them('locThan', 'Lộc Thần', '祿', 'cat',
     {'kieu': 'canTraBang', 'tru': ['nien', 'nguyet', 'nhat', 'thoi'], 'chiKhiCo': True, 'bang': bt('thapCanLoc', 'locTheoCan')},
     'Lộc = can gặp chi lâm quan, "当得势而享" — chủ sinh kế, đãi ngộ (tóm tắt). Lộc ở chi tháng gọi là Kiến Lộc, ở chi năm là Tuế Lộc, chi giờ là Quy Lộc (nguồn Việt, 3 nguồn).',
     {'coThu': nguon_co_thu('thapCanLoc', '所以甲禄寅，乙禄卯'),
      'viet': ['kaigold.vn "Lộc Thiên can" (bảng ảnh, 25/12/2026) — khớp 10/10'], 'kiemChung': 'cổ thư + 6 nguồn Việt khớp 10/10'},
     so_voi('Lộc Thần', bt('thapCanLoc', 'locTheoCan'), vn_ma('locThan')) + ' — trang ptm-loc-than ghi đảo Giáp→Mão, Ất→Dần (mâu thuẫn với口诀 trên chính site; 6 nguồn khác đồng thuận với cổ thư).',
     cap=CAP_K, vn_id='locThan')
them('kimDu', 'Kim Dư', '金輿', 'cat',
     {'kieu': 'canTraBang', 'tru': ['nien', 'nhat'], 'bang': bt('kimDu', 'kimDuTheoCan')},
     '"禄前二辰号金舆，遇此之人福最殊" — phúc ấm, xe ngựa (tóm tắt).',
     {'coThu': nguon_co_thu('kimDu', '故金舆常居禄前二辰'),
      'viet': ['kaigold.vn "Kim du" (bảng ảnh) — khớp 10/10'], 'kiemChung': 'cổ thư + kaigold.vn (khớp)'},
     None, cap=CAP_K)
them('dichMa', 'Dịch Mã (Trạch Mã)', '驛馬', 'trung',
     {'kieu': 'chiTheoBo', 'bo': 'tamHop', 'tru': ['nien', 'nhat'], 'bang': bt('dichMa', 'dichMaTheoNhomChi')},
     'Sao di chuyển, thay đổi — "寅午戌生人，马在申"; được Lộc/Quý đi kèm thì tốt (tóm tắt).',
     {'coThu': nguon_co_thu('dichMa', '寅午戌生人，马在申'),
      'viet': ['kaigold.vn "Trạch mã" (bảng ảnh) — khớp 4/4'], 'kiemChung': 'cổ thư + kaigold.vn (khớp)'},
     None, cap=CAP_K)
them('tuongTinh', 'Tướng Tinh', '將星', 'cat',
     {'kieu': 'chiTheoBo', 'bo': 'tamHop', 'tru': ['nien'], 'bang': bt('tuongTinhHoaCai', 'tuongTinh')},
     '"如将札中军也，故以三合中位谓之将星" — quyền uy, được tín phục (tóm tắt).',
     {'coThu': nguon_co_thu('tuongTinhHoaCai', '故以三合中位谓之将星'),
      'viet': ['kaigold.vn "Tướng tinh" (bảng ảnh) — khớp 4/4'], 'kiemChung': 'cổ thư + kaigold.vn (khớp)'},
     None, cap=CAP_K)
them('vanXuong', 'Văn Xương', '文昌', 'cat',
     {'kieu': 'canTraBang', 'tru': ['nien', 'nhat'], 'chiKhiCo': True, 'bang': VAN_XUONG_PHO_BIEN},
     'Sao học vấn, thông minh — "Sao văn xương nhập mệnh thì thông minh hơn người" (kaigold.vn).',
     {'coThu': None, 'viet': ['kaigold.vn "Văn xương" (bảng ảnh, 25/12/2026)'],
      'kiemChung': 'CHỈ nguồn Việt (1 nguồn: kaigold.vn) — bảng này KHÔNG có trong 《三命通會》《淵海子平》 bản Wikisource (cổ thư chỉ có "文昌貴" khác, đã nạp riêng); nghiên cứu 26–27/12/2026 không tìm được trang Việt thứ hai'},
     None, cap=CAP_V1)
them('thienY', 'Thiên Y', '天醫', 'cat',
     {'kieu': 'chiTruTraBang', 'tru': ['nguyet'], 'bang': THIEN_Y},
     'Sao y học, chữa lành (theo kaigold.vn).',
     {'coThu': None, 'viet': ['kaigold.vn "Thiên y" (bảng ảnh, 25/12/2026)'],
      'kiemChung': 'CHỈ nguồn Việt (1 nguồn: kaigold.vn) — không có chương trong hai cổ thư đã kiểm; nghiên cứu 26–27/12/2026 không tra mục này'},
     None, cap=CAP_V1)
them('quocAn', 'Quốc Ấn Quý Nhân', '國印貴人', 'cat',
     {'kieu': 'canTraBang', 'tru': ['nien', 'nhat'], 'chiKhiCo': True, 'bang': dict(vn_ma('quocAn'))},
     VN_Y('vn_y_quocAn'),
     {'coThu': None, 'viet': [], 'kiemChung': 'CHỈ nguồn Việt (4 nguồn đồng thuận 10/10): không có chữ 國印 trong 《三命通會》《淵海子平》 bản Wikisource'},
     None, cap=CAP_V2, vn_id='quocAn')
them('phucTinhQuyNhan', 'Phúc Tinh Quý Nhân', '福星貴人', 'cat',
     {'kieu': 'canTraBang', 'tru': ['nien', 'nhat'], 'chiKhiCo': True, 'bang': dict(vn_ma('phucTinhQuyNhan', 'theoCan_ptm', nhom='ngoai'))},
     VN_Y('vn_y_phucTinhQuyNhan'),
     {'coThu': None, 'viet': [], 'kiemChung': 'CHỈ nguồn Việt (ptm + đôngquang đồng thuận; lophoctutru: can năm hoặc can ngày) — cổ thư chỉ dùng chữ 福星 làm nhãn nạp âm 60 giáp, không có bảng tứ trụ'},
     'Cách tính theo CHI năm (chỉ có ở ptm: Tý→Dậu, Sửu→Tuất… +9) — 1 nguồn, không nạp.',
     cap=CAP_V2, vn_id='phucTinhQuyNhan', vn_nhom='ngoai')
them('thienKhoiThienViet', 'Thiên Khôi / Thiên Việt', '天魁 天鉞', 'cat',
     {'kieu': 'canTraBang', 'tru': ['nien'], 'chiKhiCo': True, 'bang': {k: list(v) for k, v in vn_ma('thienKhoiThienViet').items()},
      },
     VN_Y('vn_y_thienKhoiThienViet'),
     {'coThu': None, 'viet': [], 'kiemChung': 'CHỈ nguồn Việt (1 nguồn: sonchu.vn) — nguồn chỉ cho CẶP chi, không tách chi nào là Khôi, chi nào là Việt'},
     'Cùng lá số sẽ thấy cả dòng này và dòng Thiên Ất Quý Nhân; hai bảng khớp 8/10 can (xem bên dưới).',
     cap=CAP_V1, vn_id='thienKhoiThienViet')
them('hocSi', 'Học Sĩ (Học Đường theo can ngày)', '學士', 'cat',
     {'kieu': 'canTraBang', 'tru': ['nhat'], 'chiKhiCo': True, 'bang': dict(vn_ma('hocSi'))},
     VN_Y('vn_y_hocSi'),
     {'coThu': None, 'viet': [], 'kiemChung': 'CHỈ nguồn Việt (2 nguồn khớp 10/10) — cổ thư không có (chữ 学士 chỉ là chức danh)'},
     'KHÁC bảng Học Đường (學堂) cổ thư (theo nạp âm trụ năm) và khác Văn Xương Quý (文昌貴). ptm ghi tiêu đề "Can Năm" nhưng ví dụ dùng can ngày; lophoctutru ghi cột "học đường" theo NGÀY → engine tra can ngày.',
     cap=CAP_V2, vn_id='hocSi')
them('nhatQuy', 'Nhật Quý', '日貴', 'cat',
     {'kieu': 'truTrongDanh', 'danh': ['Đinh Dậu', 'Đinh Hợi', 'Quý Tỵ', 'Quý Mão']},
     'Ngày tự坐 thiên乙 — "主为人纯粹，有仁德" (tóm tắt).',
     {'coThu': nguon_truc('三命通會/卷六', 845352, '日貴', '日贵者，自坐天乙是也。此格只有四日：丁酉、丁亥、癸巳、癸卯'),
      'viet': [], 'kiemChung': 'cổ thư'}, None, cap=CAP_C)
them('nhatDuc', 'Nhật Đức', '日德', 'cat',
     {'kieu': 'truTrongDanh', 'danh': ['Giáp Dần', 'Bính Thìn', 'Mậu Thìn', 'Canh Thìn', 'Nhâm Tuất']},
     '"主为人性格慈善…逢凶有救，遇难有解" (tóm tắt).',
     {'coThu': nguon_truc('三命通會/卷六', 845352, '日德', '此格止有五日：甲寅、丙辰、戊辰、庚辰、壬戌'),
      'viet': [], 'kiemChung': 'cổ thư'}, None, cap=CAP_C)
them('chinhAnSao', 'Chính Ấn (thần sát)', '正印', 'cat',
     {'kieu': 'napAmNamTraBang', 'chiKhiCo': True, 'bang': CHINH_AN},
     '"正印，乃五行之正库…《言谈》云：生逢正印，必拜玉堂" — theo ngũ hành nạp âm của trụ năm, gặp cặp can-chi chính khố (KHÁC nghĩa với Chính Ấn thập thần).',
     {'coThu': nguon_truc('三命通會/卷三', 2184219, '論正印', '正印，乃五行之正库，金命见乙丑，木癸未，火甲戌，水土壬辰、丙辰是也'),
      'viet': [], 'kiemChung': 'cổ thư (câu nguyên văn đã đọc trực tiếp trong wikitext 本 三命通會/卷三)'}, None, cap=CAP_C)

# ══════════════════════════ TRUNG TÍNH ══════════════════════════
them('hoaCai', 'Hoa Cái', '華蓋', 'trung',
     {'kieu': 'chiTheoBo', 'bo': 'tamHop', 'tru': ['nien', 'nhat'], 'bang': bt('tuongTinhHoaCai', 'hoaCai')},
     '"故以三合底处得库谓之华盖" — nghệ thuật, tôn giáo, cô độc ("凡人命得华盖，多主孤寡") (tóm tắt).',
     {'coThu': nguon_co_thu('tuongTinhHoaCai', '故以三合底处得库谓之华盖'),
      'viet': ['kaigold.vn "Hoa cái" (bảng ảnh) — khớp 4/4'], 'kiemChung': 'cổ thư + kaigold.vn (khớp)'},
     None, cap=CAP_K)
them('khoiCang', 'Khôi Cang', '魁罡', 'trung',
     {'kieu': 'truTrongDanh', 'danh': bt('khoiCang', 'khoiCang')},
     '"魁罡聚众，发福非常，主为人性格聪明，文章振发，临事果断" — nhưng "一见财官，祸患立至" (tóm tắt).',
     {'coThu': nguon_co_thu('khoiCang', '此格有四日：庚辰、壬辰、戊戌、庚戌'),
      'viet': [], 'kiemChung': 'cổ thư + 4 nguồn Việt khớp 4/4 ngày (《淵海子平》 thơ chép "壬戌壬辰" — biến thể, dùng bảng 《三命通會》)'},
     so_voi('Khôi Cang', {'d': bt('khoiCang', 'khoiCang')}, {'d': vn_ma('khoiCang', 'Nhật trụ')}) + '. Nguồn Việt: phongthuysu "chỉ có ở trụ ngày"; lophoctutru "có sách cho bất cứ trụ nào" — engine theo cổ thư: trụ ngày.',
     cap=CAP_K, vn_id='khoiCang')
them('hongDiem', 'Hồng Diễm', '紅豔煞', 'trung',
     {'kieu': 'canTraBang', 'tru': ['nien', 'nhat'], 'bang': bt('hongDiem', 'hongDiem')},
     'Đào hoa theo can — "多情多欲少人知，六丙逢寅辛见鸡…" (tóm tắt).',
     {'coThu': nguon_co_thu('hongDiem', '甲乙逢午'),
      'viet': [], 'kiemChung': 'cổ thư + 3 nguồn Việt: bảng liệt kê khớp 10/10 với nguyên văn 「甲乙逢午、丙寅、丁未、戊子、己辰、庚戌、辛酉、壬巳、癸申」'},
     'Nguồn Việt tự mâu thuẫn ở 3 chỗ: Nhâm → Tỵ (danh sách ptm, ảnh 18) hay Tý (口诀 ptm "壬怕子", ảnh 18 để dấu hỏi); Mậu → Tý hay Thìn; Giáp → Ngọ hay Thân (ảnh 18). Nguyên văn cổ thư: 壬巳, 戊子, 甲乙逢午 → engine theo cổ thư.',
     cap=CAP_K, vn_id='hongDiem')

# ══════════════════════════ HUNG THẦN ══════════════════════════
them('daoHoa', 'Đào Hoa', '咸池', 'hung',
     {'kieu': 'chiTheoBo', 'bo': 'tamHop', 'tru': ['nien', 'nhat'], 'bang': bt('hamTri', 'hamTri')},
     '"一名败神，一名桃花煞" — "咸池非吉煞，日时与水命遇之尤凶" (tóm tắt).',
     {'coThu': nguon_co_thu('hamTri', '寅午戌卯'),
      'viet': ['kaigold.vn "Đào hoa" (bảng ảnh) — khớp 4/4'], 'kiemChung': 'cổ thư + kaigold.vn (khớp); 總論諸神煞 gọi cùng bảng là 桃花煞'},
     None, cap=CAP_K)
them('kiepSat', 'Kiếp Sát', '劫煞', 'hung',
     {'kieu': 'chiTheoBo', 'bo': 'tamHop', 'tru': ['nien', 'nhat'], 'bang': bt('kietSatVongThan', 'kietSat')},
     '"劫者，夺也" — "劫在五行绝处"; được Quan tinh sinh旺 thì thành quyền (tóm tắt).',
     {'coThu': nguon_co_thu('kietSatVongThan', '劫在五行绝处，亡在五行临官'),
      'viet': ['kaigold.vn "Kiếp sát" (bảng ảnh) — khớp 4/4'], 'kiemChung': 'cổ thư + kaigold.vn (khớp)'},
     None, cap=CAP_K)
them('vongThan', 'Vong Thần', '亡神', 'hung',
     {'kieu': 'chiTheoBo', 'bo': 'tamHop', 'tru': ['nien'], 'bang': bt('kietSatVongThan', 'vongThan')},
     '"亡者，失也" — "亡在五行临官"; mất mát, hao tán (tóm tắt).',
     {'coThu': nguon_co_thu('kietSatVongThan', '水生木，申子辰以亥为亡神'),
      'viet': [], 'kiemChung': 'cổ thư + 3 site Việt độc lập khớp 4/4 nhóm'},
     so_voi('Vong Thần', theo_nhom_chi(bt('kietSatVongThan', 'vongThan')), theo_nhom_chi(vn_ma('vongThan'))) + '. Nguồn Việt: lophoctutru thêm điều kiện "trong tứ trụ phải có tam hợp cục" ("Có sách không kể điều kiện này") — cổ thư không đặt điều kiện; engine theo cổ thư.',
     cap=CAP_K, vn_id='vongThan')
them('lucAch', 'Lục Ách', '六厄', 'hung',
     {'kieu': 'chiTheoBo', 'bo': 'tamHop', 'tru': ['nien'], 'bang': bt('lucAc', 'lucAc')},
     '"厄者，遭乎难者也" — "六厄为剥官之煞"; trắc trở, đủng đỉnh (tóm tắt).',
     {'coThu': nguon_co_thu('lucAc', '常居马前一辰，劫后二辰'), 'viet': [], 'kiemChung': 'cổ thư + 1 nguồn Việt khớp 12/12 chi'},
     so_voi('Lục Ách', theo_nhom_chi(bt('lucAc', 'lucAc')), vn_ma('lucAch')),
     cap=CAP_K, vn_id='lucAch')
them('taiSat', 'Tai Sát', '災煞', 'hung',
     {'kieu': 'chiTheoBo', 'bo': 'tamHop', 'tru': ['nien'], 'bang': bt('taiSat', 'taiSat')},
     '"其性勇猛，常居劫煞之前，冲破将星" — "主血光横死"; có Phúc thần thì thành võ quyền (tóm tắt).',
     {'coThu': nguon_co_thu('taiSat', '常居劫煞之前，冲破将星'), 'viet': [], 'kiemChung': 'cổ thư + 3 nguồn Việt khớp 12/12 chi'},
     so_voi('Tai Sát', theo_nhom_chi(bt('taiSat', 'taiSat')), vn_ma('taiSat', nhom='ngoai')),
     cap=CAP_K, vn_id='taiSat', vn_nhom='ngoai')
them('amKimDeSat', 'Ám Kim Đức Sát', '暗金的煞', 'hung',
     {'kieu': 'chiTheoBo', 'bo': 'tuXung', 'tru': ['nien'], 'bang': bt('amKimDeSat', 'amKimDeSat'),
      'nhanTheoKetQua': {k.split(' ')[0]: v for k, v in bt('amKimDeSat', 'baTen').items()}},
     'Một sát ba tên (吟呻 / 破碎 / 白衣) — "其神生旺，主人宽量大器…死绝则惨害克毒" (tóm tắt).',
     {'coThu': nguon_co_thu('amKimDeSat', '子午卯酉在巳，寅申巳亥在酉，辰戌丑未在丑'),
      'viet': [], 'kiemChung': 'cổ thư'}, None, cap=CAP_C)
them('coThan', 'Cô Thần', '孤辰', 'hung',
     {'kieu': 'chiTheoBo', 'bo': 'bonMua', 'tru': ['nien'], 'bang': {k: v['coThanh'] for k, v in bt('coThanhQuaTuc', 'coThanhQuaTuc').items()}},
     '"进前一辰见寅为孤" — "骨肉中道分离"; cô đơn, ít duyên người thân (tóm tắt).',
     {'coThu': nguon_co_thu('coThanhQuaTuc', '如亥子丑逐方三位，进前一辰见寅为孤'),
      'viet': ['bảng chuẩn phổ biến (25/12/2026) — khớp 4/4'], 'kiemChung': 'cổ thư + nguồn Việt (khớp)'}, None, cap=CAP_K)
them('quaTu', 'Quả Tú', '寡宿', 'hung',
     {'kieu': 'chiTheoBo', 'bo': 'bonMua', 'tru': ['nien'], 'bang': {k: v['quaTuc'] for k, v in bt('coThanhQuaTuc', 'coThanhQuaTuc').items()}},
     '"退后一辰见戌为寡" — "孤寡犹嫌于隔角"; thuận với đạo, tu hành; quả độc (tóm tắt).',
     {'coThu': nguon_co_thu('coThanhQuaTuc', '退后一辰见戌为寡'),
      'viet': ['bảng chuẩn phổ biến (25/12/2026) — khớp 4/4'], 'kiemChung': 'cổ thư + nguồn Việt (khớp)'}, None, cap=CAP_K)
them('thienLaDiaVong', 'Thiên La Địa Võng', '天羅地網', 'hung',
     {'kieu': 'chiCap', 'cap': [bt('thienLoaDiaVang', 'thienLoa') + ['Thiên La'], bt('thienLoaDiaVang', 'diaVang') + ['Địa Võng']]},
     '"戌亥为天罗，辰巳为地网" — "男怕天罗，女怕地网"; "人命带此，多主蹇滞" (tóm tắt).',
     {'coThu': nguon_co_thu('thienLoaDiaVang', '然何以戌亥为天罗，辰巳为地网'),
      'viet': ['kaigold.vn "Thiên la, địa võng" (25/12/2026): ghi cặp Thìn↔Tỵ, Tuất↔Hợi — cùng nghĩa với cổ thư'],
      'kiemChung': 'cổ thư + kaigold.vn (khớp)'},
     'Cổ thư chia nặng/nhẹ: 辰人得巳 nặng, 巳人得辰 nhẹ; 戌人得亥 nhẹ, 亥人得戌 nặng. Biến thể theo nạp âm: "火命人有天罗，水土命人有地网".',
     cap=CAP_K)
them('cauGiao', 'Câu Giáo Sát', '勾絞煞', 'hung',
     {'kieu': 'cauGiao'},
     '"勾者，牵连之义；绞者，羁绊之名" — "身若克煞，多心路计巧，主掌刑法之任；煞若克身，主非命而终" (tóm tắt).',
     {'coThu': nguon_co_thu('cauGiao', '阳男阴女，命前三辰为勾'),
      'viet': [], 'kiemChung': 'cổ thư + 3 nguồn Việt (ptm, phongthuysu, lophoctutru) khớp quy tắc và ví dụ'},
     so_voi('Câu Giáo', {'dương nam/âm nữ': {c: CHI[(i + 3) % 12] for i, c in enumerate(CHI)}, 'âm nam/dương nữ': {c: CHI[(i - 3) % 12] for i, c in enumerate(CHI)}},
            {'dương nam/âm nữ': vn_ma('cauGiao', 'namDươngNien_nữÂmNien', 'Câu'), 'âm nam/dương nữ': vn_ma('cauGiao', 'namÂmNien_nữDươngNien', 'Câu')}) + ' (so phần Câu; phần Giảo đối xung — nguồn Việt ghi "Giảo").',
     cap=CAP_K, vn_id='cauGiao')
them('khongVong', 'Lục Giáp Không Vong', '空亡', 'hung',
     {'kieu': 'khongVong', 'bang': chi_don(bt('khongVong', 'khongVongTheoTuan'))},
     '"有是位而无禄，曰空" — "生旺则气度宽大…多意外无心之福，死绝则一生成败飘泊" (tóm tắt).',
     {'coThu': nguon_co_thu('khongVong', '如甲子的遁至酉而十干足，所以无戌亥'),
      'viet': ['kaigold.vn "Lục giác không vọng" (bảng ảnh) — khớp 6/6'], 'kiemChung': 'cổ thư + kaigold.vn + lunar-typescript XUN_KONG (khớp)'}, None, cap=CAP_K)
them('thapAchDaiBai', 'Thập Ác Đại Bại', '十惡大敗', 'hung',
     {'kieu': 'thapAchDaiBai', 'loc': 'locThan'},
     'Ngày mà Lộc của can ngày rơi vào Không Vong — "六甲旬中十个日值禄人空亡"; "犯者未必皆凶，若内有吉神相扶…当为吉论" (tóm tắt).',
     {'coThu': nguon_co_thu('thapAcDaiBai', '甲辰、乙巳'),
      'viet': [], 'kiemChung': 'cổ thư (nguyên văn chép 乙丑 — không thỏa quy tắc, nghi lỗi chép của 己丑; engine tính theo quy tắc) + 3 nguồn Việt khớp 10/10 ngày'},
     so_voi('Thập Ác Đại Bại', {'d': sorted(THAP_AC_DAI_BAI)}, {'d': sorted(vn_ma('thapAcDaiBai', 'Nhật trụ'))}) + ' —口诀 ptm cũng chép "Ất Sửu" (như cổ thư) nhưng danh sách cùng trang và 2 nguồn khác ghi Kỷ Sửu (= kết quả quy tắc).',
     cap=CAP_K, vn_id='thapAcDaiBai')
them('nguyenThan', 'Nguyên Thần', '元辰', 'hung',
     {'kieu': 'nguyenThan'},
     'Khối năm đối xung rồi ±1 tùy dương nam/âm nữ — "大运犯之…" (tóm tắt: hao tổn, lôi kéo vào điều xấu).',
     {'coThu': nguon_co_thu('nguyenThan', '阳男阴女'),
      'viet': [], 'kiemChung': 'cổ thư + 4 nguồn Việt khớp cả 2 bảng (dương nam/âm nữ; âm nam/dương nữ)'},
     so_voi('Nguyên Thần', {'dương nam/âm nữ': {c: CHI[(i + 7) % 12] for i, c in enumerate(CHI)}, 'âm nam/dương nữ': {c: CHI[(i + 5) % 12] for i, c in enumerate(CHI)}},
            {'dương nam/âm nữ': vn_ma('nguyenThan', 'namDươngNien_nữÂmNien_xungSau1'), 'âm nam/dương nữ': vn_ma('nguyenThan', 'namÂmNien_nữDươngNien_xungTruoc1')}) + '. Ảnh 12 phongthuysu ghi "Tuất thấy Tý" (3 nguồn khác: Tỵ — nghi lỗi đánh máy); trang ptm viết trước/sau ngược với ví dụ của chính trang.',
     cap=CAP_K, vn_id='nguyenThan')
them('amDuongXoLec', 'Âm Dương Xô Lệch', '陰陽差錯煞', 'hung',
     {'kieu': 'truTrongDanh', 'danh': bt('cacSatKhacTongLuan', 'amDuongTraiSo')},
     '"女子逢之，公姑寡合…男子逢之，主退外家" — bất hòa với nhà vợ/nhà chồng (tóm tắt).',
     {'coThu': nguon_co_thu('cacSatKhacTongLuan', '阴阳差错煞'),
      'viet': ['kaigold.vn "Ngày âm dương xô lệch" (bảng ảnh, 25/12/2026) ghi Kỷ Mão, Kỷ Dậu — SAI; cổ thư chép 辛卯 辛酉, đã sửa'],
      'kiemChung': 'cổ thư (12 ngày) — nguồn Việt kaigold sai 2 ngày, đã sửa'},
     'Nguồn Việt kaigold.vn (bảng ảnh 25/12/2026) ghi Kỷ Mão, Kỷ Dậu; nguyên văn cổ thư 「丙子、丁丑、戊寅、辛卯、壬辰、癸巳、丙午、丁未、戊申、辛酉、壬戌、癸亥十二日」 → 辛卯 辛酉. Engine theo cổ thư; nghiên cứu 26–27/12/2026 không có mục đối chiếu riêng.',
     cap=CAP_L)
them('batChuyen', 'Bát Chuyên', '八專', 'hung',
     {'kieu': 'truTrongDanh', 'danh': bt('cacSatKhacTongLuan', 'batChuyen')},
     '"八专为淫欲之煞…日上有不正之妻，时上有不正之子" (tóm tắt).',
     {'coThu': nguon_co_thu('cacSatKhacTongLuan', '八专乃甲寅'), 'viet': [], 'kiemChung': 'cổ thư'}, None, cap=CAP_C)
them('cuuXu', 'Cửu Xú', '九丑', 'hung',
     {'kieu': 'truTrongDanh', 'danh': bt('cacSatKhacTongLuan', 'cuuChau')},
     '"九丑为妨害之辰…妇人犯者，主产厄；男犯，多丑不令终" (tóm tắt).',
     {'coThu': nguon_co_thu('cacSatKhacTongLuan', '九丑乃壬子'), 'viet': [], 'kiemChung': 'cổ thư'}, None, cap=CAP_C)
them('coLoanQuaXuoc', 'Cô Loan Quá Xước', '孤鸞寡鵲煞', 'hung',
     {'kieu': 'truTrongDanh', 'danh': bt('cacSatKhacTongLuan', 'coLoanQuaQue')},
     '"男克妻，女克夫" — "时对孤鸾舞一场" (tóm tắt).',
     {'coThu': nguon_co_thu('cacSatKhacTongLuan', '孤鸾寡鹊煞'), 'viet': [], 'kiemChung': 'cổ thư'}, None, cap=CAP_C)
them('amDuongSat', 'Âm Dương Sát', '陰陽煞', 'trung',
     {'kieu': 'truTrongDanhTheoGioi', 'danh': {'nam': ['Bính Tý'], 'nu': ['Mậu Ngọ']}},
     '"男属阳而喜阴，命得丙子旺水为正阴…女属阴而喜阳，命得戊午旺火为正阳…日上遇之，男得美妻，女得美夫。大忌元辰、咸池同宫" (tóm tắt: dòng tình duyên; nam gặp ngày Bính Tý, nữ gặp ngày Mậu Ngọ).',
     {'coThu': nguon_co_thu('cacSatKhacTongLuan', '阴阳煞。女属阴而喜阳'), 'viet': [], 'kiemChung': 'cổ thư (2 ngày, chia theo giới tính)'}, None, cap=CAP_C)
them('tuTySat', 'Tự Võng Sát', '自縊煞', 'hung',
     {'kieu': 'chiTruTraBang', 'tru': ['nien'], 'chiKhiCo': True, 'bang': bt('cacSatKhacTongLuan', 'tuTySat')},
     '"此煞取五行反系处，如戌人巳，巳人戌…" (tóm tắt: u uất, tự làm khổ mình).',
     {'coThu': nguon_co_thu('cacSatKhacTongLuan', '自缢煞'), 'viet': [], 'kiemChung': 'cổ thư'}, None, cap=CAP_C)
them('thienHinhSat', 'Thiên Hình Sát', '天刑煞', 'hung',
     {'kieu': 'chiTruTraBang', 'tru': ['nien'], 'chiKhiCo': True, 'chiKhiCoTru': ['thoi'], 'bang': THIEN_HINH},
     '"此煞取子丑人乙时…取时刑克本命。犯者遭刑有疾" — can của GIỜ theo chi năm.',
     {'coThu': nguon_co_thu('cacSatKhacTongLuan', '天刑煞。此煞取子丑人乙时'), 'viet': [], 'kiemChung': 'cổ thư (đủ 12 chi)'},
     'Nguyên văn chép 「甲人丙时」 giữa 午未 và 酉戌 — theo thứ tự chi phải là 申人 (OCR/giản thể 申→甲); engine điền Thân → Giờ Bính và ghi rõ đây là chỗ suy ra.',
     cap=CAP_C)
them('quaKiemSat', 'Quá Kiếm Sát', '掛劍煞', 'hung',
     {'kieu': 'truBonChi', 'danh': ['Tỵ', 'Dậu', 'Sửu', 'Thân']},
     '"此煞取巳酉丑申四柱纯全者是，或重带巳酉丑亦是…主凶暴杀人，或反为人所杀" — bốn chi Tỵ Dậu Sửu Thân đủ trong tứ trụ.',
     {'coThu': nguon_co_thu('cacSatKhacTongLuan', '挂剑煞。此煞取巳酉丑申四柱纯全者是'), 'viet': [], 'kiemChung': 'cổ thư (chỉ tính thể "四柱纯全"; thể "重带巳酉丑" không lập điều kiện)'},
     None, cap=CAP_C)
them('nhatRam', 'Nhật Nhẫn', '日刃', 'hung',
     {'kieu': 'truTrongDanh', 'danh': bt('duongNhat', 'nhatRam')},
     'Ngày ngồi trên Nhẫn — cùng họ with Dương Nhẫn (bảng nghiên cứu 論羊刃).',
     {'coThu': nguon_co_thu('duongNhat', '故羊刃常居禄前一辰'), 'viet': [], 'kiemChung': 'cổ thư (3 ngày, bảng nghiên cứu 論羊刃)'}, None, cap=CAP_C)
them('kimThan', 'Kim Thần', '金神', 'hung',
     {'kieu': 'truTrongDanh', 'tru': ['thoi'], 'danh': bt('kimThan', 'kimThan_gio')},
     '"金神乃破败之神，要制伏，入火乡为胜；如四柱中更带七杀阳刃，真贵人也" (tóm tắt).',
     {'coThu': nguon_co_thu('kimThan', '夫金神者，止有三时'),
      'viet': [], 'kiemChung': 'cổ thư 《淵海子平》 + 3 nguồn Việt khớp 3/3 cặp can-chi'},
     so_voi('Kim Thần', {'d': bt('kimThan', 'kimThan_gio')}, {'d': vn_ma('kimThan', 'Nhật trụ hoặc giờ')}) + '. Cổ thư: "止有三时" (GIỜ); nguồn Việt: "trụ ngày hoặc trụ giờ đều được" — engine theo cổ thư (chỉ giờ).',
     cap=CAP_K, vn_id='kimThan')
them('duongNhan', 'Dương Nhận', '羊刃', 'hung',
     {'kieu': 'canTraBang', 'tru': ['nhat'], 'bang': bt('duongNhat', 'duongNhatTheoCan')},
     '"羊刃常居禄前一辰" — "言旺越其分，故险"; cương猛, gặp Tuế Vận 并临 thì họa (tóm tắt).',
     {'coThu': nguon_co_thu('duongNhat', '故羊刃常居禄前一辰'),
      'viet': ['kaigold.vn "Kình dương" (bảng ảnh, 25/12/2026) — trường phái Thiệu Vĩ Hoa: can âm lấy Đế Vượng (Ất Dần, Đinh Tỵ, Tân Thân, Quý Hợi), khác cổ thư'],
      'kiemChung': 'cổ thư + ptm khớp 10/10 (Lộc tiền nhất vị); kaigold/Thiệu lệch 4 can âm (Đế Vượng)'},
     hop_chu(so_voi('Dương Nhẫn', bt('duongNhat', 'duongNhatTheoCan'), vn_ma('duongNhan')) + '. Hai trường phái cho can âm: "Lộc tiền nhất vị" (cổ thư, ptm) và "Đế Vượng" (Thiệu Vĩ Hoa/kaigold).',
            'Hai biến thể trong cổ thư: (1) mười can đều có刃 ở Lộc+1 (chương 羊刃); (2) "子平以甲丙戊庚壬五阳干有刃，乙丁己辛癸五阴干无刃" (trường phái Tử Bình). Engine theo (1), dương can là bản chính.'),
     cap=CAP_L, vn_id='duongNhan')
them('tuPhe', 'Tứ Phế', '四廢', 'hung',
     {'kieu': 'thangMuaNgay', 'bang': {c: list(v) for k, v in vn_ma('tuPhe').items() for c in chi_trong(k)}},
     VN_Y('vn_y_tuPhe'),
     {'coThu': None, 'viet': [], 'kiemChung': 'CHỈ nguồn Việt (5 nguồn; cổ thư không có chữ 四廢 với nghĩa thần sát)'},
     None, cap=CAP_V2, vn_id='tuPhe')
them('luuHa', 'Lưu Hà', '流霞', 'hung',
     {'kieu': 'canTraBang', 'tru': ['nhat'], 'chiKhiCo': True, 'bang': dict(vn_ma('luuHa'))},
     VN_Y('vn_y_luuHa'),
     {'coThu': None, 'viet': [], 'kiemChung': 'CHỈ nguồn Việt (1 nguồn: ptm) — cổ thư không có chữ 流霞'},
     None, cap=CAP_V1, vn_id='luuHa')
them('thapLinhNhat', 'Thập Linh Nhật', '十靈日', 'cat',
     {'kieu': 'truTrongDanh', 'danh': list(vn_ma('thapLinhNhat', 'Nhật trụ'))},
     VN_Y('vn_y_thapLinhNhat'),
     {'coThu': None, 'viet': [], 'kiemChung': 'CHỈ nguồn Việt (1 nguồn: ptm)'},
     None, cap=CAP_V1, vn_id='thapLinhNhat')
them('phiDao', 'Phi Đao', '飛刀', 'hung',
     {'kieu': 'canTraBang', 'tru': ['nhat'], 'chiKhiCo': True, 'bang': dict(vn_ma('phiDao'))},
     VN_Y('vn_y_phiDao'),
     {'coThu': None, 'viet': [], 'kiemChung': 'CHỈ nguồn Việt (1 nguồn: ptm) — cổ thư không có chữ 飛刀'},
     None, cap=CAP_V1, vn_id='phiDao')
# ══════════════════════════ CỔ THƯ ĐỢT 2 (27/12/2026) ══════════════════════════
# Các sát dưới đây trích thêm từ 《三命通會》 (nghiên cứu đợt 2: docs/tham-khao/than-sat-co-thu-ghi-chu-dot2.md).
# CHỈ nạp sát có MỎ NEO RÕ. Mỗi bảng được lập THEO CÁNH ĐỘC LẬP: (a) đọc công thức/chữ Hán nguyên văn trong khoQuyet,
# (b) so khớp từng ô với bangTra do bước nghiên cứu phân tích — lệch ô nào dừng ở ô đó (doi_chieu).
# Sat cổ thư có口诀 nhưng mỏ neo mơ hồ (cần hệ 12 cung / không nói rõ cách đếm) KHÔNG nạp — xem `note` cuối file.

HAN_CAN = dict(zip('甲乙丙丁戊己庚辛壬癸', CAN))
HAN_CHI = dict(zip('子丑寅卯辰巳午未申酉戌亥', CHI))
_H_STEMS = '甲乙丙丁戊己庚辛壬癸'
_H_CHIS = '子丑寅卯辰巳午未申酉戌亥'
SO_THANG_HAN = {'正': 1, '一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9, '十': 10, '十一': 11, '十二': 12}


def han_sang_viet(chuoi):
    """Chuỗi chữ Hán chỉ gồm can/chi → tên Việt, vd '庚戌' → 'Canh Tuất'."""
    return ' '.join(HAN_CAN[c] if c in HAN_CAN else HAN_CHI[c] for c in chuoi)


def cat_han(s):
    """Chuỗi Hán trong cặp ngoặc ĐẦU TIÊN của một giá trị bangTra, vd 'Tân Sửu (辛丑)' → '辛丑'."""
    m = re.search(r'[（(]([^）)]*)[）)]', s)
    if not m:
        raise SystemExit(f'LỖI: không có chữ Hán trong ngoặc: {s}')
    return m.group(1).strip()


def cat_giong(s):
    """Giá trị bangTra trước dấu ' (' hoặc ' — ', vd 'Kỷ (己) — nguyên văn viết…' → 'Kỷ'."""
    return re.split(r'\s+[（(—]', s, maxsplit=1)[0].strip()


def doi_chieu(ten, tu_nguyen_van, tu_bang_tra):
    """So bảng lập từ nguyên văn với bangTra của bước nghiên cứu — hai bên phải giống nhau từng ô."""
    if tu_nguyen_van != tu_bang_tra:
        lech = {k: (tu_nguyen_van.get(k), tu_bang_tra.get(k)) for k in set(tu_nguyen_van) | set(tu_bang_tra) if tu_nguyen_van.get(k) != tu_bang_tra.get(k)}
        raise SystemExit(f'LỖI {ten}: bảng lập từ nguyên văn ≠ bangTra — lệch: {lech}')


def bang_theo_nhom(danh_sach_nhom):
    """[(nhóm chi/can dạng chuỗi Việt, giá trị)] → bảng tra từng chi/can riêng."""
    kq = {}
    for nhom, gt in danh_sach_nhom:
        for c in nhom.split(' '):
            kq[c] = gt
    return kq


def _thang_chi(so):
    return CHI[(so + 1) % 12]


# ── 月煞 (Nguyệt Sát): nhóm tam hợp của THÁNG → chi ──
_KQ = trich('nguyetSat', '有月煞，寅午戌月丑')
V_NGUYET_SAT = bang_theo_nhom([(han_sang_viet(m.group(1)), HAN_CHI[m.group(2)]) for m in re.finditer(f'([{_H_CHIS}]{{3}})月([{_H_CHIS}])', _KQ)])
doi_chieu('Nguyệt Sát', V_NGUYET_SAT, bt('nguyetSat', 'nguyetSat_theoThang'))
if len(V_NGUYET_SAT) != 12 or len({v for v in V_NGUYET_SAT.values()}) != 4:
    raise SystemExit('LỖI Nguyệt Sát: nguyên văn không cho đủ 4 nhóm = 12 tháng')
them('nguyetSat', 'Nguyệt Sát', '月煞', 'hung',
     {'kieu': 'thangChiTraBang', 'chiKhiCo': True, 'bang': V_NGUYET_SAT},
     '"有月煞，寅午戌月丑，亥卯未月戌，申子辰月未，巳酉丑月辰" — chi theo nhóm tam hợp của THÁNG sinh (cùng đoạn với 月德/月厌; cổ thư không nói gặp ở trụ nào).',
     {'coThu': nguon_co_thu('nguyetSat', '有月煞，寅午戌月丑') + ' ‖ ' + nguon_co_thu_web('B-nguyetSat-nguHanhMoSat-tamMinhThongHoi-q609', '寅午戌月煞在丑'),
      'viet': [], 'kiemChung': 'cổ thư (bản Wikisource 卷三 + 圖書集成 q.609 「寅午戌月煞在丑」 đồng thuận; bảng lập lại từ nguyên văn khớp bangTra 12/12) + nguồn Việt trạch nhật (bảng theo Trực khớp 12/12; bảng theo chi ngày on cùng trang chỉ khớp 6/12)'},
     hop_chu('Cổ thư KHÔNG nói chi Nguyệt Sát phải gặp ở trụ nào → engine lập khi bất kỳ trụ nào thấy chi đó. Chữ 月煞 ở quyển 8/12 (四庫) nghĩa là "thất sát ở tháng", không phải sát này.',
             'Cổ thư có DỊ BẢN: bản 圖書集成 q.599 chép 「正月丑，二月戌，三月未，四月辰，五月又丑，逆排十二宮」 (= cách "tháng 1 → Sửu, nghịch 4 quý" của bảng trạch nhật thứ hai — chỉ khớp 6/12 với cách tam hợp); 《張果星宗》 lại có bảng tháng → chi khác hệ. Engine theo cách tam hợp (Wikisource 卷三 + q.609 + 選擇紀要).'),
     cap=CAP_L, vn_id='nguyetSat', vn_nhom='ngoai')

# ── 雷霆煞 (Lôi Đình Sát): 「正月起，子顺行六阳位」— tháng 1 → Tý, rồi thuận qua 6 chi dương, mỗi chi 2 tháng ──
_KQ = trich('loiTinhSat', '正月起，子顺行六阳位')
DUONG_CHI = ['Tý', 'Dần', 'Thìn', 'Ngọ', 'Thân', 'Tuất']
V_LOI_DINH = {_thang_chi(t): DUONG_CHI[(t - 1) % 6] for t in range(1, 13)}
doi_chieu('Lôi Đình Sát', V_LOI_DINH, bang_theo_nhom([(re.search(r'[（(]([^）)]+)[）)]', k).group(1), v) for k, v in bt('loiTinhSat', 'theoThang').items()]))
if len(V_LOI_DINH) != 12:
    raise SystemExit('LỖI Lôi Đình Sát: không đủ 12 tháng')
them('loiTinhSat', 'Lôi Đình Sát', '雷霆煞', 'trung',
     {'kieu': 'thangChiTraBang', 'chiKhiCo': True, 'bang': V_LOI_DINH},
     '"正七下加子，二八在寅方，三九居辰上…" / "正月起，子顺行六阳位" — chi theo THÁNG sinh. Gặp Lộc, quý nhân, 吉星 thì tốt (làm đạo luật, hành符); gặp 羊刃、的煞、飛廉 thì hung (tóm tắt).',
     {'coThu': nguon_co_thu('loiTinhSat', '正月起，子顺行六阳位'), 'viet': [], 'kiemChung': 'cổ thư (2 khổ口诀 + lời giải khớp nhau); bảng lập theo công thức khớp bangTra 12/12'},
     'Cổ thư KHÔNG nói chi Lôi Đình phải gặp ở trụ nào → engine lập khi bất kỳ trụ nào thấy chi đó. Tính chất phụ thuộc sao đi kèm (cát/hung) nên xếp "trung".',
     cap=CAP_C)

# ── 天屠煞 (Thiên Đồ Sát): cặp chi NGÀY × chi GIỜ, 10 cặp; 2 cặp Tý–Ngọ và Ngọ–Tý bị loại ──
_KQ = trich('thienDoSat', '天屠煞。此煞除子日午时')
V_THIEN_DO = {HAN_CHI[m.group(1)]: HAN_CHI[m.group(2)] for m in re.finditer(f'([{_H_CHIS}])日([{_H_CHIS}])时', _KQ)}
if '丑曰日亥时' not in _KQ or V_THIEN_DO.get('Tý') != 'Ngọ' or V_THIEN_DO.get('Ngọ') != 'Tý':
    raise SystemExit('LỖI Thiên Đồ Sát: nguyên văn không như đã đọc (「丑曰日亥时」/ hai cặp bị loại)')
del V_THIEN_DO['Tý'], V_THIEN_DO['Ngọ']  # 「除子日午时，午日子时外」— hai cặp này bị cổ thư loại
V_THIEN_DO['Sửu'] = 'Hợi'  # 「丑曰日亥时」— chữ thừa/nhầm; theo song song 11 cặp kế tiếp = ngày Sửu – giờ Hợi  # 「丑曰日亥时」— chữ thừa/nhầm trong nguyên văn; theo song song 11 cặp kế tiếp = ngày Sửu – giờ Hợi
BT_THIEN_DO = {k: cat_giong(v).replace('giờ ', '') for k, v in bt('thienDoSat', 'ngay_gio').items() if not v.startswith('LOẠI')}
doi_chieu('Thiên Đồ Sát', V_THIEN_DO, BT_THIEN_DO)
if len(V_THIEN_DO) != 10 or {'Tý', 'Ngọ'} & set(V_THIEN_DO):
    raise SystemExit('LỖI Thiên Đồ Sát: phải có đúng 10 cặp, không có ngày Tý/Ngọ')
them('thienDoSat', 'Thiên Đồ Sát', '天屠煞', 'hung',
     {'kieu': 'ngayChiGioChi', 'bang': {k: [v] for k, v in V_THIEN_DO.items()}},
     '"此煞除子日午时，午日子时外，自余丑曰日亥时，亥日丑时，寅日戌时…" — 10 cặp ngày–giờ; "君子犯者，主异疾…小人折损肢体。重犯者，主徒配" (tóm tắt).',
     {'coThu': nguon_co_thu('thienDoSat', '天屠煞。此煞除子日午时') + ' ‖ ' + nguon_co_thu_web('B-thienDo-nguHanhTinhKy', '午時'), 'viet': [],
      'kiemChung': 'cổ thư (10 cặp nêu thẳng; bảng lập lại từ nguyên văn khớp bangTra 10/10; 《五行精紀》q.23 chép cùng một câu)'},
     'Nguyên văn chép 「丑曰日亥时」 (có chữ thừa/nhầm) — engine hiểu là ngày Sửu – giờ Hợi theo song song với 11 cặp kế tiếp và ghi rõ đây là chỗ suy ra. Hai cặp Tý–Ngọ, Ngọ–Tý bị cổ thư loại («除…外»).',
     cap=CAP_C)

# ── 戟锋煞 (Kích Phong Sát): tháng → CAN; can ấy phải đứng ở CẢ ngày lẫn giờ ──
_KQ = trich('cachPhongSat', '正月起甲，二月乙')
V_KICH_PHONG = {}
_m1 = re.search(f'正月起([{_H_STEMS}])', _KQ)  # tháng 1 viết riêng: 「正月起甲」
if not _m1:
    raise SystemExit('LỖI Kích Phong Sát: không đọc được 「正月起X」')
V_KICH_PHONG['Dần'] = HAN_CAN[_m1.group(1)]
for m in re.finditer(f'(正|十一|十二|[二三四五六七八九十])月([{_H_STEMS}巳])', _KQ):
    V_KICH_PHONG[_thang_chi(SO_THANG_HAN[m.group(1)])] = HAN_CAN.get(m.group(2), 'Kỷ' if m.group(2) == '巳' else None)
if len(V_KICH_PHONG) != 12 or any(v is None for v in V_KICH_PHONG.values()):
    raise SystemExit(f'LỖI Kích Phong Sát: không đọc đủ 12 tháng: {V_KICH_PHONG}')
doi_chieu('Kích Phong Sát', V_KICH_PHONG, {re.search(r'[（(]([^）)]+)[）)]', k).group(1): cat_giong(v) for k, v in bt('cachPhongSat', 'theoThang').items()})
them('cachPhongSat', 'Kích Phong Sát', '戟锋煞', 'hung',
     {'kieu': 'thangCanDem', 'tru': ['nhat', 'thoi'], 'soLanToiThieu': 2, 'bang': V_KICH_PHONG},
     '"正月起甲，二月乙…逐月旺干加临，日时带两重者，凶；更与悬针相见，主决配伤残" — can của tháng sinh đứng ở CẢ can ngày lẫn can giờ thì phạm.',
     {'coThu': nguon_co_thu('cachPhongSat', '逐月旺干加临，日时带两重者'), 'viet': [], 'kiemChung': 'cổ thư (đủ 12 tháng; bảng lập lại từ nguyên văn khớp bangTra 12/12 — tháng 12 theo cách đọc của bước nghiên cứu)'},
     hop_chu('Tháng 12 nguyên văn chép 「十二月巳」 — 巳 là chi, không phải can; 10 can trong口诀 thiếu đúng 己 và 未 (tháng 6) đã là 己 → bước nghiên cứu đọc là Kỷ, engine theo và ghi rõ đây là chỗ suy ra. 「悬针煞」 không có định nghĩa trên đĩa nên điều kiện kèm theo không tính.',
             '《五行精紀》q.23 chép cùng口诀 nhưng khác ở 3 tháng: 「三月戊甲 … 八月甲辛 … 九月戊甲」 (thêm 甲 ở tháng 3/9, tháng 8 甲 rồi 辛) — engine theo 《三命通會》 (tháng 3/9 chỉ 戊, tháng 8 chỉ 辛).'),
     cap=CAP_L, vn_id='kichPhongSat', vn_nhom='ngoai')

# ── 宅墓煞 (Trạch Mộ Sát): 「命前五辰为灾，命后五辰为墓」 — neo = chi NĂM (四庫全書 q.11 có ví dụ: 甲申人宅舍在丑) ──
_KQ = trich('achMoSat', '宅墓煞。命前五辰为灾，命后五辰为墓')
BT_ACH_MO = bt('achMoSat', 'achMo_theoChiNam')
for i, c in enumerate(CHI):
    if BT_ACH_MO[c][next(k for k in BT_ACH_MO[c] if '+5' in k)] != CHI[(i + 5) % 12] or BT_ACH_MO[c][next(k for k in BT_ACH_MO[c] if '−5' in k)] != CHI[(i - 5) % 12]:
        raise SystemExit(f'LỖI Trạch Mộ Sát: bangTra lệch công thức ±5 ở chi {c}')
them('achMoSat', 'Trạch Mộ Sát', '宅墓煞', 'hung',
     {'kieu': 'chiNamKhoangCach', 'chiKhiCo': True,
      'viTri': [{'khoangCach': 5, 'nhan': 'Trạch (宅, 「命前五辰」)'}, {'khoangCach': -5, 'nhan': 'Mộ (墓, 「命后五辰」)'}]},
     '"宅墓煞。命前五辰为灾，命后五辰为墓，怕宅墓受岁劫等煞来破本命之灾。主呻吟" — hai vị trí tính từ chi năm; hại phát khi có sát khác (tuế, kiếp…) đến phá.',
     {'coThu': nguon_co_thu('achMoSat', '命前五辰为灾，命后五辰为墓') + ' ‖ ' + nguon_co_thu_web('B-trachMo-nguHanhTinhKy-q33', '命前五辰為宅') + ' ‖ 《三命通會 (四庫全書本)》卷11 — zh.wikisource "三命通會 (四庫全書本)/卷11" revid 761705: 「命前五辰為宅命後五辰為墓煞刼煞灾煞歲煞也」; ví dụ 「假令甲申人宅舎在丑」',
      'viet': [], 'kiemChung': 'cổ thư (bản giản thể q.3 + 四庫全書 q.10/q.11 có ví dụ + 《五行精紀》q.33 cùng công thức); công thức ±5 khớp bangTra 12/12'},
     hop_chu('Bản giản thể viết 「为灾」, bản 四庫全書 viết 「為宅」 → 「灾」 là chỗ chép hỏng của 「宅」; engine dùng tên Trạch (宅). Engine chỉ cho biết hai vị trí Trạch/Mộ đang có chi nào trong lá số — điều kiện "bị sát đến phá" (không có bảng) không tính.',
             'Biến thể theo ÂM/DƯƠNG mạng: 《玉照神應真經》註 (圖書集成 q.565) 「陽命前五辰為宅，後五辰為墓，陰命前五辰為墓，後五辰為宅」 — âm mạng đảo Trạch/Mộ; engine không phân âm dương (theo 《三命通會》/《五行精紀》 không phân).'),
     cap=CAP_C)

# ── 破煞 (Phá Sát): hai chi của 4 cặp tương phá cùng có mặt; 寅申巳亥 bị loại ──
_KQ = trich('phaSat', '此煞，卯与午，丑与辰')
CAP_PHA = [[HAN_CHI[m.group(1)], HAN_CHI[m.group(2)]] for m in re.finditer(f'([{_H_CHIS}])与([{_H_CHIS}])', _KQ)]
doi_chieu('Phá Sát', {tuple(c): True for c in CAP_PHA}, {tuple(han_sang_viet(cat_han(x)) for x in c): True for c in bt('phaSat', 'cacCap')})
if len(CAP_PHA) != 4:
    raise SystemExit('LỖI Phá Sát: phải có 4 cặp')
them('phaSat', 'Phá Sát', '破煞', 'hung',
     {'kieu': 'chiCap', 'cap': [[a, b, 'tương phá'] for a, b in CAP_PHA]},
     '"此煞，卯与午，丑与辰，子与酉，未与戌，皆相破。惟寅申巳亥原破，却三合，故不取，犯者主少年灾滞，财产耗散" — hai chi của một cặp cùng xuất hiện trong tứ trụ.',
     {'coThu': nguon_co_thu('phaSat', '此煞，卯与午，丑与辰') + ' ‖ ' + nguon_co_thu_web('B-phaSat-nguHanhTinhKy', '卯与午'),
      'viet': [], 'kiemChung': 'cổ thư (《三命通會》 + 《五行精紀》q.23 cùng 4 cặp; bảng lập lại từ nguyên văn khớp bangTra 4/4) + nguồn Việt (bản dịch 《五行精紀》 khớp 4/4 cặp)'},
     'Khác bảng tương phá thông thường: cổ thư loại hẳn 4 chi 寅申巳亥 («原破，却三合，故不取»). 四庫全書 q.12 dòng 24-25 nêu 「酉破卯卯破午» — cặp 酉–卯 không có trong bảng này; hai đoạn không nhất quán, engine theo bảng 4 cặp.',
     cap=CAP_K, vn_id='phaSat', vn_nhom='ngoai')

# ── 类财煞 / 幽微煞 (Loại Tài Sát): nhóm chi NĂM → gặp can ──
_KQ = trich('loaiTaiSat', '有类财煞，寅午戌人见乙庚')
V_LOAI_TAI = {han_sang_viet(m.group(1)): han_sang_viet(m.group(2)).split(' ') for m in re.finditer(f'([{_H_CHIS}]{{3}})人见([{_H_STEMS}]+)', _KQ)}
if len(V_LOAI_TAI) != 4 or V_LOAI_TAI['Hợi Mão Mùi'] != ['Giáp'] or any(len(v) != 2 for k, v in V_LOAI_TAI.items() if k != 'Hợi Mão Mùi'):
    raise SystemExit(f'LỖI Loại Tài Sát: {V_LOAI_TAI}')
them('loaiTaiSat', 'Loại Tài Sát (U Vi Sát)', '类财煞 幽微煞', 'cat',
     {'kieu': 'chiTheoBo', 'bo': 'tamHop', 'tru': ['nien'], 'chiKhiCo': True, 'bang': V_LOAI_TAI},
     '"有类财煞，寅午戌人见乙庚，巳酉丑人见丁壬，申子辰人见戊癸，亥卯未人见甲号，一名幽微煞，主名利并行" — người thuộc nhóm chi năm gặp các can tương ứng (cát, chủ danh lợi).',
     {'coThu': nguon_co_thu('loaiTaiSat', '有类财煞，寅午戌人见乙庚'), 'viet': [], 'kiemChung': 'cổ thư (3 nhóm nêu đủ cặp can; nhóm thứ 4 nguyên văn hỏng chữ — xem bienThe)'},
     'Nhóm 亥卯未 nguyên văn chép 「见甲号」 — 「号」 không phải can; 3 nhóm kia đều là cặp ngũ hợp (乙庚/丁壬/戊癸) nên nhiều khả năng là lỗi chép của 己. Engine CHỈ nạp Giáp (chữ chắc chắn), không tự điền Kỷ. Cổ thư không nói gặp ở trụ nào và không nói cần cả hai can hay một → engine lập khi thấy bất kỳ can nào trong danh sách.',
     cap=CAP_C)

# ── 财会煞 (Tài Hội Sát): nhóm chi NĂM → gặp cặp can-chi ──
_KQ = trich('taiHoiSat', '有财会煞，寅午戌人见辛丑')
V_TAI_HOI = {han_sang_viet(m.group(1)): [han_sang_viet(m.group(2))] for m in re.finditer(f'([{_H_CHIS}]{{3}})人见([{_H_STEMS}][{_H_CHIS}])', _KQ)}
doi_chieu('Tài Hội Sát', V_TAI_HOI, {k: [cat_giong(v)] for k, v in bt('taiHoiSat', 'taiHoi_theoChiNam').items()})
if len(V_TAI_HOI) != 4:
    raise SystemExit('LỖI Tài Hội Sát: không đủ 12 chi')
them('taiHoiSat', 'Tài Hội Sát', '财会煞', 'trung',
     {'kieu': 'chiTheoBo', 'bo': 'tamHop', 'tru': ['nien'], 'chiKhiCo': True, 'bang': V_TAI_HOI},
     '"有财会煞，寅午戌人见辛丑，巳酉丑人见乙未，申子辰人见丙戌，亥卯未人见戊辰，此妻财聚会之神，遇者主富足及有美妻横财，却防妻人毒药害命" (tóm tắt).',
     {'coThu': nguon_co_thu('taiHoiSat', '有财会煞，寅午戌人见辛丑'), 'viet': [], 'kiemChung': 'cổ thư (4 cặp nêu thẳng; bảng lập lại từ nguyên văn khớp bangTra 4/4)'},
     'Cổ thư không nói cặp can-chi gặp ở trụ nào → engine lập khi bất kỳ trụ nào là cặp đó. Vừa chủ phú túc vừa có lời đề phòng nên xếp "trung". Nằm ở quyển 6 「偏正财合论」, không phải chương thần sát.',
     cap=CAP_C)

# ── 又有一种旌钺煞 (Tân Việt Sát, loại 2): nhóm ba chi kề nhau của NĂM → gặp cặp can-chi ──
_KQ = trich('cuongVietSatLoai2', '又有一种旌钺煞，寅卯辰人见癸酉')
V_TAN_VIET_2 = {han_sang_viet(m.group(1)): [han_sang_viet(m.group(2))] for m in re.finditer(f'([{_H_CHIS}]{{3}})人见([{_H_STEMS}][{_H_CHIS}])', _KQ)}
doi_chieu('Tân Việt Sát loại 2', V_TAN_VIET_2, {k: [cat_giong(v)] for k, v in bt('cuongVietSatLoai2', 'cuongVietLoai2_theoChiNam').items()})
if len(V_TAN_VIET_2) != 4:
    raise SystemExit('LỖI Tân Việt Sát loại 2: không đủ 12 chi')
them('cuongVietSatLoai2', 'Tân Việt Sát (loại 2 — theo chi năm)', '旌钺煞', 'hung',
     {'kieu': 'chiTheoBo', 'bo': 'bonMua', 'tru': ['nien'], 'chiKhiCo': True, 'bang': V_TAN_VIET_2},
     '"又有一种旌钺煞，寅卯辰人见癸酉，巳午未人见癸卯，申酉戌人见戊子，亥子丑人见戊午，乃四时专主诛戮之神，庶人主徒配；克本命，主恶死" (tóm tắt: hung, về hình phạt).',
     {'coThu': nguon_co_thu('cuongVietSatLoai2', '又有一种旌钺煞，寅卯辰人见癸酉') + ' ‖ ' + nguon_co_thu_web('B-thienHy-tanDuc-tanViet-tamMinhThongHoi-quan3-wikisource', '寅卯辰人见癸酉'),
      'viet': [], 'kiemChung': 'cổ thư (Wikisource 卷三 + 圖書集成 q.599 cùng 4 cặp; bảng lập lại từ nguyên văn khớp bangTra 4/4) + nguồn Việt (bản dịch 《五行精紀》 khớp 4/4 nhóm)'},
     hop_chu('Cùng tên 旌钺煞 nhưng KHÁC loại 1 (loại 1: nhóm chi → chi GIỜ, mỏ neo tháng hay năm chưa rõ — không nạp). Cổ thư không nói gặp ở trụ nào → engine lập khi bất kỳ trụ nào là cặp đó.',
             'Biến thể 「又，寅午戌见辛，亥卯未见己，申子辰见丁，巳酉丑见乙，亦谓之旌德」 chính là bảng NGUYỆT ĐỨC HỢP theo tháng (丙辛/甲己/壬丁/庚乙) — trùng sát nguyetDucHop đã có, không lập riêng.'),
     cap=CAP_K, vn_id='tanVietSat', vn_nhom='ngoai')

# ── 三公煞 (Tam Công Sát): nhóm tam hợp của NĂM → gặp cặp can-chi ──
_KQ = trich('tamCongSat', '又有一种三公煞，寅午戌人壬子')
V_TAM_CONG = {han_sang_viet(m.group(1)): [han_sang_viet(m.group(2))] for m in re.finditer(f'([{_H_CHIS}]{{3}})人([{_H_STEMS}][{_H_CHIS}])', _KQ)}
doi_chieu('Tam Công Sát', V_TAM_CONG, {k: [cat_giong(v)] for k, v in bt('tamCongSat', 'tamCongSat_theoChiNam').items()})
if len(V_TAM_CONG) != 4:
    raise SystemExit('LỖI Tam Công Sát: không đủ 12 chi')
them('tamCongSat', 'Tam Công Sát', '三公煞', 'trung',
     {'kieu': 'chiTheoBo', 'bo': 'tamHop', 'tru': ['nien'], 'chiKhiCo': True, 'bang': V_TAM_CONG},
     '"又有一种三公煞，寅午戌人壬子，巳酉丑人丙午，申子辰人乙卯，亥卯未人辛酉，乃坐四方专气来克生年，为五行毒气，庶人犯之，主非横恶死。若旌钺更与三公煞会同一位，主殊贵" (tóm tắt).',
     {'coThu': nguon_co_thu('tamCongSat', '又有一种三公煞，寅午戌人壬子'), 'viet': [], 'kiemChung': 'cổ thư (đã nói thẳng 「来克生年」 = neo chi năm; 4 cặp nêu thẳng, khớp bangTra 4/4)'},
     'Cổ thư không nói cặp can-chi gặp ở trụ nào → engine lập khi bất kỳ trụ nào là cặp đó. Hung với người thường nhưng «若旌钺更与三公煞会同一位，主殊贵» → xếp "trung".',
     cap=CAP_C)

# ── 库头鬼 / 轩车煞 (Kho Đầu Quỷ): CAN NĂM → cặp「见」(chính vị) và cặp「忌」(phạm kỵ) ──
_KQ = trich('khoDauQuy', '有库头鬼，乃甲乙人见辛未，忌丁巳')
V_KHO_DAU_QUY = {}
for m in re.finditer(f'([{_H_STEMS}]{{2}})人见([{_H_STEMS}][{_H_CHIS}])，忌([{_H_STEMS}][{_H_CHIS}])', _KQ):
    for c in han_sang_viet(m.group(1)).split(' '):
        V_KHO_DAU_QUY[c] = [han_sang_viet(m.group(2)), han_sang_viet(m.group(3))]
BT_KDQ = {c: [han_sang_viet(cat_han(v['thấy'])), han_sang_viet(cat_han(v['忌']))] for k, v in bt('khoDauQuy', 'khoDauQuy_theoCanNam').items() for c in k.split(', ')}
doi_chieu('Kho Đầu Quỷ', V_KHO_DAU_QUY, BT_KDQ)
if len(V_KHO_DAU_QUY) != 10:
    raise SystemExit('LỖI Kho Đầu Quỷ: không đủ 10 can')
_NHAN_KDQ = {x: 'chính vị (見)' for v in V_KHO_DAU_QUY.values() for x in v[:1]}
_NHAN_KDQ.update({x: 'phạm kỵ (忌) — 「主车破辆，马折足」' for v in V_KHO_DAU_QUY.values() for x in v[1:]})
them('khoDauQuy', 'Kho Đầu Quỷ (Hiên Xa Sát)', '库头鬼 轩车煞', 'trung',
     {'kieu': 'canTraBang', 'tru': ['nien'], 'chiKhiCo': True, 'bang': V_KHO_DAU_QUY, 'nhanTheoKetQua': _NHAN_KDQ},
     '"有库头鬼，乃甲乙人见辛未，忌丁巳；…一名轩车煞，若犯所忌，主车破辆，马折足，妇人疾厄，常人致盗。《神白经》云：生日犯之得用，若遇时不犯忌，多主富贵" (tóm tắt).',
     {'coThu': nguon_co_thu('khoDauQuy', '有库头鬼，乃甲乙人见辛未，忌丁巳'), 'viet': [], 'kiemChung': 'cổ thư (5 nhóm × 2 cặp nêu thẳng; bảng lập lại từ nguyên văn khớp bangTra 10/10 can)'},
     'Mỗi dòng kết quả ghi rõ là «chính vị» (cặp 見) hay «phạm kỵ» (cặp 忌). Cổ thư không nói hai cặp ở trụ nào; 《神白经》 nhắc 「生日」「遇时» → nghiêng về ngày/giờ nhưng không chắc → engine lập khi bất kỳ trụ nào.',
     cap=CAP_C)

# ── 库头财 (Kho Đầu Tài): CAN NĂM → cặp can-chi (kèm theo, chủ chức lương — không phải sát) ──
_KQ = trich('khoDauQuy', '有库头财，乃甲乙人己未')
V_KHO_DAU_TAI = {}
for m in re.finditer(f'([{_H_STEMS}]{{2}})人([{_H_STEMS}][{_H_CHIS}])', _KQ.split('有库头财')[1]):
    for c in han_sang_viet(m.group(1)).split(' '):
        V_KHO_DAU_TAI[c] = [han_sang_viet(m.group(2))]
BT_KDT = {c: [han_sang_viet(cat_han(v))] for k, v in bt('khoDauQuy', 'khoDauTai_theoCanNam').items() for c in k.split(', ')}
doi_chieu('Kho Đầu Tài', V_KHO_DAU_TAI, BT_KDT)
if len(V_KHO_DAU_TAI) != 10:
    raise SystemExit('LỖI Kho Đầu Tài: không đủ 10 can')
them('khoDauTai', 'Kho Đầu Tài', '库头财', 'cat',
     {'kieu': 'canTraBang', 'tru': ['nien'], 'chiKhiCo': True, 'bang': V_KHO_DAU_TAI},
     '"有库头财，乃甲乙人己未，丙丁人庚戌，戊己人壬辰，庚辛人乙丑，壬癸人丙辰，君子多主钱谷之任，常人家业从容，即透出财官论也" (cát).',
     {'coThu': nguon_co_thu('khoDauQuy', '有库头财，乃甲乙人己未'), 'viet': [], 'kiemChung': 'cổ thư (5 cặp nêu thẳng; bảng lập lại từ nguyên văn khớp bangTra 10/10 can)'},
     'Cổ thư không nói cặp này ở trụ nào → engine lập khi bất kỳ trụ nào là cặp đó.',
     cap=CAP_C)

# ── 墓煞 (Mộ Sát): CAN NGÀY → hai cặp can-chi (七煞入墓) ──
_KQ = trich('moSat', '如甲日见庚戌、庚辰')
V_MO_SAT = {}
for m in re.finditer(f'([{_H_STEMS}])日见([{_H_STEMS}][{_H_CHIS}])、([{_H_STEMS}][{_H_CHIS}])', _KQ):
    V_MO_SAT[HAN_CAN[m.group(1)]] = [han_sang_viet(m.group(2)), han_sang_viet(m.group(3))]
BT_MO = {re.sub(r'[（(].*$', '', k).strip(): [han_sang_viet(cat_han(x)) for x in v] for k, v in bt('moSat', 'moSat_theoCanNgay').items()}
doi_chieu('Mộ Sát', V_MO_SAT, BT_MO)
if len(V_MO_SAT) != 10:
    raise SystemExit('LỖI Mộ Sát: không đủ 10 can ngày')
them('moSat', 'Mộ Sát', '墓煞', 'hung',
     {'kieu': 'canTraBang', 'tru': ['nhat'], 'chiKhiCo': True, 'bang': V_MO_SAT},
     '"墓中逢鬼要知之，夹煞持丘骨肉离…如甲日见庚戌、庚辰，乙日见辛丑、辛未…此谓七煞入墓" — theo CAN NGÀY, gặp hai cặp can-chi tương ứng (hung).',
     {'coThu': nguon_co_thu('moSat', '如甲日见庚戌、庚辰'), 'viet': [], 'kiemChung': 'cổ thư (10 can × 2 cặp nêu thẳng; bảng lập lại từ nguyên văn khớp bangTra 10/10)'},
     'Cổ thư không nói hai cặp gặp ở trụ nào → engine lập khi bất kỳ trụ nào (kể cả chính ngày) là cặp đó. Biến thể 「或曰：煞非止七煞，乃羊刃、亡、劫…夹藏墓中» không tính.',
     cap=CAP_C)

# ── 攀鞍 (Phan An): 「馬前一辰為攀鞍」 tính từ 驛馬 của nhóm chi NĂM ──
_KQ = trich('phanAn', '馬前一辰為攀鞍')
if '馬前一辰為攀鞍' not in _KQ or '馬後一辰為鞭策' not in _KQ:
    raise SystemExit('LỖI Phan An: nguyên văn không đủ hai vế')
_MA = bt('dichMa', 'dichMaTheoNhomChi')
V_PHAN_AN = {k: [CHI[(CHI.index(ma) + 1) % 12]] for k, ma in _MA.items()}
doi_chieu('Phan An', V_PHAN_AN, {k: [next(v for kk, v in vv.items() if 'TRƯỚC' in kk)] for k, vv in bt('phanAn', 'phanAn_theoNhomChi').items()})
if len(V_PHAN_AN) != 4:
    raise SystemExit('LỖI Phan An: không đủ 12 chi')
them('phanAn', 'Phan An', '攀鞍', 'cat',
     {'kieu': 'chiTheoBo', 'bo': 'tamHop', 'tru': ['nien'], 'chiKhiCo': True, 'bang': V_PHAN_AN},
     '"或曰馬前一辰為攀鞍，馬後一辰為鞭策。攀鞍有位與天元帶合者人得之貴也" — một chi TRƯỚC 驛馬 của nhóm chi năm (cát, chủ quý hiển; cần thêm «加臨吉將» mới luận).',
     {'coThu': nguon_co_thu('phanAn', '馬前一辰為攀鞍') + ' ‖ 《三命通會》卷三 論驛馬 — zh.wikisource "三命通會/卷三" revid 2184219: 「马前一辰为御，后一辰为策。」',
      'viet': [], 'kiemChung': 'cổ thư 四庫全書 q.11 (có ví dụ 癸酉生…庚子時: 馬=亥, 攀鞍=子) + q.3 (tên 御/策); vị trí = 驛馬+1 khớp bangTra 4/4 nhóm'},
     'Quyển 3 (giản thể) gọi hai vị trí này là 御 (trước ngựa) / 策 (sau ngựa); 四庫全書 q.11 gọi 攀鞍 / 鞭策 — engine dùng tên 攀鞍; vị trí 鞭策 (驛馬 −1) không lập thành sat riêng vì cổ thư không nói tính chất.',
     cap=CAP_C)

# ── 天火煞 (Thiên Hỏa Sát): 「寅午戌全而天干有丙丁五位中全不见水者是，有水则非」 ──
_KQ = trich('thienHoaSat', '此煞取寅午戌全而天干有丙丁五位中全不见水者')
them('thienHoaSat', 'Thiên Hỏa Sát', '天火煞', 'hung',
     {'kieu': 'toHop', 'chiDu': ['Dần', 'Ngọ', 'Tuất'], 'canCo': ['Bính', 'Đinh'],
      'khongCo': ['Nhâm', 'Quý', 'Tý', 'Hợi']},
     '"此煞取寅午戌全而天干有丙丁五位中全不见水者是，有水则非。若年运至火气生旺处，当防火灾" — đủ 3 chi Dần Ngọ Tuất, thiên can có Bính/Đinh, và KHÔNG có hành Thủy.',
     {'coThu': nguon_co_thu('thienHoaSat', '此煞取寅午戌全而天干有丙丁五位中全不见水者') + ' ‖ ' + nguon_co_thu_web('B-thuyNich-quaiKiem-thienHoa-nguHanhTinhKy', '不见丙丁犹自可'),
      'viet': [], 'kiemChung': 'cổ thư (《三命通會》 điều kiện nêu thẳng; 《五行精紀》q.23 có bài thơ cùng tên nhưng đọc khác ở điều kiện can — xem bienThe); nguồn Việt chỉ có bảng CHỌN NGÀY (tháng → chi ngày), không có bảng tứ trụ'},
     hop_chu('Hai chỗ cổ thư không nói rõ, engine chọn cách đọc hẹp và ghi ở đây: (1) 「五位» trong sách này = 年、月、日、时、胎 (có trụ THAI) — engine chỉ xét 4 trụ vì trụ thai của engine đang là phép chưa có nguồn cổ thư; (2) 「不见水» không nói can hay chi → engine xét cả can Nhâm/Quý lẫn chi Tý/Hợi. Ví dụ của tác giả (có 癸 ở can tháng nhưng 癸 bị hóa hỏa lúc đi vận) cho thấy cổ thư xét theo ngũ hành HÓA — engine không xét hóa.',
             '《五行精紀》q.23 「寅午戌全号天火，不见丙丁犹自可，五位都无一水神」 đọc KHÁC ở điều kiện can: «không thấy 丙丁 thì vẫn còn được» (tức có 丙丁 mới xấu) và «năm vị đều không có một nước» — engine theo 《三命通會》 (cần có 丙丁 hoặc Đinh ở thiên can). Nguồn Việt (2 trang ptm + lichngaytot) đều là bảng trạch nhật tháng → chi ngày, khác phép tứ trụ, không dùng.'),
     cap=CAP_C)

# ── 大耗 / 小耗 (Đại Hao / Tiểu Hao) — định nghĩa (A): sat của vòng 12 Thái Tuế; Đại Hao = chi năm +6, Tiểu Hao = chi năm +5 ──
# Cổ thư trên web (đợt 2 nguồn Việt, khóa coThuTuWeb): 《神峰通考》流年星耀 「六是死符小耗攻，七是栏杆并大耗」 (Thái Tuế = 1 → +5 / +6);
# 《張果星宗》q.568 「太歲第六位為小耗，第七宮為大耗」; 《五行精紀》q.28 (洞微經: …死符 大耗… = +6).
# Dị bản: 《五行精紀》q.33 「常以太歲前五辰為大耗，六辰為小耗」 (đảo +5/+6).
_CO_THU_HAO = ' ‖ '.join([nguon_co_thu_web('A9-thanPhongThongKhao-liuNienTinhDao', '六是死符小耗攻'),
                        nguon_co_thu_web('A9-zhangGuoXingZong-q568', '第七宮為'),
                        nguon_co_thu_web('A9-nguHanhTinhKy-q28-thaiTue12Sat', '死符大耗')])
_DI_BAN_HAO = nguon_co_thu_web('A9-nguHanhTinhKy-q33-vanNhapDaiTieuHao', '太歲前五辰為大耗')
V_DAI_HAO = {c: [CHI[(CHI.index(c) + 6) % 12]] for c in CHI}
V_TIEU_HAO = {c: [CHI[(CHI.index(c) + 5) % 12]] for c in CHI}


def _vn_theo_chi_nam(eid, khoa, bang_engine):
    """Nguồn Việt của định nghĩa theo CHI NĂM (bảng `khoa` của mục eid) — so máy với bảng engine; trả (ds nguồn ptm/vugioi, đã so được hay không)."""
    bang = vn_ma(eid, khoa)
    if bang is None:
        return [], False
    doi_chieu(f'{eid} ({khoa})', bang_engine, {c: [v] for c, v in bang.items()})
    return [f"{n['ten']} ({host(n['url'])})" for n in vn_muc(eid)['nguon'] if host(n['url']) in ('phongthuytuongminh.com', 'vugioi.com')], True


_VN_DAI_HAO, _SO_DAI_HAO = _vn_theo_chi_nam('daiHao', 'A_chiNam_PhaToai_ptm', V_DAI_HAO)
_VN_TIEU_HAO, _SO_TIEU_HAO = _vn_theo_chi_nam('tieuHao', 'A_chiNam_ptm', V_TIEU_HAO)
_LECH_HAO = ('Nguồn Việt có 4 định nghĩa (A: theo chi năm +6/+5 — ptm bát tự, bảng trạch nhật ptm và tổng hợp trạch nhật gọi cùng vị trí là Tuế Phá / Tử Phù, 4 nguồn vòng Thái Tuế Tử Vi; '
             'B: bảng chọn ngày hệ khác ở lichngaytot; C: "Đại Hao = Nguyên Thần" ở 2 trang; D: cổ thư đảo) — engine chọn (A) vì đông đồng thuận nhất ở cả cổ thư lẫn nguồn Việt '
             'và khớp vị trí Tuế Phá / Tử Phù của vòng 12 Thái Tuế. Cổ thư KHÔNG nói thấy ở trụ nào → engine lập khi bất kỳ trụ nào thấy chi đó.')
them('daiHao', 'Đại Hao', '大耗', 'hung',
     {'kieu': 'chiNamKhoangCach', 'chiKhiCo': True, 'viTri': [{'khoangCach': 6, 'nhan': 'Đại Hao (= vị trí Tuế Phá của vòng 12 Thái Tuế)'}]},
     '"六是死符小耗攻，七是栏杆并大耗" / "太歲第六位為小耗，第七宮為大耗" — Đại Hao ở cung thứ 7 tính từ Thái Tuế (= chi năm +6, xung chi tuổi); "大耗資財有損傷" (hao tán tài).',
     {'coThu': _CO_THU_HAO, 'viet': _VN_DAI_HAO,
      'kiemChung': ('cổ thư web (3 văn bản đồng thuận +6; 1 văn bản đảo) + nguồn Việt theo chi năm (khớp 12/12)' if _SO_DAI_HAO else 'cổ thư web (3 văn bản đồng thuận +6; 1 văn bản đảo)')},
     hop_chu(f'Dị bản cổ thư: {_DI_BAN_HAO}', _LECH_HAO),
     cap=CAP_L if _SO_DAI_HAO else CAP_C)
them('tieuHao', 'Tiểu Hao', '小耗', 'hung',
     {'kieu': 'chiNamKhoangCach', 'chiKhiCo': True, 'viTri': [{'khoangCach': 5, 'nhan': 'Tiểu Hao (= vị trí Tử Phù của vòng Thái Tuế Tử Vi)'}]},
     '"六是死符小耗攻" / "太歲第六位為小耗，第七宮為大耗" — Tiểu Hao ở cung thứ 6 tính từ Thái Tuế (= chi năm +5); hao hụt nhỏ (tóm tắt nguồn Việt).',
     {'coThu': _CO_THU_HAO, 'viet': _VN_TIEU_HAO,
      'kiemChung': ('cổ thư web (2 văn bản nêu 小耗 ở +5; 1 văn bản đảo) + nguồn Việt theo chi năm (khớp 12/12)' if _SO_TIEU_HAO else 'cổ thư web (2 văn bản nêu 小耗 ở +5; 1 văn bản đảo)')},
     hop_chu(f'Dị bản cổ thư: {_DI_BAN_HAO}', _LECH_HAO),
     cap=CAP_L if _SO_TIEU_HAO else CAP_C)

# ── 浮沉煞 (Phù Trầm Sát): 「從戌上起子，逆行至本生年位」— khởi Tý tại Tuất rồi đi NGHỊCH (Dậu, Thân, Mùi…) đến chi năm: vị trí = Tuất − chỉ số chi năm (phép ĐẢO, không phải dịch cố định);
#    cổ thư đếm tiếp từ CUNG MỆNH (cần 12 cung) — engine chỉ nạp VỊ TRÍ (bước 1) bằng bảng tra 12 chi năm ──
_KQ = trich('phucTramSat', '从戌上起，子逆行至本生年位')
V_PHU_TRAM = {c: [CHI[(CHI.index('Tuất') - i) % 12]] for i, c in enumerate(CHI)}
_VN_PHU_TRAM_BANG = vn_ma('phuTramSat', 'A_chiNam_ptm', nhom='ngoai')
if _VN_PHU_TRAM_BANG is not None:
    doi_chieu('Phù Trầm Sát (bước 1)', V_PHU_TRAM, {c: [v] for c, v in _VN_PHU_TRAM_BANG.items()})
_VN_PHU_TRAM = [f"{n['ten']} ({host(n['url'])})" for n in (vn_muc('phuTramSat', 'ngoai') or {'nguon': []})['nguon']]
them('phuTramSat', 'Phù Trầm Sát (vị trí bước 1)', '浮沉煞', 'hung',
     {'kieu': 'chiTruTraBang', 'tru': ['nien'], 'chiKhiCo': True, 'bang': {c: v[0] for c, v in V_PHU_TRAM.items()}},
     '"浮沉煞。从戌上起，子逆行至本生年位，却从年宫数，看在何宫。只在财帛宫，名串钱，主富蓄。余皆凶…" — vị trí (bước 1): khởi Tý tại Tuất, đi NGHỊCH (Dậu, Thân, Mùi, Ngọ, Tỵ, Thìn, Mão, Dần, Sửu, Tý, Hợi) đến chi năm: Tý→Tuất, Sửu→Dậu, Dần→Thân, Mão→Mùi, Thìn→Ngọ, Tỵ→Tỵ, Ngọ→Thìn, Mùi→Mão, Thân→Dần, Dậu→Sửu, Tuất→Tý, Hợi→Hợi; rơi vào cung Tài Bạch thì cát (「串錢」), cung khác đều hung.',
     {'coThu': nguon_co_thu('phucTramSat', '从戌上起，子逆行至本生年位') + ' ‖ ' + nguon_co_thu_web('B-phuTram-nguHanhTinhKy', '從戌上起子'),
      'viet': _VN_PHU_TRAM,
      'kiemChung': ('cổ thư (《三命通會》 + 《五行精紀》q.23 cùng một câu) + nguồn Việt (bảng ptm theo chi năm khớp bước 1 12/12)' if _VN_PHU_TRAM_BANG is not None
                    else 'cổ thư (《三命通會》 + 《五行精紀》q.23 cùng một câu)')},
     hop_chu('Cổ thư KHÔNG dừng ở vị trí: «却从年宫数，看在何宫» — phải đếm tiếp từ cung MỆNH rồi luận theo CUNG (chỉ cung Tài Bạch là cát); engine không có hệ 12 cung nên CHỈ nạp vị trí bước 1 và xếp "hung" theo cách của nguồn Việt (ptm tra thẳng chi trong tứ trụ, gọi sat này là hung). '
             'Mức nặng/nhẹ theo can năm (甲乙己庚壬 nhẹ; 丙丁戊辛癸 nặng) và «在寅午申未年中…多主水厄» nằm ở bangTra của bước nghiên cứu, không tính.',
             'Nguồn Việt (ptm) dừng ở bước 1 — đây là chỗ nguồn Việt KHÔNG làm đủ phép cổ thư.'),
     cap=CAP_L if _VN_PHU_TRAM_BANG is not None else CAP_C)

# ── 誉煞 (Dự Sát): 「若日禄在时上遇见…名曰誉煞」— LỘC của can ngày (bảng 十干祿) phải là chi giờ ──
# Bảng Lộc không chép lại: quy tắc tham chiếu bảng của locThan (thapCanLoc.locTheoCan). Ví dụ trong chính câu được kiểm ở bước nghiên cứu
# (丙日癸巳时 → Lộc 丙 = 巳; 壬日辛亥时 → Lộc 壬 = 亥).
if _LOC[HAN_CAN['丙']] != HAN_CHI['巳'] or _LOC[HAN_CAN['壬']] != HAN_CHI['亥']:
    raise SystemExit('LỖI Dự Sát: hai ví dụ 「六丙日得癸巳时」「六壬日得辛亥时」 không khớp bảng 十干祿')
them('duSat', 'Dự Sát', '誉煞', 'cat',
     {'kieu': 'canTraBangTaiTru', 'tru': ['nhat'], 'truTai': ['thoi'], 'bangTu': 'locThan'},
     '"若日禄在时上遇见，如六丙日得癸巳时，六壬日得辛亥时之类，名曰誉煞，不惟主富，亦主因妻有官。" — Lộc của can ngày rơi vào chi giờ; cát: 「不惟主富，亦主因妻有官」 (không chỉ giàu, còn có quan chức nhờ vợ). Cùng cấu hình 日祿歸時 của 四庫全書.',
     {'coThu': nguon_co_thu('duSat', '若日禄在时上遇见') + ' ‖ 《三命通會》四庫全書本 卷11 — zh.wikisource "三命通會 (四庫全書本)/卷11" revid ' + str(CH['duSat']['nguonPhu'][0]['revid']) + ': 「' + trich_phu('duSat', '建祿以月言') + '」',
      'viet': [], 'kiemChung': 'cổ thư (quy tắc nêu thẳng + 2 ví dụ khớp bảng 十干祿); bảng Lộc là bảng đã khớp 6 nguồn Việt của Lộc Thần'},
     'Tên 誉煞 chỉ có ở quyển 7 (đoạn luận vợ); cùng cấu hình này ở 四庫全書 gọi là 日祿歸時/歸祿 (「歸祿一格只喜時上見之」). Engine chỉ xét chi GIỜ đúng là Lộc của CAN NGÀY; Lộc rơi ở chi năm/tháng/giờ khác hay can khác không tính.',
     cap=CAP_C)

# ══════════════════════════ 12 THÁI TUẾ LƯU NIÊN ══════════════════════════
# Bảng 12 sao đứng cố định tính từ chi TUỔI (nghiên cứu nguồn Việt: 19 nguồn / 6 site đồng thuận độ dời). Cổ thư
# 《三命通會》卷三 總論諸神煞 xác nhận 6 vị trí: 「太岁…取太岁前五辰 (官符)…取太岁后一辰 (病符)…取病符对冲 (死符)…
# 取命前二辰为丧门，命后二辰为吊客」 + thơ 「五官六死十二病，三丧十一吊来临」 (đếm Thái Tuế = 1).
TT_VN = vn_muc('thaiTue12') if VN else None
if not TT_VN:
    raise SystemExit('LỖI: thiếu mục thaiTue12 trong than-sat-vn-nghien-cuu.json')
TT_TEN_HAN = TT_VN['tenHan'].split()
_doi = lambda a, b: (CHI.index(b) - CHI.index(a)) % 12
_TEN_HIEN = {'Thái Tuế': 'Thái Tuế', 'Thiếu Dương': 'Thái Dương', 'Tang Môn': 'Tang Môn', 'Thiếu Âm': 'Thái Âm', 'Quan Phù': 'Quan Phù',
             'Tử Phù': 'Tử Phù', 'Tuế Phá': 'Tuế Phá', 'Long Đức': 'Long Đức', 'Bạch Hổ': 'Bạch Hổ', 'Phúc Đức': 'Phúc Đức',
             'Điếu Khách': 'Điếu Khách', 'Trực Phù / Bệnh Phù': 'Bệnh Phù'}
_TEN_KHAC = {'Thái Dương': ['Thiếu Dương'], 'Thái Âm': ['Thiếu Âm'], 'Quan Phù': ['Ngũ Quỷ'], 'Tử Phù': ['Tiểu Hao'],
             'Tuế Phá': ['Đại Hao'], 'Bệnh Phù': ['Trực Phù']}
# vị trí cổ thư xác nhận: (khoảng cách, tên hiển thị, chữ trong thơ/ văn xuôi)
_CO_THU_TT = {
    0: '太岁 — chính vị Thái Tuế',
    2: '丧门: 「取命前二辰为丧门」 + thơ 「三丧」',
    4: '官符: 「官符煞。取太岁前五辰」 + thơ 「五官」 (đếm Thái Tuế = 1)',
    5: '死符: 「死符煞。取病符对冲」 + thơ 「六死」',
    10: '吊客: 「取命后二辰为吊客」 + thơ 「十一吊」',
    11: '病符: 「病符煞。取太岁后一辰」 + thơ 「十二病」',
}
_CAU_TT = {}
for cau in CH['thaiTueMuongMonBachHo']['khoQuyet']:
    for tu in ('五官六死', '取命前二辰为丧门', '取太岁前五辰', '取太岁后一辰', '死符煞。取病符对冲'):
        if tu in cau:
            _CAU_TT[tu] = cau
THAI_TUE = []
for sao_goc, chi in TT_VN['ma']['Tý'].items():
    kc = _doi('Tý', chi)
    # kiểm: cùng độ dời cho cả 12 chi tuổi
    for a, row in TT_VN['ma'].items():
        if _doi(a, row[sao_goc]) != kc:
            raise SystemExit(f'LỖI thaiTue12: độ dời của {sao_goc} không đồng nhất giữa các chi tuổi')
    ten = _TEN_HIEN[sao_goc]
    tt = {'khoangCach': kc, 'ten': ten, 'tenHan': TT_TEN_HAN[kc], 'tenKhac': _TEN_KHAC.get(ten, []), 'nguon': None, 'nguonViet': None}
    if kc in _CO_THU_TT:
        tt['nguon'] = nguon_co_thu('thaiTueMuongMonBachHo', {'五官六死': '五官六死', '取命前二辰为丧门': '取命前二辰为丧门',
                                                             '取太岁前五辰': '取太岁前五辰', '取太岁后一辰': '取太岁后一辰',
                                                             '死符煞。取病符对冲': '死符煞。取病符对冲'}[
                                                                 {0: '五官六死', 2: '取命前二辰为丧门', 4: '取太岁前五辰', 5: '死符煞。取病符对冲', 10: '取命前二辰为丧门', 11: '取太岁后一辰'}[kc]]) + f' — {_CO_THU_TT[kc]}'
    tt['nguonViet'] = f"{len(TT_VN['nguon'])} nguồn Việt đồng thuận (docs/tham-khao/than-sat-vn-nghien-cuu.json → thaiTue12)"
    tt['yNghia'] = next((re.sub(r'\s*\([^)]*\)\.?\s*$', '', x.split(':', 1)[1].strip()) for x in TT_VN['yNghia'].split('; ') if x.split(':')[0].strip() in (ten, sao_goc) or x.startswith(ten + ' ')), '')
    THAI_TUE.append(tt)
THAI_TUE.sort(key=lambda x: x['khoangCach'])
if [t['khoangCach'] for t in THAI_TUE] != list(range(12)) or len(TT_TEN_HAN) != 12:
    raise SystemExit('LỖI thaiTue12: không đủ 12 vị trí 0..11')
if THAI_TUE[0]['nguon'] is None:
    THAI_TUE[0]['nguon'] = nguon_co_thu('thaiTueMuongMonBachHo', '五官六死') + ' — Thái Tuế ở chính vị chi tuổi (nơi bắt đầu đếm)'

# ══════════════════════════ CỔ THƯ ĐỢT 3 (27/12/2026) ══════════════════════════
# Nguồn: docs/tham-khao/tu-binh-nguon-dot3.json (nghiên cứu đợt 3) — mỗi mục có nguon[] {ten, url, revid, tapTinRaw, dong, trich};
# trich là chuỗi con nguyên văn đã cắt bằng chương trình từ bản thảo. MỌI bảng dưới đây lập lại từ nguyên văn bằng regex rồi
# đối chiếu với bảng `bang` của bước nghiên cứu (doi_chieu) hoặc với bản chữ thứ hai.
F_D3 = os.path.join(ROOT, 'docs', 'tham-khao', 'tu-binh-nguon-dot3.json')
D3 = {}
if os.path.exists(F_D3):
    for k in ('thanSatConThieu', 'moNeo'):  # cùng một id có thể nằm ở cả hai nhóm (kiemPhongSat) — giữ mục có bảng
        for x in json.load(open(F_D3, encoding='utf-8'))['mucTieu'][k]:
            if x['id'] not in D3 or x.get('bang'):
                D3[x['id']] = x


def d3(muc, chuoi, raw_chua):
    """(câu nguyên văn, nguồn) của mục `muc` đợt 3: nguồn có tapTinRaw chứa `raw_chua` và trích chứa `chuoi`; kiểm lại câu nằm trong bản thảo."""
    for n in D3[muc]['nguon']:
        if raw_chua not in (n.get('tapTinRaw') or ''):
            continue
        for t in (n['trich'] if isinstance(n['trich'], list) else [n['trich']]):
            if chuoi in t:
                if t not in open(os.path.join(ROOT, 'docs', 'tham-khao', n['tapTinRaw']), encoding='utf-8').read():
                    raise SystemExit(f'LỖI đợt 3 {muc}: trích không nằm trong {n["tapTinRaw"]}')
                return t, n
    raise SystemExit(f'LỖI đợt 3: mục {muc} không có câu chứa "{chuoi}" ở bản thảo "{raw_chua}"')


def d3_nguon(muc, chuoi, raw_chua, ten_sach):
    t, n = d3(muc, chuoi, raw_chua)
    return (f"《{ten_sach}》 — zh.wikisource {n['url']} revid {n['revid']} (bản thảo: docs/tham-khao/{n['tapTinRaw']}, dòng {n['dong']}; truy cập {n.get('ngayTai', '?')}). "
            f"Trích: 「{t}」")


def d3_nguon_viet(muc, chuoi, raw_chua):
    """(dòng nguồn Việt ngắn cho nguon.viet, dòng dẫn đầy đủ) — nguồn Việt đợt 3 (không nằm trong file nghiên cứu đợt 1–2)."""
    t, n = d3(muc, chuoi, raw_chua)
    return (f"{n['ten']} ({host(n['url'])}, truy cập {n.get('ngayTai', '?')})",
            f"{n['ten']} — {n['url']} (bản lưu: docs/tham-khao/{n['tapTinRaw']}, dòng {n['dong']}; truy cập {n.get('ngayTai', '?')}). Trích: 「{t}」")


def d3_bang(muc, khoa):
    b = (D3[muc].get('bang') or {}).get(khoa)
    if b is None:
        raise SystemExit(f'LỖI đợt 3: {muc} không có bang.{khoa}')
    return b


def trich_ban_thao(tapTinRaw, chuoi_noi_dong):
    """Cắt từ bản thảo (đường dẫn tính từ docs/tham-khao/) đoạn NGUYÊN VĂN ngắn nhất (theo dòng) mà bản bỏ khoảng trắng chứa `chuoi_noi_dong`."""
    duong = os.path.join(ROOT, 'docs', 'tham-khao', tapTinRaw)
    cac_dong = open(duong, encoding='utf-8').read().split('\n')
    for i in range(len(cac_dong)):
        for j in range(i + 1, min(i + 6, len(cac_dong)) + 1):
            doan = '\n'.join(cac_dong[i:j]).strip()
            if chuoi_noi_dong and chuoi_noi_dong in _noi_dong(doan):
                return doan
    raise SystemExit(f'LỖI: không tìm thấy "{chuoi_noi_dong}" trong {tapTinRaw}')


def _noi_dong(s):
    return re.sub(r'[\s\u3000]+', '', s)


# ── 旌德煞 (Tân Đức Sát): 《五行精紀》「寅午戌月丙日时巳酉丑月庚日时…」 — nhóm chi của THÁNG → CAN đứng ở ngày hoặc giờ ──
_TAN_DUC_5H, _ = d3('cuongDucSat', '寅午戌月丙日时', 'ngu-hanh-tinh-ky')
V_TAN_DUC = {m.group(1): m.group(2) for m in re.finditer(f'([{_H_CHIS}]{{3}})月([{_H_STEMS}])日时', _noi_dong(_TAN_DUC_5H))}
_TAN_DUC_TMH, _ = d3('cuongDucSat', '有旌德煞', 'tam-minh-thong-hoi-quan-3')
V_TAN_DUC_2 = {m.group(1): m.group(2) for m in re.finditer(f'([{_H_CHIS}]{{3}})、([{_H_STEMS}])日', _noi_dong(_TAN_DUC_TMH))}
if len(V_TAN_DUC) != 4 or V_TAN_DUC != V_TAN_DUC_2:
    raise SystemExit(f'LỖI Tân Đức Sát: không đọc đủ 4 nhóm hoặc 《五行精紀》 ≠ 《三命通會》: {V_TAN_DUC} / {V_TAN_DUC_2}')
V_TAN_DUC_MO_RONG = bang_theo_nhom([(han_sang_viet(k), HAN_CAN[v]) for k, v in V_TAN_DUC.items()])
if len(V_TAN_DUC_MO_RONG) != 12:
    raise SystemExit('LỖI Tân Đức Sát: bảng theo tháng không đủ 12 chi')
them('tanDucSat', 'Tân Đức Sát', '旌德煞', 'cat',
     {'kieu': 'thangCanDem', 'tru': ['nhat', 'thoi'], 'soLanToiThieu': 1, 'traNhan': 'nhóm chi tháng {chi}', 'bang': V_TAN_DUC_MO_RONG},
     '"有旌德煞，如寅午戌、丙日时…" + "经云：一神主旌德，五世不贫穷；内有旌钺煞，将相及三公。德钺相会，不贵即富" — cát: nhóm chi tháng gặp can ấy ở ngày hoặc giờ.',
     {'coThu': d3_nguon('cuongDucSat', '寅午戌月丙日时', 'ngu-hanh-tinh-ky', '五行精紀') + ' ‖ ' + d3_nguon('cuongDucSat', '有旌德煞', 'tam-minh-thong-hoi-quan-3', '三命通會')
               + ' ‖ ' + d3_nguon('cuongDucSat', '有旌德煞', 'q599', '欽定古今圖書集成·三命通會')
               + ' ‖ 三命通會/卷三 (cuối 論天月二德) — zh.wikisource https://zh.wikisource.org/wiki/三命通會/卷三 revid 2184219 (bản thảo: docs/tham-khao/raw/than-sat-co-thu/01-tam-minh-thong-hoi-quan-3.wiki.txt). Trích: 「'
               + trich_ban_thao('raw/than-sat-co-thu/01-tam-minh-thong-hoi-quan-3.wiki.txt', '经云：“一神主旌德，五世不贫穷；内有旌钺煞，将相及三公。”德钺相会，不贵即富') + '」',
      'viet': [], 'kiemChung': 'cổ thư (3 bản chữ: 《五行精紀》 nói rõ 「月…日时」; 《三命通會》 2 bản cùng 4 nhóm nhưng không ghi 月/人; bảng lập lại từ nguyên văn)'},
     hop_chu('Mỏ neo: 《五行精紀》 viết 「寅午戌月丙日时」 → nhóm chi của THÁNG, đích = can NGÀY hoặc GIỜ (đợt 2 để mở vì 《三命通會》 chỉ viết 「寅午戌、丙日时」). '
             '《三命通會》 chép 「丙日进」 (lỗi chép của 时); bản 圖書集成 q.599 chỉ còn 2 nhóm.',
             'Biến thể 「又，寅午戌见辛，亥卯未见己…亦谓之旌德」 / 《五行精紀》【又旌德】「三合见本干合…生时犯之」 = bảng NGUYỆT ĐỨC HỢP theo tháng (bản dịch Vũ Giới gọi là "Tinh đức") — trùng sat nguyetDucHop đã có, không lập riêng.'),
     cap=CAP_C)

# ── 旌鉞煞 loại 1 (Tân Việt Sát): 《五行精紀》「寅午戌人寅时巳酉丑人巳时申子辰人申时亥卯未人亥时」 — nhóm tam hợp của NĂM → chi GIỜ ──
_TAN_VIET_1, _ = d3('cuongVietSat', '寅午戌人寅时', 'ngu-hanh-tinh-ky')
V_TAN_VIET_1 = {m.group(1): m.group(2) for m in re.finditer(f'([{_H_CHIS}]{{3}})人([{_H_CHIS}])时', _noi_dong(_TAN_VIET_1))}
_TAN_VIET_1_TMH, _ = d3('cuongVietSat', '有旌钺煞', 'tam-minh-thong-hoi-quan-3')
V_TAN_VIET_1_2 = {('申子辰' if m.group(1) == '甲子辰' else m.group(1)): m.group(2)
                  for m in re.finditer(f'([{_H_CHIS}甲]{{3}})、([{_H_CHIS}])时', _noi_dong(_TAN_VIET_1_TMH))}
if len(V_TAN_VIET_1) != 4 or V_TAN_VIET_1 != V_TAN_VIET_1_2:
    raise SystemExit(f'LỖI Tân Việt Sát loại 1: không đọc đủ 4 nhóm hoặc 《五行精紀》 ≠ 《三命通會》: {V_TAN_VIET_1} / {V_TAN_VIET_1_2}')
V_TAN_VIET_1_MO_RONG = {han_sang_viet(k): [HAN_CHI[v]] for k, v in V_TAN_VIET_1.items()}
them('cuongVietSatLoai1', 'Tân Việt Sát (loại 1 — chi năm → chi giờ)', '旌钺煞', 'cat',
     {'kieu': 'chiTheoBo', 'bo': 'tamHop', 'tru': ['nien'], 'chiKhiCo': True, 'chiKhiCoTru': ['thoi'], 'bang': V_TAN_VIET_1_MO_RONG},
     '"有旌钺煞，如寅午戌、寅时，亥卯未、亥时…" + "经云：一神主旌德，五世不贫穷；内有旌钺煞，将相及三公。德钺相会，不贵即富" — nhóm tam hợp của chi năm → chi của trụ GIỜ.',
     {'coThu': d3_nguon('cuongVietSat', '寅午戌人寅时', 'ngu-hanh-tinh-ky', '五行精紀') + ' ‖ ' + d3_nguon('cuongVietSat', '有旌钺煞', 'tam-minh-thong-hoi-quan-3', '三命通會')
               + ' ‖ ' + d3_nguon('cuongVietSat', '有旌鉞煞', 'q599', '欽定古今圖書集成·三命通會'),
      'viet': [], 'kiemChung': 'cổ thư (3 bản chữ cùng 4 nhóm; bảng lập lại từ nguyên văn; bản 《三命通會》 Wikisource chép 「甲子辰」 — lỗi chép của 申子辰)'},
     hop_chu('Mỏ neo: 《五行精紀》 viết 「寅午戌人寅时」 → nhóm chi của NĂM, đích = chi GIỜ (đợt 2 để mở).',
             'Cùng tên 旌鉞煞 nhưng KHÁC loại 2 (「又有一种旌钺煞，寅卯辰人见癸酉…」 — hung, đã nạp với id cuongVietSatLoai2). Loại 1 đi cặp với 旌德 trong câu 「德钺相会，不贵即富」.'),
     cap=CAP_C)

# ── 劍鋒煞 (Kiếm Phong Sát): 「甲子旬剑辰锋戌…」 — tuần của NĂM (bản 圖書集成 viết 「甲子旬人」) → chi 劍, chi 鋒 ──
_KIEM_PHONG, _ = d3('kiemPhongSat', '甲子旬剑辰锋戌', 'tam-minh-thong-hoi-quan-3')
V_KIEM_PHONG = {f'Giáp {HAN_CHI[m.group(1)]}': {'kiếm': HAN_CHI[m.group(2)], 'phong': HAN_CHI[m.group(3)]}
                for m in re.finditer(f'甲([{_H_CHIS}])旬剑([{_H_CHIS}])锋([{_H_CHIS}])', _noi_dong(_KIEM_PHONG))}
_KIEM_PHONG_2, _ = d3('kiemPhongSat', '甲子旬人劍辰鋒戌', 'q601')
V_KIEM_PHONG_2 = {f'Giáp {HAN_CHI[m.group(1)]}': {'kiếm': HAN_CHI[m.group(2)], 'phong': HAN_CHI[m.group(3)]}
                  for m in re.finditer(f'甲([{_H_CHIS}])旬人?劍([{_H_CHIS}])鋒([{_H_CHIS}])', _noi_dong(_KIEM_PHONG_2))}  # chữ 人 chỉ ở tuần đầu: 「甲子旬人劍辰鋒戌，甲午旬劍戌鋒辰」
if len(V_KIEM_PHONG) != 6 or V_KIEM_PHONG != V_KIEM_PHONG_2:
    raise SystemExit(f'LỖI Kiếm Phong Sát: không đọc đủ 6 tuần hoặc Wikisource ≠ 圖書集成: {V_KIEM_PHONG} / {V_KIEM_PHONG_2}')
doi_chieu('Kiếm Phong Sát', {k: [v['kiếm'], v['phong']] for k, v in V_KIEM_PHONG.items()},
          {f'Giáp {HAN_CHI[k[1]]}': [v['kiếm'], v['phong']] for k, v in d3_bang('kiemPhongSat', 'kiemPhongSat_theoTuan_tamMinhThongHoi').items()})
them('kiemPhongSat', 'Kiếm Phong Sát (theo tuần của năm)', '劍鋒煞', 'hung',
     {'kieu': 'tuanTraBang', 'tru': ['nien'], 'chiKhiCo': True, 'bang': V_KIEM_PHONG},
     '"甲子旬剑辰锋戌…随在各宫断，如第五宫露，损子；第四宫露，损田宅" — người sinh trong tuần 甲子 có 劍 ở 辰, 鋒 ở 戌; cổ thư luận theo 12 CUNG.',
     {'coThu': d3_nguon('kiemPhongSat', '甲子旬剑辰锋戌', 'tam-minh-thong-hoi-quan-3', '三命通會') + ' ‖ ' + d3_nguon('kiemPhongSat', '甲子旬人劍辰鋒戌', 'q601', '欽定古今圖書集成·三命通會'),
      'viet': [], 'kiemChung': 'cổ thư (2 bản chữ 《三命通會》 cùng 6 tuần × 2 chi; bảng lập lại từ nguyên văn khớp bang nghiên cứu 6/6; bản 圖書集成 viết 「甲子旬人」 → tuần của NĂM)'},
     hop_chu('Hai bảng phổ biến của ptm (A: chi tuổi = chi Kiếm Phong — phép đồng nhất 12/12; B: theo can ngày) KHÔNG khớp cách tra theo TUẦN của cả 3 bản chữ 《三命通會》 — engine theo cổ thư, bảng Việt chỉ giữ làm dẫn chứng.',
             'Cổ thư không nói gặp ở trụ nào mà luận theo 12 cung (「随在各宫断」: bản Wikisource cung thứ 5 tổn con, cung thứ 4 tổn điền trạch; bản 圖書集成 cung thứ 7 tổn vợ con, cung thứ 4 tổn điền trạch) → engine đánh dấu chi 劍/鋒 khi thấy ở BẤT KỲ trụ nào — METHOD-HEURISTIC cho phần áp dụng.',
             'Khác 戟锋煞 (Kích Phong Sát — tháng → can, id cachPhongSat) đã có.'),
     cap=CAP_L, vn_id='kiemPhongSat', vn_nhom='ngoai')

# ── 鬼門關 (Quỷ Môn Quan): nguồn Việt duy nhất có bảng đủ 12 chi (phatgiao.org.vn) — chi NĂM → chi GIỜ; 《五行精紀》口诀 chỉ đọc được 8/12 cặp ──
_QUY_MON, _ = d3('quyMonQuan', 'Quỷ Môn Quan (鬼門關)', 'phatgiao')
V_QUY_MON = {m.group(1): m.group(2) for m in re.finditer(r'năm ([^\s;,]+) gặp giờ ([^\s;,]+)', _QUY_MON)}
if len(V_QUY_MON) != 12 or set(V_QUY_MON) != set(CHI) or set(V_QUY_MON.values()) != set(CHI):
    raise SystemExit(f'LỖI Quỷ Môn Quan: không đọc đủ 12 cặp chi năm → chi giờ: {V_QUY_MON}')
doi_chieu('Quỷ Môn Quan', V_QUY_MON, d3_bang('quyMonQuan', 'quyMonQuan_chiNam_ra_chiGio_phatgiao'))
_KQ_QUY_MON, _ = d3('quyMonQuan', '子人逢酉丑居午', 'ngu-hanh-tinh-ky')
_KQ_QUY_MON = _noi_dong(_KQ_QUY_MON)
# 《五行精紀》口诀: 3 cặp nêu thẳng + 5 cặp đọc theo đối xứng của 「寅未交加」「申卯安」 và 「亥问凶辰」 — phải khớp bảng
for _doan, _cap in (('子人逢酉', [('Tý', 'Dậu')]), ('丑居午', [('Sửu', 'Ngọ')]), ('戌怕巳', [('Tuất', 'Tỵ')]),
                    ('寅未交加', [('Dần', 'Mùi'), ('Mùi', 'Dần')]), ('申卯安', [('Thân', 'Mão'), ('Mão', 'Thân')]), ('亥问凶辰', [('Hợi', 'Thìn')])):
    if _doan not in _KQ_QUY_MON or any(V_QUY_MON[a] != b for a, b in _cap):
        raise SystemExit(f'LỖI Quỷ Môn Quan: 口诀 《五行精紀》 「{_doan}」 không khớp bảng phatgiao')
_viet_qm, _cothu_qm = d3_nguon_viet('quyMonQuan', 'Quỷ Môn Quan (鬼門關)', 'phatgiao')
them('quyMonQuan', 'Quỷ Môn Quan', '鬼門關', 'hung',
     {'kieu': 'nienChiGioChi', 'bang': V_QUY_MON},
     '"人命生来若犯此，六月无霜也道寒…此主作事幽暗、遁闷，一生穷寒" (《五行精紀》引林開云); "không thể đi xa, suốt đời nơi nào có miếu âm cung thì chớ nên vào" (phatgiao.org.vn) — hung, thuộc loại QUAN SÁT (quan sát trẻ em).',
     {'coThu': d3_nguon('quyMonQuan', '子人逢酉丑居午', 'ngu-hanh-tinh-ky', '五行精紀') + ' ‖ ' + d3_nguon('quyMonQuan', '若夫百日關', 'q612', '欽定古今圖書集成·三命通會·論小兒'),
      'viet': [_viet_qm], 'kiemChung': f'cổ thư (口诀 《五行精紀》 chỉ nêu rõ 3 cặp + 5 cặp đọc theo đối xứng — 8/8 khớp bảng Việt; 4 cặp còn lại không có trong cổ thư; 《三命通會》論小兒 nói các關 này 「多不驗，故不錄」) + nguồn Việt ({_cothu_qm})'},
     hop_chu('Bảng 12 cặp: phatgiao.org.vn (Việt — mục Quan Sát, 36 quan sát trẻ em, bản chữ hiện đại) và sina.cn (Trung — bảng 年支→时支) đồng thuận 12/12 (đợt 4); cổ thư chỉ nêu 6 cặp.',
             '《五行精紀》口诀 「子人逢酉丑居午，寅未交加申卯安，亥问凶辰戌怕巳」: cách đọc đối xứng (Dần↔Mùi, Thân↔Mão, Hợi→Thìn) khớp 8/8 với bảng Việt; cách đọc thẳng (Dần→Thân, Mùi→Mão) chỉ khớp 3/6 — cả hai đều là SUY ĐỌC口诀.',
             '《張果星宗》 dùng tên 鬼門關 cho 4 cung Dần-Thân-Tỵ-Hợi trong phép HÀNH HẠN — khác hệ, không dùng.'),
     cap=CAP_L)

# ── 天官貴 (Thiên Quan): 《五行精紀》口诀 「甲戀金雞乙愛猴…」 — CAN NĂM → chi ──
_THIEN_QUAN, _ = d3('thienQuan', '甲戀金雞乙愛猴', 'ngu-hanh-tinh-ky')
VU = {'金雞': 'Dậu', '玉兔': 'Mão', '猴': 'Thân', '豬': 'Hợi', '鼠': 'Tý', '馬': 'Ngọ', '蛇': 'Tỵ', '寅': 'Dần'}
V_THIEN_QUAN = {}
for _cum in re.split('[，,]', _noi_dong(_THIEN_QUAN).split('官未休')[0]):
    _cho = []
    for _m in re.finditer(f'[{_H_STEMS}]|{"|".join(VU)}', _cum):
        if _m.group(0) in HAN_CAN:
            _cho.append(HAN_CAN[_m.group(0)])
        else:
            for _c in _cho:
                V_THIEN_QUAN[_c] = VU[_m.group(0)]
            _cho = []
if len(V_THIEN_QUAN) != 10 or set(V_THIEN_QUAN) != set(CAN):
    raise SystemExit(f'LỖI Thiên Quan: không đọc đủ 10 can từ口诀: {V_THIEN_QUAN}')
doi_chieu('Thiên Quan', V_THIEN_QUAN, d3_bang('thienQuan', 'thienQuan_theoCanNam_nguHanhTinhKy'))
# 《選擇紀要》「神殺起例」: theo can NGÀY (「故甲日酉」) — so cơ học với bảng theo can năm: khớp 8/10 (lệch Nhâm, Quý)
_TQ_TRACH, _ = d3('thienQuan', '如酉中有辛', 'tuyen-trach-ky-yeu')
_VT = {HAN_CAN[m.group(1)]: [HAN_CHI[x] for x in m.group(2).split('ㆍ')] for m in re.finditer(f'故([{_H_STEMS}])日([{_H_CHIS}]+(?:ㆍ[{_H_CHIS}]+)?)', _noi_dong(_TQ_TRACH))}
_TQ_LECH = {k: (V_THIEN_QUAN[k], v) for k, v in _VT.items() if [V_THIEN_QUAN[k]] != v}
if len(_VT) != 10 or set(_TQ_LECH) != {'Nhâm', 'Quý'}:
    raise SystemExit(f'LỖI Thiên Quan: đối chiếu 《選擇紀要》 lệch ngoài dự kiến: {_TQ_LECH}')
them('thienQuan', 'Thiên Quan (天官 quý nhân — theo can năm)', '天官貴 / 天官貴人', 'cat',
     {'kieu': 'canTraBang', 'tru': ['nien'], 'chiKhiCo': True, 'bang': V_THIEN_QUAN},
     '"【陰官貴】一名天官貴，又稱文星貴…若人遇之，主官爵崇高，聲華顯赫" (《五行精紀》) — cát; can năm → chi cần gặp trong lá số.',
     {'coThu': d3_nguon('thienQuan', '甲戀金雞乙愛猴', 'ngu-hanh-tinh-ky', '五行精紀') + ' ‖ ' + d3_nguon('thienQuan', '如酉中有辛', 'tuyen-trach-ky-yeu', '選擇紀要·上編') + ' ‖ ' + d3_nguon('thienQuan', '謂官星所居之地', 'q604', '欽定古今圖書集成·三命通會'),
      'viet': [], 'kiemChung': 'cổ thư (口诀 《五行精紀》 theo CAN NĂM —注 「以五虎六遁謂為甲用，辛為官，未上遁見辛」; bảng lập lại từ nguyên văn khớp bang nghiên cứu 10/10; 《選擇紀要》 theo CAN NGÀY khớp 8/10)'},
     hop_chu('Mỏ neo: engine theo 《五行精紀》 = CAN NĂM. Bảng phổ biến ở nguồn Việt (ptm, lichngaytot — bảng TRẠCH NHẬT) và 《選擇紀要》「神殺起例」 tra theo CAN NGÀY và lệch 2 can: Nhâm → Sửu/Mùi (cổ thư theo năm: Ngọ), Quý → Thìn/Tuất (cổ thư theo năm: Tỵ).',
             '《三命通會》論天官貴人 (圖書集成 q.604) tính theo cặp can-chi 「出本旬遁見」: 甲人 遁得辛未, 乙人 庚辰, 丙人 癸巳 — cách thứ ba, không dùng.'),
     cap=CAP_L, vn_id='thienQuan')

# ── 流星火煞 (Lưu Tinh Hỏa Sát): 《星命溯源》四庫 卷2 (chú nhỏ) — chi THÁNG → chi ──
_LTHS, _ = d3('hoaSat', '流星火煞', 'tinh-minh-trac-nguyen')
_gh = re.search(r'\{\{SK\s*notes\|([^{}]*)\}\}', _LTHS).group(1)
V_LUU_TINH_HOA = {}
for m in re.finditer(f'(正|十一|十二|[一二三四五六七八九十])([{_H_CHIS}夘])', _gh.split('順行')[0]):
    V_LUU_TINH_HOA[_thang_chi(SO_THANG_HAN[m.group(1)])] = HAN_CHI.get(m.group(2), 'Mão' if m.group(2) == '夘' else None)
if len(V_LUU_TINH_HOA) != 12 or None in V_LUU_TINH_HOA.values():
    raise SystemExit(f'LỖI Lưu Tinh Hỏa Sát: không đọc đủ 12 tháng: {V_LUU_TINH_HOA}')
doi_chieu('Lưu Tinh Hỏa Sát', V_LUU_TINH_HOA, {re.search(r'[（(]([^)）]+)[)）]', k).group(1): v for k, v in d3_bang('hoaSat', 'hoaSat_theoThang_tinhMinhTracNguyen').items()})
them('luuTinhHoaSat', 'Lưu Tinh Hỏa Sát (流星火煞)', '流星火煞', 'hung',
     {'kieu': 'thangChiTraBang', 'chiKhiCo': True, 'bang': V_LUU_TINH_HOA},
     '"流星火煞 一家大煞，正戌二巳三午四未…" (《星命溯源》卷2, chú nhỏ) — hung ("大煞"): chi theo tháng sinh cần gặp trong lá số.',
     {'coThu': d3_nguon('hoaSat', '流星火煞', 'tinh-minh-trac-nguyen', '星命溯源 (四庫全書本)'),
      'viet': [], 'kiemChung': 'cổ thư (1 nguồn; bảng 12 tháng lập lại từ chú nhỏ nguyên văn khớp bang nghiên cứu 12/12)'},
     hop_chu('Ngữ cảnh gốc: 《星命溯源》 (hệ THẦN SỐ TINH TÚ — 果老 luận HẠN) dùng theo THÁNG khi xem hành hạn; không nói gặp ở trụ nào → engine đánh dấu chi ấy ở BẤT KỲ trụ nào — METHOD-HEURISTIC cho phần áp dụng.',
             'Khác 天火煞 (Thiên Hỏa Sát — điều kiện 寅午戌全 + 丙丁 + không Thủy, id thienHoaSat) đã có. 《神峰通考》 dùng chữ 火煞 cho Hỏa làm thất sát của ngày can — không phải sát tên riêng.',
             'Cùng chú nhỏ còn bảng thứ hai 「大戾月宫符正月午二月未順數十二月至巳」 — không nạp.'),
     cap=CAP_C)

# ── 天福貴人: thêm bản chữ thứ hai (圖書集成 q.604 — cùng nội dung với 《三命通會》卷五 đã dùng) ──
_S_TP = next(s_ for s_ in S if s_['id'] == 'thienPhucQuy')
_S_TP['nguon']['coThu'] += ' ‖ ' + d3_nguon('thienPhuc', '甲人見酉', 'q604', '欽定古今圖書集成·三命通會')
_S_TP['nguon']['kiemChung'] += '; bản 圖書集成 q.604 cùng nội dung (甲人見酉，乙人見申)'

# ── 《五行精紀》【又旌德】「三合见本干合…生时犯之」 = bảng Nguyệt Đức Hợp theo nhóm chi NĂM — kiểm lại rồi ghi vào bienThe của nguyetDucHop ──
_S_NDH = next(s_ for s_ in S if s_['id'] == 'nguyetDucHop')
_KQ_TU_DUC, _ = d3('cuongDucSat', '三合见本干合', 'ngu-hanh-tinh-ky')
V_TU_DUC = {han_sang_viet(m.group(1)): HAN_CAN[m.group(2)] for m in re.finditer(f'([{_H_CHIS}]{{3}})人见([{_H_STEMS}])', _noi_dong(_KQ_TU_DUC))}
_BANG_NDH = next(s_ for s_ in S if s_['id'] == 'nguyetDucHop')['quyTac']['bang']
_TU_DUC_LECH = [(c, v) for nhom, v in V_TU_DUC.items() for c in nhom.split() if _BANG_NDH.get(c) != v]
if len(V_TU_DUC) != 4 or _TU_DUC_LECH:
    raise SystemExit(f'LỖI 【又旌德】 ≠ bảng Nguyệt Đức Hợp: {_TU_DUC_LECH}')
_S_NDH['bienThe'] = hop_chu(_S_NDH.get('bienThe'), '《五行精紀》【又旌德】「三合见本干合：寅午戌人见辛，巳酉丑人见乙，申子辰人见丁，亥卯未人见己」 (theo chi NĂM, gặp ở GIỜ) — 4 cặp trùng đúng bảng này (theo tháng); bản dịch Vũ Giới gọi là "Tân Đức Sát / Tinh đức" — không lập riêng.')

# ══════════════════════════ CỔ THƯ BỔ SUNG SAU RÀ SOÁT NGUỒN (27/12/2026) ══════════════════════════
# Thiên Khôi / Thiên Việt: trước đây "chỉ nguồn Việt (1 nguồn: sonchu.vn, dẫn Toàn thư quyển 2)". Rà soát nguồn thấy口诀 gốc của chính trang đó đã nằm
# trong bản thảo Tử Vi từ đợt 2: 《紫微斗數全書》卷二 安天魁天钺诀 (zh.wikisource revid 1963110). Cắt nguyên văn, dựng bảng bằng chương trình rồi so.
_F_Q2 = 'raw/tu-vi-co-thu/zi-wei-dou-shu-quan-shu-juan-2.wiki.txt'
_dong_q2 = open(os.path.join(ROOT, 'docs', 'tham-khao', _F_Q2), encoding='utf-8').read().split('\n')
_i_q2 = next(i for i, l_ in enumerate(_dong_q2) if '安天魁天钺诀' in l_)
_j_q2 = next(j for j in range(_i_q2 + 1, _i_q2 + 5) if _dong_q2[j].strip())
_KQ_Q2 = _dong_q2[_i_q2].replace("'''", '').strip() + ' ' + _dong_q2[_j_q2].strip()  # bỏ markup đậm của wiki ở tiêu đề mục
_HAN_CAN_ = dict(zip('甲乙丙丁戊己庚辛壬癸', CAN))
_THU_VAT_CHI = {'牛': 'Sửu', '羊': 'Mùi', '鼠': 'Tý', '猴': 'Thân', '虎': 'Dần', '马': 'Ngọ', '兔': 'Mão', '免': 'Mão', '蛇': 'Tỵ', '猪': 'Hợi', '狗': 'Tuất', '鸡': 'Dậu'}
_BANG_Q2 = {}
for _nhom, _dv in re.findall(r'([甲乙丙丁戊己庚辛壬癸六]{2,3})([牛羊鼠猴虎马兔免蛇猪狗鸡]{2})', _noi_dong(_KQ_Q2).replace('六辛逢', '六辛')):
    for _c in _nhom.replace('六辛', '辛'):
        _BANG_Q2[_HAN_CAN_[_c]] = [_THU_VAT_CHI[_dv[0]], _THU_VAT_CHI[_dv[1]]]
if sorted(_BANG_Q2) != sorted(CAN):
    raise SystemExit(f'LỖI: đọc口诀 安天魁天钺诀 được {len(_BANG_Q2)} can (mong 10): {_BANG_Q2}')
_S_KV = next(x for x in S if x['id'] == 'thienKhoiThienViet')
_lech_kv = {c: (_BANG_Q2[c], _S_KV['quyTac']['bang'][c]) for c in CAN if sorted(_BANG_Q2[c]) != sorted(_S_KV['quyTac']['bang'][c])}
if _lech_kv:
    raise SystemExit(f'LỖI: bảng Thiên Khôi / Thiên Việt của engine lệch口诀 安天魁天钺诀: {_lech_kv}')
_S_KV['nguon']['coThu'] = (f"《紫微斗數全書》卷二 安天魁天钺诀 论本生年干 — zh.wikisource \"紫微斗數全書/卷二\" revid 1963110 "
                           f"(bản thảo: docs/tham-khao/{_F_Q2}, dòng {_i_q2 + 1}–{_j_q2 + 1}; truy cập 27/12/2026). Trích: 「{_KQ_Q2}」")
_S_KV['nguon']['kiemChung'] = 'cổ thư + nguồn Việt (khớp 10/10 can) — nguồn chỉ cho CẶP chi, không tách chi nào là Khôi, chi nào là Việt'
_S_KV['nguon']['capDo'] = CAP_K
_BANG_AT = next(x for x in S if x['id'] == 'thienAtQuyNhan')['quyTac']['bang']
_lech_at = [c for c in CAN if sorted(_BANG_Q2[c]) != sorted(_BANG_AT[c])]
_SAI_CU = 'Cặp chi trùng khớp hoàn toàn với cặp chi Thiên Ất Quý Nhân đã có trong engine.'  # ghi chú cũ của bước nghiên cứu — sai ở nhóm Bính/Đinh
if _SAI_CU not in _S_KV['bienThe']:
    raise SystemExit('LỖI: không thấy câu ghi chú cũ cần sửa ở thienKhoiThienViet')
_S_KV['bienThe'] = _S_KV['bienThe'].replace(_SAI_CU, f'Cặp chi khớp {10 - len(_lech_at)}/10 can với bảng Thiên Ất Quý Nhân của engine '
                                                    f'(lệch {", ".join(_lech_at)}; chú thích cũ viết "khớp hoàn toàn" — sửa 27/12/2026).')
_S_KV['bienThe'] = hop_chu(_S_KV['bienThe'],
    f'So với Thiên Ất Quý Nhân (bảng 《三命通會》 của engine): khớp {10 - len(_lech_at)}/10 can; lệch {", ".join(_lech_at)} — '
    f'全書 viết 「丙丁猪狗位」 (Hợi, Tuất = bảng này), còn Thiên Ất Quý Nhân và bản dịch Toàn Tập §23 (「Bính đinh trư kê vị」) / iztro là Hợi, Dậu. '
    f'Rà soát 27/12/2026: có cổ thư (đồng nhất với bản dịch sonchu.vn dẫn cùng口诀).')

# ══════════════ NẠP NGHIÊN CỨU ĐỢT 4 + 4B (27/12/2026) ══════════════
# docs/tham-khao/tu-binh-tu-vi-nguon-dot4.json (A1–A5) + docs/tham-khao/tu-binh-nguon-dot4b.json (A: 9 sát "chỉ nguồn Việt").
# Trích dẫn = chuỗi `trich` của file nghiên cứu (hoặc dòng tự cắt theo tiền tố duy nhất), rồi KIỂM LẠI ở đây:
# nằm nguyên vẹn trong bản thảo, đúng số dòng (±3), sha256 khớp. Bảng của mỗi nguồn lập lại từ NGUYÊN VĂN bằng regex rồi so từng ô với bảng engine.
import hashlib

TK4 = os.path.join(ROOT, 'docs', 'tham-khao')
NC4 = json.load(open(os.path.join(TK4, 'tu-binh-tu-vi-nguon-dot4.json'), encoding='utf-8'))['mucTieu']
NC4B = json.load(open(os.path.join(TK4, 'tu-binh-nguon-dot4b.json'), encoding='utf-8'))['mucTieu']
_META4 = {}


def _thu_meta(o):
    if isinstance(o, dict):
        if isinstance(o.get('raw'), str) and o.get('url') and isinstance(o.get('sha256'), str):
            _META4.setdefault('docs/tham-khao/' + o['raw'], o)
        for v in o.values():
            _thu_meta(v)
    elif isinstance(o, list):
        for v in o:
            _thu_meta(v)


_thu_meta(NC4)
_thu_meta(NC4B)


def _chuoi_dan(duong, dong, trich, ten=None):
    """Chuỗi dẫn nguồn cho MỘT trích dẫn của bản thảo `duong` (tính từ ROOT) — có kiểm lại trích, số dòng, sha256."""
    raw = open(os.path.join(ROOT, duong), 'rb').read()
    van = raw.decode('utf-8', errors='replace')
    if trich not in van:
        raise SystemExit(f'LỖI đợt 4: trích không nằm nguyên vẹn trong {duong}: {trich[:50]}')
    d0 = int(re.match(r'\d+', str(dong)).group(0))
    dau = trich.split('\n')[0].strip()
    if not any(abs(i + 1 - d0) <= 3 for i, l in enumerate(van.split('\n')) if dau and dau in l):
        raise SystemExit(f'LỖI đợt 4: trích không thấy ở dòng {d0} (±3) của {duong}: {dau[:50]}')
    m = _META4[duong]
    sha = hashlib.sha256(raw).hexdigest()
    if not (m['sha256'] == sha or m['sha256'].startswith(sha[:16]) or sha.startswith(m['sha256'][:16])):
        raise SystemExit(f'LỖI đợt 4: sha256 của {duong} ≠ số ghi trong file nghiên cứu')
    return (f'{ten or m["ten"]} — {m["url"]}{", revid " + str(m["revid"]) if m.get("revid") else ""} '
            f'(bản thảo: {duong}, dòng {dong}; sha256 {sha[:12]}; truy cập 27/12/2026). Trích: 「{trich}」')


def _tim(muc, chuoi, so=0):
    ds = [n for n in (muc.get('nguon') or []) if isinstance(n.get('trich'), str) and chuoi in n['trich']]
    if len(ds) <= so:
        raise SystemExit(f'LỖI đợt 4: không có nguồn thứ {so} nào có trích chứa "{chuoi[:30]}"')
    return ds[so]


def _nc(muc, chuoi, so=0):
    n = _tim(muc, chuoi, so)
    return _chuoi_dan('docs/tham-khao/' + n['raw'], n['dong'], n['trich'], n['ten'])


def _dong_doc(duong, tien_to):
    """(dòng, chuỗi đã strip) của dòng DUY NHẤT bắt đầu bằng tiền tố trong bản thảo."""
    kq = [(i + 1, l.strip()) for i, l in enumerate(open(os.path.join(ROOT, duong), encoding='utf-8').read().split('\n')) if l.strip().startswith(tien_to)]
    if len(kq) != 1:
        raise SystemExit(f'LỖI đợt 4: tiền tố "{tien_to}" khớp {len(kq)} dòng trong {duong}')
    return kq[0]


def _bang_nc(muc, ten_bang):
    """Bảng dựng bởi file nghiên cứu (đợt 4 bọc trong khóa 'bang'; đợt 4b để trực tiếp)."""
    b = muc['bang'][ten_bang]
    return b['bang'] if 'bang' in b else b


def _so(ten, cua_nguon, cua_engine, mong):
    """So từng ô bảng nguồn với bảng engine (giá trị chuỗi hoặc list); (số khớp, [một phần], [lệch]) phải bằng `mong` — không thì dừng."""
    kq = {'khop': 0, 'motPhan': {}, 'lech': {}}
    for k, v in cua_engine.items():
        g = cua_nguon.get(k)
        if g is None:
            continue  # nguồn không nêu ô này
        gs = set(g) if isinstance(g, list) else {g}
        es = set(v) if isinstance(v, list) else {v}
        if gs == es:
            kq['khop'] += 1
        elif gs & es:
            kq['motPhan'][k] = (v, g)
        else:
            kq['lech'][k] = (v, g)
    if (kq['khop'], set(kq['motPhan']), set(kq['lech'])) != (mong[0], set(mong[1]), set(mong[2])):
        raise SystemExit(f'LỖI đợt 4 {ten}: đối chiếu nguồn ≠ mong đợi {mong}: {kq}')
    return kq


def _chu(bang):
    """Bảng can → chi (hoặc list chi) → chuỗi liệt kê theo thứ tự 10 can."""
    return ', '.join(f'{c} {" + ".join(bang[c]) if isinstance(bang[c], list) else bang[c]}' for c in CAN)


_S = {s_['id']: s_ for s_ in S}
_Q568 = 'docs/tham-khao/raw/than-sat-co-thu-web/03-do-thu-trung-nghe-thuat-dien-q568.render.txt'
_CT_KY = 'docs/tham-khao/raw/than-sat-co-thu-web/05-tuyen-trach-ky-yeu-thuong-bien.wiki.txt'
_TV_HAN = {'鸡': 'Dậu', '犬': 'Tuất', '羊': 'Mùi', '猴': 'Thân', '蛇': 'Tỵ', '马': 'Ngọ', '龙': 'Thìn', '兔': 'Mão', '猪': 'Hợi', '虎': 'Dần'}
_HAN_MUA = {'春': ['Dần', 'Mão', 'Thìn'], '夏': ['Tỵ', 'Ngọ', 'Mùi'], '秋': ['Thân', 'Dậu', 'Tuất'], '冬': ['Hợi', 'Tý', 'Sửu']}

# ── 文昌 (Văn Xương): 《選擇紀要》 bảng 年干 khớp 10/10; 《果老星宗》 q568/q587 lệch ô Tân (戌) ──
_m = NC4B['A']['vanXuong']
_d, _x = _dong_doc(_CT_KY, '|文昌星')
V_VX_CT = dict(zip(CAN, (HAN_CHI[o.strip()] for o in _x.split('||')[1:])))
if len(_x.split('||')) != 11:
    raise SystemExit(f'LỖI đợt 4 Văn Xương: dòng 《選擇紀要》 không đủ 10 ô: {_x}')
doi_chieu('Văn Xương (選擇紀要)', V_VX_CT, _S['vanXuong']['quyTac']['bang'])
_so('Văn Xương (果老星宗 q568)', _bang_nc(_m, 'quaLaoTinhTo_q568_bang'), _S['vanXuong']['quyTac']['bang'], (9, [], ['Tân']))
_so('Văn Xương (果老星宗 q587)', _bang_nc(_m, 'quaLaoTinhTo_q587_choKoujue'), _S['vanXuong']['quyTac']['bang'], (9, [], ['Tân']))
_e = _S['vanXuong']
_e['nguon']['coThu'] = (_chuoi_dan(_CT_KY, _d, _x, '《選擇紀要》上編 — bảng 歲貴·歲祿·文昌星·文曲星 (年干。橫看)')
                        + ' ‖ ' + _nc(_m, '庚豬辛犬壬逢虎') + ' ‖ ' + _nc(_m, '庚豬辛戌壬逢虎'))
_e['nguon']['viet'].append('Đông Quang: Sao VĂN XƯƠNG trong môn Tứ trụ (dongquangus.com, truy cập 27/12/2026)')
_e['nguon']['kiemChung'] = ('cổ thư (《選擇紀要》上編 bảng 年干 — ghi chú 「祿前四位」 — khớp 10/10; 《果老星宗》 圖書集成 q568 口诀 「庚豬辛犬」 và q587 「庚豬辛戌」 khớp 9/10, '
                            'LỆCH ô Tân: cổ thư 戌 (Tuất) — engine Tý) + nguồn hiện đại (ncc.com.tw bảng; zhuxingsheng.com 口诀 「庚猪辛鼠」 — khớp 10/10) '
                            '+ nguồn Việt (dongquangus.com khớp 10/10; kaigold.vn)')
_e['nguon']['capDo'] = CAP_L
_e['bienThe'] = hop_chu(_e.get('bienThe'),
    '《果老星宗》 (q568/q587) để Tân → 戌 (lời giải: 「獨辛不以生，而以戌為文昌」); engine theo 《選擇紀要》 và các nguồn hiện đại/Việt: Tân → Tý. '
    'Dòng口诀 q568 chép 「丙戊申宮丁巳雞」 (khác q587 「丁己雞」; lời giải và dòng bảng q568 đều cho 丁/己 → 酉) — ghi nguyên văn, không sửa.',
    'dongquangus.com khớp về giá trị nhưng nguyên văn có 2 chỗ ghi sai tên can (「đinh, tị thấy dậu」 — tị là lỗi gõ của kỷ; 「hợi thấy mão」 — hợi là lỗi gõ của quý).',
    'Rà soát 27/12/2026 (đợt 4b): trước đây ghi "CHỈ nguồn Việt (1 nguồn)" — nay có cổ thư.')

# ── 天醫 (Thiên Y): cổ thư duy nhất 《協紀辨方書》 cho cách KHÁC (正月起戌); cách engine có ở 3 nguồn hiện đại + 1 Việt ──
_m = NC4B['A']['thienY']
_t95 = _tim(_m, '正月生见丑')['trich']
V_TY = {_thang_chi(SO_THANG_HAN[a]): HAN_CHI[b] for a, b in re.findall(r'(正|十一|十二|十|[一二三四五六七八九])月生见([子丑寅卯辰巳午未申酉戌亥])', _t95)}
doi_chieu('Thiên Y (china95.net)', V_TY, _S['thienY']['quyTac']['bang'])
if '正月起戌順行十二辰' not in _tim(_m, '厯例曰天醫者正月起戌')['trich']:
    raise SystemExit('LỖI đợt 4 Thiên Y: 《協紀辨方書》 không thấy 「正月起戌順行十二辰」')
_e = _S['thienY']
_e['nguon']['coThu'] = _nc(_m, '厯例曰天醫者正月起戌')
_e['nguon']['viet'].append('Đông Quang: Sao THIÊN Y trong môn Tứ trụ (dongquangus.com, truy cập 27/12/2026)')
_e['nguon']['kiemChung'] = ('cổ thư DUY NHẤT có phép 天醫 là 《協紀辨方書》卷四 — sách TRẠCH NHẬT, cho cách KHÁC: 「正月起戌順行十二辰」 (Dần → Tuất = chi tháng + 8) — lệch 12/12 so với engine; '
                            'cách của engine (chi tháng − 1: 「正月生见丑」) có ở china95.net, shenjige.cn (khớp 12/12), k.sina.cn (「今人流传月令后一位“病符”为“天医”，可留备一说」), '
                            'xifengduzui.com (nêu cả hai cách) và dongquangus.com (Việt, khớp 12/12)')
_e['nguon']['capDo'] = CAP_L
_e['bienThe'] = hop_chu(_e.get('bienThe'),
    'Ba cách đang lưu hành: (1) chi tháng − 1 — engine; 「正月生见丑，二月生见寅…」 (china95.net, shenjige.cn, k.sina.cn, dongquangus.com); '
    '(2) 《協紀辨方書》 「正月起戌」 (chi tháng + 8) — cổ thư duy nhất, sách trạch nhật; xifengduzui.com nêu cả hai và cho là trong âm dương ngũ hành lấy 《協紀辨方書》 làm chuẩn; '
    '(3) 「天医：正月起辰」 — k.sina.cn nêu thêm (cùng trang ghi 地医：正月起戌). Engine giữ cách (1) vì là cách các nguồn tứ trụ (Trung + Việt) đang dùng; không có cổ thư nào xác nhận cách (1).',
    'dongquangus.com ghi 「chi tháng tí còn gặp hơi」 — hơi là lỗi gõ của hợi.',
    'Rà soát 27/12/2026 (đợt 4b): trước đây ghi "CHỈ nguồn Việt (1 nguồn: kaigold.vn)".')

# ── 國印 (Quốc Ấn): 《果老星宗》 圖書集成 q568 —口诀 + bảng, khớp 10/10 ──
_m = NC4B['A']['quocAn']
_d, _x = _dong_doc(_Q568, '國印：')
V_QA_CT = dict(zip(CAN, (HAN_CHI[c] for c in re.findall(f'[{_H_CHIS}]', _x))))
doi_chieu('Quốc Ấn (果老星宗 q568)', V_QA_CT, _S['quocAn']['quyTac']['bang'])
_d2, _x2 = _dong_doc(_Q568, '祿前八位號')
_ct_qa = ''.join({v: k for k, v in HAN_CHI.items()}[V_QA_CT[c]] for c in CAN)
_e = _S['quocAn']
_e['nguon']['coThu'] = (_chuoi_dan(_Q568, _d, _x, '《果老星宗》 — 圖書集成 q568, bảng 星命: dòng 國印') + ' ‖ '
                        + _chuoi_dan(_Q568, _d2, _x2, '《果老星宗》 — 圖書集成 q568,口诀 祿勳陽刃唐符國印')
                        + ' ‖ ' + _nc(_m, '唐符者，值年之星也') + ' ‖ ' + _nc(_m, '惟张果老通玄先生命理'))
_e['nguon']['kiemChung'] = (f'cổ thư (《果老星宗》 圖書集成 q568:口诀 「祿前八位號唐符，第九名為國印宮」 + bảng 「{_ct_qa}」 theo 10 can — khớp 10/10; '
                            'q570 định nghĩa 「唐符者，值年之星也。國印者，朝廷之印也」; 《神峰通考》 nói 唐符国印 là của 張果老通玄先生) + nguồn Việt (4 nguồn đồng thuận 10/10)')
_e['nguon']['capDo'] = CAP_K
_e['bienThe'] = hop_chu(_e.get('bienThe'),
    'Tên 國印貴人 là cách gọi của nguồn Việt; cổ thư (hệ 果老) chỉ gọi 國印 — 《神峰通考》: 「惟张果老通玄先生命理，专用此二星取贵」. '
    'Cùng bảng 唐符 / 飛刃 (q568) = sat Phi Đao (id phiDao). Rà soát 27/12/2026 (đợt 4b): trước đây ghi "CHỈ nguồn Việt".')

# ── 福星貴人 (Phúc Tinh Quý Nhân): 《神峰通考》口诀 khớp 8/10; 《三命通會》卷六 và bảng 《選擇紀要》 lệch ──
_m = NC4B['A']['phucTinhQuyNhan']
_t = _tim(_m, '甲丙相邀入虎乡')['trich']
V_FS_CT = {HAN_CAN[c]: ['Dần', 'Tý'] for c in re.search(f'([{_H_STEMS}]{{2}})相邀入虎乡，更逢.穴', _t).group(1)}
for _a, _b in re.findall(f'([{_H_STEMS}])([{_H_CHIS}])', _t):
    V_FS_CT[HAN_CAN[_a]] = [HAN_CHI[_b]]
V_FS_CT.update({HAN_CAN[c]: ['Sửu'] for c in re.search(f'([{_H_STEMS}]{{2}})逢牛', _t).group(1)})
V_FS_CT[HAN_CAN[re.search(f'([{_H_STEMS}])赶马头', _t).group(1)]] = ['Ngọ']
V_FS_CT[HAN_CAN[re.search(f'([{_H_STEMS}])带巳', _t).group(1)]] = ['Tỵ']
V_FS_CT[HAN_CAN[re.search(f'([{_H_STEMS}])骑龙背', _t).group(1)]] = ['Thìn']
_so('Phúc Tinh Quý Nhân (神峰通考)', V_FS_CT, _S['phucTinhQuyNhan']['quyTac']['bang'], (8, ['Ất', 'Quý'], []))
_t6 = _tim(_m, '甲人见丙寅、丙子')['trich']
V_FS_6 = {HAN_CAN[a]: [HAN_CHI[x[1]] for x in re.findall(f'[{_H_STEMS}][{_H_CHIS}]', b)] for a, b in re.findall(f'([{_H_STEMS}])人见((?:[{_H_STEMS}][{_H_CHIS}][、，]?)+)', _t6.split('余倒推')[0])}
_so('Phúc Tinh Quý Nhân (三命通會 卷六)', V_FS_6, _S['phucTinhQuyNhan']['quyTac']['bang'], (1, ['Ất'], []))
_d, _x = _dong_doc(_CT_KY, '|福星貴人')
V_FS_KY = dict(zip(CAN, ([HAN_CHI[c] for c in o.strip()] for o in _x.split('||')[1:])))
_so('Phúc Tinh Quý Nhân (選擇紀要)', V_FS_KY, _S['phucTinhQuyNhan']['quyTac']['bang'], (5, ['Giáp', 'Ất', 'Bính', 'Quý'], ['Đinh']))
_e = _S['phucTinhQuyNhan']
_e['nguon']['coThu'] = (_nc(_m, '甲丙相邀入虎乡') + ' ‖ ' + _nc(_m, '甲人见丙寅、丙子') + ' ‖ '
                        + _chuoi_dan(_CT_KY, _d, _x, '《選擇紀要》上編 — bảng 天官貴人·福星貴人 (theo can)'))
_e['nguon']['kiemChung'] = ('cổ thư — 3 bản, 3 cách: 《神峰通考》口诀 khớp 8/10 can (Ất/Quý cổ thư chỉ nêu Sửu — 牛; engine Mão + Sửu); '
                            '《三命通會》卷六 chỉ định nghĩa Giáp (丙寅、丙子) và Ất (丁亥、丁丑), nói 「是以年论」; bảng 《選擇紀要》 khớp 5/10, lệch Đinh (Dậu — engine Hợi) '
                            '+ nguồn Việt (ptm, dongquangus đồng thuận 10/10; lophoctutru: can năm hoặc can ngày)')
_e['nguon']['capDo'] = CAP_L
_e['bienThe'] = hop_chu(_e.get('bienThe'),
    '《選擇紀要》 còn định nghĩa khác 「天干食神 一名福星貴人…日干生時干曰福星貴人」 (ngày can sinh giờ can) — không phải bảng, không dùng. 《神峰通考》口诀 để Ất/Quý chỉ gặp Sửu; engine theo nguồn Việt (Mão và Sửu). '
    'Rà soát 27/12/2026 (đợt 4b): trước đây ghi "chỉ nguồn Việt".')

# ── 學士 (Học Sĩ): chưa thấy cổ thư; zhuxingsheng.com có đúng bảng dưới tên 學堂 ──
_m = NC4B['A']['hocSi']
_t = _tim(_m, '学堂取天干五行之长生位')['trich']
V_HS = {HAN_CAN[a]: HAN_CHI[b] for a, b in re.findall(f'([{_H_STEMS}])([{_H_CHIS}])', _t.split('：')[1])}
doi_chieu('Học Sĩ (zhuxingsheng 學堂)', V_HS, _S['hocSi']['quyTac']['bang'])
if '长生乃学堂之正位' not in _tim(_m, '论学堂词馆')['trich']:
    raise SystemExit('LỖI đợt 4 Học Sĩ: không thấy đoạn 論學堂詞館 của 《三命通會》卷三')
_e = _S['hocSi']
_e['nguon']['kiemChung'] += ('; đợt 4b (27/12/2026): cổ thư KHÔNG có thần sát 學士 (68 lần 學士/学士 trong 142 file .txt đều là chức danh); '
                             'zhuxingsheng.com (Trung) có đúng bảng này dưới tên 學堂 — 「学堂取天干五行之长生位：甲亥、乙午、…」 khớp 10/10; '
                             '《三命通會》卷三 論學堂詞館 lấy 學堂 theo NẠP ÂM của trụ năm — khác bảng')
_e['nguon']['capDo'] = CAP_M

# ── 四廢 (Tứ Phế): 《五行精紀》 + 《協紀辨方書》 khớp 10/10; dị bản 圖書集成 q600 (丁未 thay 丁巳) ──
_m = NC4B['A']['tuPhe']
_t = _tim(_m, '春庚申辛酉夏壬子癸亥秋甲寅乙卯冬丙午丁巳')['trich']
V_TP = {}
for _mua, _vu in re.findall(r'(春|夏|秋|冬)((?:[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥])+)', _t):
    for _th in _HAN_MUA[_mua]:
        V_TP[_th] = [han_sang_viet(x) for x in re.findall(f'[{_H_STEMS}][{_H_CHIS}]', _vu)]
doi_chieu('Tứ Phế (協紀辨方書 q05)', V_TP, _S['tuPhe']['quyTac']['bang'])
_tk = _tim(_m, '【四废日】')['trich']
V_TP_KY = {}
for _mua, _vu in re.findall(r'(春|夏|秋|冬)((?:[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥][、，]?)+)', _tk):
    for _th in _HAN_MUA[_mua]:
        V_TP_KY[_th] = [han_sang_viet(x) for x in re.findall(f'[{_H_STEMS}][{_H_CHIS}]', _vu)]
doi_chieu('Tứ Phế (五行精紀)', V_TP_KY, _S['tuPhe']['quyTac']['bang'])
if '丁未' not in _tim(_m, '又添辛酉、癸亥、乙卯、丁未')['trich']:
    raise SystemExit('LỖI đợt 4 Tứ Phế: dị bản q600 không thấy 丁未')
_e = _S['tuPhe']
_e['nguon']['coThu'] = _nc(_m, '【四废日】') + ' ‖ ' + _nc(_m, '春庚申辛酉夏壬子癸亥秋甲寅乙卯冬丙午丁巳') + ' ‖ ' + _nc(_m, '又添辛酉、癸亥、乙卯、丁未')
_e['nguon']['kiemChung'] = ('cổ thư (《五行精紀》【四废日】 「春庚申、辛酉，夏壬子、癸亥，秋甲寅乙卯，冬丙午，丁巳」 và 《協紀辨方書》卷五 歴例 — hai bản khớp 10/10 ngày; '
                            'giải rõ chỗ bất định của nguồn Việt mùa đông: Bính Ngọ + Đinh Tỵ (không phải Bính Tý); dị bản 圖書集成 q600 「春庚申，夏壬子，秋甲寅，冬丙午，三曆會同，又添辛酉、癸亥、乙卯、丁未」 — '
                            'lệch 1 ngày: 丁未 thay 丁巳) + nguồn Việt (5 nguồn)')
_e['nguon']['capDo'] = CAP_L
_e['bienThe'] = hop_chu(_e.get('bienThe'),
    'Rà soát 27/12/2026 (đợt 4b): có cổ thư — mùa đông là Bính Ngọ + Đinh Tỵ (ptm và ảnh 16 đúng; lophoctutru ghi "bính tý" là sai). 《五行精紀》 còn nêu 大四废日 (春申酉，夏亥子，秋寅卯，冬巳午 — theo chi, khác bảng) — không nạp. '
    '《協紀辨方書》 là sách trạch nhật (「其日忌出軍征伐造舍迎親…」), 五行精紀 / q600 là sách mệnh.')

# ── 流霞 (Lưu Hà): 《神峰通考》口诀 khớp 10/10 ──
_m = NC4B['A']['luuHa']
_t = _tim(_m, '甲鸡乙犬丙羊加')['trich']
V_LH = {HAN_CAN[a]: _TV_HAN[b] for a, b in re.findall(f'([{_H_STEMS}])(?:是|见|逐)?([鸡犬羊猴蛇马龙兔猪虎])', _t)}
doi_chieu('Lưu Hà (神峰通考)', V_LH, _S['luuHa']['quyTac']['bang'])
_e = _S['luuHa']
_e['nguon']['coThu'] = _nc(_m, '甲鸡乙犬丙羊加')
_e['nguon']['kiemChung'] = 'cổ thư (《神峰通考》 流霞杀 「甲鸡乙犬丙羊加，丁是猴乡戊见蛇，己马庚龙辛逐兔，壬猪癸虎是流霞」 — khớp 10/10) + nguồn hiện đại (zhuxingsheng.com cùng口诀, khớp 10/10) + nguồn Việt (ptm)'
_e['nguon']['capDo'] = CAP_K
_e['bienThe'] = hop_chu(_e.get('bienThe'),
    'Rà soát 27/12/2026 (đợt 4b): có cổ thư 《神峰通考》 (bản wikitext tải đợt 2 đã chứa 流霞杀) — chấm dứt chỗ bất định: Đinh → THÂN (「丁是猴乡」); dòng diễn nghĩa "gặp Dậu" của ptm là lỗi.')

# ── 十靈日 (Thập Linh Nhật): chưa thấy cổ thư; 3 nguồn Trung hiện đại khớp 10/10 ──
_m = NC4B['A']['thapLinhNhat']
_t = _tim(_m, '日柱是（甲辰、乙亥')['trich']
DS_TL = {han_sang_viet(x) for x in re.findall(f'[{_H_STEMS}][{_H_CHIS}]', _t.split('（')[1].split('）')[0])}
if sorted(DS_TL) != sorted(_S['thapLinhNhat']['quyTac']['danh']):
    raise SystemExit(f'LỖI đợt 4 Thập Linh Nhật: danh sách nguồn ≠ engine: {sorted(DS_TL)}')
for _c in ('丙辰、丁酉、戊午、', '庚戌、庚寅、辛亥、壬寅、癸未'):
    if not any(_c in (n.get('trich') or '') for n in _m['nguon']):
        raise SystemExit(f'LỖI đợt 4 Thập Linh Nhật: thiếu nguồn hiện đại chứa {_c}')
_e = _S['thapLinhNhat']
_e['nguon']['viet'].append('Tự điển Phật học online — mục Thần Sát (10) Thập Linh Nhật (十靈日) — chỉ nhắc tên (phatgiao.org.vn, truy cập 27/12/2026)')
_e['nguon']['kiemChung'] = ('chưa thấy cổ thư (0 lần 十靈/十灵 trong 142 file .txt đã tải; Wikisource search không ra) — 3 nguồn Trung hiện đại (sina.cn ×2, sohu.com) liệt kê đúng 10 ngày của engine '
                            '(khớp 10/10 — xác nhận cả Canh Tuất và Canh Dần); dị bản: sohu.com 「通书刊载的十灵日只有癸未日」 (1 ngày); nguồn Việt: ptm (bảng) + phatgiao.org.vn (chỉ nhắc tên)')
_e['nguon']['capDo'] = CAP_M
_e['bienThe'] = hop_chu(_e.get('bienThe'), 'Rà soát 27/12/2026 (đợt 4b): 3 nguồn Trung hiện đại xác nhận đủ 10 ngày (kể cả Canh Tuất và Canh Dần).')

# ── 飛刃 / 唐符 (Phi Đao): bảng 果老星宗 q568 khớp 10/10; tên 飛刀 không có trong cổ thư ──
_m = NC4B['A']['phiDao']
_d, _x = _dong_doc(_Q568, '《飛刃》：')
V_PD_CT = dict(zip(CAN, (HAN_CHI[c] for c in re.findall(f'[{_H_CHIS}]', _x))))
doi_chieu('Phi Đao (果老星宗 q568 bảng 飛刃)', V_PD_CT, _S['phiDao']['quyTac']['bang'])
_d3, _x3 = _dong_doc(_Q568, '《唐符》')
_e = _S['phiDao']
_e['nguon']['coThu'] = (_chuoi_dan(_Q568, _d, _x, '《果老星宗》 — 圖書集成 q568, bảng 星命: dòng 《飛刃》') + ' ‖ '
                        + _chuoi_dan(_Q568, _d3, _x3, '《果老星宗》 — 圖書集成 q568: dòng 《唐符》 (唐符即飛刃)')
                        + ' ‖ ' + _nc(_m, '祿前八位號「唐符」，第九名為「國印宮。」'))
_e['nguon']['kiemChung'] = ('cổ thư — bảng engine KHỚP 10/10 với bảng 《飛刃》 (圖書集成 q568; 「唐符即飛刃也」 — chi xung với 陽刃, 「祿前八位號唐符」); '
                            'tên 飛刀 KHÔNG có trong cổ thư đã tra (0 lần 飛刀/飞刀 trong 142 file; Wikisource search toàn tiểu thuyết) — đây là đối chiếu BẢNG, không kết luận về tên '
                            '+ nguồn Việt (ptm); phatgiao.org.vn gọi 飛刃 là "Phi Nhận"')
_e['nguon']['capDo'] = CAP_K
_e['bienThe'] = hop_chu(_e.get('bienThe'),
    'Rà soát 27/12/2026 (đợt 4b): "Phi Đao" của ptm nhiều khả năng là 飛刃 (bảng trùng 10/10); nguồn hiện đại dùng đúng tên 飛刀 với bảng này chưa tải được (zhihu 403). Chữ 飛刀 không có trong cổ thư — chỉ khớp về BẢNG.')

# ── 旌德煞 (Tân Đức Sát): thêm bản 圖書集成 q557 《月德貴人》 + nguồn hiện đại/Việt ──
_m = NC4['A3']
_t = _tim(_m, '寅午戌月丙，申子辰月壬，亥卯未月甲，巳酉丑月庚')['trich']
V_TD = {}
for _nhom, _can in re.findall(f'([{_H_CHIS}]{{3}})月([{_H_STEMS}])', _t):
    for _c in _nhom:
        V_TD[HAN_CHI[_c]] = HAN_CAN[_can]
doi_chieu('Tân Đức Sát (圖書集成 q557 月德貴人)', V_TD, _S['tanDucSat']['quyTac']['bang'])
if V_TD != _S['nguyetDuc']['quyTac']['bang']:
    raise SystemExit('LỖI đợt 4: bảng q557 月德貴人 ≠ bảng Nguyệt Đức của engine (đã ghi là trùng)')
_e = _S['tanDucSat']
_e['nguon']['coThu'] += ' ‖ ' + _nc(_m, '寅午戌月丙，申子辰月壬，亥卯未月甲，巳酉丑月庚')
_e['nguon']['viet'].append('kaigold.vn "Thần Sát Của Tứ Trụ" — mục Nguyệt đức quý nhân (bảng tháng → can; trùng bảng này) (kaigold.vn, truy cập 27/12/2026)')
_e['nguon']['kiemChung'] = ('cổ thư (4 bản chữ: 《五行精紀》 nói rõ 「月…日时」; 《三命通會》 2 bản cùng 4 nhóm nhưng không ghi 月/人; 《圖書集成》 q557 《月德貴人》 「寅午戌月丙，申子辰月壬，亥卯未月甲，巳酉丑月庚」 — '
                            'bảng lập lại từ nguyên văn khớp 12/12) + nguồn hiện đại (sohu 琴鹤堂 「其一，月德贵人即是旌德」; 福山堂 bảng 以月支為主 dòng 17 — 12/12) '
                            '+ nguồn Việt (kaigold — mục "Nguyệt đức quý nhân", 12/12)')
_e['nguon']['capDo'] = CAP_K
_e['bienThe'] = hop_chu(_e.get('bienThe'),
    'Bảng loại 1 TRÙNG khít sat Nguyệt Đức (id nguyetDuc): cùng 12 tháng → can (kiểm bằng chương trình khi sinh). Giữ 2 id vì cổ thư đặt tên riêng 旌德 và dùng cho NGÀY/GIỜ gặp can đó; kaigold gọi bảng này là "Nguyệt đức quý nhân". '
    'Rà soát 27/12/2026 (đợt 4): trước đây ghi "chỉ cổ thư".')

# ── 旌钺煞 loại 1 (Tân Việt Sát): nguồn hiện đại — bảng khớp, mỏ neo khác nhau (năm ↔ tháng) ──
_t = _tim(_m, '寅午戌人寅时，亥卯未人亥时，甲子辰人申时，巳酉丑人巳时')['trich']
_e = _S['cuongVietSatLoai1']
_e['nguon']['kiemChung'] += ('; đợt 4 (27/12/2026) — nguồn hiện đại: sohu 琴鹤堂 「时柱喜见年命三合长生…寅午戌人寅时，亥卯未人亥时，甲子辰人申时，巳酉丑人巳时」 '
                             '(neo chi NĂM → chi GIỜ, như engine; 3 thí dụ 《子平真诠》: 卯人见亥时, 寅人见寅时, 亥人见亥时); 福山堂 đặt 旌鉞1 vào bảng 以月支為主 (chi THÁNG → giờ) — '
                             'bảng 12/12 khớp ở cả hai, chỉ khác MỎ NEO')
if not any('卯人见亥时为旌钺煞' in (n.get('trich') or '') for n in _m['nguon']):
    raise SystemExit('LỖI đợt 4 Tân Việt Sát: không thấy thí dụ 《子平真诠》')
_e['nguon']['capDo'] = CAP_L
_e['bienThe'] = hop_chu(_e.get('bienThe'),
    'Rà soát 27/12/2026 (đợt 4): mỏ neo chi NĂM → chi GIỜ được 琴鹤堂 nói rõ (「年命三合长生」) và 3 thí dụ xác nhận; 福山堂 thì tra theo chi THÁNG. Nguyên văn 琴鹤堂 chép 「甲子辰人申时」 (chữ 甲 thay 申 — lỗi chép của 申子辰).')

# ── 鬼門關 (Quỷ Môn Quan): nguồn thứ hai — bảng 12 cặp của sina.cn ──
_m = NC4['A2']
_t = _tim(_m, '子年逢酉时')['trich']
V_QM = {HAN_CHI[a]: HAN_CHI[b] for a, b in re.findall(f'([{_H_CHIS}])(?:年逢|生达)([{_H_CHIS}])时', _t)}
doi_chieu('Quỷ Môn Quan (sina.cn)', V_QM, _S['quyMonQuan']['quyTac']['bang'])
_e = _S['quyMonQuan']
_e['nguon']['kiemChung'] += ('; nguồn thứ hai (đợt 4, 27/12/2026): sina.cn bảng 12 cặp 「子年逢酉时…亥年逢辰时」 khớp 12/12 (nguyên văn có lỗi chữ 「未生达寅时」 = 未年逢寅时); '
                             '《星平会海》 c5 (suanzhun.net) và bản dịch thơ lyso.vn nêu đúng 6/6 cặp như 《五行精紀》; sjxfs168.com lệch 4 cặp (Thìn→Tuất, Tỵ→Hợi, Tuất→Thìn, Hợi→Tỵ)')
_e['bienThe'] = hop_chu(_e.get('bienThe'), 'sjxfs168.com (Trung) viết 「卯辰巳生人、申戌亥为刑 / 酉戌亥生人、子辰巳难乎」 → Thìn→Tuất, Tỵ→Hợi, Tuất→Thìn, Hợi→Tỵ (đổi chỗ 2 cặp so với phatgiao / sina) — ghi hết, không chọn thay.')

# ── 天官貴 (Thiên Quan — 《五行精紀》): 3 cổ thư cùng họ口诀 + nguồn hiện đại nói rõ neo can năm; trùng tên với 2 bảng khác ──
_m = NC4['A1']
_e = _S['thienQuan']
_b = _e['quyTac']['bang']
_so('Thiên Quan (q557)', _bang_nc(_m, 'coThu_tuShuJiCheng_q557_天福貴人'), _b, (10, [], []))
_so('Thiên Quan (事林廣記)', _bang_nc(_m, 'coThu_shiLinGuangJi_c11_官星貴'), _b, (10, [], []))
_so('Thiên Quan (星學大成)', _bang_nc(_m, 'coThu_xingXueDaCheng_c01_官星貴人歌'), _b, (9, [], ['Mậu']))
_so('Thiên Quan (suanzhun)', _bang_nc(_m, 'suanzhun_从年干看'), _b, (10, [], []))
_so('Thiên Quan (琴鹤堂)', _bang_nc(_m, 'sohu_qinHeTang_甲人见X'), _b, (10, [], []))
_e['nguon']['coThu'] += (' ‖ ' + _nc(_m, '甲愛金雞乙愛猴，丁豬丙鼠己寅頭，戊尋玉兔庚壬')
                        + ' ‖ ' + _nc(_m, '甲愛金雞乙愛猴丁猪丙鼠巳寅頭戊尋玉兔庚宜馬')
                        + ' ‖ ' + _nc(_m, '甲愛金鷄乙愛猴丁猪丙䑕巳寅頭'))
_e['nguon']['kiemChung'] += ('; đợt 4 (27/12/2026): 3 cổ thư cùng họ口诀 — 《圖書集成》 q557 《天福貴人》 (10/10), 《事林廣記》續集 c11 官星貴 (10/10), 《星學大成》c01 論官星貴人歌 (9/10 — ô Mậu: Ngọ); '
                             'nguồn hiện đại nói rõ neo CAN NĂM: suanzhun.net 《五行精紀注释》 (「从年干看」; 「用于命局，年干看他柱」), sohu 琴鹤堂 (「以年干或日干取正官禄位」 + 2 thí dụ 《三车一览》)')

# ── 天官貴人 (Thiên Quan Quý Nhân — 《淵海子平》): bảng KHÁC bảng 天官貴 《五行精紀》; trùng tên — nạp riêng ──
_t = _tim(_m, '天官遁甲入羊裙')['trich']
V_TGQN = {HAN_CAN[a]: HAN_CHI[b] for a, b in re.findall(f'([{_H_STEMS}])见([{_H_CHIS}])', _t)}
if sorted(V_TGQN) != sorted(CAN):
    raise SystemExit(f'LỖI đợt 4 Thiên Quan Quý Nhân: không đọc đủ 10 can từ 163.com: {V_TGQN}')
_t2 = _tim(_m, '| 天官貴人 | 未 | 辰')['trich']
_o_tg = [o.strip() for o in next(l for l in _t2.split('\n') if '天官貴人' in l).strip().strip('|').split('|')]
if len(_o_tg) != 11:
    raise SystemExit(f'LỖI đợt 4 Thiên Quan Quý Nhân: dòng 福山堂 không đủ 10 ô: {_o_tg}')
V_TG_FS = dict(zip(CAN, (HAN_CHI[c] for c in _o_tg[1:])))
_so('Thiên Quan Quý Nhân (福山堂 bảng 年干)', V_TG_FS, V_TGQN, (9, [], ['Canh']))
_t_tyk = _tim(_m, 'Giáp nhân kiến Mùi')['trich']
V_TG_TYK = {a: b for a, b in re.findall(f'({"|".join(CAN)})\\s+(?:nhân kiến\\s+|kiến\\s+)?({"|".join(CHI)})', _t_tyk)}
_lech_tyk = sorted((c for c in CAN if V_TG_TYK.get(c) != V_TGQN[c]), key=CAN.index)
if len(V_TG_TYK) != 10 or _lech_tyk != ['Đinh', 'Mậu', 'Kỷ', 'Canh', 'Nhâm']:
    raise SystemExit(f'LỖI đợt 4 Thiên Quan Quý Nhân: thayungkhiem lệch ở {_lech_tyk} (mong Đinh, Mậu, Kỷ, Canh, Nhâm): {V_TG_TYK}')
_ma_tv = next(x for x in json.load(open(os.path.join(ROOT, 'packages', 'engine', 'data', 'tu-vi', 'sao-tap-quy.json'), encoding='utf-8'))['sao'] if x['ten'] == 'Thiên Quan')['ma']
them('thienQuanQuyNhan', 'Thiên Quan Quý Nhân (天官貴人 — 《淵海子平》; KHÁC bảng 天官貴 《五行精紀》)', '天官貴人', 'cat',
     {'kieu': 'canTraBang', 'tru': ['nhat'], 'chiKhiCo': True, 'bang': V_TGQN},
     '"天官遁甲入羊裙，乙海青龙事可陈…必作清朝头代人" (口诀 《淵海子平》, dẫn theo 163.com); "以生日对应其他地支…以时支见者最佳" — cát; CAN NGÀY → chi cần gặp ở trụ khác (gặp ở GIỜ tốt nhất).',
     {'coThu': None,
      'viet': ['thayungkhiem.vn "Thiên Quan Quý Nhân Trong Tứ Trụ" (khẩu quyết + bảng kiểu Tử Vi — lệch bảng này ở 5 can; xem bienThe) (thayungkhiem.vn, truy cập 27/12/2026)'],
      'kiemChung': ('chưa có cổ thư trên Wikisource (0 lần 「天官遁甲」 trong bản thảo đã tải; 《三命通會》卷十一 chỉ nhắc 「以天官遁甲入羊羣未上有辛」); '
                    'bảng theo口诀 dẫn 《淵海子平》 (163.com) + 福山堂 bảng 年干/神煞 (khớp 9/10 — lệch Canh: Sửu vs Hợi)')},
     hop_chu('Mỏ neo: CAN NGÀY (163.com: 「以生日对应其他地支…以时支见者最佳」; thayungkhiem: 「Mốc tra: Can ngày là chính, can năm là phụ」).',
             f'TRÙNG TÊN — ba bảng KHÁC NHAU: (1) bảng này (《淵海子平》): {_chu(V_TGQN)}; (2) 天官貴 《五行精紀》 (id thienQuan, neo CAN NĂM): {_chu(_b)}; '
             f'(3) bảng 天官 của Tử Vi (sao-tap-quy.json, neo can năm): {_chu(_ma_tv)}. thayungkhiem.vn dùng tên "Thiên Quan Quý Nhân" cho bảng kiểu (3) (lệch bảng này ở '
             f'{"、".join(_lech_tyk)}; ô Tân ghi Thân).'),
     cap=CAP_M)

# ── Ghi nhận tìm kiếm không ra (để không tra lại): 劍鋒煞, 流星火煞 ──
_tim(NC4['A4'], '劍鋒同宫乙未人劍亥鋒夘')
_e = _S['kiemPhongSat']
_e['bienThe'] = hop_chu(_e.get('bienThe'),
    'Rà soát 27/12/2026 (đợt 4): KHÔNG tìm được nguồn thứ hai cho bảng theo tuần — chỉ 《三命通會》卷三 và các bản sao (圖書集成 q601…). 《星學大成》卷20 có đoạn khác '
    '「劍鋒同宫乙未人劍亥鋒夘巳酉人劍鋒俱丑…」 — nhiều chữ nghi lỗi OCR (夘/卯, 巳/已), KHÔNG đọc được thành bảng 6 tuần; cùng quyển gọi 劍鋒 là 福煞 trong bài thơ 「經云劍鋒之煞細推詳」.')
_e = _S['luuTinhHoaSat']
_e['bienThe'] = hop_chu(_e.get('bienThe'),
    'Rà soát 27/12/2026 (đợt 4): KHÔNG có nguồn thứ hai — bảng 12 tháng → chi chỉ có ở chú nhỏ 《星命溯源》卷2; 張果星宗 (đã tải đợt 3) kể cùng thí dụ nhưng chỉ viết 「又加流星等杀」, bỏ chú.')

# ══════════════════════════ ghi file ══════════════════════════
ids = [s_['id'] for s_ in S]
if len(ids) != len(set(ids)):
    raise SystemExit('LỖI: id trùng')
kiem_chung = {}
for s_ in S:
    kiem_chung.setdefault(s_['nguon']['capDo'], []).append(s_['ten'])
    if not s_['nguon'].get('capDo'):
        raise SystemExit(f"LỖI: {s_['id']} chưa có capDo")
    if s_['nguon']['capDo'] not in (CAP_V1, CAP_V2, CAP_M) and not s_['nguon'].get('coThu'):
        raise SystemExit(f"LỖI: {s_['id']} ghi mức có cổ thư nhưng thiếu nguon.coThu")
out = {
    'source': (
        'Thần Sát Tử Bình — bảng GHÉP TỪ NGUỒN bằng packages/engine/scripts/sinh-than-sat.py (27/12/2026): '
        '(1) 《三命通會》(欽定四庫全書本) và 《淵海子平》 trên zh.wikisource.org —口诀/bảng trích trong '
        'docs/tham-khao/than-sat-co-thu.json (327 chuỗi nguyên văn đã đối chiếu máy móc với wikitext thô, kèm revid từng trang; + 43 mục cổ thư lấy trên Wikisource ở đợt 2, ghi ở khóa coThuTuWeb của file nghiên cứu Việt; '
        'bản thảo ở docs/tham-khao/raw/than-sat-co-thu/); (2) nghiên cứu bảng tra tiếng Việt 26–27/12/2026 trong '
        'docs/tham-khao/than-sat-vn-nghien-cuu.json (đợt 1 + đợt 2: thanSat / themNgoaiDanhSach / khongTimThay / coThuTuWeb; bằng chứng ở docs/tham-khao/raw/than-sat-vn/ và raw/than-sat-co-thu-web/) — dùng để so máy với '
        'bảng cổ thư (kết quả ghi trong bienThe) và nạp các sao chỉ có ở nguồn Việt; (3) kaigold.vn "Thần Sát Của Tứ Trụ" '
        '(truy cập 25/12/2026) cho Văn Xương thể phổ biến, Thiên Y và dòng chữ 12 tháng Thiên Đức; '
        '(4) đợt 3 (27/12/2026): docs/tham-khao/tu-binh-nguon-dot3.json — trích nguyên văn của 《五行精紀》《三命通會》(Wikisource + 圖書集成)《選擇紀要》《星命溯源》'
        ' và 1 trang phatgiao.org.vn, kèm bản thảo ở docs/tham-khao/raw/than-sat-dot3/; mọi bảng đợt 3 lập lại từ nguyên văn và đối chiếu với bảng của bước nghiên cứu; '
        '(5) đợt 4 + 4b (27/12/2026): docs/tham-khao/tu-binh-tu-vi-nguon-dot4.json và docs/tham-khao/tu-binh-nguon-dot4b.json — cổ thư 《事林廣記》《星學大成》《圖書集成》q557/q568/q570/q600、'
        '《選擇紀要》《協紀辨方書》《神峰通考》 và trang hiện đại, bản thảo ở docs/tham-khao/raw/nguon-dot4/ và raw/nguon-dot4b/; mỗi trích dẫn được kiểm lại (chuỗi con nguyên vẹn, đúng dòng, sha256) và mỗi bảng lập lại từ nguyên văn rồi so từng ô.'
    ),
    'note': (
        'Thần sát là LỚP PHỤ tham khảo bên cạnh cấu trúc chính (cường nhược, cách cục, dụng thần) — cổ thư tự cảnh báo '
        '"神煞，古有百二十名，其说穿凿支离，造化恐不如是". Trường yNghia là diễn giải TÓM TẮT (METHOD-HEURISTIC). '
        'Trụ áp dụng: "tru" liệt kê trụ nào được tra (nien/nguyet/nhat/thoi); "chiKhiCo": chỉ tính là mang sát khi lá số thật có chi/can đó '
        '(kết quả chỉ liệt kê can/chi thực có trong tứ trụ). Mức kiểm chứng nguon.capDo: '
        '"cổ thư + nguồn Việt (khớp)" / "cổ thư + nguồn Việt (có chỗ lệch)" (lệch ghi trong bienThe) / "chỉ cổ thư" / '
        '"chỉ nguồn Việt (≥2 nguồn)" / "chỉ nguồn Việt (1 nguồn)" / "nguồn hiện đại ≥2 (chưa có cổ thư)". '
        'Đợt 4 + 4b (27/12/2026) nâng mức 11 sát từng "chỉ nguồn Việt": Văn Xương (選擇紀要 khớp 10/10; 果老星宗 lệch ô Tân), Quốc Ấn (果老星宗 q568 khớp 10/10), Tứ Phế (五行精紀 + 協紀辨方書 khớp 10/10; dị bản q600), '
        'Lưu Hà (神峰通考 khớp 10/10), Phi Đao (khớp bảng 飛刃/唐符 果老星宗 — tên 飛刀 không có trong cổ thư), Phúc Tinh Quý Nhân (神峰通考 khớp 8/10), Thiên Y (cổ thư 協紀辨方書 cho cách KHÁC), '
        'Học Sĩ / Thập Linh Nhật (chưa thấy cổ thư; ≥2 nguồn hiện đại khớp 10/10); thêm sat Thiên Quan Quý Nhân (天官貴人 《淵海子平》, khác bảng 天官貴 《五行精紀》). '
        'Đợt 3 (27/12/2026, nguồn docs/tham-khao/tu-binh-nguon-dot3.json) nạp thêm 6 sat có mỏ neo rõ: 旌德煞 (《五行精紀》「寅午戌月丙日时」 — tháng → can ngày/giờ), 旌钺煞 loại 1 (「寅午戌人寅时」 — chi năm → chi giờ), '
        '劍鋒煞 (「甲子旬剑辰锋戌」 — tuần của NĂM theo bản 圖書集成 「甲子旬人」), 鬼門關 (bảng 12 chi của phatgiao.org.vn; 《五行精紀》口诀 khớp 8/12 cặp), 天官貴 (「甲戀金雞乙愛猴」 theo CAN NĂM), 流星火煞 (《星命溯源》 chú nhỏ, tháng → chi). '
        'Chưa nạp vì KHÔNG có bảng đủ: Văn Khúc (cổ thư chỉ có bài 文曲星歌 không có cách tra + 1 bảng chọn ngày theo can năm — 《選擇紀要》), Thiên Thọ (天壽 chỉ là tên cách 天壽朝元 / sao Tử Vi), Thai Tinh (胎星 chỉ nhắc tên; 胎神 = Bạch Hổ sát của hệ thần số), '
        'Thiên Phú (天富 chỉ là sao trạch nhật — bảng tháng → chi ngày — và cung 田宅 của thần số), Phiên Lồng, Ám Kính, Trục Mã (không tìm thấy nguồn nào; 逐馬 chỉ có trong cụm 背祿逐馬; "trục mã" ở trang Việt là sao trạch nhật đồng hành với Trực Mãn). '
        'Đợt 4b (27/12/2026) quét 406 file Việt + web: 6 tên này KHÔNG có bảng tứ trụ nào — chỉ chốt "không tìm thấy". '
        'Cổ thư CÓ口诀 nhưng chưa nạp vì cần hệ 12 CUNG hoặc chỉ là điều kiện (xem docs/tham-khao/tu-binh-nguon-dot3.json mucTieu.moNeo): '
        '日刑煞, 流血煞 (「若在命宫…三合…对宫」 — cần Mệnh cung), 浮沉煞 (cần 12 cung), 水溺煞 (điều kiện 丙子/癸未/癸丑 + 咸池/金神/羊刃 + 纳音克身 trên cả lá), '
        '四煞/五鬼 (3 cách giải nghĩa mâu thuẫn trong chính cổ thư), 背禄逐马 (định nghĩa điều kiện theo can ngày × tháng lệnh, không có bảng tra). '
        'Chỉ được NHẮC TÊN, định nghĩa không đủ: 晦氣煞/轉趾煞 (luật lưu niên, ví dụ chưa đọc duy nhất); 宅舍/破宅煞/田園 (vị trí cung ±5/−1 theo chi năm — ±5 trùng Trạch/Mộ của 宅墓煞); '
        '控神/邀神/窺神/迫神煞 (lưu niên × vị trí thái tuế); 沐浴煞/隔角/折腰煞/执拗煞/平头煞. '
        'Nạp một phần: 浮沉煞 (chỉ vị trí bước 1 — cổ thư luận tiếp theo CUNG); 大耗/小耗 (định nghĩa đông đồng thuận nhất: chi năm +6/+5; dị bản và 3 định nghĩa khác ghi trong bienThe). '
        'Đối chiếu cổ thư trên web (khóa coThuTuWeb của file nghiên cứu Việt, 43 mục): dị bản 春戊/春戌 của 天喜神, 《五行精紀》 đọc khác ở 戟锋煞/天火煞/月煞 — đều ghi trong bienThe từng sat.'
    ),
    'bo': {'tamHop': TAM_HOP, 'bonMua': BON_MUA, 'tuXung': TU_XUNG},
    'thanSat': {s_['id']: s_ for s_ in S},
    'thaiTue': {
        'source': (
            'Vòng 12 Thái Tuế lưu niên — bảng 12 vị trí tính từ chi TUỔI: 19 nguồn Việt / 6 site đồng thuận (docs/tham-khao/than-sat-vn-nghien-cuu.json → thaiTue12, '
            'bằng chứng docs/tham-khao/raw/than-sat-vn/); 6/12 vị trí được 《三命通會》卷三 總論諸神煞 xác nhận (xem thuTu[i].nguon).'
        ),
        'note': (
            'Cách dùng: lấy chi TUỔI (trụ năm) làm gốc, Thái Tuế ở chính chi tuổi, các sao kế đi theo chiều Tý→Sửu→Dần…; '
            'năm lưu niên rơi vào cung sao nào thì "gặp" sao đó. Tên hiển thị theo ptm (Bát Tự) + cổ thư; tenKhac ghi tên gọi khác của nguồn Tử Vi. '
            'yNghia là diễn giải tóm tắt từ nguồn Việt (METHOD-HEURISTIC).'
        ),
        'thuTu': THAI_TUE,
    },
    'thongKe': {
        'soThanSat': len(S),
        'theoLoai': {loai: sum(1 for s_ in S if s_['loai'] == loai) for loai in ('cat', 'trung', 'hung')},
        'theoMucKiemChung': {k: len(v) for k, v in kiem_chung.items()},
        'danhSachKiemChung': kiem_chung,
        'soThaiTue': len(THAI_TUE),
    },
}
json.dump(out, open(F_OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(f'Đã sinh {os.path.relpath(F_OUT, ROOT)}: {len(S)} thần sát + {len(THAI_TUE)} Thái Tuế')
for k in (CAP_K, CAP_L, CAP_C, CAP_V2, CAP_V1, CAP_M):
    v = kiem_chung.get(k, [])
    print(f'  [{k}] {len(v)}: {", ".join(v)}')

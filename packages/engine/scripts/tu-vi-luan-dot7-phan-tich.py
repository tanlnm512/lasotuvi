#!/usr/bin/env python3
"""Đợt 7 — PHÂN TÍCH CÂU LUẬT cổ thư thành cấu trúc cơ học (phiên chính GLM-5.4 viết, 28/12/2026).

Mỗi vế của câu luật được tách thành: danh sách KHOÁ SAO (tên đủ chữ 《全書》 như trong anhXaSao của data đợt 6),
CAN năm sinh, ĐỊA CHI, và `conLai` = phần chữ còn lại sau khi bỏ các token ấy. Engine chỉ đọc kết quả — không tự
đoán câu Hán. Nhận diện chỉ theo BẢNG TOKEN TƯỜNG MINH dưới đây (tên đủ + nhóm viết tắt + chữ lẻ có ngữ cảnh sao);
chữ không nhận diện được nằm ở `conLai`, engine dựa vào đó để biết câu còn điều kiện chưa kiểm được.

Khoá đặc biệt: '禄' (chữ 禄 đứng lẻ) = Lộc Tồn HOẶC Hóa Lộc; '魁钺' = Thiên Khôi hoặc Thiên Việt;
'诸杀' = 6 sát (Kình, Đà, Hỏa, Linh, Kiếp, Không) khi sách nói "加杀/杀曜/凶杀/恶杀"; '四杀' = Kình, Đà, Hỏa, Linh
(theo chính chú thích của sách: "四杀羊陀火铃也" — 卷三 mục 紫微).

Generator bo-sung-tu-vi-luan-dot7.py gọi phan_tich(ds). Chạy riêng để in báo cáo:
    python3 -I packages/engine/scripts/tu-vi-luan-dot7-phan-tich.py
"""
import json
import os
import re
import sys

GOC = '/Users/tanle/Projects/tu-binh'
DOT6 = json.load(open(os.path.join(GOC, 'packages', 'engine', 'data', 'tu-vi', 'luan-giai.json'), encoding='utf-8'))
TEN_DAY_DU = sorted([k for k, v in DOT6['anhXaSao'].items() if v and k != '魁钺'], key=len, reverse=True)

LUC_SAT = ['擎羊', '陀罗', '火星', '铃星', '地劫', '天空']
TU_SAT = ['擎羊', '陀罗', '火星', '铃星']

# ─── bảng nhóm viết tắt / gộp 2 chữ → khoá cơ sở ───
NHOM = {
    '左右': ['左辅', '右弼'], '昌曲': ['文昌', '文曲'], '辅弼': ['左辅', '右弼'], '魁钺': ['魁钺'],
    '羊陀': ['擎羊', '陀罗'], '火铃': ['火星', '铃星'], '铃火': ['铃星', '火星'], '羊铃': ['擎羊', '铃星'], '羊火': ['擎羊', '火星'],
    '空劫': ['天空', '地劫'], '劫空': ['地劫', '天空'],
    '四杀': TU_SAT, '诸杀': LUC_SAT, '凶杀': LUC_SAT, '恶杀': LUC_SAT, '杀曜': LUC_SAT, '杀凑': LUC_SAT, '加杀': LUC_SAT,
    '紫府': ['紫微', '天府'], '府相': ['天府', '天相'], '日月': ['太阳', '太阴'], '阴阳': ['太阴', '太阳'],
    '机月': ['天机', '太阴'], '同梁': ['天同', '天梁'], '梁同': ['天梁', '天同'], '机梁': ['天机', '天梁'], '梁机': ['天梁', '天机'],
    '巨日': ['巨门', '太阳'], '巨机': ['巨门', '天机'], '机巨': ['天机', '巨门'],
    '武贪': ['武曲', '贪狼'], '贪武': ['贪狼', '武曲'], '武府': ['武曲', '天府'], '武相': ['武曲', '天相'], '武破': ['武曲', '破军'],
    '杀破': ['七杀', '破军'], '破杀': ['破军', '七杀'], '贪杀': ['贪狼', '七杀'], '贞杀': ['廉贞', '七杀'], '廉杀': ['廉贞', '七杀'],
    '廉破': ['廉贞', '破军'], '破廉': ['破军', '廉贞'], '贞巨': ['廉贞', '巨门'], '廉巨': ['廉贞', '巨门'], '巨暗': ['巨门'],
    '巨宿': ['巨门'], '机宿': ['天机'], '月宿': ['太阴'], '阴宿': ['太阴'], '梁宿': ['天梁'],
    '科权禄': ['化科', '化权', '化禄'], '权禄': ['化权', '化禄'], '禄权': ['化禄', '化权'], '科权': ['化科', '化权'],
    '权科': ['化权', '化科'], '科禄': ['化科', '化禄'], '禄科': ['化禄', '化科'],
    '刑忌': ['天刑', '化忌'], '羊刃': ['擎羊'], '帝座': ['紫微'], '帝星': ['紫微'], '禄马': ['禄', '天马'],
    '廉真': ['廉贞'], '廉侦': ['廉贞'], '贪狠': ['贪狼'],
    '马头': ['天马'], '流羊': ['擎羊'], '流陀': ['陀罗'], '天禄': ['禄存'], '天魁': ['魁钺'], '天钺': ['魁钺'],
}
# từ chỉ KHÁI NIỆM (không phải sao) chứa chữ của sao — phải nhận trước chữ lẻ
BO_QUA = ['空亡', '劫杀', '寅年申月巳日亥时', '文武', '截路', '空乡', '寅月', '三宿', '天罗', '地网', '罗网', '桃花', '文星', '正曜', '吉曜', '凶曜',
          '恶曜', '吉星', '凶星', '恶星', '耗使', '破耗', '大耗', '小耗', '南极', '北斗', '六甲', '六乙', '六丁', '六丙', '六戊', '六己', '六庚', '六辛', '六壬', '六癸']
# ─── chữ lẻ → khoá; 'hai_ben' = phải có ngữ cảnh sao ở CẢ hai phía (chữ dễ lẫn với từ thường) ───
MOT_CHU = {
    '破': ['破军'], '贪': ['贪狼'], '机': ['天机'], '梁': ['天梁'], '武': ['武曲'], '府': ['天府'],
    '廉': ['廉贞'], '贞': ['廉贞'], '阴': ['太阴'], '月': ['太阴'], '阳': ['太阳'], '日': ['太阳'],
    '昌': ['文昌'], '曲': ['文曲'], '辅': ['左辅'], '左': ['左辅'], '弼': ['右弼'], '右': ['右弼'],
    '禄': ['禄'], '权': ['化权'], '科': ['化科'], '忌': ['化忌'], '羊': ['擎羊'], '刃': ['擎羊'], '陀': ['陀罗'], '铃': ['铃星'], '劫': ['地劫'],
    '紫': ['紫微'], '微': ['紫微'], '帝': ['紫微'], '极': ['紫微'], '魁': ['魁钺'], '钺': ['魁钺'],
    '杀': ['七杀'],
}
MOT_CHU_HAI_BEN = {  # cần ngữ cảnh sao ở CẢ hai phía (chữ lẫn với từ thường: 巨商/巨万, 对照/相会, 同宫/同守…)
    '巨': ['巨门'], '火': ['火星'], '空': ['天空'], '马': ['天马'], '相': ['天相'], '同': ['天同'],
}
# ngữ cảnh sao: chữ được phép kề bên một chữ lẻ để chữ lẻ tính là sao
CHU_SAO = set(''.join(TEN_DAY_DU) + ''.join(NHOM) + ''.join(MOT_CHU) + ''.join(MOT_CHU_HAI_BEN))
DONG_TU = set('同会逢遇值加守夹拱照冲临居于坐立安在到随依兼更并合聚来入重叠朝迎带')
CAN = '甲乙丙丁戊己庚辛壬癸'
CHI = '子丑寅卯辰巳午未申酉戌亥'
NGU_CANH = CHU_SAO | DONG_TU | set('命身男女星宿宫位地上休囚旺衰死墓绝长生无不' + CAN + CHI + '，。；：、')


def _la_sao_le(s, i, ch):
    """Chữ lẻ s[i] có tính là sao không (xét chữ kề trước/sau). Trả về False hoặc danh sách khoá."""
    truoc = s[i - 1] if i > 0 else ''
    sau = s[i + 1] if i + 1 < len(s) else ''
    dau = i == 0 or truoc in '，。；：、 '
    if ch in MOT_CHU_HAI_BEN:
        if not ((dau or truoc in NGU_CANH) and (sau == '' or sau in NGU_CANH)):
            return False
    else:
        if not (dau or truoc in NGU_CANH):
            return False
        if dau and not (sau == '' or sau in NGU_CANH):  # đầu vế: chữ sau phải là ngữ cảnh sao (破财 ≠ 破武)
            return False
    if ch == '同' and not (sau == '' or (sau in CHU_SAO and sau not in '左右辅弼昌曲文') or sau in '，。；：、'):
        return False  # 同宫/同守/同临/同度/同来/同左右 = "cùng"
    if ch == '相' and (sau in '扶助护临会合守度对逢遇值' or truoc in '对照互'):  # 相扶/相会/对照 = từ thường
        return False
    if ch in '曲昌' and sau in '全折直':
        return False
    if ch in '月日' and re.match(rf'[{CAN}][{CHI}]?[{CHI}]?(年|月|日|时)', s[i - 2:i + 3] if i >= 2 else ''):
        return False  # can-chi-tháng/ngày/giờ
    if ch == '杀':
        if truoc in '加四诸凶恶带上御众牛无' or sau in '曜凑羊陀火铃空劫':
            return ['诸杀']
        if truoc in '陀羊铃火劫空':
            return ['诸杀']  # 羊陀杀… = sát tinh nói chung
        return ['七杀']
    return True


def tach_token(s):
    """Tách chuỗi Hán thành list token: (loai, chuỗi, khoá). loai ∈ sao|can|canChiNam|chi|conLai."""
    s = s.replace('戍', '戌')
    out, i, n = [], 0, len(s)
    while i < n:
        m = re.match(rf'[{CAN}][{CHI}](?=生人|年)', s[i:])
        if m:
            out.append(('canChiNam', m.group(0), [m.group(0)]))
            i += 2
            continue
        m = re.match(rf'([{CAN}]+)(生人|人|命|皆为|皆|俱)', s[i:])
        if m is None and i > 0 and s[i - 1] not in CAN:  # chuỗi ≥ 2 can liền nhau = danh sách can (丙丁富贵, 乙辛己丙至公卿)
            m = re.match(rf'([{CAN}]{{2,}})', s[i:])
        if m and (i == 0 or s[i - 1] not in CAN + '二三四五六七八九'):
            out.append(('can', m.group(0), list(m.group(1))))
            i += m.end()
            continue
        m = re.match(r'[六][甲乙丙丁戊己庚辛壬癸]', s[i:])
        if m:
            out.append(('can', m.group(0), [m.group(0)[1]]))
            i += 2
            continue
        tu = next((b for b in BO_QUA if s.startswith(b, i)), None)
        if tu:
            out.append(('conLai', tu, None))
            i += len(tu)
            continue
        m = re.match(rf'[{CHI}]+', s[i:])
        if m:
            run = m.group(0)
            sau = s[i + len(run):i + len(run) + 1]
            truoc = s[i - 1] if i > 0 else ''
            ok = i == 0 or len(run) >= 2 or sau in '宫上位地年月日时生休囚旺衰死墓绝垣中' or truoc in DONG_TU or truoc in CHU_SAO
            if not ok or (run == '子' and sau == '女'):
                out.append(('conLai', run, None))
            else:
                out.append(('chi', run, list(run)))
            i += len(run)
            continue
        tu = next((b for b in TEN_DAY_DU if s.startswith(b, i)), None)
        loai = 'sao'
        if tu is None:
            tu = next((b for b in NHOM if s.startswith(b, i) and not (b == '权禄' and i > 0 and s[i - 1] in '多有带')), None)
        dq = _la_sao_le(s, i, s[i]) if s[i] in MOT_CHU_HAI_BEN else False
        if tu is None and dq:
            tu = s[i]
        if tu is None and s[i] in MOT_CHU and _la_sao_le(s, i, s[i]):
            tu = s[i]
        if tu is not None:
            if len(tu) == 1 and isinstance(_la_sao_le(s, i, tu), list):
                khoa = _la_sao_le(s, i, tu)
            else:
                khoa = NHOM.get(tu) or MOT_CHU.get(tu) or MOT_CHU_HAI_BEN.get(tu) or [tu]
            out.append(('sao', tu, list(khoa)))
            i += len(tu)
            if i < n and s[i] in '星宿' and not s.startswith(('天刑', '天姚'), i):
                out.append(('conLai', '', None))
                i += 1
            continue
        out.append(('conLai', s[i], None))
        i += 1
    return out


def tong_hop(tokens):
    """Gom token → dict {sao, can, canChiNam, chi, conLai} (sao/can/chi giữ thứ tự, không lặp)."""
    kq = {'sao': [], 'can': [], 'canChiNam': [], 'chi': [], 'conLai': '', 'toi': []}
    for loai, chu, khoa in tokens:
        if loai == 'conLai':
            kq['conLai'] += chu
        else:
            if chu not in kq['toi']:
                kq['toi'].append(f'{chu}:{"+".join(khoa)}')
            for k in khoa or []:
                if k not in kq[loai]:
                    kq[loai].append(k)
    return kq


def tach_ve(trich):
    return [v.strip() for v in re.split(r'[，。；：\n]', trich) if v.strip()]


def phan_tich_ve(ve):
    kq = {'nguyenVan': ve, **tong_hop(tach_token(ve))}
    kq['toi'] = ','.join(kq['toi'])
    return kq


def phan_tich_cau_chi(x):
    """dd/sp/dc/dp: từng vế; vế không có chi/sao thì kế thừa từ vế trước (đánh dấu)."""
    ve = [phan_tich_ve(v) for v in tach_ve(x['trich'])]
    for k, v in enumerate(ve):
        if k > 0 and not v['chi']:
            v['chi'] = list(ve[k - 1]['chi'])
            v['chiKeThua'] = True
        if k > 0 and not v['sao'] and x['id'].startswith(('dc', 'dp', 'dd', 'sp')) and v['can']:
            v['sao'] = list(ve[k - 1]['sao'])
            v['saoKeThua'] = True
        if len(v['chi']) > 1 and any(t[0] == 'sao' for t in tach_token(v['nguyenVan'])) \
                and re.search(rf'[{CHI}]+[^{CHI}]+[{CHI}]+', v['nguyenVan'].replace('戍', '戌')):
            v['nhieuChi'] = True
    return {'ve': ve}


def phan_tich_nam(x):
    """tn_<chi>_1/2: từng vế = sao + vị trí + can + kết luận; tn_<chi>_3: danh sách cát / danh sách hung."""
    t = x['trich'].replace('戍', '戌')
    if x['khoi'] in (1, 2):
        ve = []
        for v in tach_ve(t):
            p = phan_tich_ve(v)
            p['viTri'] = ''.join(re.findall(r'在.[宫]?|.{1,2}宫|守岁限|守命及岁限|守命限|守命|在命|及岁限|岁限', v))
            ve.append(p)
        return {'ve': ve}
    cau = [c for c in re.split(r'。', t) if c.strip()]
    assert len(cau) == 2, (x['id'], cau)
    m1 = re.match(r'(.+?)，(.+)$', cau[0])
    m2 = re.match(r'[若如][遇值](.+?)，(.+)$', cau[1])
    assert m1 and m2, (x['id'], cau)
    return {'cat': {'nguyenVan': m1.group(1), **tong_hop(tach_token(m1.group(1)))},
            'khangDinh': m1.group(2),
            'hung': {'nguyenVan': m2.group(1), **tong_hop(tach_token(m2.group(1)))},
            'ketHung': m2.group(2)}


QUAI_CHI = {'坎': ['子'], '离': ['午'], '震': ['卯'], '巽': ['巳', '亥'], '艮': ['丑', '未'], '兑': ['酉'], '乾': ['戌', '亥'], '坤': ['未', '申']}
NGU_HANH = '金木水火土'


def phan_tich_ngu_hanh(x):
    ve = []
    for v in tach_ve(x['trich']):
        m = re.search(rf'[{NGU_HANH}]', v)
        q = re.findall('[' + ''.join(QUAI_CHI) + ']', v)
        ve.append({'nguyenVan': v, 'nguHanh': m.group(0) if m else None, 'quai': q,
                   'chi': [c for g in q for c in QUAI_CHI[g]]})
    assert sum(1 for v in ve if v['nguHanh']) == 5, (x['id'], ve)
    return {'ve': ve}


# ─── 论诸星同垣: câu "đơn giản" = chỉ gồm tên sao + động từ + kết luận, KHÔNG có chữ điều kiện dưới đây ───
DIEU_KIEN_CAM = set('庙旺陷得利益平昼夜早晚暮男女命身宫位地垣度乡迁财官福田妻疾奴子父兄貌限岁流年运格东西南北中单迭生死墓绝胎反背入出祖内外前边方分星曜重'
                 '无不非吉凶夹冲拱朝照临守虎兔龙蛇猴鸡狗猪力士')


# chữ có trong PHẦN CHÚ của sách → chú nêu điều kiện ngoài câu 7 chữ (Mệnh/Thân ở đâu, giới, sinh ngày đêm, hạn, độ sáng…) → không tự ghép
CHU_DIEU_KIEN = set('命身宫居迁女男夜昼早晚限岁流年运陷墓绝')


def phan_tich_to_hop(x):
    t = x['trich']
    cau, _, chu = t.partition('  ')
    tokens = tach_token(cau)
    p = tong_hop(tokens)
    con_lai = re.sub(r'[，。；]', '', p['conLai'])
    loai = 'cau'
    if re.fullmatch(r'\S+\s+(?:[庙旺地陷][子丑寅卯辰巳午未申酉戌亥]+\s*)+', t):
        loai = 'doSang'
    elif re.fullmatch(r'(左辅|右弼|伤|使)+', t):
        loai = 'tieuDe'
    # token: từng cụm tên sao theo thứ tự câu, mỗi cụm = danh sách khoá "một trong" (tên đủ → 1 khoá; tắt như 昌曲 → 2 khoá)
    token, da_thay = [], []
    for loai_t, chu_t, khoa in tokens:
        if loai_t == 'sao' and chu_t not in da_thay:
            da_thay.append(chu_t)
            token.append(list(khoa))
    return {'loai': loai, 'cau': cau, 'chu': chu, 'sao': p['sao'], 'token': token, 'can': p['can'], 'chi': p['chi'], 'conLai': con_lai,
            'donGian': loai == 'cau' and not (set(con_lai) & DIEU_KIEN_CAM) and not (set(chu) & CHU_DIEU_KIEN)}


def phan_tich_sao_nhac(x):
    """tk/ln/td/cg: mọi khoá sao được nhắc trong nguyên văn; với cách cục (kc/cg) chỉ xét phần ĐỊNH NGHĨA (không xét tên cách)."""
    van_ban = x.get('dinhNghia') if x['nhom'] == 'G.cach' and not x['id'].endswith('_t') else x['trich']
    return {'sao': tong_hop(tach_token(van_ban))['sao']}


def phan_tich(ds):
    """Gán x['phanTich'] theo nhóm; trả về số đoạn đã phân tích. Ném AssertionError nếu gặp câu không tách được."""
    n = 0
    for x in ds:
        nhom, id_ = x['nhom'], x['id']
        if nhom in ('G.menhChiDat', 'G.menhChiDot', 'G.menhSaoChi'):
            x['phanTich'] = phan_tich_cau_chi(x)
        elif nhom == 'G.namChi':
            x['phanTich'] = phan_tich_nam(x)
        elif nhom == 'G.thamKhao' and id_ == 'gc_ngu_hanh':
            x['phanTich'] = phan_tich_ngu_hanh(x)
        elif nhom == 'G.toHop':
            x['phanTich'] = phan_tich_to_hop(x)
        elif nhom in ('G.thamKhao', 'G.luanNguoi', 'G.cach'):
            x['phanTich'] = phan_tich_sao_nhac(x)
        else:
            raise AssertionError(id_)
        n += 1
    return n


def bao_cao(ds, file=sys.stdout):
    """In từng vế đã phân tích để phiên chính đọc đối chiếu."""
    for x in ds:
        p = x.get('phanTich')
        if not p:
            continue
        if 've' in p:
            file.write(f"[{x['id']}]\n")
            for v in p['ve']:
                file.write(f"    {v['nguyenVan']:<22} sao={v.get('sao')} can={v.get('can')} ccn={v.get('canChiNam')} chi={v.get('chi')}"
                           f"{' [kế thừa]' if v.get('chiKeThua') or v.get('saoKeThua') else ''}{' [nhiều chi]' if v.get('nhieuChi') else ''}"
                           f"{' viTrí=' + v['viTri'] if v.get('viTri') else ''} còn='{v.get('conLai', '')}'\n")
        elif 'cat' in p:
            file.write(f"[{x['id']}] CAT {p['cat']['sao']} còn='{p['cat']['conLai']}' ⇒ {p['khangDinh']}\n"
                       f"    HUNG {p['hung']['sao']} còn='{p['hung']['conLai']}' ⇒ {p['ketHung']}\n")
        elif 'donGian' in p:
            if p['loai'] != 'cau':
                file.write(f"[{x['id'][-26:]}] {p['loai']}: {p['cau']}\n")
            else:
                file.write(f"[{x['id'][-26:]}] {'ĐƠN GIẢN' if p['donGian'] else '        '} sao={p['sao']} chi={p['chi']} can={p['can']} còn='{p['conLai']}' | {p['cau']}\n")
        else:
            file.write(f"[{x['id']}] sao={p['sao']}\n")


if __name__ == '__main__':
    r = json.load(open(os.path.join(GOC, 'docs', 'tham-khao', 'tu-vi-luan-co-thu-dot7.json'), encoding='utf-8'))
    ds = r['doan']
    phan_tich(ds)
    loc = sys.argv[1] if len(sys.argv) > 1 else ''
    bao_cao([x for x in ds if loc in x['id'] or (loc == 'ty' and x['nhom'] == 'G.toHop') or (loc == 'tn' and x['nhom'] == 'G.namChi')
             or (loc == '' )])

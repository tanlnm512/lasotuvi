#!/usr/bin/env python3
"""Đợt 7 — gộp bản dịch của flash (tu-vi-luan-dich-dot7-NN.json) vào file nghiên cứu + kiểm máy từng bản dịch.
Phiên chính GLM-5.4, 28/12/2026. Không sửa data JSON của engine (bước --sinh sẽ đọc file nghiên cứu).

Kiểm: JSON hợp lệ · id khớp · dich không rỗng · không còn chữ Hán ngoài ngoặc vuông · tỉ lệ dài hợp lý ·
      SỐ DÒNG dịch = số vế nguyên văn (mỗi vế ngắt bởi ，；。 một dòng; G.toHop: vế 7 chữ + 1 dòng chú) ·
      吉→cát / 凶→hung · tên sao Hán–Việt xuất hiện khi nguyên văn nhắc tên sao đó.
Ra: docs/tham-khao/tu-vi-luan-co-thu-dot7.json (trường dich) + /tmp/tubinh-scripts/tu-vi-luan-kiem-dich-dot7.txt
"""
import glob
import importlib.util
import json
import math
import re
import sys
# Đường dẫn gốc — script nằm ở packages/engine/scripts/tu-vi-luan-kiem-tra/, chạy từ mọi thư mục (python3 -I <script>)
import os as _os
GOC = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..', '..', '..'))
DAY = _os.path.dirname(_os.path.abspath(__file__))

_spec = importlib.util.spec_from_file_location('day_du', DAY + '/tu-vi-luan-day-du-ten-dot7.py')
day_du = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(day_du)

TK = GOC + '/docs/tham-khao'
F = TK + '/tu-vi-luan-co-thu-dot7.json'
BAO_CAO = DAY + '/tu-vi-luan-kiem-dich-dot7.txt'
HAN = re.compile(r'[\u3400-\u9fff]')
# (chữ trong trich, các cách viết chấp nhận trong dich)
TEN_SAO = [
    ('紫微', ['Tử Vi']), ('天机', ['Thiên Cơ']), ('太阳', ['Thái Dương']), ('武曲', ['Vũ Khúc']), ('天同', ['Thiên Đồng']),
    ('廉贞', ['Liêm Trinh']), ('廉真', ['Liêm Trinh']), ('天府', ['Thiên Phủ']), ('太阴', ['Thái Âm']), ('贪狼', ['Tham Lang']),
    ('贪狠', ['Tham Lang']), ('巨门', ['Cự Môn']), ('天相', ['Thiên Tướng']), ('天梁', ['Thiên Lương']), ('七杀', ['Thất Sát']),
    ('破军', ['Phá Quân']), ('文昌', ['Văn Xương']), ('文曲', ['Văn Khúc']), ('左辅', ['Tả Phụ']), ('右弼', ['Hữu Bật']),
    ('禄存', ['Lộc Tồn']), ('擎羊', ['Kình Dương']), ('陀罗', ['Đà La']), ('火星', ['Hỏa Tinh']), ('铃星', ['Linh Tinh']),
    ('地劫', ['Địa Kiếp']), ('天空', ['Địa Không']), ('天马', ['Thiên Mã']), ('天伤', ['Thiên Thương']), ('天使', ['Thiên Sứ']),
    ('天刑', ['Thiên Hình']), ('化禄', ['Hóa Lộc']), ('化权', ['Hóa Quyền']), ('化科', ['Hóa Khoa']), ('化忌', ['Hóa Kỵ']),
    ('魁钺', ['Khôi', 'Việt']), ('太岁', ['Thái Tuế']),
]
CAN = '甲乙丙丁戊己庚辛壬癸'
CAN_VI = dict(zip(CAN, ['Giáp', 'Ất', 'Bính', 'Đinh', 'Mậu', 'Kỷ', 'Canh', 'Tân', 'Nhâm', 'Quý']))
CHI = '子丑寅卯辰巳午未申酉戌亥'
CHI_VI = dict(zip(CHI, ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi']))


def khong_ngoac_nhom(s):
    """Chuỗi bỏ phần trong ngoặc vuông [] và ()."""
    return re.sub(r'\[[^\]]*\]|\([^)]*\)', '', s)


def so_ve(t):
    return len([z for z in re.split(r'[，；。]', t) if z.strip()])


def ki_em(x):
    canh = []
    t, d = x['trich'], x['dich'].strip()
    if not d:
        canh.append('DỊCH RỖNG')
        return canh
    han = HAN.findall(khong_ngoac_nhom(d))
    if han:
        canh.append(f'còn chữ Hán ngoài ngoặc: {"".join(han)[:20]}')
    ty = len(d) / max(1, len(t))
    if ty < 0.3 or ty > 8:
        canh.append(f'tỉ lệ dài bất thường {ty:.2f} ({len(t)} → {len(d)})')
    dong = [z for z in d.split('\n')]
    SANG = re.compile(r'\S+\s+(?:[庙旺地陷][子丑寅卯辰巳午未申酉戌亥]+\s*)+')
    if x['nhom'] == 'G.toHop':
        if SANG.fullmatch(t):
            if not (len(dong) == 1 and d.startswith('[độ sáng sách ghi:')):
                canh.append(f'dòng độ sáng phải dịch thành 1 dòng "[độ sáng sách ghi: …]" ({len(dong)} dòng)')
        elif re.fullmatch(r'(左辅|右弼|伤|使|左|右)+', t):
            if not (len(dong) == 1 and d.startswith('[tiêu đề mục:')):
                canh.append('dòng tiêu đề phải dịch thành 1 dòng "[tiêu đề mục: …]"')
        else:
            cau, _, chu = t.partition('  ')
            du_kien = max(1, math.ceil(len(cau) / 7)) + (1 if chu else 0)
            if len(dong) < du_kien:
                canh.append(f'số dòng {len(dong)} < kỳ vọng tối thiểu {du_kien} (vế 7 chữ {"+ 1 dòng chú" if chu else ""})')
            if chu and not any(z.startswith('[chú sách:') for z in dong):
                canh.append('thiếu dòng "[chú sách: …]" cho phần chú thích')
    elif x['nhom'] == 'G.namChi' and x['khoi'] in (1, 2):
        if len(dong) < so_ve(t):
            canh.append(f'số dòng dịch {len(dong)} < số vế nguyên văn {so_ve(t)}')
    else:
        if len(dong) != so_ve(t):
            canh.append(f'số dòng dịch {len(dong)} ≠ số vế nguyên văn {so_ve(t)}')
    if '吉' in t and 'cát' not in d.lower():
        canh.append('có 吉 nhưng dịch thiếu "cát"')
    if '凶' in t and 'hung' not in d.lower():
        canh.append('có 凶 nhưng dịch thiếu "hung"')
    if re.search(r'\b(lành|xấu|tốt)\b', d) and ('吉' in t or '凶' in t):
        canh.append('dùng lành/xấu/tốt thay cho cát/hung')
    for chu, cac_ten in ([] if x['nhom'] == 'G.cach' else TEN_SAO):  # tên cách nằm ở trường ten, không ở dich
        if chu in t and not any(ten in d for ten in cac_ten):
            canh.append(f'nhắc {chu} nhưng thiếu "{cac_ten[0]}"')
    if 'Thiên Không' in d and '天空' in t:
        canh.append('dịch 天空 thành "Thiên Không" (phải là Địa Không)')
    # can/chi năm sinh + địa chi được nhắc trong câu luật theo chi (dd, sp, dc, dp, tn khoi 1–2)
    if x['nhom'] in ('G.menhChiDat', 'G.menhChiDot', 'G.menhSaoChi') or (x['nhom'] == 'G.namChi' and x['khoi'] in (1, 2)):
        for c in set(re.findall(f'[{CAN}](?=[{CAN}]*(?:生人|生|人|命))', t)):
            if CAN_VI[c] not in d:
                canh.append(f'can {c} ({CAN_VI[c]}) thiếu trong dịch')
    return canh


HOA_THUONG = re.compile(r'(?<![A-Za-zĐđ])hóa\s+(?:sao\s+)?(Khoa|Quyền|Lộc|K[ỹỵ])')


def chuan_hoa(dich):
    """"hóa Khoa / hóa sao Quyền" → "Hóa Khoa / Hóa Quyền" (tên tứ hóa viết hoa theo brief); viết hoa chữ đầu mỗi dòng;
    "người và của" → "người và tài" (人财 — thống nhất giữa các đợt dịch)."""
    d = HOA_THUONG.sub(lambda m: 'Hóa ' + (m.group(1) if m.group(1) != 'Kỹ' else 'Kỵ'), dich)
    d = d.replace('người và của', 'người và tài')
    d = re.sub(r'(?m)^([a-zà-ỹ])', lambda m: m.group(1).upper(), d)  # viết hoa trước để quy tắc tên đầy đủ khớp chữ đầu dòng
    return day_du.day_du_ten(d)


def main():
    # CẢNH BÁO: bước này GHI ĐÈ trường `dich` của file nghiên cứu bằng bản dịch thô của flash → mọi sửa tay sau khi đọc
    # (tu-vi-luan-sua-dich-dot7.py) sẽ mất. Chỉ chạy khi gộp lại từ đầu, và phải chạy SUA ngay sau đó (xoá marker
    # '[sửa phiên chính…]' trong dichGhiChu để SUA áp lại). Thiếu cờ --ghi-de thì chỉ kiểm, không ghi.
    if '--ghi-de' not in sys.argv:
        raise SystemExit('Chỉ kiểm (không ghi). Muốn gộp thật phải thêm cờ --ghi-de, rồi chạy tu-vi-luan-sua-dich-dot7.py.')
    cho_phep_thieu = '--cho-phep-thieu' in sys.argv
    chi_so = [z for z in sys.argv[1:] if z.isdigit()]
    r = json.load(open(F, encoding='utf-8'))
    bo = {x['id']: x for x in r['doan']}
    da_gap = set()
    loi = []
    canh_bao = []
    for f in sorted(glob.glob(TK + '/tu-vi-luan-dich-dot7-*.json')):
        ten_f = f.split('/')[-1]
        if chi_so and ten_f.split('-')[-1].split('.')[0] not in chi_so:
            continue
        try:
            ds = json.load(open(f, encoding='utf-8'))
        except Exception as e:
            loi.append(f'{ten_f}: JSON LỖI — {e}')
            continue
        for x in ds:
            id_ = x['id']
            if id_ not in bo:
                loi.append(f'{ten_f}: id lạ {id_}')
                continue
            if id_ in da_gap:
                loi.append(f'{ten_f}: id lặp {id_}')
            da_gap.add(id_)
            if re.sub(r'\s+', '', x.get('trich', '')) != re.sub(r'\s+', '', bo[id_]['trich']):
                canh_bao.append(f'{id_}: file đợt dịch đã sửa trich (file nghiên cứu giữ nguyên nguyên văn)' + f' — {x.get("ghiChu", "")[:80]}' if x.get('ghiChu') else f'{id_}: file đợt dịch đã sửa trich (file nghiên cứu giữ nguyên nguyên văn)')
            if not x.get('dich', '').strip():
                loi.append(f'{ten_f}: {id_} dịch rỗng')
                continue
            bo[id_]['dich'] = chuan_hoa(x['dich'])
            if x.get('ghiChu'):
                bo[id_]['ghiChu'] = x['ghiChu']
            y = dict(bo[id_])
            for c in ki_em(y):
                canh_bao.append(f'{id_}: {c}')
    thieu = [i for i in bo if i not in da_gap]
    with open(BAO_CAO, 'w', encoding='utf-8') as g:
        g.write(f'LỖI ({len(loi)}):\n' + '\n'.join(loi) + f'\n\nCHƯA CÓ DỊCH ({len(thieu)}): {thieu}\n\nCẢNH BÁO ({len(canh_bao)}):\n' + '\n'.join(canh_bao) + '\n')
    if cho_phep_thieu or not (loi or thieu):
        json.dump(r, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
        open(F, 'a', encoding='utf-8').write('\n')
    print(f'đã gộp {len(da_gap)}/{len(bo)} · lỗi {len(loi)} · thiếu {len(thieu)} · cảnh báo {len(canh_bao)} → {BAO_CAO}')
    return 1 if (loi or (thieu and not cho_phep_thieu)) else 0


if __name__ == '__main__':
    sys.exit(main())

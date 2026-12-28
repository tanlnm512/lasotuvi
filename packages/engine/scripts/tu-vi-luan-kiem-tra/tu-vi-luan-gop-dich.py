#!/usr/bin/env python3
# [đợt 6 — công cụ kiểm của phiên chính, đã dùng để kiểm 550 bản dịch] Gộp bản dịch của flash từ docs/tham-khao/tu-vi-luan-dich-dot6-NN.json vào file nghiên cứu (kiểm khớp cơ học từng câu; ghi báo cáo /tmp/tubinh-scripts/tu-vi-luan-kiem-dich.txt). Dùng: python3 -I <file> --cho-phep-thieu 01 02 …
# (đường dẫn cứng theo máy lập bảng; chạy với python3 -I)
"""Gộp bản dịch của flash (tu-vi-luan-dich-dot6-NN.json) vào file nghiên cứu + kiểm máy từng bản dịch.
Phiên chính GLM-5.4, 28/12/2026. Không sửa data JSON của engine (bước --sinh sẽ đọc file nghiên cứu).

Kiểm: JSON hợp lệ · id khớp · dich không rỗng · không còn chữ Hán ngoài ngoặc vuông · tỉ lệ dài hợp lý ·
      số dòng thơ · 吉→cát / 凶→hung · tên sao Hán–Việt xuất hiện khi nguyên văn nhắc tên sao đó.
Ra: docs/tham-khao/tu-vi-luan-co-thu-dot6.json (trường dich) + /tmp/tubinh-scripts/tu-vi-luan-kiem-dich.txt
"""
import glob
import json
import re
import sys

TK = '/Users/tanle/Projects/tu-binh/docs/tham-khao'
F = TK + '/tu-vi-luan-co-thu-dot6.json'
BAO_CAO = '/tmp/tubinh-scripts/tu-vi-luan-kiem-dich.txt'
HAN = re.compile(r'[\u3400-\u9fff]')
GAN = {  # tên gọi đầy đủ khi nguyên văn chỉ ghi 1 chữ
    '紫微': 'Tử Vi', '天机': 'Thiên Cơ', '太阳': 'Thái Dương', '武曲': 'Vũ Khúc', '天同': 'Thiên Đồng', '廉贞': 'Liêm Trinh',
    '天府': 'Thiên Phủ', '太阴': 'Thái Âm', '贪狼': 'Tham Lang', '巨门': 'Cự Môn', '天相': 'Thiên Tướng', '天梁': 'Thiên Lương',
    '七杀': 'Thất Sát', '破军': 'Phá Quân', '文昌': 'Văn Xương', '文曲': 'Văn Khúc', '左辅': 'Tả Phụ', '右弼': 'Hữu Bật',
    '禄存': 'Lộc Tồn', '擎羊': 'Kình Dương', '陀罗': 'Đà La', '火星': 'Hỏa Tinh', '铃星': 'Linh Tinh', '地劫': 'Địa Kiếp',
    '天空': 'Địa Không', '天马': 'Thiên Mã', '天伤': 'Thiên Thương', '天使': 'Thiên Sứ', '斗君': 'Đẩu Quân',
}
# (chữ trong trich, các cách viết chấp nhận trong dich)
TEN_SAO = [
    ('紫微', ['Tử Vi']), ('天机', ['Thiên Cơ']), ('太阳', ['Thái Dương']), ('武曲', ['Vũ Khúc']), ('天同', ['Thiên Đồng']),
    ('廉贞', ['Liêm Trinh']), ('廉貞', ['Liêm Trinh']), ('天府', ['Thiên Phủ']), ('太阴', ['Thái Âm']), ('太陰', ['Thái Âm']),
    ('贪狼', ['Tham Lang']), ('貪狼', ['Tham Lang']), ('巨门', ['Cự Môn']), ('巨門', ['Cự Môn']), ('天相', ['Thiên Tướng']),
    ('天梁', ['Thiên Lương']), ('七杀', ['Thất Sát']), ('七殺', ['Thất Sát']), ('破军', ['Phá Quân']), ('破軍', ['Phá Quân']),
    ('文昌', ['Văn Xương']), ('文曲', ['Văn Khúc']), ('左辅', ['Tả Phụ']), ('左輔', ['Tả Phụ']), ('右弼', ['Hữu Bật']),
    ('禄存', ['Lộc Tồn']), ('祿存', ['Lộc Tồn']), ('擎羊', ['Kình Dương']), ('陀罗', ['Đà La']), ('陀羅', ['Đà La']),
    ('火星', ['Hỏa Tinh']), ('铃星', ['Linh Tinh']), ('鈴星', ['Linh Tinh']), ('地劫', ['Địa Kiếp']), ('天空', ['Địa Không']),
    ('天马', ['Thiên Mã']), ('天馬', ['Thiên Mã']), ('天伤', ['Thiên Thương']), ('天傷', ['Thiên Thương']), ('天使', ['Thiên Sứ']),
    ('化禄', ['Hóa Lộc']), ('化祿', ['Hóa Lộc']), ('化权', ['Hóa Quyền']), ('化權', ['Hóa Quyền']), ('化科', ['Hóa Khoa']),
    ('化忌', ['Hóa Kỵ']), ('魁钺', ['Khôi', 'Việt']), ('魁鉞', ['Khôi', 'Việt']), ('斗君', ['Đẩu Quân']),
]


def khong_ngoac_nhom(s):
    """Chuỗi bỏ phần trong ngoặc vuông [] và ()."""
    return re.sub(r'\[[^\]]*\]|\([^)]*\)', '', s)


def ki_em(x, dong):
    canh = []
    t, d = x['trich'], x['dich'].strip()
    if not d:
        canh.append('DỊCH RỖNG')
    han = HAN.findall(khong_ngoac_nhom(d))
    if han:
        canh.append(f'còn chữ Hán ngoài ngoặc: {"".join(han)[:20]}')
    ty = len(d) / max(1, len(t))
    if ty < 0.3 or ty > 8:
        canh.append(f'tỉ lệ dài bất thường {ty:.2f} ({len(t)} → {len(d)})')
    if '\n' in t:
        sd, st = len([z for z in d.split('\n') if z.strip()]), len([z for z in t.split('\n') if z.strip()])
        if sd != st:
            canh.append(f'số dòng {st} → {sd}')
    if '吉' in t and 'cát' not in d.lower():
        canh.append('có 吉 nhưng dịch thiếu "cát"')
    if '凶' in t and 'hung' not in d.lower():
        canh.append('có 凶 nhưng dịch thiếu "hung"')
    if re.search(r'\b(lành|xấu|tốt)\b', d) and ('吉' in t or '凶' in t):
        canh.append('dùng lành/xấu/tốt thay cho cát/hung')
    for chu, cac_ten in TEN_SAO:
        if chu in t and not any(ten in d for ten in cac_ten):
            canh.append(f'nhắc {chu} nhưng thiếu "{cac_ten[0]}"')
    if 'Thiên Không' in d and '天空' in t:
        canh.append('dịch 天空 thành "Thiên Không" (phải là Địa Không)')
    return canh


HOA_THUONG = re.compile(r'(?<![A-Za-zĐđ])hóa\s+(?:sao\s+)?(Khoa|Quyền|Lộc|K[ỹỵ])')


def chuan_hoa(dich):
    """"hóa Khoa / hóa sao Quyền" → "Hóa Khoa / Hóa Quyền" (tên tứ hóa viết hoa theo brief)."""
    return HOA_THUONG.sub(lambda m: 'Hóa ' + (m.group(1) if m.group(1) != 'Kỹ' else 'Kỵ'), dich)


def khong_markup(trich):
    return '\n'.join(z for z in trich.split('\n') if z.strip() and not z.strip().startswith('<'))


def main():
    cho_phep_thieu = '--cho-phep-thieu' in sys.argv
    chi_so = [z for z in sys.argv[1:] if z.isdigit()]  # chỉ gộp các đợt đã dịch xong (vd: 01 02 03)
    r = json.load(open(F, encoding='utf-8'))
    bo = {x['id']: x for x in r['doan']}
    theo_chu = {}
    for x in r['doan']:
        theo_chu.setdefault(re.sub(r'\s+', '', x['trich']), []).append(x)
    da_gap = set()
    loi = []
    canh_bao = []
    tach = []  # (id file, [id nghiên cứu]) — một phần tử file ứng với nhiều đoạn nghiên cứu (đã tách lại sau khi chia đợt)
    for f in sorted(glob.glob(TK + '/tu-vi-luan-dich-dot6-*.json')):
        ten_f = f.split('/')[-1]
        if chi_so and ten_f.split('-')[-1].split('.')[0] not in chi_so:
            continue
        try:
            ds = json.load(open(f, encoding='utf-8'))
        except Exception as e:
            loi.append(f'{ten_f}: JSON LỖI — {e}')
            continue
        for x in ds:
            t_khong_markup = khong_markup(x.get('trich', ''))
            khoa = re.sub(r'\s+', '', t_khong_markup)
            dich_sg = x.get('dich', '')
            ds_dich = [z.strip() for z in dich_sg.split('\n') if z.strip() and not z.strip().startswith('<')]
            if khoa in theo_chu:
                dich_theo = {theo_chu[khoa][0]['id']: dich_sg}
            else:
                # phần tử đã bị TÁCH lại trong nghiên cứu (bài hỏi–đáp có thẻ thơ; câu kỵ tách theo chi tuổi):
                # ghép các đoạn nghiên cứu liền nhau cùng tiền tố cho khớp nguyên văn, rồi chia bản dịch theo SỐ DÒNG
                tiendo = re.match(r'^(.*?)(?:_\d+)?$', x['id']).group(1)
                ung_vien = [z for z in r['doan'] if z['id'] == tiendo or z['id'].startswith(tiendo + '_') or z['id'].startswith(x['id'] + '_')]
                dich_theo = {}
                for n in range(1, len(ung_vien) + 1):
                    nhom = ung_vien[:n]
                    if re.sub(r'\s+', '', khong_markup('\n'.join(z['trich'] for z in nhom))) == khoa:
                        so_dong = [len([q for q in z['trich'].split('\n') if q.strip()]) for z in nhom]
                        if sum(so_dong) != len(ds_dich):
                            loi.append(f'{ten_f}: {x["id"]} đã tách thành {n} đoạn nhưng số dòng dịch {len(ds_dich)} ≠ nguyên văn {sum(so_dong)}')
                        else:
                            vi = 0
                            for z, m in zip(nhom, so_dong):
                                dich_theo[z['id']] = '\n'.join(ds_dich[vi:vi + m])
                                vi += m
                            tach.append((x['id'], [z['id'] for z in nhom]))
                        break
                if not dich_theo:
                    loi.append(f'{ten_f}: {x["id"]} không tìm thấy đoạn nghiên cứu tương ứng (trich bị đổi hoặc không ghép được)')
            for id_, dich_ in dich_theo.items():
                if id_ in da_gap:
                    loi.append(f'{ten_f}: id lặp {id_}')
                da_gap.add(id_)
                if not dich_.strip():
                    loi.append(f'{ten_f}: {id_} dịch rỗng')
                bo[id_]['dich'] = chuan_hoa(dich_)
                dich_ = bo[id_]['dich']
                if x.get('ghiChu'):
                    bo[id_]['ghiChu'] = bo[id_].get('ghiChu', '')
                    bo[id_]['ghiChu'] = (bo[id_]['ghiChu'] + '; ' if bo[id_]['ghiChu'] else '') + x['ghiChu']
                y = dict(x)
                y['trich'] = bo[id_]['trich']
                y['dich'] = dich_
                for c in ki_em(y, id_):
                    canh_bao.append(f'{id_}: {c}')
    thieu = [i for i in bo if i not in da_gap]
    with open(BAO_CAO, 'w', encoding='utf-8') as g:
        g.write(f'LỖI ({len(loi)}):\n' + '\n'.join(loi) + f'\n\nCHƯA CÓ DỊCH ({len(thieu)}): {thieu}\n\nCẢNH BÁO ({len(canh_bao)}):\n' + '\n'.join(canh_bao) + '\n')
    if cho_phep_thieu or not (loi or thieu):
        json.dump(r, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
        open(F, 'a', encoding='utf-8').write('\n')
    print(f'đã gộp {len(da_gap)}/{len(bo)} · lỗi {len(loi)} · thiếu {len(thieu)} · cảnh báo {len(canh_bao)} · tách {len(tach)} → {BAO_CAO}')
    with open(BAO_CAO, 'a', encoding='utf-8') as g:
        g.write('\nTÁCH: ' + '; '.join(f'{a}→{b}' for a, b in tach) + '\n')
    return 1 if (loi or (thieu and not cho_phep_thieu)) else 0


if __name__ == '__main__':
    sys.exit(main())

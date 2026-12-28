#!/usr/bin/env python3
# [đợt 6 — công cụ kiểm của phiên chính, đã dùng để kiểm 550 bản dịch] Kiểm 吉→cát / 凶→hung theo từng vế (câu Hán tách theo ,。；！？ và xuống dòng; câu Việt theo ,.!?; và xuống dòng).
# (đường dẫn cứng theo máy lập bảng; chạy với python3 -I)
"""Kiểm 吉→cát / 凶→hung theo TỪNG VẾ (câu Hán tách theo ,。；！？ và xuống dòng; câu Việt theo ,.!?; và xuống dòng).
In các đoạn có vi phạm: vế Hán chứa 吉/凶 mà câu Việt tương ứng (đối chiếu theo thứ tự khi số vế bằng nhau)
không có "cát"/"hung"; hoặc số vế Hán chứa 吉/凶 ≠ số vế Việt chứa cát/hung (hiển thị để phiên chính đọc tay).
Tùy chọn --ids: chỉ in các đoạn có id trong danh sách. Tùy chọn --json: ghi danh sách id ra file."""
import json, re, sys
F = '/Users/tanle/Projects/tu-binh/docs/tham-khao/tu-vi-luan-co-thu-dot6.json'
HA = re.compile(r'[，。；！？\n]')
VT = re.compile(r'[,\.!?;\n]')
r = json.load(open(F, encoding='utf-8'))
id_chon = set(sys.argv[sys.argv.index('--ids') + 1].split(',')) if '--ids' in sys.argv else None
vi_pham = {}
tong_ve = 0
for x in r['doan']:
    if id_chon is not None and x['id'] not in id_chon: continue
    ha = [s for s in HA.split(x['trich']) if s.strip()]
    vt = [s for s in VT.split(x['dich']) if s.strip()]
    ha_kf = [s for s in ha if '吉' in s or '凶' in s]
    vt_ch = [s for s in vt if re.search(r'cát|hung', s)]
    if not ha_kf: continue
    tong_ve += len(ha_kf)
    ds = []
    if len(ha) == len(vt):
        for h, v in zip(ha, vt):
            if ('吉' in h or '凶' in h) and not re.search(r'cát|hung', v):
                ds.append((h, v))
    else:
        # số vế không bằng: chỉ báo khi số vế cát/hung thiếu
        if len(vt_ch) < len(ha_kf):
            ds = [(h, None) for h in ha_kf] + [('(số vế Hán ' + str(len(ha)) + ' ≠ Việt ' + str(len(vt)) + ')', None)]
    if ds:
        vi_pham[x['id']] = ds
print(f'đoạn có 吉/凶: {sum(1 for x in r["doan"] if "吉" in x["trich"] or "凶" in x["trich"])} · vế chứa 吉/凶: {tong_ve} · đoạn bị gắn cờ: {len(vi_pham)}')
for id_, ds in vi_pham.items():
    print('##', id_)
    for h, v in ds:
        print('   Hán :', h[:90])
        if v is not None: print('   Việt:', v[:150])
if '--json' in sys.argv:
    f = sys.argv[sys.argv.index('--json') + 1]
    json.dump(sorted(vi_pham), open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('ghi', f, len(vi_pham))

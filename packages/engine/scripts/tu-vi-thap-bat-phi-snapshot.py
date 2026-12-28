#!/usr/bin/env python3
"""Đợt 9b — ghi "đáp án" oracle cho test lá số 十八飛星 (tests/tu-vi-thap-bat-phi.kiem.test.ts).

Với mỗi mẫu của bo-mau (dùng chung 12 mẫu của đợt 7) + các mẫu riêng phủ các nhánh của phép an 十八飛星
(tháng nhuận · giờ Tý muộn · 6 ngày qua cung 3/8/13/18/23/28 với giờ 午 (chưa qua) / 未 (qua) · ngày 30 · nam/nữ):
  1. dựng lá số bằng CLI (đúng ChartInput của test) → lsv (cần namCanChi + input.ngayAm + input.hour + input.gender);
  2. chạy oracle tu-vi-thap-bat-phi-oracle.py → đáp án;
  3. ghi tests/fixtures/tu-vi/thap-bat-phi/<ten>.json (không sửa tay).
Test dựng LẠI lá số bằng bản TS (buildLaSoTuVi + buildLaSoPhiTinh) và so TRÙNG KHỚP TUYỆT ĐỐI với đáp án.

Chạy:  python3 -I packages/engine/scripts/tu-vi-thap-bat-phi-snapshot.py
"""
import json
import os
import subprocess

GOC = '/Users/tanle/Projects/tu-binh'
THU_MUC = os.path.join(GOC, 'packages', 'engine', 'tests', 'fixtures', 'tu-vi', 'thap-bat-phi')

# 12 mẫu dùng chung của đợt 7 (tests/fixtures/luan-giai-dot7/bo-mau.json) + mẫu riêng phủ nhánh 十八飛星
BO = json.load(open(os.path.join(GOC, 'packages', 'engine', 'tests', 'fixtures', 'luan-giai-dot7', 'bo-mau.json'), encoding='utf-8'))['mau']
THEM = [
    {'ten': 'pt-am-nhu-2004', 'input': {'calendar': 'am', 'date': {'year': 2004, 'month': 2, 'day': 3, 'leap': True}, 'hour': 13, 'minute': 0, 'gender': 'nu', 'tz': 7}},
    {'ten': 'pt-ty-muon-23h', 'input': {'calendar': 'am', 'date': {'year': 1991, 'month': 5, 'day': 10, 'leap': False}, 'hour': 23, 'minute': 30, 'gender': 'nam', 'tz': 7}},
    {'ten': 'pt-ngay3-gio-ngo', 'input': {'calendar': 'am', 'date': {'year': 2004, 'month': 1, 'day': 3, 'leap': False}, 'hour': 12, 'minute': 0, 'gender': 'nam', 'tz': 7}},
    {'ten': 'pt-ngay3-gio-mui', 'input': {'calendar': 'am', 'date': {'year': 2004, 'month': 1, 'day': 3, 'leap': False}, 'hour': 13, 'minute': 20, 'gender': 'nu', 'tz': 7}},
    {'ten': 'pt-ngay8-gio-ty', 'input': {'calendar': 'am', 'date': {'year': 1984, 'month': 7, 'day': 8, 'leap': False}, 'hour': 0, 'minute': 15, 'gender': 'nu', 'tz': 7}},
    {'ten': 'pt-ngay13-chieu', 'input': {'calendar': 'am', 'date': {'year': 1975, 'month': 12, 'day': 13, 'leap': False}, 'hour': 18, 'minute': 0, 'gender': 'nam', 'tz': 7}},
    {'ten': 'pt-ngay30-sang', 'input': {'calendar': 'am', 'date': {'year': 2024, 'month': 8, 'day': 30, 'leap': False}, 'hour': 7, 'minute': 45, 'gender': 'nu', 'tz': 7}},
    {'ten': 'pt-duong-lich-2000', 'input': {'calendar': 'duong', 'date': {'year': 2000, 'month': 2, 'day': 5, 'leap': False}, 'hour': 21, 'minute': 5, 'gender': 'nam', 'tz': 7}},
]


def chay_cli(m):
    i = m['input']
    d = i['date']
    ngay = f"{d['year']}-{d['month']:02d}-{d['day']:02d} {i['hour']:02d}:{i['minute']:02d}"
    co = ['--lunar', ngay] + (['--leap'] if d.get('leap') else []) if i['calendar'] == 'am' else ['--solar', ngay]
    kq = subprocess.run(['npx', 'tsx', 'packages/engine/src/cli/index.ts', *co, '--gender', i['gender'], '--tz', str(i['tz']), '--tu-vi', '--json'],
                        cwd=GOC, capture_output=True, text=True, check=True)
    return json.loads(kq.stdout)['laSo']


def main():
    import importlib.util
    spec = importlib.util.spec_from_file_location('oracle_pt', os.path.join(GOC, 'packages', 'engine', 'scripts', 'tu-vi-thap-bat-phi-oracle.py'))
    oracle = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(oracle)
    os.makedirs(THU_MUC, exist_ok=True)
    for m in BO + THEM:
        lsv = chay_cli(m)
        kq = oracle.tu_lsv(lsv)
        f = os.path.join(THU_MUC, m['ten'] + '.json')
        json.dump({'ten': m['ten'], 'input': m['input'], 'namCanChi': lsv['namCanChi'], 'ngayAm': lsv['input']['ngayAm'], 'ketQua': kq},
                  open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f"{m['ten']:<20s} {lsv['namCanChi']} ngày {lsv['input']['ngayAm']} giờ {kq['chiGio']} · Mệnh {kq['menh']} Thân {kq['than']} · {len(kq['sao'])} sao")
    print(f"đã ghi {len(BO) + len(THEM)} file oracle → {os.path.relpath(THU_MUC, GOC)}")


if __name__ == '__main__':
    main()

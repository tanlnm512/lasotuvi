#!/usr/bin/env python3
"""Đợt 7 — ghi "đáp án" oracle cho test so sánh bản TypeScript.

Đọc tests/fixtures/luan-giai-dot7/bo-mau.json, với mỗi mẫu: dựng lá số bằng CLI (đúng ChartInput của test),
chạy bản tham chiếu tu-vi-luan-dot7-oracle.py, ghi tests/fixtures/luan-giai-dot7/<ten>.oracle.json.
Test (tests/luan-giai-tu-vi-dot7.kiem.test.ts) so kết quả src/engine/luan-giai-tu-vi-dot7.ts với file này
và kiểm sha256 của data — đổi data mà chưa chạy lại script này thì test báo rõ.
Đợt 8: thêm các mục toHopLuat (luận cung), hanLuat (luật hạn tại mỗi đại hạn), luuLuat (luật lưu theo năm), demLuat, và nhãn câu có luật trong
thamKhaoSao; mỗi mẫu chạy CLI thêm một lần cho mỗi năm xem để lấy luuNien (--luu-nien N) làm ngữ cảnh luật lưu.

Chạy:  python3 -I packages/engine/scripts/tu-vi-luan-dot7-snapshot.py
"""
import hashlib
import importlib.util
import json
import os
import subprocess
import sys

GOC = '/Users/tanle/Projects/tu-binh'
THU_MUC = os.path.join(GOC, 'packages', 'engine', 'tests', 'fixtures', 'luan-giai-dot7')
DATA = os.path.join(GOC, 'packages', 'engine', 'data', 'tu-vi', 'luan-giai-dot7.json')


def _nạp(name, file_name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(GOC, 'packages', 'engine', 'scripts', file_name))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def chay_cli(m, them=()):
    i = m['input']
    d = i['date']
    ngay = f"{d['year']}-{d['month']:02d}-{d['day']:02d} {i['hour']:02d}:{i['minute']:02d}"
    co = ['--lunar', ngay] + (['--leap'] if d.get('leap') else []) if i['calendar'] == 'am' else ['--solar', ngay]
    cmd = ['npx', 'tsx', 'packages/engine/src/cli/index.ts', *co, '--gender', i['gender'], '--tz', str(i['tz']), '--tu-vi', *them, '--json']
    kq = subprocess.run(cmd, cwd=GOC, capture_output=True, text=True, check=True)
    return json.loads(kq.stdout)


def lap_la_so(m):
    """(lá số, {năm: luuNien}) — đợt 8: 7 câu luật lưu cần ngữ cảnh năm lưu của từng năm xem (CLI --luu-nien N)."""
    lsv = chay_cli(m)['laSo']
    luu = {str(nam): chay_cli(m, ('--luu-nien', str(nam)))['luuNien'] for nam in m['cacNam']}
    return lsv, luu


def main():
    oracle = _nạp('oracle_dot7', 'tu-vi-luan-dot7-oracle.py')
    bo = json.load(open(os.path.join(THU_MUC, 'bo-mau.json'), encoding='utf-8'))['mau']
    sha = hashlib.sha256(open(DATA, 'rb').read()).hexdigest()
    for m in bo:
        lsv, luu = lap_la_so(m)
        kq = oracle.chay(lsv, m['cacNam'], luu)
        ten_file = os.path.join(THU_MUC, m['ten'] + '.oracle.json')
        json.dump({'ten': m['ten'], 'input': m['input'], 'cacNam': m['cacNam'], 'sha256Data': sha,
                   'laSoTomTat': {'namCanChi': lsv['namCanChi'], 'cuc': lsv['cuc']['ten'], 'menh': lsv['menhCung']['chi'],
                                  'than': lsv['thanCung']['chi'], 'gioi': lsv['input']['gender']},
                   'ketQua': kq}, open(ten_file, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        open(ten_file, 'a', encoding='utf-8').write('\n')
        print(f"{m['ten']:18s} Mệnh {lsv['menhCung']['chi']} Thân {lsv['thanCung']['chi']} · "
              f"toHop {sum(len(v) for v in kq['toHop'].values())} + luật {kq['demLuat']['khop']} (hạn {kq['demLuat']['hanKhop']}, lưu {kq['demLuat']['luuKhop']}) · "
              f"cách khớp {sum(1 for x in kq['cachCuc'] if x.get('trangThai') == 'khớp')} · cách hạn khớp {sum(1 for h in kq['cachHan'] for x in h['doan'] if x.get('trangThai') == 'khớp')} · "
              f"thamKhao {len(kq['thamKhao'])}")
    print(f'đã ghi {len(bo)} file oracle · sha256 data {sha[:12]}…')
    return 0


if __name__ == '__main__':
    sys.exit(main())

#!/usr/bin/env python3
"""Đợt 9 — "đáp án" của bản tham chiếu Python cho TOÀN BỘ lá mẫu phủ (228 câu luật + 49 cách cục — đợt 12 thêm kc_quy_10): mỗi lá mẫu trong
tests/fixtures/luan-giai-dot7/phu-luat.json và phu-cach.json được dựng lại bằng engine (một lần, scripts/tu-vi-luan-dot7-phu-laso.ts),
cho qua bản tham chiếu tu-vi-luan-dot7-oracle.py, rồi ghi:
  · sha256 của chuỗi JSON chuẩn hoá (key sắp xếp) của các mục phụ thuộc bảng luật / cách cục: toHopLuat · hanLuat · luuLuat · demLuat · cachCuc · cachHan
  · các đoạn KHỚP của đúng câu luật / cách mà lá mẫu ấy phủ (để người đọc soát từng dòng đánh giá).
→ tests/fixtures/luan-giai-dot7/phu-oracle.json (tên không kết thúc bằng .oracle.json để audit K2 không nhầm với snapshot chính). Test luan-giai-tu-vi-dot9-cau-truc.test.ts tính lại các mục ấy bằng bản TS và so sha256:
nếu hai bản lệch nhau ở BẤT KỲ dòng đánh giá nào (kể cả dòng không khớp) trên 276 lá phủ hết mọi predicate mới của đợt 9 → test đỏ.

Vì sao cần: 12 lá mẫu của snapshot chính có thể không chạm tới các predicate hiếm (lucHop, saoChiVi, khongVong theo 旬空, saoGiaiDoan…);
lá mẫu phủ thì chắc chắn chạm từng predicate ít nhất một lần.

Chạy (tại gốc repo):  python3 -I packages/engine/scripts/tu-vi-luan-dot7-phu-snapshot.py            # ghi đáp án (chỉ khi định ghi thật)
                       python3 -I packages/engine/scripts/tu-vi-luan-dot7-phu-snapshot.py --in <chuỗi id>  # so bản TS với đáp án, in chỗ lệch đầu
"""
import hashlib
import importlib.util
import json
import os
import subprocess
import sys

GOC = '/Users/tanle/Projects/tu-binh'
ENGINE = os.path.join(GOC, 'packages', 'engine')
THU_MUC = os.path.join(ENGINE, 'tests', 'fixtures', 'luan-giai-dot7')
DATA = os.path.join(ENGINE, 'data', 'tu-vi', 'luan-giai-dot7.json')
FILE_RA = os.path.join(THU_MUC, 'phu-oracle.json')      # KHÔNG kết thúc bằng .oracle.json: audit K2 duyệt *.oracle.json theo định dạng snapshot chính
CAC_MUC = ['toHopLuat', 'hanLuat', 'luuLuat', 'demLuat', 'cachCuc', 'cachHan']


def chuan_hoa(x):
    """Chuỗi JSON chuẩn hoá — trùng với hàm chuanHoa() của test (key sắp xếp, không khoảng trắng, chữ giữ nguyên)."""
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(',', ':'))


def _nap(name, file_name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ENGINE, 'scripts', file_name))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def dung_la_so(loc='', co_ts=False):
    """Chạy script TS dựng lá số cho các lá mẫu (lọc theo chuỗi id nếu có) → {id: {loai, input, cacNam, lsv, luuTheoNam, kq?}}."""
    f_tam = '/tmp/tu-binh-phu-laso.json'
    cmd = ['npx', 'tsx', 'packages/engine/scripts/tu-vi-luan-dot7-phu-laso.ts', f_tam] + (['--ts'] if co_ts else []) + (['--id', loc] if loc else [])
    subprocess.run(cmd, cwd=GOC, check=True, capture_output=True, text=True)
    return json.load(open(f_tam, encoding='utf-8'))


def lech_dau(a, b, duong='$'):
    """(đường, chuỗi a, chuỗi b) của chỗ lệch đầu tiên giữa hai kết quả; None nếu trùng khớp tuyệt đối."""
    if chuan_hoa(a) == chuan_hoa(b):
        return None
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a:
                return (f'{duong}.{k}', '(TS không có)', chuan_hoa(b[k])[:300])
            if k not in b:
                return (f'{duong}.{k}', chuan_hoa(a[k])[:300], '(oracle không có)')
            r = lech_dau(a[k], b[k], f'{duong}.{k}')
            if r:
                return r
        return (duong, chuan_hoa(a)[:300], chuan_hoa(b)[:300])
    if isinstance(a, list) and isinstance(b, list):
        for i in range(max(len(a), len(b))):
            if i >= len(a) or i >= len(b):
                return (f'{duong}[{i}]', '(TS không có)' if i >= len(a) else '', '(oracle không có)' if i >= len(b) else '')
            r = lech_dau(a[i], b[i], f'{duong}[{i}]')
            if r:
                return r
        return (duong, chuan_hoa(a)[:300], chuan_hoa(b)[:300])
    return (duong, chuan_hoa(a)[:300], chuan_hoa(b)[:300])


def main():
    oracle = _nap('oracle_dot7_phu', 'tu-vi-luan-dot7-oracle.py')
    if '--in' in sys.argv:
        # ── chế độ SO: so bản TS với đáp án đã ghi cho các lá mẫu có id chứa chuỗi ──
        loc = sys.argv[sys.argv.index('--in') + 1]
        dap_an = json.load(open(FILE_RA, encoding='utf-8'))['mau']
        so_lech = 0
        for id_, m in dung_la_so(loc, co_ts=True).items():
            ts = {k: m['kq'].get(k) for k in CAC_MUC if k in m['kq']}
            o = oracle.chay(m['lsv'], m['cacNam'], m['luuTheoNam'] or None)
            r = lech_dau(ts, {k: o.get(k) for k in CAC_MUC})
            print(f"{'LỆCH' if r else 'khớp'} {id_}" + (f' — {r[0]}\n     TS    : {r[1]}\n     oracle: {r[2]}' if r else '') + f"\n     sha TS {hashlib.sha256(chuan_hoa(ts).encode('utf-8')).hexdigest()[:12]} · đáp án {dap_an.get(id_, {}).get('sha256', '?')[:12]}")
            so_lech += bool(r)
        sys.exit(1 if so_lech else 0)
    bo = dung_la_so()
    sha_dl = hashlib.sha256(open(DATA, 'rb').read()).hexdigest()
    mau = {}
    for id_, m in bo.items():
        o = oracle.chay(m['lsv'], m['cacNam'], m['luuTheoNam'] or None)
        muc = {k: o.get(k) for k in CAC_MUC}
        if m['loai'] == 'cach':
            khop = [x for x in o.get('cachCuc', []) if x['id'] == id_] + [x for blk in o.get('cachHan', []) for x in blk['doan'] if x['id'] == id_]
        else:
            khop = [x for k in ('toHopLuat', 'hanLuat') for ds in o.get(k, {}).values() for x in ds if x['id'] == id_]
            khop += [x for mm in o.get('luuLuat', {}).values() for ds in mm.values() for x in ds if x['id'] == id_]
        assert khop, f'{id_}: oracle không thấy câu / cách này khớp trên chính lá mẫu phủ — chạy lại tu-vi-luan-dot7-phu-luat.ts --ghi'
        mau[id_] = {'loai': m['loai'], 'input': m['input'], 'cacNam': m['cacNam'], 'sha256': hashlib.sha256(chuan_hoa(muc).encode('utf-8')).hexdigest(), 'khớp': khop}
    json.dump({'_ghiChu': 'Đợt 9 — đáp án bản tham chiếu Python cho các lá mẫu phủ câu luật (phu-luat.json) và cách cục (phu-cach.json). sha256 = hash của chuỗi JSON chuẩn hoá '
                          '(key sắp xếp) các mục toHopLuat · hanLuat · luuLuat · demLuat · cachCuc · cachHan; test luan-giai-tu-vi-dot9-cau-truc tính lại bằng bản TS và so. '
                          'Ghi bởi scripts/tu-vi-luan-dot7-phu-snapshot.py — không sửa tay.',
               'sha256Data': sha_dl, 'cacMuc': CAC_MUC, 'mau': mau}, open(FILE_RA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(FILE_RA, 'a', encoding='utf-8').write('\n')
    print(f"đã ghi {os.path.relpath(FILE_RA, GOC)}: {len(mau)} lá mẫu phủ ({sum(1 for v in mau.values() if v['loai'] == 'cau')} câu luật · {sum(1 for v in mau.values() if v['loai'] == 'cach')} cách) · sha256 data {sha_dl[:12]}…")


if __name__ == '__main__':
    main()

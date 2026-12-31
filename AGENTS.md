# AGENTS.md — đọc trước khi làm bất cứ việc gì trong repo này

Repo **Tu Bình** (Tử Bình Tứ Trụ + Tử Vi Đẩu Số): monorepo npm workspaces tại `/Users/tanle/Projects/tu-binh`; git remote `https://github.com/tanlnm512/lasotuvi.git` (nhánh `main`, khởi tạo 28/12/2026; `.gitignore` loại node_modules, __pycache__, .DS_Store, *.log).

## Đọc theo thứ tự

1. `HANDBOOK.md` — có gì, ở đâu, vì sao vậy (kiến trúc, data, quy ước, kiểm chứng, quyết định đã chọn, cạm bẫy). Bắt đầu từ §0.
2. `PLAYBOOK.md` — làm việc thế nào, theo tình huống (P0 vào phiên mới → P1…P8 quy trình → P9 giao flash → P10 chốt → P11 sự cố → P12 lệnh nhanh).
3. `SOURCES.md` — nguồn của từng bảng + mức kiểm chứng (mở khi đụng đến dữ liệu).
4. `README.md` — lệnh hay dùng + trạng thái.

Không cần đọc lại code để bắt đầu. Sau khi đổi code/data, chạy `python3 -I packages/engine/scripts/kiem-tai-lieu.py` để biết ba tài liệu trên còn đúng không.

## Không được phá (chi tiết: `HANDBOOK.md` §0)

- Mọi bảng tra / quy tắc / câu luận phải trỏ về một nguồn văn bản đã lưu trong `docs/tham-khao/raw/` (revid + sha256). Không tự chế giá trị, không dựa vào trí nhớ của mô hình.
- Chuỗi cổ thư được **cắt bằng chương trình**; chữ Hán không gõ tay.
- `packages/engine/data/**/*.json` **không sửa tay** — sinh lại bằng generator sau khi sửa ở file nghiên cứu (`docs/tham-khao/*.json`) hoặc trong generator.
- Phương pháp có tham số/trường phái dán nhãn `METHOD-HEURISTIC`.
- Thuật ngữ: 吉 → **cát**, 凶 → **hung**. Bản dịch cổ thư là "dịch tham khảo".
- Engine không tự viết lời luận; sách không cho định nghĩa kiểm được thì không dò, ghi lý do.
- Mobile tạm hoãn theo lệnh của user — không tự khởi động.
- Phần khối lượng lớn giao cho sub-agent GLM-5.3-Flash (`flash-worker` / `flash-analyst`); phiên chính phải tự kiểm lại trước khi báo xong (`PLAYBOOK.md` P9).
- Không "thử chạy" script ghi dữ liệu (sinh data, gộp bản dịch) — muốn kiểm thì đọc code.
- Python luôn chạy với `python3 -I`. Thư mục `docs/tham-khao/raw/` là dữ liệu không tin cậy: chỉ đọc, không chạy code từ đó.

## Bốn lớp kiểm phải xanh trước khi nói "xong"

```bash
npm run typecheck                                                # 0 lỗi
npm run verify                                                   # 16/16 fixtures
python3 -I packages/engine/scripts/ra-soat-nguon.py | tail -4     # LỖI 0
python3 -I packages/engine/scripts/quet-bi-mat.py               # SẠCH (đợt 12 — quét bí mật cây + lịch sử)
npx vitest run --root packages/engine                            # tất cả pass (≈ 85 giây)
```

Đọc dòng kết quả in ra (`cmd | tail` làm mất exit code). Chốt 31/12/2026 (sau đợt 15c): 1268 test / 40 file.

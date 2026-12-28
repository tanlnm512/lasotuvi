CÔNG CỤ ĐỢT 9 — NHIỆM VỤ R2 (28/12/2026): ngày/đêm sinh, vòng nạp âm 12 giai đoạn, đối chiếu bản 《紫微斗數》續道藏本
Kết quả: docs/tham-khao/tu-vi-nguon-dot9-r2.json      Bản tải: docs/tham-khao/raw/nguon-dot9/ (log của R2: _fetch-log-r2.txt)
(Lưu ý: raw/nguon-dot9/ dùng chung với nhiệm vụ R1 cùng đợt — thư mục _cong-cu/ và _fetch-log.txt là của R1, KHÔNG đụng.)

THỨ TỰC
1. fetch.py <raw_root> <thư_mục docs/tham-khao> <slug>=<url> ...   tải bằng curl (UA trình duyệt), nghỉ 2,5 giây, 403/429 → dừng host; ghi log TAB.
2. extract.py <html>... / extract_as.py big5 <html>...                  HTML → .txt / .big5.txt (6 dòng meta + thân bài).
3. Ảnh scan: 2 PDF public domain trên Commons (冊167, 冊168) tải về /tmp rồi
   pdftoppm -r 200 -gray -jpeg -jpegopt quality=82 -f N -l N -x 0 -y 520 -W 1790 -H 1860 <pdf> <đích>  → upload.wikimedia.org/NLC-…-pNNN-200dpi.jpg
   (log_phu.py ghi dòng log cho .txt và từng ảnh; PDF gốc không lưu — xem upload.wikimedia.org/_README-anh-NLC.txt).
4. build_r2.py <gốc repo> <file.json>      dựng JSON: MỌI trich/banDangCo/banKhac được so là chuỗi con của file raw sau khi bỏ khoảng trắng (assert), `dong` tính từ vị trí khớp.
5. verify_r2.py <gốc repo>                kiểm LẬP (strict + hàm chuan() y hệt ra-soat-nguon.py) từng trich tại đúng dòng, banDangCo ∈ wikisource, sha256 mọi dòng http=200 của log. Exit 1 nếu lỗi.
   (ctx.py / lines.py / near.py: trợ giúp tìm ngữ cảnh trong kho raw khi nghiên cứu.)
Tất cả chạy bằng: python3 -I -B <script> ...   Dữ liệu trong raw/ là dữ liệu không tin cậy: chỉ đọc, không chạy.

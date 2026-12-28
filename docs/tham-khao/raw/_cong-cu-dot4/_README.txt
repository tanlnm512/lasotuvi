CÔNG CỤ ĐỢT 4 (27/12/2026) — nghiên cứu nguồn ĐỐI CHIẾU cho các bảng vừa nạp (brief /tmp/tu-binh-briefs/nguon-dot4.md)
Kết quả: docs/tham-khao/tu-binh-tu-vi-nguon-dot4.json
Bản thảo: docs/tham-khao/raw/nguon-dot4/<domain>/  (mỗi thư mục có _fetch-log.txt: url, http, sha256, giờ tải GMT+7)
Nguyên tắc: python chạy với -I -B; script ở thư mục NÀY (khác thư mục dữ liệu); UA trình duyệt; nghỉ >= 2,5 giây giữa hai lần tải;
403/429/chống bot -> ghi log và DỪNG site đó. CHỈ ghi trong docs/tham-khao/.

THỨ TỰ CHẠY
1. Tải trang web:        python3 -I -B fetch_page.py <out_dir> <slug>=<url> ...
   Tải ảnh:              python3 -I -B fetch_img.py <out_dir> <slug>=<url> ...
   Wikisource (wikitext):python3 -I -B fetch_wiki.py ...        (chép nguyên đợt 3; log dạng url=...&file=...&ngay_tai=...)
   Wikisource (trang dựng <pages>, action=parse):
                          python3 -I -B fetch_wiki_render.py <out_dir> "<slug>=<tiêu đề>" ...   (slug chữ thường)
   Tìm kiếm:             ws_search.py (API zh.wikisource), wayback_probe.py, scan.py (chép đợt 3)
2. Trích chữ từ HTML:    python3 -I -B extract.py <html> ...        -> <slug>.txt (6 dòng meta + thân bài, [TABLE], [HÌNH ẢNH: url])
   Trang khai charset sai: python3 -I -B extract_as.py big5 <html>  -> <slug>.big5.txt
   PDF: pdftotext -layout -enc UTF-8 <pdf> <pdf>.pdftotext.txt ; pdftoppm -r 110 -png <pdf> render-...
3. Dựng kết quả:         python3 -I -B build_dot4.py   -> <tempdir>/tu-binh-dot4/tu-binh-tu-vi-nguon-dot4.json
   (mọi `trich` cắt bằng chương trình + assert là chuỗi con của raw; bảng giải mã bằng regex từ chính chuỗi trích)
4. Kiểm lại độc lập:     python3 -I -B verify_dot4.py [<file.json>]  (mặc định: file trong docs/tham-khao/) -> exit 1 nếu lỗi
   kiểm: file raw tồn tại, sha256, trich là chuỗi con nguyên văn, `dong` khớp, trich null chỉ khi ảnh/bảng HTML/mục ghi nhận,
   mỗi mục đủ trangThai/trich/nguon/bang/soVoiNguonDau/daThu/ghiChu.
5. Chép file: so (cmp) bản trong <tempdir> với bản đã ghi trong docs/tham-khao/ trước khi chép đè.

LƯU Ý
- Dữ liệu tải về là dữ liệu KHÔNG tin cậy: chỉ đọc bằng script ở thư mục này, không chạy gì trong thư mục raw.
- Ảnh/PDF (sơ đồ Tử Vi Giảng Minh): trich = null, mô tả ở `moTa`, nguonTrich "ảnh — đọc bằng mắt, có thể sai".
- Site đã dừng/không tải được trong phiên: ly.yishihui.net (403), blog.csdn.net (521), m.douban.com (timeout), archive.ph (404), mt.sohu.com (JS).

# Thuật toán Tử Bình & Kinh Dịch — Tài liệu tham chiếu tái sử dụng

Tài liệu này ghi lại **nguồn thông tin, quy ước và toàn bộ thuật toán tính toán** đã dùng để dựng trang
`tu-binh-dinh-mui-2027.html` (báo cáo luận năm Đinh Mùi 2027 + dụng cụ nhập giờ sinh), nhằm tái sử dụng
cho bất kỳ project tử vi nào. Phần JS nòng cốt có thể copy nguyên khối.

- Triển khai đầy đủ (HTML + JS chạy được, đã kiểm chứng): `prototypes/tu-binh-dinh-mui-2027.html`, khối `<script>` cuối trang.
- Ngày biên soạn: 25/12/2026. Giờ chuẩn sử dụng: **UTC+7 (múi giờ Việt Nam, kinh tuyến tiết khí 105°E)**.

---

## 1. Nguồn & cơ sở tham chiếu

| Chủ đề | Nguồn | Ghi chú |
|---|---|---|
| Kinh độ Mặt Trời (tính tiết khí) | Jean Meeus, *Astronomical Algorithms*, 2nd ed., chương 25 (Solar Coordinates, độ chính xác thấp) | Công thức L0, M, C; sai số ~0,01° ≈ **15 phút giờ**. Triển khai JS khớp hàm `SunLongitude` trong thuật toán âm lịch Việt Nam của **Hồ Ngọc Đức** (dựa Meeus, tham số múi giờ = 7): `http://www.informatik.uni-leipzig.de/~duc/amlich/` |
| Đổi ngày Julius (JDN) & chu kỳ 60 ngày chi | Công thức JDN Gregory/Julian chuẩn (cũng trong Meeus ch. 7); ánh xạ `(JDN + 49) mod 60` với 0 = Giáp Tý | Đã kiểm chứng bằng mốc biết trước: **01/01/2000 = ngày Mậu Ngọ** |
| Quy tắc lập trụ: ngũ hổ đông nguyên (tháng từ năm), ngũ thử nguyên (giờ từ ngày), biên giới năm = Lập Xuân | Tử Bình truyền thống (trường phái Tử Bình, chuẩn mực chung mọi sách lập quán) | Xem §5 |
| Quy tắc 23:00 đổi ngày (tử thời) | *Tử Bình Chân Thuyên* (quy ước được đa số trường phái Tử Bình dùng) | Một số ít trường dùng 23:30 hoặc giữ nguyên ngày — xem §13 |
| Khởi đại vận: 3 ngày = 1 năm; dương nam/âm nữ thuận hành | Tử Bình truyền thống | Có trường phái chia mảnh hơn (ngày→tháng, giờ→ngày) — project này dùng mốc nguyên 3 ngày = 1 năm |
| Thập thần, tàng can, nạp âm 30 | Chuẩn Tử Bình (bảng dữ liệu cố định, mọi trường phái đồng nhất phần chính khí) | Xem §6–§8 |
| Quan hệ chi: lục hợp, xung, tam hợp/bán hợp, hình, hại | Chuẩn; cặp hình theo bộ Sửu–Mùi–Tuất, Dần–Tỵ–Thân, Tý–Mão + tự hình Thìn Ngọ Dậu Hợi | Cặp **Dần–Tỵ** vừa hình vừa hại (nhiều sách ghi cả hai) — trang ưu tiên hiển thị "Hình". Cặp **phá** không đưa vào engine (đa số luận Tử Bình hiện đại coi phá rất nhẹ) |
| Mai Hoa Dịch (số năm/tháng/ngày/giờ → mod 8 quái, mod 6 hào) | Thiệu Ung (Thiệu Khang Tiết), *Mai Hoa Dịch Số* | Cách gieo **theo lá số + năm xem** trong project này là biến thể tự xây — xem §11 và §12 (không phải nguyên văn cổ pháp) |
| Tên 64 quẻ, thứ tự Văn Vương | Bản dịch Chu Dịch Việt thông dụng | Mã quái dựng từ nhị tiến quái Tiên Thiên — xem §11 |
| Heuristic dụng thần theo mùa, chấm điểm tháng ★, trọng số ngũ hành | **Quy ước riêng của project** (không phải cổ pháp) | Dán nhãn rõ ở §12; ai tái sử dụng không được nhầm với bài luận tay |

---

## 2. Quy ước giờ & ranh giới (bắt buộc đọc trước khi tính)

1. Toàn bộ giờ sinh hiểu là **giờ địa phương UTC+7**; mọi so sánh với tiết khí dùng cùng mốc (tiết khí tính cho kinh tuyến 105°E).
2. **Biên giới năm** (trụ năm) là thời điểm **Lập Xuân** (~04/02), KHÔNG phải ngày 1/1 dương lịch hay Tết âm lịch.
3. **Biên giới tháng** (trụ tháng) là 12 **tiết** (không phải trung khí): Lập Xuân → tháng Dần … Đại Tuyết → tháng Tý, Tiểu Hàn → tháng Sửu.
4. **Giờ Tý đầu ngày**: sinh từ 23:00:00 trở đi → trụ ngày tính theo **ngày hôm sau** (trường Tử Bình Chân Thuyên). Trụ giờ vẫn là giờ Tý (chi 0).
5. Chi giờ chia 2 giờ: Tý 23–01, Sửu 01–03, Dần 03–05, Mão 05–07, Thìn 07–09, Tỵ 09–11, Ngọ 11–13, Mùi 13–15, Thân 15–17, Dậu 17–19, Tuất 19–21, Hợi 21–23.

---

## 3. Nòng cốt lịch pháp (JS dùng được ngay)

```js
const TZ = 7; // UTC+7

// Ngày Julius Day của một ngày dương lịch (mốc 00:00 UT của ngày đó)
function jdFromDate(dd, mm, yy) {
  const a = Math.floor((14 - mm) / 12), y = yy + 4800 - a, m = mm + 12 * a - 3;
  return dd + Math.floor((153 * m + 2) / 5) + 365 * y + Math.floor(y / 4)
       - Math.floor(y / 100) + Math.floor(y / 400) - 32045;
}

// Kinh độ hoàng đạo của Mặt Trời (độ), đầu vào JDN dạng thực (UT).
// Meeus ch.25 độ chính xác thấp — sai số ~0.01° (~15 phút giờ).
function sunLon(jd) {
  const T = (jd - 2451545.0) / 36525, T2 = T * T, T3 = T2 * T, dr = Math.PI / 180;
  const L0 = 280.46645 + 36000.76983 * T + 0.0003032 * T2;
  const M  = 357.52910 + 35999.05030 * T - 0.0001559 * T2 - 0.00000048 * T3;
  const C  = (1.91460 - 0.004817 * T - 0.000014 * T2) * Math.sin(dr * M)
           + (0.019993 - 0.000101 * T) * Math.sin(dr * 2 * M)
           + 0.000290 * Math.sin(dr * 3 * M);
  return ((L0 + C) % 360 + 360) % 360;
}

// 12 tiết: [kinh độ mục tiêu, tên tiết, chi index của tháng bắt đầu từ tiết đó]
const TIET = [
  [315, "Lập Xuân", 2], [345, "Kinh Trập", 3], [15, "Thanh Minh", 4], [45, "Lập Hạ", 5],
  [75, "Mang Chủng", 6], [105, "Tiểu Thử", 7], [135, "Lập Thu", 8], [165, "Bạch Lộ", 9],
  [195, "Hàn Lộ", 10], [225, "Lập Đông", 11], [255, "Đại Tuyết", 0], [285, "Tiểu Hàn", 1]
];

function wrap180(x) { const t = ((x % 360) + 360) % 360; return t > 180 ? t - 360 : t; }

// Thời điểm (JDN thực, UT) Mặt Trời đạt kinh độ `lon` trong năm dương lịch `year`
function termJDUT(year, lon) {
  const days = (((lon - 280.2) % 360) + 360) % 360 / 0.98565; // xấp xỉ: Jan 1 ≈ 280°
  const guess = jdFromDate(1, 1, year) + days;
  const d0 = Math.floor(guess) - 6;
  let prev = wrap180(sunLon(d0) - lon);
  for (let d = d0 + 1; d <= d0 + 16; d++) {
    const diff = wrap180(sunLon(d) - lon);
    if (prev < 0 && diff >= 0) return d - 1 + (0 - prev) / (diff - prev); // nội suy tuyến tính trong ngày
    prev = diff;
  }
  return null;
}

// Tập 24×mốc của 3 năm quanh năm sinh (đơn vị giờ địa phương)
function termsOf(year) {
  return TIET.map(t => ({ jd: termJDUT(year, t[0]) + TZ / 24, ten: t[1], chi: t[2] }));
}

// Vị trí trong chu kỳ 60 từ cặp can–chi
function idx60(stem, branch) {
  for (let i = stem; i < 60; i += 10) if (i % 12 === branch) return i;
  return 0;
}
```

Cách dùng chung: với thời điểm sinh `(d, m, y, hh, mi)`:
`birthLocal = jdFromDate(d, m, y) + (hh + mi / 60) / 24` (giờ địa phương, so trực tiếp với `term.jd`).

---

## 4. Trụ ngày

```js
const dayShift = hh >= 23 ? 1 : 0;            // tử thời đổi ngày (Tử Bình Chân Thuyên)
const dayIdx  = ((jdFromDate(d, m, y) + dayShift + 49) % 60 + 60) % 60; // 0 = Giáp Tý
const dCan = dayIdx % 10, dChi = dayIdx % 12;
```

Kiểm chứng mốc: `jdFromDate(1,1,2000)` → `(JDN+49) % 60 = 54` = **Mậu Ngọ** ✓.

---

## 5. Trụ năm, trụ tháng, trụ giờ

```js
// TRỤ NĂM — năm "tử bình" bắt đầu tại Lập Xuân
const lapXuan = termsOf(y).find(t => t.ten === "Lập Xuân").jd;
const yNum = birthLocal >= lapXuan ? y : y - 1;
const yIdx = ((yNum - 1984) % 60 + 60) % 60;  // 1984 = Giáp Tý
const yCan = yIdx % 10, yChi = yIdx % 12;

// TRỤ THÁNG — tiết gần nhất trước giờ sinh quyết định chi; can theo ngũ hổ đông nguyên
const cur = /* phần tử của termsOf(y-1..y+1) có jd lớn nhất và ≤ birthLocal */;
const mBranch = cur.chi;                                              // Lập Xuân→Dần(2) … Tiểu Hàn→Sửu(1)
const mStem = ((yIdx % 5) * 2 + 2 + ((mBranch - 2 + 12) % 12)) % 10;  // ngũ hổ đông nguyên

// TRỤ GIỜ — chi chia 2 giờ; can theo ngũ thử nguyên
const hb = Math.floor((hh + 1) / 2) % 12;               // 23:00–00:59 → Tý(0)
const hStem = ((dCan % 5) * 2 + hb) % 10;               // ngày Giáp/Kỷ bắt đầu Giáp Tý
```

Cách nhớ ngũ hổ đông nguyên: năm Giáp–Kỷ tháng Dần là **Bính** Dần (bước 2); năm Ất–Canh là Mậu; Bính–Tân là Canh; Đinh–Nhâm là Nhâm; Mậu–Quý là Giáp. Công thức `(yIdx % 5) * 2 + 2` cho đúng chuỗi này.
Ngũ thử nguyên: ngày Giáp–Kỷ giờ Tý là Giáp Tý; Ất–Canh là Bính Tý; Bính–Đinh là Mậu Tý; Mậu–Quý là Canh Tý; Canh–Tân là Nhâm Tý; Nhâm–Quý là Mậu Tý. Công thức `(dCan % 5) * 2` khớp.

---

## 6. Thập thần (nhìn từ nhật chủ)

```js
// ds = can nhật chủ, x = can cần xác định (index 0..9, Giáp = 0)
function thanShen(ds, x) {
  const de = Math.floor(ds / 2), xe = Math.floor(x / 2), dp = ds % 2, xp = x % 2;
  if (de === xe) return dp === xp ? "Tỷ Kiên" : "Kiếp Tài";
  if ((de + 1) % 5 === xe) return dp === xp ? "Thực Thần" : "Thương Quan";   // DM sinh
  if ((de + 2) % 5 === xe) return dp === xp ? "Thất Tài" : "Chính Tài";      // DM khắc
  if ((de + 3) % 5 === xe) return dp === xp ? "Thất Sát" : "Chính Quan";     // bị khắc
  return dp === xp ? "Phiên Ấn" : "Chính Ấn";                                 // sinh DM
}
```

Chu trình hành: Mộc → Hỏa → Thổ → Kim → Thủy → Mộc (`(e+1)%5` là sinh, `(e+2)%5` là khắc; `e = floor(can/2)` với thứ tự hành Mộc0 Hỏa1 Thổ2 Kim3 Thủy4).

---

## 7. Bảng dữ liệu cố định

```js
const CAN = ["Giáp","Ất","Bính","Đinh","Mậu","Kỷ","Canh","Tân","Nhâm","Quý"];
const CHI = ["Tý","Sửu","Dần","Mão","Thìn","Tỵ","Ngọ","Mùi","Thân","Dậu","Tuất","Hợi"];
const HC  = ["甲","乙","丙","丁","戊","己","庚","辛","壬","癸"];
const HZ  = ["子","丑","寅","卯","辰","巳","午","未","申","酉","戌","亥"];
const EH  = [0,0,1,1,2,2,3,3,4,4];                    // hành thiên can (Mộc0 Hỏa1 Thổ2 Kim3 Thủy4)
const EZ  = [4,2,0,0,2,1,1,2,3,3,2,4];                // chính khí địa chi
const TANG = [                                        // tàng can theo chi
  ["Quý"], ["Kỷ","Quý","Tân"], ["Giáp","Bính","Mậu"], ["Ất"], ["Mậu","Ất","Quý"],
  ["Bính","Canh","Mậu"], ["Đinh","Kỷ"], ["Kỷ","Đinh","Ất"], ["Canh","Nhâm","Mậu"],
  ["Tân"], ["Mậu","Tân","Đinh"], ["Nhâm","Giáp"]
];
```

**Nạp âm** (30 âm, vị trí `Math.floor(idx60 / 2)`, theo thứ tự chu kỳ):

Hải Trung Kim · Lô Trung Hỏa · Đại Lâm Mộc · Lộ Bàng Thổ · Kiếm Phong Kim · Sơn Đầu Hỏa · Giản Hạ Thủy · Thành Đầu Thổ · Bạch Lạp Kim · Dương Liễu Mộc · Tuyền Trung Thủy · Ốc Thượng Thổ · Phích Lịch Hỏa · Tùng Bách Mộc · Trường Lưu Thủy · Sa Trung Kim · Sơn Hạ Hỏa · Bình Địa Mộc · Bích Thượng Thổ · Kim Bạch Kim · Phú Đăng Hỏa · Thiên Hà Thủy · Đại Dịch Thổ · Thoa Xuyến Kim · Tang Đố Mộc · Đại Khê Thủy · Sa Trung Thổ · Thiên Hỏa · Thạch Lựu Mộc · Đại Hải Thủy.

(Copy từ trang: `const NAPAM = [...]` — đã đúng thứ tự trên.)

---

## 8. Đại vận

```js
const yangYear = yIdx % 2 === 0;                 // năm dương (Giáp, Bính, Mậu, Canh, Nhâm)
const forward = (gioiTinh === "nam") === yangYear; // dương nam / âm nữ → thuận; ngược lại → nghịch
// Mốc tiết kế tiếp (thuận) hoặc liền trước (nghịch) giờ sinh:
const days = Math.abs(nextTerm.jd - birthLocal);
const khoiYears = days / 3;                       // 3 ngày = 1 năm
// Vận thứ i (1..8): can = mStem ± i, chi = mBranch ± i (± theo hướng), tuổi [khoi + 10(i-1), khoi + 10i)
// Vận hiện tại: tuổi = (hôm nay − ngày sinh)/365.25; tìm i chứa tuổi (trước khởi vận → chưa có vận)
```

Đây là cách chia **nguyên 10 năm/vận**. Nếu project cần độ mảnh hơn (ngày = tháng, giờ = ngày), thay dòng `khoiYears`.

---

## 9. Quan hệ địa chi (bảng cặp dùng trong engine)

```js
const HOP_CHI   = [[0,1],[2,11],[3,10],[4,9],[5,8],[6,7]];                    // lục hợp
const XUNG_CHI  = [[0,6],[1,7],[2,8],[3,9],[4,10],[5,11]];                    // tứ xung
const HINH_PAIRS= [[1,7],[7,10],[10,1],[2,5],[5,8],[0,3]];                    // Sửu–Mùi–Tuất; Dần–Tỵ–Thân; Tý–Mão
const TU_HINH   = [4,6,9,11];                                                 // Thìn Ngọ Dậu Hợi
const HAI_CHI   = [[0,7],[1,6],[2,5],[3,4],[8,11],[9,10]];                    // lục hại
const BAN_HOP   = [                                                           // bán hợp tam hợp (chi, chi, hành)
  [11,3,"Mộc"],[3,7,"Mộc"],[11,7,"Mộc"],
  [2,6,"Hỏa"],[6,10,"Hỏa"],[2,10,"Hỏa"],
  [8,0,"Thủy"],[0,4,"Thủy"],[8,4,"Thủy"],
  [5,9,"Kim"],[9,1,"Kim"],[5,1,"Kim"]
];
```

Quy tắc xét thứ tự trong engine: trùng → tự hình (nếu thuộc TU_HINH) → lục hợp → xung → hình → hại → bán hợp → vô tương tác. Lưu ý: **Dần–Tỵ** vừa nằm bộ hình vừa là cặp hại (trang hiển thị "Hình"; bài tay thường ghi "hình/hại").
Cục tam hợp hoàn chỉnh khi **cả ba chi** của một bộ (vd Hợi+Mão+Mùi) cùng xuất hiện trong {chi gốc ∪ chi đại vận ∪ chi lưu niên} — engine chỉ kiểm tra bộ chứa chi lưu niên đang xét.

---

## 10. Quan hệ thiên can

```js
const COP_CAN  = [[0,5],[1,6],[2,7],[3,8],[4,9]];   // Giáp–Kỷ, Ất–Canh, Bính–Tân, Đinh–Nhâm, Mậu–Quý
const XUNG_CAN = [[0,4],[1,5],[2,8],[3,9]];         // Giáp–Mậu, Ất–Kỷ, Bính–Nhâm, Đinh–Kỷ
```

Còn lại xếp theo sinh–khắc giữa hai hành (`EH`).

---

## 11. Mai Hoa Dịch số hóa (biến thể "mệnh–vận" của project)

**Nguồn cơ sở:** phép起卦 Thiệu Ung — lấy số năm (chi số 1–12), tháng, ngày, giờ, mod 8 ra quái, mod 6 ra hào động. **Điểm tự xây của project:** thay "tháng/ngày/giờ lúc gieo quẻ" bằng **tháng/giờ của lá số và ngày số của trụ ngày**, giữ nguyên số chi **năm xem** (Đinh Mùi 2027 → Mùi = 8). Kết quả cố định theo lá số (cùng số, cùng quẻ — không ngẫu nhiên).

```js
const MUI_SO = 8; // chi số năm xem: Tý=1 … Sửu=12 → Mùi=8

const mNum   = ((chiThangTru - 2 + 12) % 12) + 1;  // số tháng kiểu Mai Hoa (Dần = 1 … Sửu = 12)
const dayNum = dayIdx + 1;                          // Giáp Tý = 1 … Quý Hợi = 60
const hourNum= chiGio + 1;                          // Tý = 1 … Hợi = 12

const upper = ((MUI_SO + mNum + dayNum) % 8) || 8;           // thượng quái
const lower = ((MUI_SO + mNum + dayNum + hourNum) % 8) || 8; // hạ quái
const moving = (((MUI_SO + mNum + dayNum + hourNum) % 6) || 6); // hào động (1 = hào tiên)

// Quái số ↔ bits (quét từ HÀO DƯỚI lên; 1 = dương):
const TRIT = { 1:[1,1,1], 2:[1,1,0], 3:[1,0,1], 4:[1,0,0], 5:[0,1,1], 6:[0,1,0], 7:[0,0,1], 8:[0,0,0] };
const bitsToNum = b => 8 - (b[0]*4 + b[1]*2 + b[2]);   // nghịch đảo của TRIT
// Hexagram 6 hào: lines = TRIT[lower].concat(TRIT[upper]) (chỉ số 0..5 = hào 1..6)
// Quẻ biến: lật bits[moving-1], rồi mã mới = bitsToNum(bits[3..5]) + "" + bitsToNum(bits[0..2])

const TRI = { 1:["Càn","Kim"], 2:["Đoài","Kim"], 3:["Ly","Hỏa"], 4:["Chấn","Mộc"],
              5:["Tốn","Mộc"], 6:["Khảm","Thủy"], 7:["Cấn","Thổ"], 8:["Khôn","Thổ"] };

// Thể–Dụng (quy ước Mai Hoa): hào động nằm quái nào thì quái đó là DỤNG, quái kia là THỂ.
// Quan hệ (chu trình ở §6): cùng hành = đồng khí; Dụng sinh Thể = thuận; Thể sinh Dụng = hao;
// Dụng khắc Thể = áp lực rèn; Thể khắc Dụng = mình nắm chủ động.
```

**Tên 64 quẻ** — mảng `HEXNAME` (thứ tự Văn Vương) và `HEXKEY` (mã `"thượng"+"hạ"`, ví dụ `"31"` = Ly trên Càn dưới = Hỏa Thiên Đại Hữu) nằm nguyên trong `<script>` của `tu-binh-dinh-mui-2027.html`. Cặp mảng ghép 1–1: `HEXNAME[HEXKEY.indexOf(key)]`.

---

## 12. Phần HEURISTIC — quy ước riêng của project (KHÔNG phải cổ pháp)

Những phần sau đây do project tự đề xuất để trang chạy được với mọi lá số. Khi tái sử dụng, hãy ghi nhãn rõ hoặc thay bằng bài luận tay:

1. **Phân bố ngũ hành** (thanh bar %): trọng số thô — thiên can 1,0 (nhật chủ 0,7), tháng trụ chính khí 1,9, chi khác chính khí 1,2–1,4, mỗi tàng can 0,5. Chỉ để "soi" thiếu/thừa, không quyết định vượng suy.
2. **Gợi ý dụng thần theo mùa sinh** (chỉ là điều hậu thô): đông → Hỏa, Thổ; hạ → Thủy, Kim; xuân → Hỏa, Kim; thu → Hỏa, Thổ. Dụng thần thật phải xem vượng suy cả cục.
3. **Chấm tháng ★** (0–10 → 1–5★): gốc 6; can/chi tháng gặp dụng thần ±1,5 (dụng khắc lại nó +0,5); tổng quan hệ chi với {chi gốc ∪ chi vận} cộng trừ ±3 (hợp +2, bán hợp +1, tự hình/trùng −1/−0,5, hại −1, xung/hình −2); can tháng khắc can đại vận −1. Ngưỡng: ≥9 Vượng nhất, ≥7 Vượng, ≥5 Trung, ≥3 Thủ, còn lại Thủ nhất.
4. **Biến thể Mai Hoa mệnh–vận** (§11).

---

## 13. Độ chính xác & các điểm tranh cãi trường phái

- **Tiết khí:** sai số công thức ~15 phút (bỏ qua ΔT, quang sai nhỏ). Sinh gần ranh giới tiết (±1 giờ) nên đối chiếu lịch có giờ đổi tiết chính xác.
- **Tử thời:** project dùng "23:00 đổi ngày" (Tử Bình Chân Thuyên); trường phái khác giữ nguyên ngày hoặc đổi ở 23:30 — cần nêu rõ khi dựng tool cho người dùng.
- **Tháng theo tiết, không theo trung khí** — khác với cách chia tháng âm lịch (theo trung khí + tháng nhuận).
- **Hình:** có sách chỉ nhận cặp khi đủ bộ ba; project nhận cả cặp đôi (chuẩn phổ biến).
- **Phá** (Tý–Dậu, Mão–Ngọ, …) và **tự hình** mức nhẹ — engine bỏ phá, giữ tự hình −1.
- **Khởi vận:** chia 3 ngày = 1 năm là mốc nguyên; sách dày hơn chia 1 ngày = 4 tháng rồi quy ra giờ.
- **Dụng thần:** KHÔNG có thuật toán chuẩn — mọi tool tự động chỉ là heuristic; quyết định cuối thuộc bài luận tay.

---

## 14. Test vectors (đã chạy và khớp trên trang)

| # | Giờ sinh (UTC+7) | Tứ trụ kỳ vọng | Ghi chú |
|---|---|---|---|
| 1 | Nam, 05/12/1990, 10:00 | Canh Ngọ · Đinh Hợi · **Giáp Thìn** · Kỷ Tỵ | Lá số gốc báo cáo; khởi vận ≈ 0,76 tuổi thuận; vận hiện tại (2026) Tân Mão; quẻ 火天大有 hào 5 động → 乾为天; tiết gần nhất trước sinh = Lập Đông |
| 2 | Nam, 03/02/1990, 08:00 | Kỷ Tỵ · Đinh Sửu · Kỷ Hợi · Mậu Thìn | Trước Lập Xuân → năm 1989; tiết gần nhất = Tiểu Hàn |
| 3 | Nam, 04/02/1990, 11:00 | Canh Ngọ · Mậu Dần · Canh Tý · Nhâm Ngọ | Sau Lập Xuân → năm 1990; tháng đầu năm Canh = Mậu Dần |

Mốc thêm để tự kiểm khi port sang ngôn ngữ khác: 01/01/2000 = ngày Mậu Ngọ (ngày chi); Lập Xuân 2027 ≈ 04/02/2027 (giờ Việt Nam).

---

## 15. Bản đồ mã nguồn trong trang

| Phần | Vị trí trong `tu-binh-dinh-mui-2027.html` |
|---|---|
| Dữ liệu (CAN/CHI/Hàn tự/EH/EZ/TANG/NAPAM) + lịch pháp + tiết khí | `<script>` cuối trang, đầu khối IIFE |
| Thập thần, quan hệ can–chi, chip phân loại | hàm `thanShen`, `canRel`, `chiRel`, `chip` |
| Tính trụ + đại vận | hàm `compute` |
| Render kết quả nhập giờ sinh | hàm `render` (dùng lại class CSS `.pillars`, `.davan`, `.mtx`, `.months`, `.hex-card` của trang) |
| Mai Hoa + 64 quẻ | hằng `TRI/TRIT/HEXNAME/HEXKEY` + khối dựng quẻ trong `render` |
| Bài luận tay năm 2027 (không tự động) | các section tĩnh `01`–`07` trong HTML |

## 16. Quickstart tái sử dụng

1. Copy khối JS §3 + bảng dữ liệu §7, §9, §10 + mảng 64 quẻ từ trang (§11).
2. Đầu vào: `d, m, y, hh, mi, gioiTinh`. Đầu ra tối thiểu: 4 trụ (§4–§5) → thập thần (§6) → đại vận (§8).
3. Chạy lại **3 test vectors ở §14** trước khi tin vào bất kỳ kết quả nào.
4. Ghi nhãn rõ phần heuristic (§12) trên giao diện nếu có người dùng cuối.

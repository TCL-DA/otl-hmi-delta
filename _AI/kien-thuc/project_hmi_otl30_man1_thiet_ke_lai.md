---
name: project-hmi-otl30-man1-thiet-ke-lai
description: "Thiết kế lại màn 1 SELECT của HMI OTL-30A — v19 khớp bản thiết kế 56/56 khung, sinh từ MỘT file v18.py, chờ chủ máy duyệt"
metadata:
  node_type: memory
  type: project
  modified: 2026-10-01T15:11:13.748Z
---

**01/10/2026** — dựng lại màn **1 (SELECT)** của `OTL-30A-AI-1001`.

## Bản đang dùng

`F:\Project\113_HMI\1_HMI_noVR_AI\OTL-30A-AI-1001-v12.dpa` — **đang mở trong DIAScreen,
chờ chủ máy duyệt**. File gốc `OTL-30A-AI-1001-FINAL.dpa` **KHÔNG bị đụng**.
Bản trung gian v6–v11 là rác, xoá được (mỗi bản ~0,5 MB trên đĩa).

⛔ **Màn 1 là `700×510`, `is_sub: true`** (popup phủ lên màn nền) — không phải 1024×600.
File có 11 cỡ màn khác nhau. Luôn `dpa_screens` trước khi dựng bố cục.

## Đã xong trong v12

- Bố cục 5 dải trong 700×510, nội dung kết ở 683×486: header (vạch ember 7×38 + tên
  trang 22 đậm) · thẻ cảnh báo 672×64 · 5 nút chế độ 128×56 · 3 thẻ (NẠP LIỆU & CÂN 400 /
  HỒ SƠ 130 / LÀM NGUỘI 130, cao 150) · 6 ô thiết bị 106×140.
- **Sửa 3 nhãn gán SAI thanh ghi** (lỗi có sẵn trong file gốc, không phải do tôi):
  - `$M32` = `netWTG` **khối lượng đích (kg)** — nhãn cũ ghi "Hẹn tắt".
  - `$M14` = `feederSet` **thời gian thổi feeder (giây)** — nhãn cũ ghi "Tự động nạp liệu",
    trùng nhãn bên cạnh và tràn đè sang thẻ khác.
  - Nút `W40023`: khe EN ghi "Switch to auto" nhưng khe VI ghi "Manual mode" — **ngược
    nghĩa**, thợ dễ bấm nhầm. Nay cả hai khe cùng nói chuyển sang AUTO.
- Dịch nốt khe VI: Preheat · PC Control · Drum/Airflow · Mixer · Cooling · Profile.
- `FontAlign` 34→**33** (căn trái) cho nhãn + tiêu đề thẻ.
- `PictureStretch` 1→**0** cho 9 đối tượng mang ảnh → hết kéo méo icon.
- Cỡ chữ về số **chẵn**, màu chữ `#14161A`.
- `dpa_validate` ok + repack trùng byte; `dpa_soat_nhanh` 0 lỗi.

## 01/10 chiều — đã giải xong mâu thuẫn "nút luôn xám"

Thủ phạm **KHÔNG** phải "nút không ảnh". Là khoá **`Style` = 3 = Invisible** →
Delta không sơn mặt nút nên mọi khoá màu vô hiệu. Bảng: **0 Standard · 1 Raised ·
2 Round · 3 Invisible** (manual liệt kê đúng 4 mục; project chỉ dùng 0 và 3; demo
chính hãng `DOP100_FullDemo.dpa` có đủ 0/1/2/3).

Bắt thêm lỗi công cụ: **`dpa_el_set_colors` để sót `FgFillStopColor0/1`** — mọi đối
tượng hiện đúng màu trong project đều có stop color = `FgFillColor`, 5 nút này thì
stop color = 0. Đổi màu nền phải đặt cả ba khoá.

**v13 đã làm:** 5 nút chế độ (idx 29/31/33/47/48 màn 1) `Style` 3→0 + đồng bộ stop
color về ember `#F2761A`. `dpa_validate` ok, repack trùng byte, `dpa_soat_nhanh` 0 lỗi.
File gốc `-FINAL` và `v12` không bị đụng.

## 01/10 chiều (2) — xong nền 6 icon ngả xanh

Đo được bằng số, không phải đoán: 6 ảnh `00023/24/29/30/31/32` có nền đặc
**`#F8FCF8`** (trắng ngả xanh) — 3 ô đã khoá đúng `TransColor=#F8FCF8` nhưng mép khử
răng cưa vẫn để lại quầng; 5 ảnh `00018/19/20/21/28` thì có **alpha thật**, mà Delta
không trộn alpha nên dễ ra viền đen. Thẻ sau lưng cả 6 ô đều `#FFFFFF`.
Thêm một lỗi chưa ai ghi: ô **Làm nguội** dùng ảnh **106×86** ở trạng thái 0 và
**91×74** ở trạng thái 1 → icon nhảy cỡ khi đổi trạng thái.

**v14 đã làm:** bẹt 12 ảnh xuống nền `#FFFFFF`, flood-fill từ mép để nắn nền (không
đụng ruột icon), đưa hết về **91×74**, nạp vào bank thành ảnh **99–110**, gán lại cho
6 ô với `stretch=0`, và đặt `TransColor` = `#FFFFFF` cho cả 6. Một `dpa_batch` 16 bước.
Đã **xuất ảnh ra lại từ chính v14** để kiểm: 12/12 nền trắng tinh, alpha đặc, cùng cỡ.
`dpa_validate` ok + repack trùng byte, `dpa_soat_nhanh` 0 lỗi.

## 01/10 tối — v15 + kết quả mổ mã máy HMIApp.exe

**v15** = v14 + 5 nút chế độ đổi `Style` 0→**2 (Round, bo góc)**. Validate ok, repack
trùng byte, soát 0 lỗi. Không ưng thì lùi về **v14** (Style=0, vuông) bằng một lệnh.

**Mổ `HMIApp.exe`** (bộ vẽ thật, 32-bit Qt5) bằng `pefile` + `capstone` — kết quả đầy đủ
nằm trong skill `dopsoft-dpa`. Tóm tắt: bộ đọc khoá ở `0x445374` (`FgFillType` là **1
byte**, bản đồ ô nhớ `+0x10/+0x14/+0x1c/+0x58/+0x70/+0x78/+0x80`); hàm dựng gradient ở
`0x5b3fe0` (nơi DUY NHẤT gọi `QRadialGradient`); bảng rẽ nhánh `0x5b53c0` có giá trị
**4 → gradient**; `FgFillStyle` mới là ô chọn kiểu gradient.

⛔ **Vẫn chưa đủ chứng minh** giá trị vào bảng đó chính là `FgFillType` thô: file thật có
`FgFillType=6` trên thanh bar `type 3.1` và bàn phím `type 12.x`, mà bảng chỉ tới 5.
→ **Không ghi số đoán vào file.** Dứt điểm rẻ nhất: bật Gradient cho 1 nút trong
DIAScreen, lưu, rồi `dpa_diff`. Đã quét cả máy: **không file .dpa nào từng dùng gradient**.

## 01/10 khuya → 02/10 — v16 + **v17**: bộ áo XÁM–ĐỎ–ĐEN (bản đang dùng)

Chủ máy bác màu cam ("tôi không thích orange color"), chốt: **xám làm nền, phối đỏ + đen;
nút ON đỏ, OFF đen**, và đưa bộ icon mới. Dựng mockup bằng PIL (`man1_OFF.png` / `man1_ON.png`)
rồi mới ghi vào file — "do exactly like these picture".

**`OTL-30A-AI-1001-v17.dpa` = BẢN ĐANG DÙNG** (dựng từ **v13**, không phải v15 — nền icon của
v14 và nút bo góc của v15 bị bộ áo mới thay hết). Script dựng lại được:
`...\3e1e159b-...\scratchpad\build_v17.py` (một `dpa_writer.batch`, ~70 bước).

Bảng màu: thẻ `#ECEEEF` · nền trang `#C9CCD0` · đen `#1A1A1A` · đỏ `#D32F2F` · chữ `#141414`,
nhãn `#4A4F55`, đơn vị `#6E7378`, viền `#A9ADB2`. Thanh tiêu đề đen 700×56 (đưa xuống đáy lớp
bằng `el_send_back`) + vạch đỏ 7×38 + phụ đề "OTL-30A · Main menu".
6 icon thiết bị nạp mới theo cặp OFF/ON 96 px từ `Assets\261001_HMI-v5-OFF-ON`.

⛔ **v17 khác v16 đúng một điều — nhưng là điều sống còn: `PictureOffset`.** Bộ vẽ Delta tìm ảnh
theo **offset byte trong Picture Bank**, KHÔNG theo `Picture Name`. Gán ảnh xong mà không tính
lại `PictureOffset` (= `15 + tổng độ dài các record trước`) thì ô ảnh ra trắng/ảnh cũ.

**Đã soát 02/10:** `dpa_validate` ok + `repack_identical`, 27 màn; `dpa_soat_nhanh` **0 lỗi**;
đo màu theo VÙNG + phóng 6× nhìn mắt: nền, thẻ, 5 nút đen, 6 icon, nút quay lại, nút gạt, cả
3 vạch đỏ đầu thẻ **đều đúng**. Ảnh so sánh thiết kế ↔ file thật:
`F:\Project\113_HMI\1_HMI_noVR_AI\THIET-KE_man1_v17_SOSANH.png`.

## 02/10 — **v19**: khop ban thiet ke 56/56 khung, sinh tu MOT nguon

Chu may xem v17 va bac: "khong giong, i want 100% giong nhau". Cach lam cu (ve mockup roi
ghi tay vao file) khong bao gio khop duoc. Nay doi cach:

⭐ **`F:\Project\113_HMI\1_HMI_noVR_AI\_script\man1_layout.py` giu MOT bang toa do `G` + bang chu `F`** →
`python man1_layout.py ve` ra ban thiet ke, `python man1_layout.py ghi` ra file `.dpa`. Cung mot bo so nen
hai ben **giong nhau do cau tao**, khong phai do do mat. Kiem: 56/56 khung cua `G` co that
trong file.

**Do duoc, khong doan:** `FontSize` cua Delta = **dung co pixel cua PIL** (chu
"ROASTER CONTROL" FontSize 22 → rong 222 px o ca hai ben). Delta **can giua chu theo chieu
doc** trong khung; `FontAlign` 33 = trai, 34 = giua; anh ve **can giua** khung.

**v19 sua so voi v17:** bang canh bao ve (12,66,676,56) + **xoa vach do thua ben trai**;
5 nut ve dung x = 12+137i (vat nen chui dung duoi nut, het duong vien doi); them **duong ke
doc** giua 2 cot the NAP LIEU; them don vi **kg** cho Target va **s** cho Feeder; nhan 12 pt
**in dam**; so 26 pt (Mix+cool 30 pt) ve **Arial** (bo Arial Black); ten ho so `$M1000` doi
xuong day the PROFILE (dung cho "Open profile" cua mockup); 6 o thiet bi ve x = 12+114i.
`dpa_validate` ok + repack trung byte, `dpa_soat_nhanh` **0 loi**, DIAScreen bien dich 0 loi.

⛔ **Ba cai bay moi gap (deu da ghi vao sổ):**
1. `set_text` ma truyen ca `vi=` la **de mat ban dich tieng Viet**. Chi truyen `en=`.
2. Delta **khong ve noi hinh chu nhat rong 1 px** — toi thieu 2 px.
3. Mau dang chuoi `"#RRGGBB"` **khong tu doi sang so** khi khoa chua co san trong khe
   (doi tuong vua chep) → Delta doc ra 0 = **den**. Phai ghi so: `R + G*256 + B*65536`.

⚠ Trong anh chup DIAScreen, vat the mong (vach do 7 px, duong ke 2 px) bi **vien 1 px cua
trinh soan thao** phu kin nen trong nhu mau den — may that khong co vien nay.

Script phu cung thu muc `_script`: `chup_diascreen.ps1` (chup cua so DIAScreen) · `doc_element.py` (doc X/Y/W/H + mau tung element). Ba cai bay tren da ghi vao **Loi 7/8/9 cua skill `dopsoft-dpa`** kem muc "Cach dung bo cuc KHOP 100%".

**File:** `OTL-30A-AI-1001-v19.dpa` · thiet ke `THIET-KE_man1_v7_OFF/ON.png` ·
so sanh `THIET-KE_man1_v19_SOSANH.png` (deu o `F:\Project\113_HMI\1_HMI_noVR_AI`).

## CÒN TREO

1. **Chủ máy duyệt v19** (xem ảnh so sánh ở trên). Duyệt rồi thì đây là bản thay cho `-FINAL`,
   và vẫn còn 2 món của [[project_hmi_otl30_ban_1001_final]] phải làm **trước khi nạp máy**:
   đặt mật khẩu cấp 2/3 trong DIAScreen + dựng bảng Operation Log màn 23.
2. ⛔ **Số của `Gradient Fill` — nghi mạnh là `4`, CHƯA đủ chứng minh, cấm ghi đại.**
   Chi tiết mổ mã máy ở mục trên. (Bộ áo mới dùng màu phẳng nên không còn gấp.)
3. 4 tab chưa khai thác bao giờ: `Operating conds.` (Interlock, Invisible Address,
   Min. Press Time), `User Security Level`, `Macro`, toạ độ động của `Coord.`
4. Bản `_THAMDO-style.dpa` (5 nút ghi STYLE 0/1/2/3) đã hết việc — bộ áo xám–đỏ–đen chốt
   `Style=0` (vuông). Xoá được.

## Bài học đã ghi vào skill, không lặp lại

6 lỗi + Luật 0 nằm ở **đầu** `SKILL.md` của skill `dopsoft-dpa` (dòng 9). Gọn lại:
`dpa_preview` nói dối về **cỡ màn** và **màu nút**, bỏ qua `FontAlign`; cỡ chữ phải
**chẵn**; nới khung nút mang ảnh là **méo icon**. Xem [[feedback-hmi-bo-cuc-the-va-nhan-en]].

Liên quan: [[project-hmi-dpa-ghi-duoc]] · [[project-hmi-otl30-man-chet-dieu-huong]] ·
[[project-30kg-loader-vacuum-gio-0915]]


## Dòng chỉ mục đầy đủ (dồn từ MEMORY.md 02/10/2026)

[⭐ Màn 1 SELECT OTL-30A — XÁM–ĐỎ–ĐEN](project_hmi_otl30_man1_thiet_ke_lai.md) — **v19 là bản đang dùng**, khớp bản thiết kế **56/56 khung** vì sinh từ MỘT file `_script/man1_layout.py` (bảng toạ độ chung → vừa vẽ mockup vừa ghi .dpa); ⭐ FontSize Delta = **đúng cỡ pixel PIL**, chữ căn giữa theo chiều dọc, ảnh căn giữa khung; ⛔ `set_text` truyền `vi=` là **mất bản dịch tiếng Việt**; ⛔ Delta **không vẽ nổi rect rộng 1 px**; ⛔ màu dạng chuỗi `#RRGGBB` **không tự đổi** khi khoá chưa có sẵn → ghi số `R+G*256+B*65536`; ⚠ ảnh chụp DIAScreen: vật mỏng bị **viền 1 px của trình soạn thảo** phủ kín nên trông đen; ⛔ gán ảnh phải tính lại `PictureOffset`; ⛔ "nút luôn xám" = `Style=3` Invisible
[⚡ MCP dpa nhanh gấp 21 lần + skill nhẹ 27%](project_hmi_otl30_man1_thiet_ke_lai.md) — `dpa_parser._payload()` XOR bằng vòng lặp Python → `bytes.translate()`: 590 → 5,3 ms (×111); `p.load()` nguội 610 → 29 ms; test 174/174, repack trùng byte. ⚠ **phải khởi động lại MCP** mới ăn. Cache theo mtime → **ghi file MỚI là mất cache**, gộp mọi sửa vào MỘT `dpa_batch`. `SKILL.md` 38,6 → 28,2 KB, sổ lỗi dời lên đầu

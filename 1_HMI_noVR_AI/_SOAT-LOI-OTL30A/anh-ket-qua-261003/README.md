# Ảnh kết quả HMI OTL-30A — 03/10/2026

Mọi ảnh chụp từ **HMIApp thật của Delta** (bộ mô phỏng DOP-110WS, 1024×600). HMIApp chạy đúng bản biên dịch DIAScreen 1.8 của file `.dpa`, không phải ảnh tự vẽ.
- **v23** = bản trước khi sửa (`OTL-30A-AI-1002-v23.dpa`).
- **v25** = bản mới nhất (`OTL-30A-AI-1002-v25.dpa`, **chưa nạp panel**).
- Sinh lại toàn bộ thư mục này: `_scripts\xuat_anh_ket_qua_261003.py`.

| Thư mục | Nội dung | Điều kiện chụp |
|---|---|---|
| `01_v25_tat-ca-man` | 27 màn của v25 | Board ảo chạy firmware **bản sửa khoá** (03/10), số liệu sống (BT/ET…) |
| `02_v23_tat-ca-man` | 27 màn của v23 | Cùng điều kiện |
| `03_so-sanh_v23-v25` | Ghép **TRÁI v23 · PHẢI v25** từng màn; tên có `_DOI` = màn có khác biệt | — |
| `04_chuc-nang` | Ghép trước · sau cho từng việc sửa, số liệu đặt sẵn để thấy rõ | Không firmware (đặt giá trị bằng tay) |
| `05_firmware_khoa-nut_AB` | **TRÁI firmware đang nạp (02/10) · PHẢI bản sửa (03/10)**, cùng HMI v25 | Máy nghỉ / sau khi bấm START |
| `06_v26_don-gon` | Ảnh 5 màn đã xoá + điểm khác duy nhất của v26 | — |
| `07_v26_tat-ca-man` | 22 màn của **v26** (bản mới nhất) | Không firmware, $M mặc định |

Ghi chú:
- Bản tiếng Việt chưa chụp được trên runtime: bộ mô phỏng luôn tự về tiếng Anh. Phần VI đã được kiểm chính xác điểm ảnh bằng chính ảnh chữ VI DIAScreen dựng sẵn (0 lỗi).
- Ô "##.#" / "#" là ô chưa có dữ liệu sống (bình thường trên mô phỏng), không phải lỗi.

## Nên xem trước: `04_chuc-nang` (mỗi ảnh = TRÁI v23 · PHẢI v25)

| Ảnh | Xem gì |
|---|---|
| `f1_man2_tat` / `f1_man2_bat-AB` | Ô trống thanh dưới → nút **Afterburner** (đen = tắt, đỏ = bật). Tốc độ trống ở 50 Hz: v23 **48.3** → v25 **49.0 Rpm** |
| `f2_man3_AUTO` | Màn AUTO: thêm Afterburner; tốc độ trống v23 **58.0** → v25 **49.0 Rpm** (trước 2 màn lệch nhau) |
| `f3_man2_chan-khong-1000Pa` | Chân không -1000 Pa hiện gọn, không đè chữ "Pa" |
| `f4_man6_tien-trinh-100` | Thanh tiến trình **100 %**: v23 chữ số 0 đè dấu %, v25 tách rõ |
| `f5_man6_thong-ke-ho-so` | Khung Thống kê có nút mới **Compare roast** (v25) |
| `f6_man19_so-sanh` | Màn so sánh hồ sơ: v23 toàn ô "0.0" lệch hàng, cùng đọc 1 thanh ghi · v25 dữ liệu thật mm:ss + % khớp (103/97/85/98) |
| `f7_popup08` / `f7_popup11` | Popup xoá hồ sơ: v23 chỉ có nút Xoá · v25 có **Cancel / Huỷ** |
| `f8_popup14_warm-up` | Popup Warm-up: v23 chữ START trắng trên nền trắng (tàng hình) · v25 thấy rõ; Target hiện "210" khớp Set temp |
| `f9_man10_lich-su` | Màn History: v23 trống trơn · v25 **bảng dữ liệu lịch sử** (BT, ET, RoR có dấu âm, gas, gió, trống, phút:giây) |
| `f10_man23_nhat-ky` | Màn Operation logging: v23 trống · v25 **bảng nhật ký thao tác** ("Afterburner button · 0 → 1") |
| `f11_man5_dieu-huong` | Nút Back / Next / Exit: v23 cùng icon "⇆", chữ đè lên icon · v25 chevron trái / phải / mũi tên về, chữ tách rõ |
| `f12_man9_he-thong` | Nút Lock / Scale: chữ không còn đè lên icon |

## `05_firmware_khoa-nut_AB` — khoá nút (TRÁI bản đang nạp 02/10 · PHẢI bản sửa 03/10)

| Ảnh | Bản đang nạp (02/10) | Bản sửa (03/10, chưa nạp) |
|---|---|---|
| `may-nghi_man1`, `may-nghi_man2` | Biển cấm trên Switch to AUTO, PC Control, Loader, Drum+Air, Mixer, Cooling — thợ không bấm được | Mở hết |
| `dang-rang_man1`, `dang-rang_man2` | Switch to AUTO / PC Control **mở** trong lúc rang | Chỉ khoá Switch to AUTO / PC Control (đúng thiết kế) |

Nút "Loop." luôn có biển cấm ở cả hai bản. Đó là khoá B4 của macro HMI khi chưa chọn hồ sơ, đúng thiết kế.

## `03_so-sanh_v23-v25` — từng màn (TRÁI v23 · PHẢI v25)

Số liệu sống (nhiệt độ, đồng hồ) khác nhau giữa hai lần chụp, nên đừng tính đó là thay đổi. Thay đổi **thiết kế** thật nằm ở các màn sau:

| Màn | Thay đổi |
|---|---|
| 2, 31 MANUAL | Nút Afterburner; tốc độ trống 49 rpm; sửa chữ tiếng Việt sai nghĩa |
| 3 AUTO | Nút Afterburner; tốc độ trống |
| 4 | Nút Preheat hiện ra (trước tàng hình); bỏ chữ "Hand" lặp |
| 5, 24, 25 CONFIG | Icon Back / Next / Exit riêng, chữ không đè icon |
| 6, 12, 13 PROFILE | Nút Compare roast; số 100 % không đè; nút Delete chữ không đè icon; màn 12 bỏ nút "trang sau" thừa chồng lên Refresh |
| 8, 11 popup xoá | Nút Cancel |
| 9 SYSTEM | Lock / Scale chữ tách khỏi icon |
| 10 History | Bảng lịch sử |
| 14 Warm-up | START hiện rõ; Target 210 |
| 15 Login | Chữ "TOUCH TO LOGIN" trắng trên nút xanh (trước đen trên xanh, khó đọc) |
| 16, 17, 18 popup xác nhận | Chữ Yes/No/OK canh phải, không đè icon (thấy rõ ở bản tiếng Việt "Không") |
| 19 So sánh | Dàn lại + dữ liệu thật |
| 20 TUNE | Số % tiến trình không đè dấu % |
| 21, 22 SELECT cũ | Nút cam hiện chữ (trước tàng hình) |
| 23 Nhật ký | Bảng nhật ký thao tác |
| 1, 7, 30 | Không đổi |

## `06_v26_don-gon` — bản dọn gọn v26 (03/10, chưa nạp)

v26 = v25 bỏ phần không dùng (chi tiết: `..\v26_THAY-DOI.md`). Trên runtime, 21 trong 22 màn còn giữ **giống v25 từng điểm ảnh**.
- `man-da-xoa_anh-v25/`: ảnh 5 màn đã xoá (4, 7, 21, 22, 31) để anh xem lại. Không nút, macro hay firmware nào mở được chúng.
- `man12_3-cong-tac_v25-trai_v26-phai_phong-to`: điểm khác duy nhất. Ở v25, 3 công tắc chọn hồ sơ trang 2 bị **vẽ chồng 2 lần**, viền đậm hơn các công tắc khác. Ở v26 chỉ vẽ 1 lần, giống hệt các công tắc còn lại.
- `man12_v26_bam-chon-ho-so-15`: bấm thử công tắc hồ sơ 15 trên v26, chọn đúng (W40215 = 1, W40016 = 15).

## `08_v27_UI-moi` — giao diện mới v27 (03/10, chưa nạp)

22 màn của `OTL-30A-AI-1002-v27.dpa` chụp trên HMIApp. Một phong cách XÁM–ĐỎ–ĐEN (theo màn 1 đã duyệt), chữ từ 14 trở lên, vùng chạm từ 44 px. Chi tiết và số đo: `..\v27_THAY-DOI.md`.

## `09_so-sanh_v26-v27` — trước và sau

Mỗi file ghép v26 (trái) với v27 (phải), cùng tên file với thư mục 07 và 08. Nên xem trước: `man02` (màn chính), `man06` (hồ sơ), `man19` (so sánh), `man24` (cấu hình).

Xuất lại bằng `..\_scripts\xuat_anh_v27.py <thư mục ảnh chụp>`.

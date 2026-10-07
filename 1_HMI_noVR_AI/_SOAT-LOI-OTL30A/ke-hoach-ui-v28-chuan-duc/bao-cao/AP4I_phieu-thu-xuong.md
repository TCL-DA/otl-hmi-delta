# Phiếu thử ở xưởng — bản AP4I trên panel thật + board bàn

Soạn 08/10/2026 (đêm) cho buổi thử kế tiếp. Panel dự phòng DOP-110WS `169.254.116.153` **đang chạy bản thử T-B14** (`cb95df53`),
board bàn đang chạy firmware `6e33f60` **enDebug = 1**, COM9 debug. Web 6081 + noVNC 6080 trên máy DESKTOP-MUDPMH4.

AP4I = AP4H (bỏ khoá B6, đồ thị theo `$942`, RoR max, bộ ghi 2 USB, Lua thẻ nhớ) + T-B11…T-B14 (vạch mốc, xoá đồ thị giữa mẻ,
tự giãn 3 cấp, màu đường WinCC) + **L50** (ô giây RoR max hệ số 0,1 → 1: trước đó 107 s hiện "10").
Đã đạt ở nhà: bộ gác 0/0/0, đơn vị 337/337, HMIApp `kiem_i` (xoá đồ thị + tự giãn) + `kiem_giay` (94 / 107 / 999), B0 80/80. Commit 113_HMI `41e343a`.

**Điều HMIApp không chứng minh được — phải đo ở xưởng:** (1) Lua có chạy trên panel thật không (`pcall` có hay không);
(2) đồ thị giãn đúng cấp với nhịp macro panel thật ~1,95 lần/giây; (3) ô giây RoR max hiện đủ số.

## Đã chuẩn bị sẵn

| Thứ | Ở đâu | Ghi chú |
|---|---|---|
| File màn hình để nạp | `thu-nghiem\AP4\nap\AP4I_nap.dpa` | bản sao của `OTL-30A-AI-1007-v28-AP4I.dpa` (DIAScreen ghi đè file lúc nạp) |
| Firmware giao khách | `thu-nghiem\AP4\nap\fw\FW_6e33f60_enDebug0_giao-khach.bin` | build 08/10 từ cây sạch `6e33f60`; RAM 73,0 %, Flash 40,7 %; sha256 `b700fafad395a6d7…` |
| Script kiểm chỉ đọc | `thu-nghiem\AP4\kiem_panel_i.py` | `lua` / `theo` / `chup` — đọc Modbus TCP, không chạm, không ghi. Đã thử trên HMIApp (`$515 = 2`) |
| Review firmware | `100_OTL...\docs\review\2026-10-08_review-firmware-xuong-0710.md` | không lỗi chặn nạp |

## 0. Chuẩn bị

| # | Việc | Ai |
|---|---|---|
| 0.1 | Sao lưu bản panel đang chạy (T-B14) như các lần trước | Claude |
| 0.2 | Mở `AP4I_nap.dpa` trong DIAScreen, **đặt lại mật khẩu** PLC / VNC / web / Lua như bản đang chạy (NETAPP mã hoá, không sửa tay INI) | **Chủ máy** |
| 0.3 | Cắm USB 2.0 ≤ 32 GB FAT32 vào panel (bộ ghi 2 + thẻ nhớ Lua) | Chủ máy |

## 1. Nạp

`python nap_panel.py mo AP4I_nap.dpa` → `python nap_panel.py tai`. Không chụp VNC lúc đang nạp. Panel tự khởi động lại.

## 2. Lua có chạy không — BƯỚC CHẶN

`python kiem_panel_i.py lua` (chờ panel khởi động xong ~30 s).

| Kết quả | Nghĩa | Làm gì |
|---|---|---|
| `$515 = 1` hoặc `2`, `$509 = 1` | Lua chạy, thẻ nhớ ghi được | tiếp bước 3 |
| `$515 = 0` | Lua chết ở phần đầu (như T-B9 dòng 49) | chụp VNC tìm hộp "Lua run error"; **dừng, nạp lại T-B14**, về nhà sửa |
| `$509 = 2` | Lua chạy nhưng thẻ nhớ lỗi | kiểm USB (FAT32, ≤ 32 GB), rút cắm, đọc lại |

## 3. Nhìn màn hình (rảnh, chưa rang)

| # | Xem | Mong đợi |
|---|---|---|
| 3.1 | Màn 2, góc trên đồ thị | dòng "RoR max 0.0 / 0 s"; trục Y 0–400; 4 ô chú giải BT xanh đậm / ET đỏ gạch / RoR xanh thép / Gas hồng |
| 3.2 | Nút Mixer, Quạt làm nguội | bấm được (không khoá B6), đèn relay Waveshare CH2 / CH1 bật tắt theo |
| 3.3 | Màn 21 (tab Đồ thị) | cùng màu đường, không có dải "Locked by controller" |

## 4. Rang thử 1 mẻ (board bàn, BT giả lập qua `me_rang_that.py` như 07/10)

Mở song song: `python kiem_panel_i.py theo 1500` (ghi nhật ký `panel-I\<giờ>.csv`).

| # | Lúc | Mong đợi | Đọc ở |
|---|---|---|---|
| 4.1 | BT ≥ nhiệt nạp − 30 °C | cờ đồ thị bật (`$942` = 1), đồ thị bắt đầu vẽ | script in "CỜ ĐỒ THỊ" |
| 4.2 | Charge, TP, DE, FCs, Drop | đủ **5 vạch cam** trên đồ thị; script in 5 dòng "MỐC" mã 1…5, giây tăng dần, **Drop giây > 0** | ảnh màn 2 + nhật ký |
| 4.3 | Sau TP | "RoR max x.x / **yyy** s" — **số giây hiện đủ 2–3 chữ số** (lỗi L50 cũ: 107 → "10") | ảnh màn 2 |
| 4.4 | ~10,5 phút từ khi đồ thị bật | cấp đồ thị 3 → 2 (khung 11,7 → 17,5 phút) | script in "CẤP ĐỒ THỊ" |
| 4.5 | Sau Drop ~16 s | cờ đồ thị tắt (`$942` = 0), vạch Drop đã vào đồ thị | nhật ký |
| 4.6 | Mẻ thứ 2 | đồ thị vẽ lại từ đầu (không nối mẻ cũ), cấp về gốc | ảnh |
| 4.7 | Web 6081 | mẻ tự ghi, nút **Phiếu** tải được phiếu rang theo mẫu công ty, Báo cáo → "Theo mẫu công ty" tải được | trình duyệt |

## 5. Sau thử

| # | Việc |
|---|---|
| 5.1 | `python quay_clip.py man2_AP4I 10` (MP4 vào `F:\Kho-anh\10_Video\HMI-v28-panel\`) |
| 5.2 | Ghi kết quả: báo cáo, `trang-thai.json`, nhật ký; commit 113_HMI |
| 5.3 | Panel giữ AP4I hay nạp lại T-B14 — chủ máy quyết |
| 5.4 | Board giao khách: nạp `FW_6e33f60_enDebug0_giao-khach.bin` (board bàn đang enDebug = 1) — **chỉ khi chủ máy bảo** |

## 6. Nếu trượt

- **Bước 2 trượt**: lỗi Lua (không phải màn hình) → giữ ảnh hộp lỗi + `$515`, không sửa tại chỗ.
- **4.4 trượt** (không giãn / giãn sai lúc): ngưỡng nhịp `CAP3 = 1232`, `CAP2 = 1843` tính theo ~1,95 nhịp/giây đo 07/10;
  đọc `$948` trong nhật ký để tính lại nhịp thật — không sửa tại chỗ.
- **4.2 thiếu vạch**: đối chiếu dòng "MARK" ở debug COM9 (firmware có phát mốc không) với nhật ký `$614`.

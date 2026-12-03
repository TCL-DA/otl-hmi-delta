---
name: project-soat-tinh-nang-hmi-that-2110
description: "21/10/2026 soát tính năng panel thật -> chủ máy 'sửa đi, toàn bộ': ĐÃ SỬA 9 mục + 3 lỗi lộ thêm; firmware ĐÃ NẠP board bàn thử, HMI LO109 ĐÃ NẠP panel, đo lại đạt hết (kể cả chép SD lúc nạp hạt); CHƯA commit"
metadata:
  node_type: memory
  type: project
  modified: 2026-10-21T13:12:29.203Z
---

Chủ máy 21/10: "tìm ra các tính năng trên HMI (test trên HMI thật) mà nó đang không hoạt động hoặc hoạt động không hiệu quả"
rồi "sửa đi, toàn bộ". Công cụ soát: scratchpad phiên 31a97562 `soat/pn.py` + c1..c5.

**Firmware (repo 100, CHƯA commit, ĐÃ NẠP board bàn thử ST-Link 21/10 ~14:4x, 3 env build đạt, RAM 83,1 %):**
- MachineStatus.h: mã 24 / 51 / 53 / 54 nay lên HMI (trước bị lọc -> thợ thấy "52 Đang reset dữ liệu" khi máy tắt gas chờ nguội).
- Program.h: mẻ lưu ghi tệp TẠM `rec.csv`, tới nạp hạt mới chép dần (128 B/vòng) sang `<ô>.csv`; huỷ trước nạp chỉ xoá tệp tạm;
  huỷ mẻ -> mã 51. `loadAllProfileDates` gom FC16 9 ô/lệnh (trước 210 lệnh đơn, vòng quét đứng ~12 s).
- Modbus_Master.h: nút Xoá hồ sơ -> nhánh xoá thật `sdDeleteProfileEn` (trước tạo lại tệp rỗng mang ngày hôm nay).
- Preheat_PID.h + Preheat.h: mồi hụt -> đóng gas, THỔI SẠCH (PRE_IGNITE) rồi mới mồi lại (trước đóng-mở cùng nhịp); PC_Link.h:
  chốt 75 s cũng tắt làm nóng. Đo: 3 lần mồi 65 s cách 9,6 s thổi, kết thúc mã 25, không còn 414.

**HMI:** `_script/ui_sua_soat.py` (Z66 trước Z65 + Z67 sau Z64, đã nối vào `ui_zoom.lam`), sửa nguồn `ui_tho.py` (câu 8),
`ui_zoom.goi_y_do_thi` ($815), Lua AP4 `lua_do_thi_gian.lua` (goiY $815, lamMoiHoSo đảo $38=W40039, tieuDeHop $812) +
`lua_tho.lua`; 4 câu mới nguon.tsv 640..643 + 12 tsv; chạy lại ui_phong_rieng.py. Dựng NHANH `AP4/dung_nhanh_lo108.py` từ
`R0-1021-Z65b.dpa` (bản trước Z64) -> `R0-1021-ZOOM109-NN.dpa` -> `nap/T-R0-1021-LO109.dpa` ĐÃ NẠP panel. ⛔ chưa dựng trọn từ R0.
- Sửa thư viện chung `112_Quanly/mcp-dpa/dpa_writer.setstr`: chuỗi UTF-16 có byte 0x5C ('作') làm re báo "bad escape" -> lambda.

**Đo trên panel thật LO109 (đạt):** Xoá hồ sơ ô 30 chỉ xoá tên ô 30, tệp SD xoá thật; mẻ ô 30 huỷ trước nạp KHÔNG tạo tệp;
mã 52->53->51 + hộp gợi ý "Lồng nóng hơn nhiệt nạp…"; màn công nhân "Chờ lồng nguội"; Hồ sơ tự điền ngày giờ sau 1,0 s;
'Trước' về đúng Cảnh báo / Hệ thống; chạm ô mã cảnh báo -> Cảnh báo; trang 3 sạch; So sánh 00:00; công nhân không còn hộp
trắng đè + ổ khoá thay ⊘; 414 một dòng; nhật ký thao tác có mô tả (277 phần tử, 14 ngôn ngữ); tiêu đề 4 hộp thoại đủ lần đầu.
**Đo nạp hạt KHÔNG cần lửa (mẹo bàn thử):** đặt nhiệt nạp rang thường `$M23 = 0` (TCP 2023) -> firmware bỏ chờ nguội / bật gas,
vào thẳng chờ nạp; bấm Nạp liệu = CHARGE, Mở cửa trống = xả. Đo 15:20: ô 30 ra 21/10/26 · nạp 15:20 · rang 0:36 (chép tệp tạm
+ ghi đè header đúng), giây rang không khựng lúc nạp. ⛔ Chạm ô hồ sơ ĐANG chọn = BỎ chọn -> mẻ ghi vào 0.csv (ô 0 ẩn; còn 1 tệp
0.csv mẻ thử 36 s trên thẻ SD board). Sau đó sửa thêm firmware (đã nạp 15:2x): mã 53 chỉ khi thật sự chờ nguội (một lần / mẻ),
nhiệt nạp 0 -> mã 56 (nay lên HMI); bỏ ghi W40002 = 0 mỗi vòng lúc chờ nguội. Đo lại: nạp tay 56 + $815 = 1, chờ nguội 53 + $815 = 2.
Bảng nhật ký thao tác Delta không có khoá đổi thứ tự (mới nhất vẫn ở cuối).

**ĐÃ COMMIT + PUSH 21/10:** firmware `35e1a36` (đợt 19/10 may3kg + ô 21 + lib/ModbusESP) + `13b73e9` (sửa hôm nay), nhánh
feat/roast-lab-datasource; HMI `567fcfb` nhánh v28-lo50-1010 (repo PRIVATE, lần đầu đẩy nhánh). .gitignore HMI chặn thêm
`R0-*-Z[0-9]*.dpa` (bản trung gian mang số bí mật) + `_script/fonts/` (phông cắt Microsoft) + tệp xuất i18n. Đã xoá 46
`desktop.ini` Drive trong `113_HMI/.git` (refs/desktop.ini làm hỏng repack). mcp-dpa KHÔNG phải kho git.
Danh sách máy khách cần cập nhật: `112_Quanly/CAP-NHAT-MAY-KHACH_211026.md` (ưu tiên 1: Ba Lan, seri 010626, M06).
**Bản khách v3.14.0 ĐÃ DỰNG, CHƯA THỬ, CHƯA GIAO:** nhánh `fw/khach-v3.14.0` (`82d58fd`, worktree scratchpad), .bin ở
`43_Update_CMS_26/211026_v3.14.0/` (README ⛔), HMI vá ở 113_HMI thư mục 2/5/6. ⛔ Chủ máy 21/10: "ai kêu m test file đó…
test file mới nhất làm bữa giờ thôi" — bàn thử CHỈ để thử bản mới nhất (LO109 + 13b73e9), KHÔNG tự nạp HMI đời cũ của khách lên.
Đã trả bàn thử về LO109 + firmware 13b73e9, thử lại đạt (xoá hồ sơ, huỷ trước nạp, 53/51, điều hướng).
**CHƯA SỬA ĐƯỢC:** tiêu đề hộp thoại lần mở ĐẦU sau khởi động (cách hiện trễ $812 chỉ đạt 1/2 lần khởi động).
- Nhật ký rang (màn 10 bảng số / 21 đồ thị) KHÔNG hỏng: đo 16:2x mẻ không lửa 2:05 -> 12 dòng / 12,5 s + đồ thị đúng. Trống chỉ khi
  panel vừa nạp lại chương trình / chưa có mẻ qua nạp hạt; chỉ giữ mẻ gần nhất (lịch sử dài ở web 6081).
- 17:17 mẻ giả lập ô 01 (scratchpad `soat/c11_me_gia_lap_o1.py`, LO110) ĐẠT: 5:46, TP/DE/FCs đúng, bảng 12,5 s tới giây xả,
  đồ thị đủ, Hồ sơ ô 01 = 21/10/26 17:17 · 05:45. Bẫy script: hồ sơ nạp xong ghi đè $M23 -> đặt 0 SAU; hộp "Ghi đè hồ sơ?"
  hiện trễ 1–2 s -> chờ màn 16. Còn lệch: đường RoR vẽ tím, thang ×10 trên trục °C (28,7 hiện ~287) mà chú thích RoR màu xám.
- **21/10 tối (CS-02):** HMI v28 thiếu ô $M54 (bù Agtron) + $M55..$M61; $M53 'Chế độ xả khay' có ô (Cài đặt › Hệ thống) mà
  firmware bỏ qua (cờ build 0). Sửa: platformio env genericSTM32F103RC `-DMACHINE_HAS_AUTO_ESCAPE_SWITCH=1` (fw 296888a, ĐÃ NẠP
  board); HMI Z68 `_script/ui_trang_rang_tu_dong.py` = màn 39 'Rang tự động, an toàn' (8 ô) + màn 40 giải thích + Lua macDinhM
  (cờ $M1541 = 111, ngoài bảng TCP) — commit 113_HMI 1a5bfbe. **LO111 ĐÃ NẠP** (chưa có giải thích), 3 mẻ đạt (bù 0,5 xả 216,2
  thay 216,7; xả khay BẬT/TẮT; mở tay đóng 69 s). **LO112 (có màn 40) ĐÃ DỰNG, CHƯA NẠP.** Chủ máy về nhà 20:12 — ⏳ việc treo:
  nạp LO112 + chụp kiểm màn 40; rang mẻ CS-01 (`soat/c14_me_cs01_o10.py`) LƯU Ô 10 (đè mẻ Hồng 17/10, chủ máy đã chỉ định).
  Sau nạp LO111 panel tự hiện tiếng Trung giản thể ($M1535 = 10) — đã chọn lại tiếng Việt; chưa rõ ai / gì đổi.
- Đồ thị màn rang đầu mẻ: vẽ từ giây ~13; ảnh "trống" giây 20/70 trước đó là lúc panel chưa vẽ lại; đường Gas đôi khi hiện trễ rồi bắt kịp.
- ⛔ Lò ảo `rang-that/lo_nhiet.py` HỎNG với bản $820: vẫn đọc khối cũ ($626 mã = 108 đứng yên) -> không suy relay, không đốt;
  vòng lặp đứng ~5 phút rồi đặt BT/ET 30 °C. Trả mạch giả lập: COM3 9600, DTR/RTS tắt, gửi `B1800\nE2000\n`.
Liên quan [[project-hmi-z64-z65-14-ngon-ngu]] [[project-ban-thu-board-panel-that]] [[project-fw-chot-moi-hut-dong-gas]]

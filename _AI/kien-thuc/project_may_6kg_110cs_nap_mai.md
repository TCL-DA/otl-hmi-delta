---
name: project-may-6kg-110cs-nap-mai
description: "M10 = máy 6 kg CÀ KỂ (mã đặt 10/11), panel DOP-110CS, board V300, áp hút qua biến tần TRỐNG (v3.15.2), KHÔNG cắm USB. FW v3.15.2 ĐÃ NẠP 10/11 16:56; HMI v28.114.4 chờ chủ máy bấm Download. Hồ sơ cũ .TXT trên thẻ SD → đã chuyển .csv (chờ chép vào thẻ). Gói: 43_Update_CMS_26\\00_NAP-MAY_BAN-MOI-NHAT\\M10_…. Khai $M62 = 0x861F"
metadata:
  node_type: memory
  type: project
  modified: 2026-12-01T13:38:04.927Z
---

Panel 110CS lắp cho **máy rang 6 kg** (không phải máy 30 kg cacao 110WS).

## Phần cứng (bảng hỏi 06/11, SỬA 10/11 lúc nạp)
Board **V300** (10/11: "firmware v300 nha" — 06/11 khai V400, SAI) · bếp GAS **CÓ dây tín hiệu lửa** ·
**đủ 3 núm VR** · biến tần trống ID 4 · biến tần gió ID 5 · **áp hút đọc qua biến tần TRỐNG ID 4** (chốt cuối chiều 10/11, FW v3.15.2
`MACHINE_VACUUM_FROM_DRUM=1`; sáng 10/11 lỡ đổi sang gió ở v3.15.0/.1 — SAI) · **KHÔNG có relay ngoài ID 7** · loader + cân tự động · đốt khói · tách đá.
Hồ sơ: `docs/config/config-6kg-110cs-261106.md` (đã sửa 10/11).

**Why:** 10/11 mình nạp bản V400 + vacuum-trống theo hồ sơ 06/11, chủ máy phải chặn giữa chừng để sửa → phải dựng/nạp lại.
**How to apply:** trước khi nạp máy khách, đọc lại 3 điểm dễ sai (board V300/V400, áp hút ở biến tần nào, relay ngoài)
và nói rõ trong 1 câu "nạp bản V… / áp hút qua …" để chủ máy kịp chặn.

## Firmware — đã nạp 10/11/2026
Env **`may6kg`**: `-DV300=true -DMACHINE_HAS_AUTO_ESCAPE_SWITCH=1 -DMACHINE_BATCH_KG=6 -DMACHINE_HAS_IO_RELAY_MODULE=0`
(Config.h nay bọc `#if !defined(V300)…` nên env chọn board được). RAM 83,1 %, Flash 43,3 %, bin SHA-1 `26cc01c6…`.
Nạp bằng OpenOCD trực tiếp (`transport select swd`) — Verified OK. Chưa commit.

## HMI
`AP4/nap/NAP-PANEL_6kg_110CS_ZOOM114-NN7_261106.dpa` — 110CS KHÔNG có mạng → nạp **qua cáp USB**.
Bộ nạp USB tự động (scratchpad `nap_usb.py`, chưa đưa vào `dia_download.py`): mở bản sao → Environment (50086) radio "USB"
→ ID_DOWNLOAD 50068. Panel cũ có khoá **"Disable Protection"** khi Download — 12345678 SAI; mật khẩu đúng xem
[[reference-mat-khau-cap10-panel-hmi]]. Kèm hộp nâng firmware panel 1.0110-7 → 1.0144-5 (phải Yes).
**ĐÃ NẠP 10/11/2026** — chủ máy tự nhập mật khẩu + nạp xong (firmware panel nâng lên 1.0144-5).
⛔ **Máy này KHÔNG cắm USB vào panel** (chủ máy 10/11: "bản HMI này ko dùng usb cắm vô máy, nên bỏ cái USB này đi") —
bản ZOOM114 gốc báo **"EM0_100002 Write Error / Please check the external device (USB)"** vì Lua ghi mẻ + sự kiện vào EM0.
Bản đúng: **`NAP-PANEL_6kg_110CS_ZOOM114-NN7-KHONG-USB_261110.dpa`** — Lua có công tắc `CO_USB = false` (emR/emW thành rỗng,
không dò USB lúc khởi động, không thử lại 30 s). Hệ quả: nhật ký mẻ / sự kiện trong thẻ nhớ không còn ghi
(màn Nhật ký mẻ 10 dùng History trong panel — vẫn chạy). Kèm: mỗi lần bật, $M53..61 NGOÀI DẢI → về mặc định
(panel cũ để số rác → "###", firmware dùng số rác). Đã thử trên HMIApp + board ảo (bản sao đổi model 110WS vì
110CS không có TCP): rác về mặc định, ô trong dải giữ nguyên, không hộp lỗi.
Bẫy thử mô phỏng: bản giao khách đóng ghi Modbus TCP (ngoại lệ 2) → ghi rác thẳng vào `emu/state/<máy>/MM.db`
VÀ `emu/work/MM.db` (lúc bật nó chép work đè kho).

## Hồ sơ rang cũ trên thẻ SD (10/11)
Thẻ SD máy có `0.TXT`–`15.TXT` đời cũ (dòng `R<giây>,BT,ET,c4,c5,c6,RoR E` + mốc `P…E`) + `16.TXT` (JSON, KHÔNG phải hồ sơ)
+ `LOADCFG.CSV` (cùng định dạng mới, giữ). Firmware v3.15.0 VẪN nạp được `.txt` (thử `N.csv` trước rồi `N.txt`, Program.h ~585)
nhưng **danh sách màn Hồ sơ chỉ đọc `N.csv`** (`loadAllProfileDates`, Program.h ~1266) → ô cũ hiện trống; ô 0 không chọn được.
⛔ Chủ máy KHÔNG chấp nhận chép .csv chuyển đổi vào thẻ (đã xoá thư mục đó) → **firmware v3.15.1** (Program.h): danh sách
đọc cả `N.txt` (dòng mốc P cuối tệp, 160 byte cuối), nạp .txt xoá mốc hồ sơ trước (16.TXT JSON từng "nạp OK" bằng mốc cũ),
bù giây hụt tới giây xả (4/6/8.TXT), đọc dòng P vào int (sscanf %d vào dAddress uint16 từng ghi đè ô kề). Ô 1 = tệp 1, 0 không dùng.
Thử nguyên văn mã với 17 tệp thật: ĐẠT HẾT. Gói `101126_M10-6kg-Ca-Ke_v3.15.1` + thư mục nạp M10.
**ĐÃ NẠP board 10/11** (Verified OK, SHA-1 bin `8F35BB60…`). Chưa thấy màn Hồ sơ trên panel sau khi nạp — chờ chủ máy soát.
Ghi chú phụ: nhánh .csv đọc ET không ×10 nhưng `sdET` không ai đọc → vô hại.

## Số vòng trống (10/11)
Chủ máy: "tốc độ trống max bị sai, max của 6kg là 71 rpm". Firmware ghi Hz biến tần trống (×100) vào `W40085`
(`map(% trống, 0..100, 3000, 5000)` → 100 % = 50,00 Hz); HMI màn 2 có ĐÚNG 2 ô (index 34, 201) nhân `GainValue`
→ rpm. Bản v28 để 0,0098 (= 49 rpm máy 30 kg) → M10 đổi 0,0142 (= 71 rpm): **HMI v28.114.2** (so byte: chỉ khác 2 hệ số,
DIAScreen biên dịch 0 lỗi). Máy cỡ khác: hệ số = rpm max / 5000. CHƯA NẠP — WM_COMMAND Download lần này DIAScreen biên dịch
xong rồi KHÔNG truyền (panel không khởi động lại: ổ G: DELTA vẫn giờ 13:45), gửi lại thì bỏ qua → nhờ chủ máy bấm.
Bẫy bộ nạp USB: `Popen` DIAScreen tự thoát, chạy tiếp ở tiến trình con → dò theo tên tiến trình (`nap_usb.py` đã sửa, có `bam <pid>`).
⛔ Panel M10 (firmware panel 1.0144, NeedPWD=0): `WM_COMMAND ID_DOWNLOAD 50068` qua USB chỉ BIÊN DỊCH ("Compilation successful")
rồi KHÔNG truyền, không hộp thoại, không dòng Output, panel không khởi động lại (thử 2 lần 14:26 + 14:41, mở mới hẳn vẫn vậy).
Lúc 10:21 (panel firmware 1.0110 cũ) cùng lệnh thì có truyền (hiện hộp nâng firmware). DIAScreen 1.9 không có CLI nạp.
⛔ SỬA LẠI 17:12: bấm nút ribbon qua UIA (`AP4/nap_ribbon.py`) cũng CHỈ biên dịch, KHÔNG truyền (17:05 thử lại: panel không
khởi động lại). Lần 14:55 lên được là chủ máy bấm tay cùng lúc. **HMI v28.114.2 ĐÃ NẠP 10/11 14:55** (chủ máy bấm).
Chiều 10/11: FW **v3.15.2** (áp hút ở biến tần TRỐNG, `MACHINE_VACUUM_FROM_DRUM=1`) ĐÃ NẠP 16:56 Verified OK ·
HMI **v28.114.4** (nhãn áp hút trống ID 4 + ô Pa góc thẻ Gió khi chạy gió theo %) dựng + biên dịch sạch, CHỜ chủ máy bấm Download.

## Đã lưu 10/11 15:00
Commit firmware `8263c30` (nhánh feat/roast-lab-datasource: Config.h, Program.h, platformio.ini, config-6kg-auto-M10.md) ·
113_HMI `da66b8c` (README 7_/8_, 00_DOC-TRUOC.md, AP4/nap_usb.py + nap_ribbon.py + soi_download.py + doc_phim_tat_dia.py).
Script dựng kho (không git): `43_Update_CMS_26\00_NAP-MAY_BAN-MOI-NHAT\_cong-cu\` — viet_huong_dan.py (sinh HUONG-DAN-NAP.txt),
sap_xep_nap.py, cat_v3151.py, cat_hmi_trong71.py, doc_mat_khau.py, chuyen_ho_so_txt_csv.py, thu_ho_so_txt/thu.py (bài thử .txt).

## 01/12/2026 — lên ngang M11 (chủ máy: "Dừng không tắt lửa + 3 trục", phần cứng giữ nguyên) — CHƯA NẠP
FW **v3.15.4** env may6kg (bin `065CB3CE…`, dựng lại từ zip a8a940e trùng byte) + HMI **v28.114.10** = v28.114.9 + chữ
"Gas stays ON" dưới nút Dừng (`_cong-cu\dung_m10_v3154.py`, khác đúng 1 phần tử). Kho nạp + 113_HMI đã thay;
lưu `011226_M10-6kg-Ca-Ke_v3.15.4\`; gói gửi đối tác `GUI-DOI-TAC_011226_May-6kg-M10_v3.15.4\` + `.zip` (tên file trung tính).
⛔ M10 có NÚM: sau Dừng gas/gió/trống về núm (núm 0 → gas 0 %, relay vẫn bật) — khác M11 giữ đúng mức gas.
Board ảo: không dựng được với -DV300 (mô hình RS485 chỉ ở cổng V400) → thử logic bằng cờ M10 bỏ V300.

## Việc đầu tiên sau khi nạp
Khai `$M62` = **0x861F (34335)** ở Cài đặt › Hệ thống › Máy (chưa khai thì CHẶN rang); bit 5 relay ngoài = 0, bit 11 = 0.
Soi: thẻ Gas/Gió/Trống chế độ núm · số áp hút nhảy khi đổi gió · huy hiệu cảnh báo 0 · Lua chạy sau ~1 s.

Liên quan: [[reference-nap-firmware-may-moi]] · [[project-hmi-z64-z65-14-ngon-ngu]] · [[feedback-hoi-du-phan-cung-bien-the]]

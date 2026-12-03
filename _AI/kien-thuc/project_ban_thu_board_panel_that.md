---
name: project-ban-thu-board-panel-that
description: "09/10/2026 xưởng: bàn thử board + panel THẬT + lò ảo PC — cách dựng, MỌI LỖI tìm được (firmware + HMI + bàn thử) và trạng thái sửa; firmware đã nạp board, chưa commit"
metadata:
  node_type: memory
  type: project
  modified: 2026-10-21T08:07:33.542Z
---

Chủ máy 09/10 ở xưởng: "test giống tối hqua trên HMI và board thực tế", "tự rang, quay 1 s/khung, xem kỹ, tự sửa lỗi", "ghi nhớ hết lỗi".

## Cách dựng (thu-nghiem/rang-that/ trong 113_HMI)
- `lo_nhiet.py` lò ảo (= sim_core.cpp premix, mồi 40 s; lồng rỗng `F_RONG=1.581` — chủ máy: gas 100 % lồng rỗng ~2 phút lên 220 °C).
  Đọc panel TCP $600..$627 + $650 relay gas W40002 / $651 START / $652 làm nóng (chỉ bản thử `nap/T-R0-1009-LO*.dpa`), đẩy BT+ET qua COM3
  bằng `B<×10>\n E<×10>\n`. `rang_that.py` thợ chạm VNC (lam_nong/ho_so/start/rang). `chay_nhieu_me.py N <thư mục>` = N mẻ có quay
  `quay_1s.py` + MP4 vào F:\Kho-anh\10_Video\HMI-v28-panel\261009\ + quét khung (scratchpad soi_khung.py).
- Mạch giả lập BT+ET: `F:\Project\48_RS485_RTU_BT_SIMU` ESP32 CP2102 COM3 (MAC 78:21:84:70:9a:2c), `ModbusSlaveBTET.h` trả slave 1 BT + 2 ET.
  Sao lưu flash gốc ở `backup\`. Mở COM3 phải tắt DTR/RTS trước. ⛔ 10/10: dù đã tắt DTR/RTS, mở COM3 + ghi B/E lúc board đang chạy
  -> board lỡ vài nhịp Modbus BT/ET -> TỰ CẮT GAS, mã 403 STT_ERR_GAS_FAULT (Modbus_Master.h, chốt tới khi đọc lại được). Không mở
  COM3 chỉ để "thử nhanh" khi chủ máy đang thao tác trên bàn; cần đổi BT/ET thì chạy lò ảo `lo_nhiet.py` và nói trước.
- Bàn thử: board V4.0 (LED CH1 hỏng, relay vẫn đóng). Tín hiệu lửa CH1: chủ máy bật công tắc tay. Panel đã TẮT TIẾNG (menu hệ thống > Audio = 0).
- Kịch bản: Start phải GIỮ 1,2 s; nút gas/gió ± bước 5 % (đừng bấm dồn tìm từng 1 %); đọc $700 bằng doc_tu(700) (không phải $M700).

## LỖI ĐÃ SỬA
Firmware (repo 100, Program.h + Config.h, build OK, ĐÃ NẠP board bàn thử, CHƯA COMMIT):
1. Bước chờ nguội chỉ bật gas khi CH1 KHÔNG có lửa -> cảm biến lửa kẹt "có lửa" thì không bật relay, mẻ treo im. Sửa: bật theo trạng thái relay (START_GAS_BTN_R==0).
2. Đồ thị bật sớm ngay lúc bật gas khi máy nóng sẵn (ghi cả 40 s mồi + đoạn tụt). Sửa: thêm rorBT >= TREND_PRECHARGE_MIN_ROR (300).
3. sdEnsure() thử SD.begin mỗi 10 s khi KHÔNG có thẻ -> chặn vòng quét ~2 s, giây rang đứng 2–3 s mỗi 10 s, HMI báo giả
   "BOARD CONNECTION LOST" suốt mẻ. Sửa: đang rang/làm nóng thì không thử lại. (CHƯA kiểm lại bằng mẻ quay phim.)
HMI (ui_zoom.py + lua_do_thi_gian.lua -> bản `R0-1009-ZOOM4.dpa`, bản thử `T-R0-1009-LO4` ĐANG trên panel):
4. Nhãn dock 2 dòng chạm đáy (ui_parts_v28.o_lenh Noto 3/22/4) — đã nạp, đo 3 px.
5. Bấm Start đồ thị mẻ trước không xoá -> $628 = W40001, Lua xoá $1721 + về gốc ở sườn Start.
6. Lua vẽ lại đồ thị làm macro nhịp báo giả mất kết nối -> Z7: $702 = 1 thì không tính mất nhịp.
7. Nhật ký thao tác lưu HMI tối đa 10 000 dòng, ĐẦY THÌ DỪNG -> mỗi chạm bật hộp "Reach the maximum numbers of records. Operation stopped"
   che màn rang (thợ vài tuần là đầy). Sửa Z8: [LOG] LogHoldPlace=2 (USB) + LogOutOfSpace=1 (ghi đè). ĐÃ ĐO panel thật: bơm 10 500
   thao tác -> 0 hộp thoại, bảng Operations vẫn ghi. (Mã: 2 = USB như HoldPlace02; 0 = dừng, 1 = ghi đè — 219 file .dpa đều 0/0.)
8. Bộ ghi 2 (USB 1 s) thêm DataClearVar02=$1723.0, Lua xoá ở sườn Start.
9. Màn phụ 1024×514 runtime KHÔNG tô nền -> khe thẻ lộ nút ± màn vận hành. Z9: tấm nền 'page' 1024×514 ở lớp đáy 10 màn phụ
   (ui_zoom.nen_day_man_phu, mẫu hình 10.2 của chính màn vì 2:20 đã xoá). Bản R0-1009-ZOOM5 / thử LO5 ĐANG trên panel, đã soi: sạch.

10. Đồ thị (Z11–Z13 + Lua): thẻ con trỏ bỏ Gas (chủ máy chọn), dock 'Gas valve'/'Tray door', kênh 7 cam tắt, RoR vẽ từ TP,
    vẽ lại không bỏ dở khi Xả, trục 0–350 GridNumber 7 / MainScale 8, khung {18, 25} (chủ máy chọn), xung vẽ lại 120 ms × 2/nhịp.
    ⛔ BẪY ĐÃ DÍNH: xung 15 ms (và 60 ms) -> History BỎ SÓT điểm, đường cong bóp 1/4–3/4 khung; chỉ 120 ms đủ 100 %.
    ⛔ BẪY ĐÃ DÍNH: DotNum của đồ thị 9.1 dùng để CHIA giá trị (BT 1557 = 155,7) — đặt 0 là BT/ET vượt trục, mất hết. KHÔNG đổi.
    ⛔ Chủ máy rất ghét đồ thị xấu: TỰ chụp + soi đồ thị ngay đầu mẻ trên panel thật TRƯỚC khi báo/khoe.

11. Dải đỏ "BOARD CONNECTION LOST" lẻ 1–2 khung/mẻ (sau khi sửa SD): stt 282/283 = cảm biến BT/ET lỡ 1 khung
    -> ModbusMaster chờ timeout 2 s -> vòng quét đứng ~2,2 s. Gốc ở BÀN THỬ: ESP32 đọc trễ, khung trả lời thiết bị khác
    dính liền khung hỏi -> sai CRC cả cụm. Sửa ModbusSlaveBTET.h (thử 8 byte cuối) + bỏ in lại dòng B/E (9600 baud).
    Cách soi: lo.csv cột bt_board đứng yên >= 2 s trong khi bt tăng + cột stt.
    (Máy thật: 1 lần lỡ khung cảm biến cũng làm loop đứng 2 s — timeout 2 s là mặc định, chưa đụng.)

## Kịch bản chủ xưởng / công nhân (09/10 tối, `kich_ban_chu_xuong.py`, thư mục 261009-kich-ban-chu-xuong)
- Thẻ SD board: có cắm nhưng boot báo mã 11 (không đọc) -> mọi mẻ báo 106 lưu hồ sơ hỏng. Chủ máy rút cắm lại -> hết 11, boot 5,6 s.
  Kiểm thẻ: reset board qua openocd (`init; reset run; shutdown`) + đọc $626 xem có mã 11.
- HMI v28: chạm phần tử có Level > cấp hiện tại (vd Parameters 1:34 cấp 2) -> hộp Login Delta BẬT TRỄ (> 2,5 s sau chạm; ảnh chụp
  sớm tưởng "không có") và NẰM ĐÈ, nuốt mọi chạm sau -> kịch bản AUTO 19:42 hỏng. Không có nút Đăng xuất, màn Login 15 không nút nào tới.
- Bằng chứng hồ sơ lưu thật trên SD (sau sửa B2): công nhân chọn ô 2 -> mã 102 tải OK, Start mở (19:5x).
  Nút đổi Manual/AUTO 1 chạm là đổi; hộp báo Manual tiêu đề chỉ hiện "T" (lỗi chữ).
- BÁO CHÁY GIẢ 401 sau xả: xả lúc ET 268 °C, gas đã tắt, BT trong lồng rỗng leo theo khí nóng tới 251,5 °C (> 250) ~15 s.
  Máy thật có thể dính khi xả với ET > ~250 °C -> cần chủ máy quyết (bỏ qua 401 khi lồng rỗng sau xả / dùng ngưỡng khác).
- Ô cảnh báo đỏ "401" của mẻ trước GIỮ suốt mẻ sau (máy vẫn cho Start + bật gas) — mã cũ không xoá / không cần xác nhận.
- Đầu màn rang ghi "Profile 0" khi Manual dù đã chọn ô 15 để lưu — không thấy đang ghi vào ô nào.
- ⛔ GỐC: 54 phần tử (30 nút chọn hồ sơ, xoá, chế độ…) khoá theo coil {Link2}1@B2; board ghi B2 bằng 1 lệnh writeSingleCoil
  không gửi lại -> máy rảnh vẫn khoá, CẢ NGÀY không chọn được ô, mẻ Manual không lưu vào ô 2/15/22 (chủ máy bấm cũng không ăn).
  Sửa Z14 ui_zoom.py: khoá theo $922.0 = (W40001 == 1) do macro đồng hồ tính -> R0-1009-ZOOM12 / thử LO12 ĐÃ NẠP 19:0x, chọn ô OK.
  Mẹo kiểm bản đang chạy: ghi $922 = 1 qua TCP, bản có macro trả về 0 sau ~1 s.
- Nạp DIAScreen mà CHỤP VNC / ĐỌC TCP cùng lúc -> "Abnormal SIZE information returned by HMI" (lặp lại lần 2 ngày 09/10). Nạp xong ~2 phút mới đụng panel.

## TÀI KHOẢN PIN (Z16, 09/10 tối) — `_script/ui_tai_khoan.py`, bản R0-1009-ZOOM14 / thử LO14, CHƯA nạp panel, CHƯA commit
- ⛔ Đo panel thật: hộp Login Delta cho qua nhưng KHÔNG đọc được ai đăng nhập (macro CurrentUserLevel, Status Block, Lua
  account.GetCurrentLogin / ACCOUNT_LEVEL đều 0) -> chủ máy chọn PIN riêng từng người + "chủ xưởng soi được 100 % PIN" + khôi phục
  bằng mã gọi OTL (`112_Quanly\tai-khoan-hmi\ma_mo_otl.py`, bí mật từng máy trong bi_mat_may.json — ngoài repo).
- 10 người $M1510.. PIN / $M1520.. vai (2 chủ xưởng, 1 công nhân). Mặc định <PIN> / <PIN> / <PIN>. Cờ $950 $951 $926 (công nhân) $927.
- ⛔ Mỗi macro Delta TỐI ĐA 512 dòng (lỗi "Clock Macro Error, Line:512(-96)") -> khối PIN nằm ở macro NỀN (LineBrk 500).
- ⛔ Nút chép từ mẫu mang theo khoá / hộp "Are you sure?" của mẫu -> đặt lại InterLockVar, ConFirmWindow.
- Lỗi có sẵn đã sửa: Settings -> Operate -> Settings không mở (nút Operate không trả $10 về 0) — 8 nút.
- ⛔ Chủ máy 09/10: KHÔNG làm "tự đăng xuất khi để máy" — "cái đó nguy hiểm" (màn khoá bật giữa lúc cần thao tác). Đừng đề xuất lại.
- Z17 (09/10 đêm) XONG 4 việc, bản R0-1009-ZOOM15 / thử LO15: Lua kiểm bảng người dùng (mem.static = $M đọc / ghi được từ Lua),
  nhật ký mã 9000 + loại×16 + người vào USB (ghiSuKien) + $641/$642, bộ đếm sai $M1533, cờ PIN tạm $M1534 -> $929.0 khoá điều
  hướng + mở màn 31, $619 = người đang đăng nhập (web đọc). Web noVNC: su_kien.nghia mã 9000+, tự ghi vào/ra theo $619,
  me.json có 'nguoi', /bao-cao/tai-khoan.xlsx.
- Kiểm: HMIApp `thu_tai_khoan_emu.py` 66/66 · `thu_tk_khoa_that_emu.py` 6/6 (khoá tự mở sau 300 s thật) · web pytest 38/38 ·
  `thu_web_nhat_ky_emu.py` 4/4. Chấm 75/100. CHƯA nạp panel, CHƯA commit (113_HMI, mcp-dpa compiler, noVNC không git).
  Chưa kiểm được ở nhà: ghi USB thật, panel thật, kịch bản rang có đăng nhập. Còn thiếu để lên 80+: che ở nguồn (board), web vai công nhân, tên người. Chấm 60/100 (thiếu nhật ký theo người, che ở nguồn, web vai công nhân).
- Z18–Z20 (09/10 khuya) bản **R0-1009-ZOOM18 / thử LO18** (CHƯA nạp, CHƯA commit): PIN bảng người dùng CHE '*' ($640.0),
  nút "Show PINs" ($653, Lua tự che sau 10 s, công nhân bật -> xoá); mô tả phần tử đúng cho nhật ký thao tác (bản chép từng ghi
  "Mix&Cool timer"); màn thợ `_script/ui_tho.py` + `lua_tho.lua` ($660–$673: giai đoạn, ô kính 17 ảnh, mức 0..5); màn đăng nhập
  đỏ–đen + logo + thông tin hãng (HANG trong ui_tai_khoan.py, OEM qua env OTL_HANG = tệp ngoài repo), thẻ PIN dời phải 180 px
  (ô PIN (692, 325)); ui_zoom gọi `K.dung_font('Noto Sans')` (chữ thêm ở bước ZOOM từng ra Arial). ⛔ `kit.them_icon` hỏng ở R0
  (mẫu 2:52 đã bỏ) -> icon = đèn đọc bit + `dat_anh(states=[1])`. Bài thử: `chup_tho_emu.py` (màn thợ), `thu_tk_lo_pin_emu.py` (lộ PIN).
- **10/10 tối (ở NHÀ, không có panel / board) — ĐÃ LÀM XONG TRÊN MÔ PHỎNG: bản `R0-1010-ZOOM53` / thử `LO53`**
  (`113_HMI\1_HMI_noVR_AI\NAP-CAI-NAY_BAN-THU_v28-LO53_1010.dpa` + HUONG-DAN). CHƯA nạp panel, CHƯA commit. Gồm:
  Z40 dời khối `$600–$699 → $820–$919` (`_script/ui_doi_khoi.py`: bước ĐẦU của `ui_zoom.lam` dời nội dung R0, gác `kiem_sach` ở
  cuối — còn trỏ `$6dd` là dừng dựng; ô đánh dấu `$819 = 820`; TCP phát hành `$819 × 29`; web `noVNC/panel_web.py` `Panel._o`
  tự dò + `Mb.o()` trong `thi_nghiem_acc15_vung_tcp.py` cho lo_nhiet / rang_that; ô lò ảo `$870..$872`);
  Z41 ô nhóm "Phụ trợ" (`ui_phu_tro.py`: bảng CÙNG MÀN ẩn / hiện theo `$811.0`, nút chắn chạm ghi ô giả `$814`, 3 khối trạng
  thái = đèn đọc thẳng W40006 / W40012 / W40010, màn phông 26 → về màn 2 rồi mở bảng); Z42 4 màn giải thích thông số 32..35
  (`ui_giai_thich.py`, nút "Giải thích" trên trang 5 / 24 / 25 / 30). ⛔ Macro đồng hồ nay **489 / 512 dòng** — thêm logic thì
  đưa sang Lua hoặc đèn đọc thẳng word, đừng thêm dòng macro. ⛔ `$M1535` (ngôn ngữ) KHÔNG ghi được qua TCP — bài thử đổi
  ngôn ngữ bằng chạm công tắc VI (328, 43) trên màn Cài đặt. Bài thử mới: `thu_phu_tro_emu.py`, `thu_giai_thich_emu.py`,
  `thu_khoi_820_emu.py`; web pytest `kiem/test_khoi_dia_chi.py`. Dựng nhanh một bước mới để soi: chạy bước đó trên bản ZOOM
  đã dựng (~1 phút) thay vì dựng lại cả `ui_zoom` (5–6 phút). CÒN LẠI khi tới xưởng: nạp LO53, soi 6 mục "CẦN SOI TRÊN PANEL
  THẬT" trong HUONG-DAN (bảng Phụ trợ trên màn Cảnh báo / màn rang có bị vẽ đè không, chắn chạm nút Bắt đầu mẻ, ngày giờ Hồ sơ,
  web), rang trọn mẻ. Firmware đọc nhanh nút lệnh: xem [[project-fw-nut-lenh-doc-nhanh]].
- **(đã xong ở mục trên) 10/10 17:45 chủ máy chốt 3 việc:**
  (1) DỜI CẢ KHỐI `$600–$699 → $820–$919` (+220), **web 6081 nhận cả hai bản HMI cũ / mới**. Hướng đã tính: ô đánh dấu
  `$599 = 820` do Lua ghi mỗi vòng (bản cũ `$599` = 0) → web / lò ảo đọc `$599` chọn gốc 600 hay 820; thêm bước đầu `ui_zoom.lam`
  dời nội dung đã nằm sẵn trong R0 (macro + phần tử của g4h / g4i / r0 — thử `dpa_addr_shift_range`, chặn dời hai lần); sửa
  literal trong ui_khoa / ui_preheat / ui_tai_khoan / ui_tho / ui_zoom + 5 file Lua (rd / wr — KHÔNG regex mù số 6xx) + bài thử
  emu / panel + `rang_that`, `lo_nhiet`, `chay_nhieu_me`, `dang_nhap_panel`, `kiem_tk_panel`, `ban_thu_lo` + noVNC `panel_web`,
  `bao_cao_mau`, `su_kien`, `bao_ve`; kiểm bảng TCP bản phát hành có lộ `$599` + `$820..` không. `lo_nhiet` đang chạy mã cũ →
  phải chạy lại (mở COM3 = 403, tự nhả). Xong: 8 bộ mô phỏng + rang trọn mẻ thật + bấm "Làm mới" hồ sơ (ngày giờ hết rác).
  (2) Ô cuối thanh dưới "Buồng đốt khói" → Ô NHÓM "Phụ trợ": chạm mở bảng công tắc lớn Loader (W40006) · Buồng đốt khói
  (W40012) · Tách đá (W40010); thanh dưới vẫn 10 ô; ô nhóm có chấm báo thiết bị đang bật (state-clarity). Dùng ui-ux-pro-max.
  (3) ĐÃ COMMIT mốc LO50: repo `F:\Project\113_HMI` nhánh **`v28-lo50-1010`** commit `3a6405f` (master vẫn 976b6ac, CHƯA push).
  ⛔ Bản dựng từ khi có tài khoản PIN (ZOOMnn, nap/T-R0-*, NAP-CAI-NAY_*) chứa SỐ BÍ MẬT thật của máy trong Lua → đã chặn bằng
  `.gitignore`, chỉ commit nguồn (R0 + _script + Lua giữ chỗ `__BI_MAT_MAY__`). Sửa ở `112_Quanly\noVNC` (ten_may…) chưa commit.
  Bàn thử để lại: panel LO50 đang đăng nhập chủ xưởng, `lo_nhiet.py 261010-LO41` + web 6081 vẫn chạy (tắt máy thì mất).
- **10/10 16:50: PANEL CHẠY LO50** (R0-1010-ZOOM50; file `113_HMI\1_HMI_noVR_AI\NAP-CAI-NAY_BAN-THU_v28-LO50_1010.dpa` + HUONG-DAN).
  So với LO47: (1) BỎ TRÙNG trong thẻ tiến trình — bỏ ô DEV (= Phát triển), chữ chế độ dưới đồng hồ (pid 115 = viên 2:129), giờ Sấy
  (= giờ DE), 5 cột mốc dàn đều +12 px (`ui_pha.BO_TRUNG / DOI_COT`; `rang_that.DE_GIENG/FCS_GIENG` đã đổi theo); luật: hàng trên =
  MỐC (lúc nào, bao nhiêu độ), dòng dưới = GIAI ĐOẠN (bao lâu, %). (2) ô của thanh dời `$680–$699 → $900–$919` vì board ghi đè
  `$600–$809` ([[panel-w-trung-o-noi-bo]]); `lua_pha` giữ số mẻ sau xả, chỉ xoá khi START = 1 liên tục 2 s. Kiểm: mô phỏng
  `thu_pha_emu.py` 9/9 + 7 bộ cũ; panel thật bấm "Làm mới" hồ sơ → ô mới giữ, ô cũ $683 về 0. 3 lượt rang thật (LO41, LO47, LO49)
  13/13; clip `F:\Kho-anh\10_Video\HMI-v28-panel\261010\` (LO47, LO49), tờ ghép `AP4/panel/clip/`. LO50 chưa rang trọn mẻ.
  ⚠ CÒN TỒN chờ chủ máy quyết: dời nốt khối `$600–$699` (+220) — đụng web 6081 + lò ảo + rang_that + bài thử; hiện màn Hồ sơ
  vẫn hiện ngày giờ rác. Nạp panel xong board báo 403 (cắt gas khi mất Modbus, tự nhả) — không phải lỗi HMI.
  Chủ máy hỏi nút Tách đá / Loader: đang ở màn Cài đặt (1:27 W40010, 1:26 W40006), không có trên dock — chưa đổi.
- **10/10 15:05: PANEL CHẠY LO47** (R0-1010-ZOOM47): Z38 GỘP dải mốc + thanh giai đoạn thành 1 thẻ "tiến trình mẻ" 8..118
  (thẻ chồng chỉ chủ xưởng, `Kit.lop` xuống dưới nội dung; Phát triển đọc W40080/81 + W40079 như ô DEV; bỏ vạch 177..179; khung ô
  nhập 153/154/159/160 chỉ chủ xưởng — viền đậm lòi quanh dải thợ), đồ thị (11,154,715,505); thanh giai đoạn chỉ chạy khi $628 =
  START (lúc làm nóng board ghi giờ làm nóng vào W40068/69); Z39 tắt biển cấm ⊘ Delta (InterLockViewMode 1 -> 0) trên ±/ô số gas
  $921, chỉ còn dấu khoá viền đứt $693. Mô phỏng LO46: 5/5 · 10/10 · 70/70 · 9/9 · 7/7 · 13/13.
  ⛔ `rang_that.py <phiên>` phải TRÙNG phiên đang chạy của `lo_nhiet.py` (đọc `<phiên>/lo.json`) — chạy phiên khác thì mọi trường
  lò = None, script chạy lệch bước. Không mở lại lo_nhiet (mở COM3 = board báo 403). Hai bộ test HMIApp chạy chồng = lỗi giả.
- **10/10 chiều: PANEL CHẠY LO41** (R0-1010-ZOOM41): + Z35 màn làm nóng (`ui_preheat.py`), Z36 đèn ô Cài đặt ($940 qua $941:
  14/26/31) + bỏ chữ "24 kg", Z37 màn đăng nhập theo bản vẽ chủ máy (`ui_tai_khoan._theo_ban_ve`, ô PIN mới (684, 383)),
  Z38 thanh giai đoạn Sấy/Maillard/Phát triển (`ui_pha.py` + `lua_pha.lua`, 3 đèn ảnh 60 bước — thanh 3.1 không có nền trong
  suốt). File USB 'OTL_', web `noVNC/ten_may.py`. Mô phỏng 7 bộ đạt (ngôn ngữ N4 thỉnh thoảng chập chờn thời gian, chạy lại đạt).
  Việc tiếp chủ máy đã duyệt hướng: ô mốc DE/FCs 3 trạng thái, kiểu KHOÁ viền đứt, mặt 'đang nhấn', viên trạng thái có chấm.
- Trước đó LO37 (10/10 trưa) = `113_HMI\1_HMI_noVR_AI\NAP-CAI-NAY_BAN-THU_v28-LO37_1010.dpa` (+ HUONG-DAN);
  bản phát hành R0-1010-ZOOM37. Thử tài khoản trên panel thật `AP4/thu_tai_khoan_panel.py`: 65/65. Sửa thêm Z30 đăng nhập = màn
  nền, Z31 Mã OTL đúng tự đóng, Z32 $10 = 0 khi đăng xuất, Z33 Cài đặt trên màn phông 26, Z34 khoá 30 s + không khoá khi rang.
  Mô phỏng: tài khoản 70/70, phông 13/13, lộ PIN 9/9, ngôn ngữ 7/7, thợ 10/10, chạm-ẩn 7/7. CHƯA commit.
- Bản 10/10 sáng LO32 (nạp 08:31): Z28 phong cách OTL, bỏ Level 2 ở Xoá hồ sơ / Xoá hết / Parameters, chặn $M1535 rác,
  Z29 tấm nền màn đăng nhập 15 (LO31 nạp 08:12 lộ viên chế độ + ô dock màn 2) + xoá 'Sai mã.' Mã OTL khi Quay lại. Mô phỏng
  7/7 · 9/9 · 66/66 · 10/10 · 7/7. Đã đưa chủ máy PIN mặc định. CHƯA commit. Nạp: `AP4/nap_panel.py mo <bản sao>` + `tai`, đóng
  DIAScreen bằng `dia_compile.close_no_save(pid, main, print)` (tham số log là HÀM). Web 6081 phải tắt cả `giu_web_song.pyw`
  (nó bật lại panel_web sau 5 s) rồi mới tắt panel_web; nạp xong bật lại bằng pythonw giu_web_song.pyw.
- Bản 10/10 trước đó: R0-1009-ZOOM27 / thử LO27: + Z25 đổi màu CẢ APP (`theme_otl.py`, chạy đầu
  bước ZOOM: khoá màu + kho ảnh) + Z26 công tắc ngôn ngữ (`ui_ngon_ngu.py`: màn 15 + màn 1, $M1535 giữ khi mất điện -> W40057;
  bài `thu_ngon_ngu_emu.py`) + Z27 icon dock khối đặc (`icon_dock.py`). Phần dưới là các bước trước đó.
- Bản 10/10 sáng: R0-1009-ZOOM23 / thử LO23: + Z21 thanh dưới bộ áo OTL (`ui_dock.py`,
  6 màn dock) + Z22 hệ màu 60-30-10 (dải trạng thái trên 17 màn, thanh mức + dải giai đoạn thợ, nút chính → xanh đen; đỏ = đang
  chạy/bật) + tên giao diện "OTL Roast Lab" (HMI đăng nhập + web ui.html; bản cũ ui.html ở scratchpad phiên) + ẩn nút Compare với thợ.
- ⛔ Z20 bắt 2 lỗi khoá thợ của Z15: (1) phần tử ĐÃ có khoá khác bị bỏ qua âm thầm -> nhóm Gas ($M36, khoá cũ $933) nằm dưới
  thanh "Gas n/5" của thợ: đo LO18 thợ chạm thanh mức là gas đặt 0 -> 10 % (đèn/chữ phủ lên KHÔNG chặn chạm). Nay cờ gộp
  `KHOA_GOP` ($920 = $922 HOẶC thợ cho PC control, $921 = $933 HOẶC thợ cho Gas), khoá lạ thì dừng dựng. (2) W40010 là DESTONER
  (firmware DESTONER_BTN_W), PC control là W40014 — Z15 khoá nhầm. Bài `thu_tho_cham_an_emu.py` 7/7 trên LO19.

## SẴN SÀNG CHO LẦN GẮN BÀN THỬ KẾ (chuẩn bị 12/10/2026 rạng sáng — chủ máy: "chuẩn bị sẵn sàng hết đi, chuẩn bị tôi gắn màn hình thật và board thật vào")
- Việc đầu tiên: `python …/thu-nghiem/rang-that/kiem_ban_thu.py` (CHỈ ĐỌC, 5 s; đã thử với máy mô phỏng): panel nối chưa, bản HMI cũ / mới (`$819`), Lua + thẻ nhớ, người đăng nhập (`$839`), mã board (`$40`), BT / ET, web 6081, cổng COM (không mở), VNC; in "VIỆC TIẾP THEO".
- File nạp: `113_HMI/1_HMI_noVR_AI/NAP-CAI-NAY_BAN-THU_v28-LO68_1012.dpa` + `_HUONG-DAN.txt` (trình tự nạp, 13 mục cần soi a–m). Panel thật đang LO50; LO53 chưa từng nạp. KHÔNG nạp khi chủ máy chưa bảo.
- Web 6081 đang chạy mã mới 12/10 (tự dò khối `$820`); firmware build đạt, board giữ bản 09/10.
- Thứ mô phỏng không kiểm được, phải làm trên bàn: mục a–m trong HUONG-DAN (bảng Phụ trợ vẽ đè, nhịp chớp ô ⚠, chữ Noto trên nút Dừng, thẻ nhớ sau nạp, một mẻ trọn có quay phim).

## 12/10/2026 SÁNG — panel + board thật (không tải) đã gắn; chủ máy: "làm tiếp đi"
- Đã nạp panel qua USB: LO68 (08:55) -> LO69 -> LO71 -> LO73 -> LO74 -> LO75 -> LO76 -> LO77 -> LO78 -> LO80 -> **LO83** (bản `AP4/nap/T-R0-1012-LO83.dpa` = `NAP-CAI-NAY_BAN-THU_v28-LO83_1012.dpa` + HUONG-DAN; Z53 đếm ngược chờ lửa `_script/ui_cho_lua.py` ($998 / $999); firmware board = commit `f43afea` ([[project-fw-chot-moi-hut-dong-gas]]); kịch bản `rang-that/rang_5_ho_so.py` (5 mẻ lưu ô 5..9 + 5 mẻ AUTO); Z52 địa chỉ web trên màn Cài đặt `_script/ui_ip_web.py` — một bản cho cả 110WS / 110CS, web ghi IP vào $1100..$1105, dòng TCP thứ 5; LO78 bộ 9 bài mô phỏng 159 mục đạt; Z51b đếm ngược tay đảo / hút liệu / buồng đốt khói / tách đá, ô $994..$997 — ⛔ $900..$919 có Lua ghi theo phép tính địa chỉ, đừng dùng; tiếng Anh viết lại toàn bộ `_script/ui_cau_chu_en.py`). Nguồn đã commit `62a8e06` + `0b597b8` + `0d01ffd` (113_HMI nhánh v28-lo50-1010); firmware working tree đã nạp board + commit `405b37a`.
  ⚠ ZOOM69..74 dựng NHANH bằng cách chạy riêng bước mới trên ZOOM68 (script nháp `buoc_lo75.py`); `ui_zoom.py` đã có đủ
  Z48..Z51 nhưng CHƯA dựng lại trọn từ nguồn R0 và chưa chạy 9 bài mô phỏng — việc phải làm trước khi gọi là bản phát hành.
- Soi trên panel thật LO68: a, b, c, d, g, h, k, m ĐẠT (bảng Phụ trợ không bị vẽ đè, chắn chạm nút Bắt đầu, Làm mới hồ sơ
  không số rác, ô ⚠ chớp, gợi ý đồ thị, công tắc nét, tấm che Hồ sơ). Chưa làm: f (mẻ trọn có quay phim), l (con trỏ đồ thị cần
  có đường cong), j (rang 1–2 mẻ rồi web kéo về).
- Lỗi chỉ panel thật mới lộ, đã sửa: Z48 viên "Có lửa / Không lửa" trong ô Lệnh gas (7 màn, kể cả màn phông 26) thay icon nền
  hồng lạc; Z49 "GasTự động" dính chữ + "Thấp - cần bổ su" bị cắt (chữ tiếng Việt dài hơn hộp — mô phỏng chạy tiếng Anh).
- Việc chủ máy giao thêm sáng 12/10: Z50 câu chữ chuẩn kỹ thuật + vai Chuyên gia / Tiêu chuẩn (`_script/ui_cau_chu.py` 64 câu
  màn + `ui_cau_chu_cb.py` 83 câu cảnh báo; xem [[feedback-cau-chu-ky-thuat-va-vai-chuyen-gia]]); Z51 đếm ngược 4 lệnh tự đóng
  (Lua `demNguoc` CHỈ đếm trong chuỗi mẻ — bấm tay lúc rảnh board không tự đóng, chủ máy nhắc 12/10; xả khay chỉ đếm khi board tự mở lúc hết giờ làm nguội (LO75 đặt lỏng, chủ máy bấm tay vẫn thấy số); bài `AP4/thu_lua_dem_nguoc.py <lua>` 16/16; $963 cờ, $962 / $967 / $968 / $969 giây còn lại — ⛔ $980..$986 bị `GETSYSTEMTIME` ghi đè; lệnh $6 / $7 / $8 / $4, thời gian $M1 / $M2 / $M3 / $M22); web 6081 thêm
  ô "Lửa" ([[feedback-bao-co-lua-phai-ro]]).
- Mẻ rang thật 12/10 11:18 (LO77, lò ảo): đếm ngược nạp / cửa trống / làm nguội / xả khay khớp board ±1–2 s. ⛔ Lò ảo `lo_nhiet.py` (OTL_LO_ET=1) TỰ mở COM3 — KHÔNG mở cổng trong OTL Toolbox trước (lần đầu tôi mở -> lò ảo "Access is denied", mô hình chạy tới 300 °C mà board vẫn 180).
- Board bàn thử giữ mã 403 sau các lần panel khởi động lại vì nạp (xác nhận không xoá được) — cần reset board trước khi rang thử.
- Web cùng đợt: ô Lửa, ẩn số trùng màn panel ([[feedback-web-khong-lap-so-cua-hmi]]), gói log mã hoá ([[reference-xuat-log-ma-hoa-web]]).
- ⛔ Ảnh VNC giữ một kết nối có thể là khung cũ từng mảng -> mỗi ảnh kết luận chụp bằng kết nối mới (đã ghi sổ lỗi skill).
- Link web cho máy khác cùng Wi-Fi: `http://192.168.1.44:6081/` (IP Wi-Fi của máy tính nối panel; DHCP có thể đổi).
- **12/10 CHIỀU: 5 mẻ lưu + 5 mẻ AUTO ĐẠT ĐỦ 10/10** (LO83 + firmware f43afea, thư mục `rang-that/261012-5-ho-so`). AUTO: ô 5
  193,2→xả 13:43/220,9 · ô 6 đạt · ô 7 nạp 183,8→14:06/227,4 · ô 8 183,3→11:24/211,8 · ô 9 202,9→12:00/224,3. Mẻ huỷ 414 giữa
  chừng đều do chủ máy chưa bấm nút lửa kịp (board đóng gas đúng 75 s — chốt firmware đúng).
  Bẫy kịch bản (đã sửa trong `rang_that.py`): (1) cột `lua` trong lo.csv là LỬA GIẢ LẬP của lò ảo (tự bật sau IGN_DELAY), KHÔNG
  phải tín hiệu lửa board — lửa thật đọc $59 (W40060); (2) sau mẻ huỷ / dừng, bấm lại đúng ô hồ sơ đang chọn thì board không tải
  ($118 = W40119 = 0, nút Bắt đầu mẻ khoá "Chưa nạp hồ sơ", mã trạng thái đứng ở 102/164 cũ) -> chọn ô bên cạnh rồi quay về;
  căn cứ đã nạp = $118, không phải mã 102; (3) nút Bắt đầu mẻ có lúc cần giữ 2,0 s (1,2 s hụt).

## 19/10/2026 chiều — panel + board mang từ máy điện về phòng, đổi lại thành máy 30 kg gas
- Firmware env mặc định (`genericSTM32F103RC`, gồm cả sửa chưa commit: env may3kg + Artisan ô 21 mixer) ĐÃ NẠP 15:0x qua ST-Link,
  Verified OK, khởi động sạch (log Prolific nay là **COM9**; phải reset board bằng openocd mới bắt được dòng khởi động). RAM 83,0 %.
- HMI `AP4/nap/T-R0-1015-LO99.dpa` (bản thử gas dựng bằng `rang-that/ban_thu_lo.py` từ `AP4/R0-1015-ZOOM99.dpa` — đã có vá Z56 nField 8)
  ĐÃ NẠP qua mạng 15:09 (MCP `dpa_nap_panel_mang`, 63 s). Trước nạp tắt `giu_web_song.pyw` rồi `panel_web.py`, nạp xong bật lại pythonw giu_web_song.
  Sau nạp: đăng nhập bằng `tools/hong_qua_panel.Panel().dang_nhap()`, clip `F:\Kho-anh\10_Video\HMI-v28-panel\261019\` sạch.
- `$M62` vẫn = 34496 (cấu hình máy điện: đốt khói + tách đá) — chủ máy tự chọn lại trên màn 36; tắt công tắc lửa CH1 thì board mới chốt.
- Bẫy: dây mạng cắm mà card Realtek "Disconnected" — chủ máy cắm lại là được. `$40 = 0` ngay sau khi panel khởi động là bình thường
  (board chỉ ghi mã khi đổi); bằng chứng board nói chuyện = `$60/$61` khác 0.

## LỖI CÒN MỞ (chưa sửa)
- (ĐÃ SỬA 21/10 Z66, LO109) Xoá hồ sơ xoá tên ô 01 + firmware tạo lại tệp rỗng; (đã có chữ) mồi lửa thất bại mã 25.
  Xem [[project-soat-tinh-nang-hmi-that-2110]].
- Ô nhập màn Preheat bị khoá theo B2 (Lock save) mà không có dấu hiệu khoá (chỉ "#").
- (ĐÃ XONG 09/10 + 12/10) Thẻ con trỏ: bỏ cặp Gas; LO68 thêm icon con trỏ ở đầu thẻ.
- "command"/"discharge" cách viền 2 px — chỉ sửa bằng đổi chữ, chờ chủ máy.
- Đường RoR trên đồ thị vọt 300–400 khi nạp/xả (thang RoR trên trục °C).
- Panel đang bản THỬ LO5 (TCP rộng + $650..$652): xong phải nạp bản phát hành R0-1009-ZOOM5 (+ sửa còn lại). Commit 113_HMI + firmware chưa làm.
Liên quan [[project-hmi-font-noto-r0]] [[project_bt_serial_tester]] [[project-rang-mo-phong-0810-toi]]

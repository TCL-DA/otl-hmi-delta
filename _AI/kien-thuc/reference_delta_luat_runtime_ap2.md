---
name: reference-delta-luat-runtime-ap2
description: "Luật runtime Delta DOP-110 / DIAScreen 1.8 ĐO ĐƯỢC ở AP2 (05/10/2026): chữ tĩnh dạng ảnh vs vẽ lúc chạy, FgColor là khoá dải nền, ngắt dòng theo ký tự, \\r\\n, Arial Narrow, ảnh chữ dùng chung, kiểu bit/word của đèn, biển cấm 38 px, hình 1 px, đổi ngôn ngữ W40057"
metadata:
  node_type: memory
  type: reference
  modified: 2026-10-10T03:00:57.397Z
---

Bảng đầy đủ + bằng chứng: `F:\Project\113_HMI\1_HMI_noVR_AI\_SOAT-LOI-OTL30A\ke-hoach-ui-v28-chuan-duc\bao-cao\G2_review-codex.md` phụ lục B; script thí nghiệm ở `thu-nghiem\AP2\thi_nghiem_{ph39,chu,font,rt}.py`. Mức bằng chứng E3 (DIAScreen biên dịch + HMIApp trên PC), chưa kiểm panel thật. Đã gói vào `_script\ui_kit_v28.py` + `ui_guard2.py`. Thuộc [[project-hmi-otl30-v28-ke-hoach]].

Các bẫy dễ dính nhất khi sửa `.dpa`:

- **Chữ tĩnh 10.6 dạng ảnh** (`UseBMPText=1`, `SmoothFont=1`): dải nền của ảnh chữ sơn bằng **`FgColor`** (không phải `BgColor`) → đặt cả 6 khoá màu = màu nền dưới. Kiểu thường cỡ 16 chỉ 2 màu (không khử răng cưa), rộng hơn PIL 7–10 %. `Arial Narrow` và `FontRatio` không có tác dụng. Các chữ trùng chuỗi + font + cỡ + đậm dùng CHUNG một ảnh chữ mang căn lề của chữ đầu tiên → trùng chuỗi thì phải cùng căn lề.
- **Chữ tĩnh vẽ lúc chạy** (`UseBMPText=0` + project `ElementSmoothFont=1`): mượt thật (23–50 màu), bề rộng 0,91–0,98 PIL, Arial Narrow chạy (chỉ Latin-1), không dải nền, đủ dấu tiếng Việt trên HMIApp.
- Chữ dài hơn hộp bị ngắt **theo ký tự, giữa từ** (cả hai cách vẽ). Xuống dòng cứng là `\r\n`; `\n` trần không ngắt.
- Chữ của nút căn trên/dưới nằm sát mép 1–3 px → nhãn lệch tâm phải là phần tử riêng (chữ tĩnh hoặc đèn) căn giữa hộp; chữ tĩnh và đèn đặt trên nút KHÔNG chặn chạm.
- **Đèn 2.x:** đọc bit (coil `{Link2}1@B13` hoặc `$995.0`) phải `MemLen=0`; đọc word phải `MemLen=1`; lệch → "Element address input error", không dịch. Link Modbus RTU (Slave) KHÔNG có bit-trong-word (`W40015.1`). Dòng lỗi trong bảng Output của DIAScreen nằm ngay SAU dòng phần tử lỗi.
- `VisibleCondition`: 0 = hiện khi bit = 1; 1 = hiện khi bit = 0. Ô số có dấu: `MemFmt=1`.
- Biển cấm khi khoá liên động: 38 × 38 px giữa phần tử (`InterLockViewMode=0` thì không hiện). Hình 10.2 không viền dày 1 px không được vẽ. Đèn mẫu v26 2:36 mang ảnh ngọn lửa ở trạng thái 1 — chép thì phải bỏ ảnh.
- Đổi ngôn ngữ trên HMIApp: ghi byte thấp `W40057` (0 EN, 1 VI). Macro của v26 ghi đè `W40001`, `W40151`, `B3` (nền) và `B10`, `B11` (đồng hồ) nên không dùng làm giá trị thử.
- `dpa_exact_lint` chỉ chính xác với ảnh chữ; với chữ vẽ lúc chạy (nút, chữ tĩnh `UseBMPText=0` nhiều dòng) nó mô hình sai vị trí → kiểm bằng đo trên ảnh HMIApp (`test_v28.py` hàm `do_le`).

**⛔ 09/10/2026 — HMIApp trên PC VẼ "Noto Sans" ĐẬM BẰNG TAHOMA BOLD, panel thật thì đúng Noto:** đo cùng chữ "Charge" 16 đậm: khung VNC panel thật 54 px (= Noto Bold), HMIApp 58 px (= Tahoma Bold, có viền màu ClearType, chữ "I"/"1" có chân nên trên nền đen trông như font có chân). Chữ đậm CŨ đã duyệt cũng bị → đừng "sửa font" theo ảnh HMIApp; muốn soi font thì cắt khung từ video VNC panel thật (`F:\Kho-anh\10_Video\HMI-v28-panel\<ngày>`, ffmpeg) rồi đo bề rộng. Hệ quả: chữ đậm trên HMIApp rộng hơn panel ~3–14 % (ngắt dòng có thể khác).

**Bổ sung 05/10/2026 (lần sửa G2, E3 trên HMIApp trừ khi ghi khác):**
- **Nhấp nháy `Twinkles` của Delta là ĐẢO MÀU (XOR)**: mặt trắng thành đen, viền xanh thành tím. v26 có 17 State mang `Twinkles=1` (nút 2:42 "Mở cửa trống" trạng thái BẬT, đèn 2:36, nút 2:152…). Chép nút v26 sang màn mới là mang theo. Trái R-COL-07 → Kit đặt `Twinkles=0`; bộ gác coi `Twinkles` là khoá được bảo vệ (PH-57).
- **Ảnh chữ mượt + một State `Twinkles=1` trên cùng màn → HMIApp vẽ NHOÈ cả màn** (nét 1 px đen thành hai hàng xám 43/204), kể cả khi State đó không hiện. Chỉ một trong hai thì sắc. Thí nghiệm `thu-nghiem\AP2\thi_nghiem_ph58.py` (PH-58). **⛔ SAI — PH-68 (05/10 L24): không phải do Twinkles. HMIApp có HAI chế độ vẽ chọn theo từng phiên: S (nét ngang 1 px = một hàng 0/255) và X (lệch nửa điểm, hai hàng 44/204; nét dọc không đổi). So ảnh giữa hai phiên phải cùng chế độ — phân loại bằng `thu-nghiem\AP2\che_do_ve.py` (x=600, y=86..87 màn 90). Phiên đầu ngay sau DIAScreen hay ra X (nghi vấn).** **Chưa đủ (PH-59, 05/10):** một phiên của bản KHÔNG ảnh chữ, KHÔNG `Twinkles` cũng bị nhoè y như vậy (6898 điểm khác, chạm nhãn không ăn), 1 trong 3 lượt, 16 phiên thử lại đều nét — còn một nguyên nhân chưa biết; phép "ảnh thật trùng ảnh đối chứng ngoài ô chữ" của `test_v28.py` bắt được.
- **Dòng macro trong .dpa = mã lệnh 4 byte + 5 chuỗi [câu chữ, toán hạng 1..4] + 12 byte cờ.** HMI chạy theo mã + toán hạng; câu chữ chỉ để đọc. Dịch lại câu chữ bằng `dpa_macro_compiler.compile_line` ra đúng mã + toán hạng ở cả 794 dòng của v26; cờ thì KHÔNG suy ra được (65 dòng lệch) → nối macro phải giữ nguyên byte cũ (PH-24).
- **Khoá `ReadLink` / `WriteLink` / `InterLockLink` / `VisibleLink` / `TriggerLink` luôn = 1** ở cả 1222 phần tử v26, kể cả khi địa chỉ là ô nhớ trong hay `None`. Khoá liên động đang dùng: 65/65 là coil của link; `InterLockLevel` 0 = khoá khi coil = 1.
- **Bẫy công cụ mcp-dpa (E2):** `W.setk` nối khoá CHƯA có vào CUỐI khối — sau cả thân macro (PH-54); `W._rebuild_screen` bỏ mất mục `[AuxKeyElement]` rỗng sau `[Screen]` của màn 1 và 30 (PH-52). Kit28 chặn / bù cả hai; công cụ chưa sửa.
**Bổ sung 05/10/2026 (L29, vòng sửa G3 — thí nghiệm `thu-nghiem\AP3\G3s\thi_nghiem_l29*.py`, E3):**
- **Khung 10.2 CÓ viền phần tử (`ShowBorder=1`, `BorderType=0`) luôn vẽ VUÔNG** (vát 1 px) dù `RoundRadius` 16, `antialiasing=1`, `EnableCustomRadius` 0/1 — ảnh T1 của AP0 cũng vuông. Khung KHÔNG viền (`ShowBorder=0`/`BorderType=6`) thì bo tròn, mượt. Muốn bo + viền: hai lớp (ngoài tô màu viền, trong lùi 1 px, r − 1) — `Kit.khoi` làm sẵn. Đếm màu góc 7×7: bo 8 ra 11–13, bo 6 ra 8–10 (thẻ trắng trên nền xám nhạt ít mức trung gian); nút ảnh PIL 26.
- **Đồ thị 9.1 vẽ hộp vuông kín** (nền + viền `BorderColor`, mặc định 0 = đen) → đặt trên thẻ bo thì phải lùi ≥ 3 px trong thẻ (bo 8). Vạch chia trục (ScaleColor) là nét ngang 1 px do runtime vẽ — `che_do_ve.py` nay dò ở x = 51, y 95…115.
- **Bàn phím số:** `KeyPadLeft/Top/Right/Bottom` đặt khung phím; `TitleHeight` CỘNG THÊM dưới khung (mép dưới = Bottom + TH − 1); TH = 0 thì tiêu đề bị cắt; TH 34 vừa. Bàn phím KHÔNG tự đóng khi đổi màn (emu_screen) — thí nghiệm nhiều ô phải mỗi ô một phiên.
- Đèn đè lên nút (cùng coil khoá, State 0 trong suốt) không chặn chạm và chỉ hiện khi nút đã khoá — luật che PH-61 của `ui_guard2` miễn đúng ca này.
- Màn vẽ lại khoá liên động TRỄ sau khi coil đổi: bộ nhớ đã B13 = 0 mà ảnh còn biển cấm; chạm ngay lúc đó bị bỏ (PH-83) → bài thử phải chờ ảnh đổi rồi mới chạm.
- **Đo chữ trên ảnh HMIApp:** dựng bản đối chứng không chữ (chuỗi rỗng; chữ tĩnh dạng ảnh thì giữ chuỗi, chữ trùng màu nền), chụp cùng bộ nhớ, lấy hiệu. Hai lượt chạy cho ảnh trùng từng điểm (0 điểm khác ngoài ô chữ) nên phép đo lặp lại được. Macro nền v26 đứng ở màn ≠ 2: đặt W40119 = 1 thì B3 = (W40008 ≠ 0) và W40001/W40151 không bị ghi.
- **Màn phụ KHÔNG được tô nền trên panel thật** (HMIApp có tô → bài thử mô phỏng không bắt được): chỗ trống lộ màn nền bên dưới.
  MỌI màn phụ, MỌI cỡ, phải có hình 10.2 phủ kín ở lớp dưới cùng — `ui_zoom.nen_day_man_phu(moi_co=True)` + `kiem_nen_man_phu`
  (bước dựng tự dừng). 10/10 LO31: màn đăng nhập 15 cỡ 1024 × 600 bị Z9 bỏ qua (chỉ xét 1024 × 514) → lộ viên chế độ + ô dock.
- **Panel thật ghép lớp màn phụ SAI** (đo 10/10 LO32, HMIApp không lộ): phần tử màn NỀN đổi ẩn/hiện (vd tấm che thợ `$926` tắt khi
  chủ xưởng vào) hoặc bàn phím số đóng → panel vẽ lại phần tử màn nền ĐÈ LÊN màn phụ đang mở (lộ nút ±, nhãn, "FCs °C"…), vẽ
  lại sau đó mới sạch. Đổi số (BT/ET) thì không lộ. → Màn khoá / đăng nhập phải là MÀN NỀN (Z30: `ui_tai_khoan.login_man_nen`,
  vào xong `OPENSCREEN(2)`), không để màn phụ đè lên màn vận hành lúc có đổi ẩn/hiện lớn. Nặng nhất: công nhân mở Cài đặt → cả
  màn thợ (ô kính, mức, dải giai đoạn) vẽ đè (LO34). Z33 `_script/ui_phong.py`: Cài đặt + màn con mở trên MÀN NỀN "phông" 26 (dock
  màn 2, trên trống) — nút Cài đặt dock: `OPENSCREEN(26)` rồi `OPENSCREEN(1)`; trên phông tắt Cài đặt → `OPENSCREEN(2)`; ô Hồ sơ /
  Cảnh báo của phông trả `$10 = 0`. Bài `AP4/thu_phong_emu.py` 13 bước.
- **Bài mô phỏng ghi thẳng ô `$` bỏ sót lỗi giao diện**: 10/10 Mã OTL đúng xong ô PIN vẫn bị ẩn (khung Mã OTL còn mở) — bài
  emu ghi `$955` nên đạt. Bài thử phải GÕ THẬT (bàn phím ảo) ở bước người dùng; panel thật dùng `AP4/thu_tai_khoan_panel.py`
  (VNC + đọc cờ TCP, mọi vòng lặp có giới hạn — vòng không giới hạn từng chạm mù 14 phút).
- **Màn phụ (L33, AP4 đợt A):** màn phụ 1024 × 514 ở (0, 0) để thanh dưới của màn nền chạm được; Goto của màn nền mang Before Execute `CLOSESUBSCREEN <id>` thì đóng được màn phụ rồi mới chuyển. Ghi W40022 = id màn phụ (emu `C.man`) mở nó ĐÈ LÊN màn nền đang có — bài thử phải về màn 2 trước.
- **Report List 12.7:** byte cao của `Style` chọn nơi lưu báo cáo — Style 0…4 → DIAScreen "HMI does not support SMC card", không dịch; 256 (v26) vẽ viền vuông xám (không theo BorderColor / màu state); **259 = 256 + 3** dịch được và không vẽ mặt (258, 260 cũng không viền). HMIApp không mô phỏng Report List (chạm không mở gì, cả v26) → chức năng kiểm trên panel thật.
- Nút đa trạng thái v26 có `ConFirmWindow = 1` → chạm mở hộp "Are you sure?" (YES ≈ (448, 368)); bài thử chạm phải bấm YES.
- Đọc lỗi biên dịch DIAScreen: bảng Output là SysListView32 — đọc chéo tiến trình (`LVM_GETITEMTEXTW`), dòng lỗi nằm NGAY SAU dòng phần tử gây lỗi ("Report List (x, y)").

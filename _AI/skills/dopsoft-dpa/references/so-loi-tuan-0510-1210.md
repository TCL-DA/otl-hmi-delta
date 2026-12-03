# Sổ lỗi HMI tuần 05–12/10/2026 (panel thật + v28 + bộ áo V7) và luật tốc độ bổ sung

ĐỌC FILE NÀY (cùng [sổ lỗi 02–03/10](so-loi-va-luat-toc-do.md)) TRƯỚC KHI ĐỤNG VÀO .dpa / panel / máy mô phỏng.
Chủ máy 12/10/2026: "lưu lại toàn bộ lỗi về HMI trong 1 tuần nay … vào skill, api và mcp dpa để sau này không lặp lại, cải
tiến chất lượng làm việc, cải tiến tốc độ làm việc".

Số liệu quét nhật ký (`mcp-dpa\quet_phien.py <projects> 2026-10-05 <ra.json>`): **101 phiên · 14.443 lệnh · 685 lệnh lỗi ·
1.531 lần đọc ảnh**. Lỗi theo loại: 232 Traceback Python · 70 sửa file chưa đọc · 68 thiếu file · 54 SyntaxError ·
53 in tiếng Việt ra console (cp1252) · 45 import · 44 thoát chuỗi · 42 vá chuỗi không khớp · 40 hết giờ lệnh · 12 heredoc Bash
vỡ · 11 DIAScreen sập / hộp thoại. Tốn nhất: kết quả `Read` 11,1 triệu ký tự — gần như toàn bộ là ĐỌC ẢNH (70–83 nghìn ký tự / ảnh).

Cột "Chặn ở đâu": **[công cụ]** = đã đóng vào kit / MCP / bài thử, không cần nhớ; **[luật]** = phải tự làm đúng.

## P. Panel thật ≠ HMIApp — bài mô phỏng ĐẠT vẫn sai trên máy

| # | Đã đo trên panel DOP-110WS thật | Hậu quả đã gặp | Chặn ở đâu |
|---|---|---|---|
| P1 | Coil `{Link2}1@Bn`: đèn đọc LUÔN 0, ẩn / hiện ra rác (nhấp nháy), khoá liên động theo coil do MACRO HMI ghi KHÔNG khoá | Khoá B3 / B4 / B12 / B13 của cả v26 không có tác dụng; 54 nút khoá theo B2 kẹt cả ngày | [công cụ] Kit28 `COIL_BOARD` dựng chữ bằng đèn; `ui_zoom.khoa_b2_noi_bo`. [luật] cờ HMI tự tính = bit nội bộ `$n.0` do macro tính từ Ô WORD nguồn |
| P2 | Panel dùng chung bộ nhớ: `{Link2}1@W400nn` ≡ `$(nn−1)`. Board GHI `$0–$439` và `$600–$810` (bảng ngày giờ 30 hồ sơ: lúc khởi động, bấm Làm mới, mỗi lần cửa xả đóng) | Ô của HMI ở `$680–$690` về 0 lúc xả (mất ~2 giờ dò); màn Hồ sơ hiện ngày giờ rác | [công cụ] `ui_doi_khoi.kiem_sach` dừng dựng nếu còn trỏ `$600..$699`; ô đánh dấu `$819 = 820`. [luật] ô mới chỉ lấy ở vùng trống bên dưới |
| P3 | Màn phụ KHÔNG được tô nền | Khe thẻ lộ nút ± / viên chế độ của màn dưới | [công cụ] `ui_zoom.nen_day_man_phu(moi_co=True)` + `kiem_nen_man_phu` (dừng dựng) |
| P4 | Phần tử màn NỀN đổi ẩn / hiện hoặc bàn phím số đóng → panel vẽ nó ĐÈ lên màn phụ đang mở | Công nhân mở Cài đặt: cả màn thợ vẽ đè | [luật] màn khoá / đăng nhập / Cài đặt mở trên MÀN NỀN ("phông" 26), không phải màn phụ đè lên màn vận hành |
| P5 | Macro đồng hồ ~1,95 lần / giây (HMIApp ~1 lần / giây) | Bộ đếm "giây" chạy nhanh gấp đôi | [luật] đếm nhịp ≠ đếm giây; Lua dùng `sys.GetTick()` |
| P6 | HMIApp KHÔNG có `pcall`; panel có. `os.date` làm máy Lua của panel SẬP (pcall không đỡ) | Lua chết, hộp Error đè màn | [công cụ] `dpa_lua_check` cảnh báo cả hai (12/10) |
| P7 | HMIApp vẽ "Noto Sans" ĐẬM bằng Tahoma Bold (rộng hơn ~7 %, có chân) | "Sửa font" theo ảnh HMIApp là sửa sai | [luật] soi font / độ vừa chữ đậm bằng khung VNC của panel thật |
| P8 | History kích bằng xung 15 / 60 ms bỏ sót điểm; 120 ms đủ. `DotNum` của đồ thị 9.1 dùng để CHIA giá trị | Đường cong bóp còn 1/4 khung; đặt DotNum = 0 thì BT vượt trục | [luật] xung 120 ms; KHÔNG đổi DotNum đồ thị |
| P9 | Nhật ký thao tác 10 000 dòng, đầy thì DỪNG + hộp thoại che màn rang mỗi lần chạm | Thợ vài tuần là dính | [công cụ] `ui_zoom`: `LogHoldPlace=2`, `LogOutOfSpace=1` |
| P10 | Bộ ghi History 2 (USB) đầy 10 000 mẫu → hộp "Reach the maximum numbers of records" lặp mỗi giây | Chặn màn hình | [công cụ] `DataClearVar02=$1723.0`, Lua xung khi Start |
| P11 | Đang nạp DIAScreen mà chụp VNC / đọc TCP → "Abnormal SIZE information returned by HMI", nạp đứt | 2 lần ngày 09/10 | [luật] nạp xong chờ ~2 phút mới đụng panel |
| P12 | Modbus TCP của HMI chỉ mở `$0…$1023` và `$M…`; `$M1535` không ghi được qua TCP | Bài thử ghi `$1200` báo ngoại lệ 2 | [luật] ô cho web / bài thử nằm trong dải; đổi ngôn ngữ bằng chạm |
| P13 | Mở COM3 (mạch giả lập BT + ET) lúc board đang chạy → board lỡ nhịp Modbus → tự cắt gas, mã 403 | Mẻ đang rang hỏng | [công cụ] `rang-that\kiem_ban_thu.py` chỉ liệt kê cổng, không mở. [luật] chỉ lo_nhiet.py mở COM3, nói trước |
| P14 | Hộp Login Delta bật trễ > 2,5 s và nuốt mọi chạm; panel không cho đọc ai đang đăng nhập | Kịch bản AUTO hỏng; không truy được người | [công cụ] tài khoản PIN bằng Lua (`ui_tai_khoan.py`), `$839` = người đang đăng nhập |
| P15 | Chữ tĩnh / đèn phủ lên nút KHÔNG chặn chạm; nút đang ẩn thì chạm XUYÊN xuống nút dưới | Thợ chạm thanh mức là đổi gas | [công cụ] cờ khoá gộp `KHOA_GOP`; nút chắn chạm ghi ô giả `$814` (bảng Phụ trợ) |

Vùng `$` còn trống (cập nhật 12/10, sau khi dùng `$816` gợi ý đồ thị và `$817` chớp cảnh báo): `$440–$499`, `$516–$599`,
`$812`, `$813`, `$815`, `$818`, `$874–$879`, `$888`, `$889`. Kiểm bằng `dpa_addr_usage` + grep các file Lua trước khi lấy.

## M. Macro và Lua

| # | Lỗi / giới hạn | Cách đúng | Chặn ở đâu |
|---|---|---|---|
| M1 | Mỗi macro Delta tối đa 512 dòng; macro đồng hồ đã 489 | Logic mới: Lua, hoặc đèn đọc thẳng ô word; không thêm dòng macro | [luật] |
| M2 | Macro chia SỐ THỰC trong biểu thức, chỉ cắt khi gán | Chia nguyên: gán ô trung gian trước | [luật] |
| M3 | Trình dịch macro của MCP chưa có `IF coil == ON`; DIAScreen không nhận `IF coil == 1` | Tính từ ô word nguồn | [luật] |
| M4 | **Bảng trên thẻ nhớ không có chặn**: tóm tắt mẻ `EM 1000 + b×32` chạm vùng sự kiện `EM 100000` sau 3 092 mẻ → đè sự kiện | Ghi VÒNG: ô `(b−1) % 3092 + 1`; dùng lại ô thì xoá ô 9..22 | [công cụ] `ui_zoom.VONG_TOM_TAT`; bài `AP4\thu_lua_vong.py` (lupa, 14 bước, Lua cũ thì LOI); web `panel_web.o_tom_tat`; `dpa_lua_check` cảnh báo ghi EM không chặn |
| M5 | Ghi ~35 ô EM liền một nhịp → Lua của panel CHẠY LẠI giữa mẻ | Chia nhỏ theo nhịp; khởi động lại thì nối tiếp mẻ chưa đóng | [công cụ] `dpa_lua_check` cảnh báo vòng ghi ≥ 30 ô |
| M6 | Lua của bản dựng chứa số bí mật từng máy | Không commit bản dựng | [công cụ] `.gitignore` 113_HMI |
| M7 | Lua viết xong chỉ biết sai cú pháp sau ~7 phút dựng + biên dịch + bật máy mô phỏng | Biên dịch thật trong mili giây | [công cụ] `dpa_lua_check` dùng lupa (12/10) |
| M8 | `mem.static` = `$M` đọc / ghi được từ Lua; `mem.inter` = `$`; `mem.em` = thẻ nhớ | — | tra cứu |

## G. Giao diện — lỗi của tuần này (đa số lọt qua vì KHÔNG AI NHÌN điểm ảnh ở trạng thái ít gặp)

| # | Lỗi đã mắc | Vì sao lọt | Chặn ở đâu |
|---|---|---|---|
| G1 | Đổi màu MẶT ẢNH (bộ áo V7: nút Start / ô ⚠ sang đỏ) nhưng chữ / đèn / ô số đè lên giữ màu mực → 'Gas shuts off', mã '414', 'Chưa nạp hồ sơ' TỐI TRÊN ĐỎ | Lọt 4 bản dựng: bước đổi màu chỉ thấy khoá màu của từng phần tử; 8 bài thử chỉ đọc ô nhớ; lint theo `FgColor` không biết mặt là ảnh | [công cụ] MCP `emu_lint_chu` + bài `AP4\soi_ban_dung_emu.py` (5 trạng thái). [luật] đổi màu một MẶT thì liệt kê mọi phần tử nằm đè trong hộp của nó (`dpa_el_at`) |
| G2 | Ô hiện số chỉ có MỘT màu chữ mà nền đổi theo trạng thái | — | [luật] hai bản ô số, ẩn / hiện theo bit trạng thái (`ui_zoom.so_canh_bao_trang`) |
| G3 | Đổi màu ảnh đã khử răng cưa theo TỪNG ĐIỂM ẢNH → mép lệch màu, nút gạt "mờ mờ" | Bảng đổi màu chỉ có màu chính, điểm trung gian ở mép ánh xạ lệch | [luật] ảnh có mép cong: VẼ LẠI thẳng bằng màu đích sau bước đổi màu (`ui_zoom.cong_tac_v7`) |
| G4 | Tấm che (chữ mặt đặc) đặt lệch 1 px so với viền thẻ → lộ viền xám + nét chữ ở mép | Chỉ thấy ở trạng thái công nhân | [công cụ] bước H0 của `soi_ban_dung_emu`. [luật] hộp tấm che = hộp thẻ: thẻ viền ở `x0` và `x1 − 1` |
| G5 | Hai thứ KHÁC nghĩa trông giống nhau: số đang đo (ô lớn) và số tại con trỏ đồ thị (thẻ dưới) | Bước dàn lại thẻ bỏ mất icon của bản vẽ | [luật] description-similarity: thêm dấu phân biệt (icon / nhãn); đối chiếu bản vẽ `v28_layout.py` khi dàn lại |
| G6 | Nhấp nháy bằng `Twinkles` = đảo màu XOR (trắng thành đen) | — | [công cụ] Kit đặt `Twinkles=0`. [luật] chớp = Lua đảo một bit + ô đè CÙNG MÀU nền lên đúng phần cần chớp; thông tin chính (nền đỏ + mã) không được phụ thuộc Lua |
| G7 | Ảnh mới vẽ bằng màu token cũ, thêm TRƯỚC bước đổi màu nhưng không được đổi → ô đè `#C62828` lộ thành mảng trên nền `#B91C1C` | Bước đổi màu không quét ảnh mới | [luật] ảnh mới vẽ bằng HẰNG MÀU ĐÍCH (`theme_otl.DO`…); kiểm bằng so điểm ảnh với nền (bước C2b) |
| G8 | Chấm / đèn "đang chạy" kiểu LED, vạch màu ở mép nút / thẻ, viền đỏ theo trạng thái | Chủ máy "cực ghét" | [luật] trạng thái = đảo màu cả ô / rãnh công tắc / chữ; viền luôn trung tính |
| G9 | Khung trống không lời (đồ thị lúc làm nóng 20–30 phút) | — | [luật] empty-state: một dòng nói chuyện gì sẽ xảy ra (`ui_zoom.goi_y_do_thi`, cờ do Lua đặt) |
| G10 | Phần tử chép từ mẫu mang theo khoá liên động, hộp "Are you sure?", ảnh, Twinkles, mô tả nhật ký của mẫu | Nút ghi nhật ký thành "Mix&Cool timer" | [luật] sau `copy_element`: đặt lại InterLockVar, ConFirmWindow, ảnh, mô tả |
| G11 | Bước khoá thợ BỎ QUA ÂM THẦM phần tử đã có khoá khác | Thợ đổi được gas | [công cụ] `ui_zoom.tai_khoan`: khoá lạ → dừng dựng |
| G12 | Tin tên nhãn để đoán địa chỉ (W40010 là Tách đá, không phải PC control) | Khoá nhầm nút | [luật] tra `include\Define.h` (`*_BTN_W`) trước khi gán |
| G13 | Chữ nhãn 2 dòng chạm đáy ô; chữ dài bị ngắt giữa từ | — | [công cụ] Kit ngắt ở dấu cách, không vừa → `LoiKit` |

## K. Kit và công cụ

| # | Bẫy | Trạng thái |
|---|---|---|
| K1 | `kit.them_icon` hỏng ở bản nguồn R0 (mẫu ảnh 2:52 đã bỏ) — vấp HAI lần (09/10, 12/10), mỗi lần mất một lượt dựng | **Đã sửa 12/10**: tự chuyển sang đèn 2.1 mang cùng ảnh ở hai trạng thái |
| K2 | `W.setk` nối khoá CHƯA có vào cuối khối (sau cả thân macro) | Dùng `kit.chen_khoa` (chèn trước `antialiasing=`); công cụ gốc chưa sửa |
| K3 | `W._rebuild_screen` bỏ mục `[AuxKeyElement]` rỗng của màn 1 và 30 | Kit28 tự bù; công cụ gốc chưa sửa |
| K4 | `copy_element(props=…)` chỉ nhận khoá mà phần tử gốc đã có | Chép trước, đặt sau |
| K5 | `dpa_lint_contrast` so khoá `FgColor`: báo nhầm nút mặt ảnh (Save đỏ bị báo "trắng trên xám"), sót chữ đè mặt ảnh | Dùng `emu_lint_chu` (đo điểm ảnh) |
| K6 | `dpa_exact_lint` chỉ đúng với chữ ảnh; chữ vẽ lúc chạy thì mô hình sai vị trí | Đo trên ảnh HMIApp |
| K7 | `dpa_lua_check` cũ đếm ngoặc theo từng dòng → báo nhầm câu lệnh nhiều dòng | **Đã sửa 12/10**: biên dịch thật bằng lupa, đạt thì bỏ báo nhầm |
| K8 | `emu_start` xong quên đăng nhập → mọi cú chạm / bài soi web trúng màn khoá (B9 hỏng oan) | **Đã sửa 12/10**: `emu_start(dang_nhap=<PIN>)` |
| K9 | Kịch bản kiểm viết trong thư mục tạm của phiên → phiên sau mất, viết lại | **12/10**: `AP4\chay_bai_thu.py`, `soi_ban_dung_emu.py`, `thu_lua_vong.py`; web `noVNC\kiem\thu_tay\` |
| K10 | Sửa công cụ MCP xong vẫn gọi bản cũ | Máy chủ MCP chỉ nạp bản mới ở phiên Claude mới; trong phiên hiện tại gọi thẳng `python` |

## T. Bài thử và quy trình

| # | Lỗi | Cách đúng |
|---|---|---|
| T1 | "8 bài thử đạt" ≠ giao diện đúng: các bài chỉ đọc ô nhớ ở trạng thái mặc định | Soi ĐIỂM ẢNH ở trạng thái ít gặp: đang có mẻ · cảnh báo chờ xác nhận · công nhân · bảng đang mở (`soi_ban_dung_emu.py`) |
| T2 | Bài mô phỏng ghi thẳng ô `$` bỏ sót lỗi giao diện (ô PIN vẫn ẩn sau Mã OTL đúng) | Bước quan trọng phải CHẠM thật |
| T3 | Bài lỗi lẻ tẻ (phông N4 / N6, tài khoản T13) khi máy đang dựng / chạy pytest / trình duyệt ẩn song song | `chay_bai_thu.py` tự chạy lại một lần và ghi cột 'lai'; không chạy việc nặng song song; hai bộ HMIApp chồng nhau = lỗi giả |
| T4 | Chụp phần tử chớp bằng ảnh cách đều → trùng pha, tưởng không chớp | Đọc bit pha ngay trước mỗi ảnh, đếm cả hai pha |
| T5 | Bộ dò hình học "lòi khỏi thẻ" báo phần tử chỉ hiện ở trạng thái khác | Chụp ĐÚNG trạng thái rồi mới kết luận (lỗi thật hoá ra là tấm che lệch 1 px, không phải ổ khoá) |
| T6 | Phép kiểm sát ngưỡng (đếm điểm trắng lúc đang vẽ lại; viền nút kéo tương phản 2,86) | Chờ đủ nhịp vẽ lại; lùi hộp 3 px bỏ viền; kiểm bằng điều kiện có nghĩa ("hết đỏ") thay vì đếm trắng |
| T7 | Khoá liên động vẽ lại TRỄ sau khi bit đổi; chạm ngay lúc đó bị bỏ | Chờ ảnh đổi rồi mới chạm |
| T8 | Chủ máy rất ghét đồ thị xấu | TỰ chụp + soi đồ thị đầu mẻ trên panel thật trước khi báo |
| T9 | `rang_that.py <phiên>` khác phiên đang chạy của `lo_nhiet.py` → mọi trường lò = None | Cùng phiên; không mở lại lo_nhiet |
| T10 | Bài web bật máy chủ thử thiếu `OTL_WEB_DATA` → chạy trên dữ liệu THẬT | Luôn đặt đủ DATA + TK + NHAT_KY riêng (`noVNC\kiem\thu_tay\bat_web_thu.py`) |

## C. Luật tốc độ / tiết kiệm token bổ sung (đo tuần này)

1. **Ảnh là thứ tốn nhất** (1.531 lần đọc, ~11 triệu ký tự). Kết luận bằng SỐ: đếm điểm ảnh, đọc ô nhớ, `emu_lint_chu`.
   Chỉ mở ảnh khi có LOI, và mở TỜ GHÉP vùng lỗi phóng to (NEAREST), không mở cả màn 1024 × 600.
2. **Soi cả LOẠI trước khi dựng lại.** Đêm 12/10 dựng 5 bản (LO64 → LO68, mỗi bản ~7 phút + biên dịch + thử ~25 phút) vì mỗi
   lần soi lại lộ thêm một lỗi CÙNG loại "chữ tối trên đỏ". Tìm một lỗi → chạy công cụ quét cả loại ở mọi trạng thái → sửa hết
   → dựng MỘT lần.
3. **Thử một bước mới trên bản ZOOM đã dựng** (~1 phút) rồi mới dựng cả `ui_zoom` (6–7 phút).
4. **Một lệnh cho cả bộ thử:** `python AP4\chay_bai_thu.py <bản biên dịch> <thư mục>` (9 bài, ~20 phút, tự chạy lại bài lỗi).
5. **Kiểm Lua trước khi dựng:** `dpa_lua_check` (lupa) + `thu_lua_vong.py` — mili giây thay cho một vòng dựng.
6. **`emu_start(dang_nhap=…)`** thay 3 lệnh (bật, chờ, ghi PIN).
7. **Script có `\`, `'`, tiếng Việt hoặc dài hơn ~15 dòng: Write ra file rồi chạy** (heredoc vỡ 12 lần; lỗi thoát chuỗi 44 lần).
8. **In gọn:** `| head`, đếm, lọc `^LOI|KET QUA`. Một lần in 200 dòng lint = vài chục nghìn ký tự.
9. **Đọc file trước khi Edit** (70 lần lỗi "file chưa đọc"): script ngoài vừa sửa file thì phải đọc lại đoạn cần sửa.
10. **Bàn thử:** `rang-that\kiem_ban_thu.py` (5 giây, chỉ đọc) thay cho dò tay từng thứ; đọc tệp `_HUONG-DAN` của bản đang chạy.

## D. Đã đóng vào công cụ 12/10/2026

| Công cụ | Thay đổi |
|---|---|
| MCP `emu_lint_chu` (mới) + `mcp-dpa\emu\soi_chu.py` | Soi tương phản chữ trên ẢNH màn đang chạy theo hộp từng phần tử; bỏ phần tử đang ẩn theo bit thật; trả danh sách hộp < 3 : 1 + tờ ghép. Dùng cho ảnh đã chụp: `python emu\soi_chu.py <ảnh> <file.dpa> <màn>` |
| MCP `emu_start` | Thêm `dang_nhap`, `o_dang_nhap` (mặc định `$955`), `cho_s`; không truyền thì kết quả có dòng nhắc |
| MCP `dpa_lua_check` | Biên dịch thật bằng lupa (`bien_dich`); `canh_bao`: `os.date`, `pcall` trần, ghi EM không chặn, vòng ghi ≥ 30 ô EM |
| Kit `ui_kit_v28.them_icon` | Thiếu mẫu ảnh 2:52 thì tự dùng đèn hai trạng thái cùng ảnh |
| `ui_zoom.py` | Z44 gợi ý đồ thị · Z45 chớp icon cảnh báo · Z46 chữ trên nút Start · Z46b số mã trắng · Z47 công tắc V7 · `VONG_TOM_TAT` · mỗi bước tự đếm phần tử, sai số lượng thì `LoiKit` |
| Bài thử thường trực (AP4) | `chay_bai_thu.py` (tự chạy lại), `soi_ban_dung_emu.py` (30 mục, 5 trạng thái), `thu_lua_vong.py` |
| Bàn thử | `rang-that\kiem_ban_thu.py` (chỉ đọc) |
| Test mcp-dpa | `test_soi_chu.py` 8 ca (ảnh tự vẽ: tối trên đỏ phải báo; đường kẻ, phần tử ẩn không báo; Lua). `test_all` 178/178, `test_v7` 15/15 |
| Web 6081 | `tep_tuan.py` (log mỗi tuần một file), `kiem\thu_tay\` (kịch bản trình duyệt + `bat_web_thu.py`) |

Chưa đóng (cần làm khi có dịp): K2, K3 trong `dpa_writer`; `IF coil` trong trình dịch macro; lint "mặt đổi màu → liệt kê chữ
đè lên" ngay lúc dựng (hiện chỉ bắt ở bước soi trên máy mô phỏng).

## E. Bài học khi lên PANEL THẬT (12/10/2026 sáng, bản LO68 -> LO69)

1. **Ảnh VNC của panel có thể là khung CŨ từng mảng.** Giữ một kết nối VNC rồi `captureScreen` nhiều lần: vùng nhỏ đổi nhanh
   (icon chớp 0,5 s) trả về ô 16 px cũ lẫn mới -> thấy "icon cụt còn một vạch đáy", tưởng panel vẽ sai, suýt sửa thiết kế.
   **Luật: mỗi ảnh dùng để KẾT LUẬN phải chụp bằng kết nối VNC MỚI** (`api.connect` -> `captureScreen` -> `disconnect`), và đọc
   ô điều khiển (`$817`…) ngay trước + sau ảnh để biết pha.
2. **Máy mô phỏng không tạo được tổ hợp tín hiệu "lạ" của máy thật.** Đèn "có lửa" vẽ nền đỏ nhạt (giả định ô lệnh gas đang
   bật); bàn thử có lửa mà lệnh gas tắt -> ô vuông hồng lạc trên ô trắng. **Luật: ảnh đè lên phần tử đổi nền KHÔNG được mang
   nền riêng** — dùng hình bo góc gốc Delta (10.2) + đèn chữ trong suốt, hoặc soi đủ mọi tổ hợp bit (2 × 2) trước khi nạp.
3. **Link Modbus Slave không có bit-trong-word** (`{Link2}1@W40002.0` bị từ chối): ẩn / hiện theo tín hiệu board thì dùng ô
   gương nội bộ (`$820` = W40060 do macro chép).
4. **Tín hiệu an toàn (có lửa / không lửa) phải có CHỮ** + mặt đổi cả viên, không chỉ icon 20 px (chủ máy 12/10) — Z48
   `ui_zoom.bao_lua`.
5. Nạp panel qua USB bằng `nap_panel.py mo` + `tai` mất ~2 phút kể cả biên dịch; kiểm xong bằng `kiem_ban_thu.py` ($819 = 820,
   "Lua khởi động" tăng 1). Đóng DIAScreen: `dia_compile.close_no_save(pid, main, print)`.
6. **Chọn ô $ trống: phép quét chữ $nnn trong file KHÔNG đủ.** Lệnh macro ghi cả dải chỉ viết ô đầu: `$980 = GETSYSTEMTIME` ghi
   đè $980..$986. Bộ đếm ngược Z51 đặt ở $981..$985 -> trên panel thật ô số hiện ngày giờ (10, 12, 1, 9, 25). **Luật: ô mới
   phải thử trên máy đang chạy — ghi giá trị lạ, chờ 5 giây, đọc lại — trước khi dựng.** Ô đã thử sạch 12/10: $962 $963 $967 $968 $969.
7. **Chữ tiếng Việt dài hơn hộp** không lộ khi máy mô phỏng chạy tiếng Anh ('GasTự động', 'cần bổ su…'): chụp soi phải có lượt
   tiếng Việt; `dpa_lint_text_fit` sau mỗi lần đổi câu chữ.
8. **Hiện trạng thái của board thì phải đọc firmware xem KHI NÀO trạng thái đó có thật.** Đếm ngược tự đóng (Z51) lần đầu đếm cho mọi
   lần lệnh bật; board chỉ bật timer tự đóng trong chuỗi mẻ (`chargeTimerEn` / `dropTimerEn` / `coolStep`), bấm tay lúc rảnh cửa mở
   mãi -> số đếm về 0 mà cửa không đóng = HMI nói sai. Chủ máy bắt được ngay. Tra `grep 'TimerEn = 1'` trước khi vẽ.
9. **Sửa theo toạ độ phải khoá thêm loại phần tử + địa chỉ đọc.** Z49 lần đầu tìm 'chữ tĩnh ở (148, 298, 174, 24)' trên màn 24 / 25
   -> đổi nhầm cỡ chữ dải '100 … 500 °C'; phần tử cần sửa là đèn đọc W40124 trên màn 1. Bộ lọc `_tim` luôn gồm Type + ReadVar + hộp.

## F. Rang trên PANEL + BOARD THẬT (12/10/2026 chiều, LO83 + firmware f43afea — 5 mẻ lưu + 5 mẻ AUTO đạt 10/10)

Kịch bản: `113_HMI/.../thu-nghiem/rang-that/rang_that.py` + `rang_5_ho_so.py <thư mục> [luu|auto|ca_hai] [từ hồ sơ thứ]`.
1. **Lửa THẬT của board = $59 (W40060, chân CH1).** Cột `lua` trong `lo.csv` / `lo.json` của lò ảo `lo_nhiet.py` là lửa MÔ HÌNH
   (tự bật sau `IGN_DELAY` khi relay mở) — KHÔNG phải tín hiệu board. 12/10 tôi báo "có lửa 17:33:55" theo cột đó, thật ra board
   chưa từng có lửa -> 414 đúng 75 s. Theo dõi chờ lửa: đọc `$59` + `$40` (414 = huỷ) + `$998` (giây còn lại trên panel).
2. **Bàn thử: nút lửa chỉ giữ khi gas mở** -> người phải bấm SAU khi board mở gas, trong 75 s (chốt `pclSafety`). Báo người
   NGAY khi `$1 = 1` (gas mở), kèm giờ hạn = giờ mở + 75 s. Đừng "chờ lửa trước rồi mới chạy".
3. **Ô hồ sơ là nút ĐẢO + board không tải lại ô cũ.** Bấm lại đúng ô đang chọn: lúc thì bỏ chọn, lúc (sau mẻ huỷ 414 / dừng) ô
   hiện dấu chọn nhưng 'Chưa nạp', nút Bắt đầu mẻ khoá "Chưa nạp hồ sơ", mã trạng thái đứng ở 102 / 164 / 211 cũ. **Căn cứ đã
   nạp = $118 (W40119) = 1**, không phải mã 102. Không nạp trong 12 s -> chọn ô BÊN CẠNH, chờ 6 s, quay về ô cần.
4. **Nút Bắt đầu mẻ (giữ-xác-nhận) có lúc cần giữ 2,0 s** — 1,2 s hụt 2 lần liền. Hụt thì giữ lại 2,0 s, đọc `$0` để biết ăn chưa.
5. **Nút chế độ Manual/AUTO là nút đảo** — đọc `$925.0` trước, đã AUTO thì không bấm.
6. **Xác nhận cảnh báo ($990 = 0) bị chốt lại ngay** khi board còn giữ mã 401..414 / 417 (macro đồng hồ chốt theo MỨC). Sửa Z54
   `ui_cho_lua.chot_theo_suon` (chốt theo SƯỜN, nhớ mã cũ ở $943) — có trong LO84, chưa nạp 12/10. Không chặn Start mẻ mới.
7. **Mẻ huỷ 414 giữa chừng không phải lỗi máy** khi người chưa bấm lửa — firmware đóng gas đúng 75 s, tắt START, mở khoá HMI.
   Huỷ xong: dừng kịch bản (giết `rang_5_ho_so` / `rang_that` / `lo_nhiet` / `quay_1s`), `ghi 990 0`, chạy lại từ hồ sơ đó.
8. Lò ảo TỰ mở COM3 — không mở cổng trong OTL Toolbox; tắt lò ảo thì BT đứng yên -> đừng Start mẻ tay khi lò ảo đã tắt.

## H. Bước Z55 cấu hình máy (13/10/2026) — bẫy mới

| # | Bẫy | Cách đúng |
|---|---|---|
| H1 | Bản R0 KHÔNG có khoá `AlarmGroup` → `op_alarm_add` / `dpa_alarm_add` của MCP báo "thiếu AlarmGroup" | Tự chép dòng mẫu: từ `\r\nAlarmEnableNNN=` tới hết dòng `AlarmTriggerMinNNN-001=`, `TM._renumber`, đặt `AlarmTriggerMaxNNN-001` = mã (toán tử 2 = bằng) — `ui_cau_hinh.canh_bao` |
| H2 | Bản PHÁT HÀNH thu hẹp bảng Modbus TCP (không có `$M`) → board ảo đọc `$M` qua TCP hỏng, `emu_start(m_profile=…)` ngoại lệ 2 | Bài trọn hệ chạy trên bản BÀN THỬ (`ban_thu_lo.py` = TCP rộng `$M0..$M1023`). Panel thật: board đọc `$M` qua RS485, không phụ thuộc bảng TCP |
| H3 | Nút gạt chép từ `$M53` màn 9 mang `ConFirmWindow=1` → chạm nhanh nhiều công tắc bị hộp "Are you sure?" nuốt | Sau `copy_element` đặt `ConFirmWindow 0` (G10 cùng loại) |
| H4 | `emu_read` ô word trả số CÓ DẤU (36604 đọc ra −28932) | So sánh `& 0xFFFF` |
| H5 | Đổi ngôn ngữ: `$M1535` không ghi được qua TCP (P12) | Ghi byte thấp `W40057` (1 = Việt) hoặc chạm nút Tiếng Việt màn 15 (800, 76) |
| H6 | Công tắc I/O 116 × 56 trang Cài đặt ĐANG TẮT: viền `#A19B97` trên trắng 2,74 : 1 (ảnh `ve_io` qua bước đổi màu V7) — có sẵn từ Z28/Z43, chỉ lộ khi soi công tắc ở trạng thái tắt | Z55 `cong_tac_io_v7` vẽ lại thẳng bằng `DA_VIEN` cho MỌI công tắc cùng cặp ảnh (19 cái) → `emu_lint_chu` 10/10 |
| H7 | Tên ảnh trong kho là số thứ tự (`HMI-OTL-ROASTER00344`), không phải tên tệp vẽ | Tìm theo cặp ảnh của một phần tử chuẩn, không theo tên tệp |
| H8 | `kit.khoi` / `them_chu` mặc định chép mẫu v26 (2:20 / 2:27) đã mất ở R0 → "chưa có khoá RoundRadius" | Như Z42: `K.MAU_THE['khoi']` = tấm nền của màn, `['chu']` = nhãn ô đầu hàng, trả lại sau |
| H9 | Dựng file `.py` / HTML bằng heredoc Python có `\r\n`, `\1` → hỏng (lần này `\1&nbsp;\2` biến số thành ký tự điều khiển) | B1: Write / Edit trực tiếp, không vá chuỗi bằng heredoc |

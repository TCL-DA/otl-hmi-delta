# Sổ lỗi 2 ngày làm .dpa (02–03/10/2026) và luật tốc độ / tiết kiệm token

ĐỌC FILE NÀY TRƯỚC KHI ĐỤNG VÀO .dpa (và [sổ lỗi tuần 05–12/10/2026](so-loi-tuan-0510-1210.md) — panel thật, Lua, bộ áo V7, bài thử). Số liệu quét nhật ký 52 phiên: 4.562 lệnh, 316 lệnh lỗi, 380 lần đọc ảnh.
Lỗi nhiều nhất: 114 Traceback Python · 41 lỗi in tiếng Việt ra console (cp1252) · 22 thiếu file · 21 lỗi cú pháp ·
20 lần DIAScreen sập / hộp thoại · 15 lỗi thoát chuỗi · 15 hết giờ lệnh · 12 lỗi cú pháp Bash · 12 vá chuỗi không khớp.

## A. Lỗi làm hỏng file hoặc kết luận sai

| # | Lỗi đã mắc | Hậu quả | Chặn ở đâu |
|---|---|---|---|
| A1 | Gắn ảnh cho State vốn không có ảnh: khoá ảnh bị nối vào CUỐI khối (sau `PictureAlign`) | DIAScreen báo thiếu kho ảnh `PicBank01`, sập ngẫu nhiên 0xC0000005 khi đóng; mất ~40 phút dò | `dpa_writer.ensure_pic_keys` (đã gắn vào `dpa_el_set_picture`); `dpa_validate` + `ui_guard.py` báo |
| A2 | Bỏ ảnh nhưng để `PIB Name` còn giá trị, tên ảnh rỗng | DIAScreen sập khi đóng | `Kit.no_picture`; `dpa_validate` báo |
| A3 | Khoá màu có số đuôi (`FgFillStopColor0`) ghi chuỗi `#RRGGBB` | 96 khoá rác trong file | `setk` nhận `...Color\d*`; `dpa_validate` báo |
| A4 | Đổi `DotNum` mà quên `GainValue` | Ô hiện "100" thay vì "10.0" | Số hiện = thô × Gain / 10^DotNum; lint X7 so độ lớn |
| A5 | `dpa_set_text` trên đèn/nút nhiều State | Mọi State cùng một chữ | Truyền `state=k` |
| A6 | `dpa_el_delete_where` | Xoá nhầm cả loại phần tử | Xoá theo `nPartsID`, kiểm đếm trước/sau |
| A7 | Sửa `HMI.cin` bằng tay | HMIApp tự thoát (khoá CRC = MTIME gzip) | `dpa_cin.save_cin` |
| A8 | Kết luận "TransEffect làm đảo màu" từ 1 ảnh | Sai: đèn `Twinkles=1` nhấp nháy bằng đảo màu | Chụp nhiều khung + chụp bản gốc rồi mới kết luận |
| A9 | Thêm `UseBMPText=1` theo phỏng đoán | Chữ mất đậm | Không đoán khoá; đổi MỘT thứ mỗi lần thử |
| A10 | Đếm lỗi lint thô (02/10: ~1.941) | Con số thổi phồng, phần lớn là báo nhầm | Lọc cặp loại trừ, gộp vùng chạm, đọc mẫu trước khi báo số |
| A11 | Tin tên nhãn để đoán nghĩa thanh ghi (`$M9` "Gas turn-on temp" = 150) | Firmware coi là khoảng lùi: máy ảo đứng im | Đối chiếu firmware trước khi đặt giá trị |
| A12 | Bản vá chiều khoá B2/B6 theo ghi chú | Sai chiều (1 = KHOÁ) | Đo bằng `emu_probe_interlock` |
| A13 | Ghi số liệu vào tài liệu chưa đếm lại (61 thay vì 56) | Báo cáo sai | Đếm bằng lệnh trước khi ghi con số |
| A14 | Lint X6 đo từng nút riêng; khoá `GoToScreen` ở cin khác tên | Báo nhầm vùng chạm nhỏ | Đã gộp nút liền nhau cùng hành động |

## B. Lỗi làm mất thời gian

| # | Lỗi | Cách làm đúng |
|---|---|---|
| B1 | Python trong heredoc Bash có `\\r\\n`, đường dẫn Windows, dấu `'` | Ghi script ra file bằng Write rồi chạy. Sau khi vá bằng script: `ast.parse` file đích |
| B2 | In tiếng Việt ra console (41 lần lỗi cp1252) | Luôn `PYTHONIOENCODING=utf-8`; script tự `sys.stdout.reconfigure(encoding="utf-8")` |
| B3 | Mỗi thao tác ghi quét lại cả file (83 ms): màn 217 phần tử mất hơn 3 phút, lệnh hết giờ 120 s | Phiên sửa trong bộ nhớ (`Kit`, xem [UI kit](dong-bo-giao-dien-ui-kit.md)): 36 giây |
| B4 | Dò lỗi sập bằng cách thử từng phần khi lỗi KHÔNG cố định | Chạy lại đúng file đó 2–3 lần trước; lỗi lúc có lúc không thì tìm khác biệt cấu trúc so với bản không lỗi |
| B5 | `| tail` che lỗi script phía trước | Xem mã thoát; không nối lệnh sau bằng `;` khi lệnh trước có thể lỗi |
| B6 | Sau `layer()` / xoá phần tử vẫn dùng chỉ số cũ | Tra theo `nPartsID` hoặc theo chữ |
| B7 | Chụp popup khi nó chưa kịp mở | So ảnh với màn nền, chưa khác thì thử lại (`ui_shots.py` đã làm) |
| B8 | Kết nối Modbus TCP tới HMIApp bị đóng sau ~40 s nghỉ | `TcpMaster` tự nối lại |
| B9 | `import dpa_writer` trước khi thêm đường dẫn | Nạp `ui_kit` / `server` trước |
| B10 | Tạo thư mục trùng số thứ tự trong `112_Quanly` | Đọc quy ước thư mục trước khi tạo |
| B11 | Dùng SendKeys / chuột thật | Cấm. Chỉ PostMessage / BM_CLICK tới đúng cửa sổ |
| B12 | Người dùng tự bấm trên cửa sổ mô phỏng khi AI đang chạy | Chụp màn trước mỗi lần chạm; đừng giả định HMI đang ở màn mình để lại |

## C. Luật tốc độ và tiết kiệm token

1. **Kiểm cấu trúc trước, biên dịch sau.** `dpa_validate` (mili giây) bắt A1–A3 trước khi tốn 30 giây mở DIAScreen.
2. **Một lệnh cho cả chuỗi:** dựng → guard → biên dịch → lint EN + VI → chụp. Mẫu: `ui_shots.py`.
3. **Ảnh: ghép tờ, cắt vùng.** 380 lần đọc ảnh trong 2 ngày. Ghép 4–6 màn vào một tờ; chỉ cắt vùng cần soi; không mở lại ảnh đã xem.
4. **Không liệt kê thả cửa.** `dpa_find_key ".*"`, `dpa_elements` cả màn, `dpa_macros`, `dpa_tools_catalog` trả 30–50 nghìn ký tự mỗi lần. Lọc theo vùng / loại / chữ; đặt `limit` nhỏ; máy chủ MCP tự cắt kết quả dài và lưu bản đủ ra file.
5. **Log gọn.** In dòng tóm tắt; lọc dòng lặp; không bật chế độ chi tiết của trình biên dịch (một lần sập in hàng trăm dòng giống nhau).
6. **Dựng lại từ nguồn bằng script**, không sửa tay nhiều bước. Script nhận biến môi trường để bỏ từng phần khi dò lỗi.
7. **Việc chạy lâu để nền + chờ theo điều kiện** (vòng `until` tìm chuỗi trong log), không ngủ mò.
8. **Đo rồi mới tối ưu:** `cProfile` 1 lần cho biết đúng hàm chậm (`sections` → `_protected`).
9. **Đọc tiền lệ trước:** file này, [UI kit](dong-bo-giao-dien-ui-kit.md), [mô phỏng HMIApp](mo-phong-hmiapp.md). Đừng dò lại thứ đã đo.
10. **Mô phỏng:** giữ một tiến trình sống (`emu\emu_server.py` + `ec.py`) thay vì bật / tắt cho mỗi lần chụp.

## D. Đã đóng vào công cụ (03/10/2026) — không cần nhớ, công cụ tự chặn

| Công cụ | Thay đổi |
|---|---|
| `dpa_writer.save()` (mọi lệnh ghi của MCP) | Tự đổi màu `#RRGGBB` sang COLORREF; TỪ CHỐI ghi khi có khoá ảnh sau `PictureAlign`, `PIB Name` không tên ảnh, trùng `nPartsID` |
| `dpa_validate` | Báo thêm 4 dạng lỗi trên (`style_errors`). Các bản cũ v13–v25 của OTL-30A dính lỗi màu chuỗi là lỗi thật, không phải báo nhầm; v26 và v27 sạch |
| `dpa_build` | Kiểm cấu trúc trước khi mở DIAScreen; trả `sap_khi_dong`, `canh_bao_kho_anh`; mỗi hộp thoại chỉ ghi log một lần; tự dọn DIAScreen sau khi sập |
| `dpa_el_set_picture` | Đặt khoá ảnh đúng vị trí (`ensure_pic_keys`) |
| `dpa_set_text` | Thêm `state` |
| `dpa_exact_lint` X6 | Gộp nút liền nhau cùng địa chỉ ghi hoặc cùng màn đích |
| Máy chủ MCP `dpa` | Kết quả quá 20.000 ký tự tự cắt, lưu bản đủ ra file (`ban_du`); cần nguyên thì `day_du=true` |
| `dpa_writer.sections` | Quét nhanh gấp 3 (80 → 26 ms), kết quả giống hệt trên 14 file. Một thao tác ghi MCP (`set_prop/state/text`) còn 16–23 ms |
| `emu` | `emu_server.py` + `ec.py` giữ mô phỏng sống; `TcpMaster` tự nối lại; `dia_compile_check.py` |
| Test | `test_v7.py` (15 mục), `test_cau_truc.py` (3 dạng hỏng cố ý phải bị bắt) |
| Soát lại sau này | `mcp-dpa\quet_phien.py <thư mục projects> <từ ngày> <ra.json>`: đếm lệnh lỗi theo loại + kết quả dài nhất từ nhật ký phiên Claude |

### Đóng thêm 07/10/2026 (đo khi làm đồ thị panel OTL-30A)

| Công cụ | Thay đổi |
|---|---|
| `dpa_build` / `emu/dia_compile.py` | **Biên dịch hỏng bắt trong ~30 s** (cũ: chờ hết 420 s rồi để DIAScreen mở chặn lần dịch sau). Hai tín hiệu: hộp "Find n error(s)!" với n > 0, hoặc DIAScreen đứng yên CPU ≥ 12 s mà không có HMI.cin. Đọc nguyên văn ô Output (danh sách của tiến trình 32-bit, đọc chéo tiến trình), chụp ảnh `_loi_bien_dich.png`, tự đóng DIAScreen bấm No. Trả `loi_bien_dich`, `output_cuoi`, `anh` |
| `dpa_writer.structure_errors` | Luật `history_errors`: `DataClearVarNN` phải là địa chỉ BIT — chặn trong mili giây, khỏi mở DIAScreen |
| `dpa_writer.save()` | Chỉ chặn lỗi cấu trúc **do lần sửa gây ra**; lỗi có sẵn trong file nguồn vẫn cho ghi và báo ở `loi_co_san_trong_nguon` (trước đây file nguồn trùng `nPartsID` làm MỌI lệnh ghi lên file đó bị từ chối) |
| Nhóm mới `t_trend.py` | `dpa_trend_get`, `dpa_trend_set` (đồ thị 9.1: kênh, màu vẽ thật, lưới, thu phóng, bộ ghi History) |
| Test | `test_history_regressions.py` 7 ca, `test_trend.py` 3 ca (trùng byte bản đã chạy panel), `test_mcp_regressions.py` viết lại theo cách cắt kết quả hiện hành; `test_all` 178/178 |

### Đóng thêm 14/10/2026 (nạp HMI máy điện qua dây mạng — làm tay mất ~40 phút)

| Công cụ | Thay đổi |
|---|---|
| Mới `emu/dia_download.py` + MCP `dpa_nap_panel_mang` + `nap_panel.py mang` | Một lệnh: kiểm `DOPSoft.ini` (chỉ đọc) → bản sao → Ethernet (Environment 50086) → Download → biên dịch (lỗi thì đọc hết Output) → HMI Selection (Qt, UI Automation + PostMessage chuột vào hwnd Qt) → Start transfer → chờ cổng 502 mất/có lại → đóng không lưu. Thử khô 38 s |
| `dia_compile.output_messages` | Đọc HẾT bảng Output (cũ 400 dòng đầu; OTL-30A có ~2 700 dòng, dòng lỗi ở cuối → báo lỗi rỗng) |
| `nap_panel.py mo` | Nhịp chờ 3 s → 1 s |

## F. Sổ lỗi 13–14/10/2026 (đã mắc thật)

| # | Lỗi | Hậu quả | Luật |
|---|---|---|---|
| F1 | **Sửa tay `DOPSoft.ini`** (`CommInterface` 1/2/3) để đoán đường nạp | DIAScreen ghi lệch cả file khi thoát (`HMIPackagesInfoFileName`, `Language`, `SkinPath`, `Compress`) → MỌI biên dịch báo `Memory calculation failed (file (CIN) access error)`; chủ máy chờ ~30 phút | ⛔ Không đụng file đó. Đường nạp chọn ở hộp Environment (50086). Lỡ rồi: đóng DIAScreen, chép bản ini sạch (giữ CRLF) |
| F2 | `sed -i` trên file CRLF bằng Git Bash | Mất CRLF | Sửa file Windows bằng Python `newline=''` / Edit |
| F3 | Gửi `WM_COMMAND 19999` tưởng là cài đường nạp | Mở nhầm "Device Communication" của PROJECT (may mà bấm Cancel) | Tra ID trong XML ribbon (`<NAME>ID_…</NAME><VALUE>`) và đọc tên hộp trước khi bấm gì |
| F4 | Gửi Download khi hộp Environment còn mở | Hai hộp chồng nhau, DIAScreen treo | Mỗi bước chờ hộp trước đóng hẳn |
| F5 | Ảnh `PrintWindow` của DIAScreen không có thanh trạng thái ('Download:…') | Không biết đường nạp | `ImageGrab` cả màn rồi cắt; hoặc đọc kết quả bằng UIA |
| F6 | Hộp HMI Selection (Qt): `SetValue`, Legacy `Select` chỉ tô màu | "Please select a HMI" | Bật Automatic search + PostMessage nhấn chuột vào hwnd Qt — đã đóng vào `dia_download` |
| F7 | Ô số biến thể mượn `GainValue` 0,1; nhãn 'Heat' xuống dòng; 'Chamber' che số | 245,6 hiện '4.5' / '24.5' | Soi giả lập ở CẢ hai ngôn ngữ, ghi giá trị thật (W40097 = 2456) trước khi báo xong |
| F8 | Kéo khung nền ẢNH, tưởng ảnh giãn theo | Mép nút vẫn ló khi mở bảng Phụ trợ | Đo điểm ảnh mép (bài P4 mới) — vẽ lại ảnh đúng cỡ |
| F9 | Ghi nhầm 'đã có dây phản hồi bếp' từ câu "3 s sau có phản hồi" | Bếp điện chờ lửa 75 s | Phần cứng mơ hồ thì HỎI "có dây tín hiệu không" (sổ lỗi firmware) |

Sửa công cụ MCP xong phải mở phiên Claude Code mới thì máy chủ MCP mới nạp bản mới.

## E. Số đo tham chiếu

| Việc | Thời gian |
|---|---|
| DIAScreen nạp + biên dịch | 13–16 s + 9 s (máy ấm); OTL-30A T-B14 cả quy trình 26 s |
| Biên dịch hỏng → có dòng lỗi + DIAScreen đã đóng | ~30 s (cũ 420 s + phải đóng tay) |
| Nạp panel qua USB (`nap_panel.py mo/tai`) → panel chạy bản mới | ~60 s |
| Nạp panel qua MẠNG một lệnh (`dia_download`): tới lúc thấy panel trong HMI Selection | 38 s (làm tay 14/10: ~40 phút) |
| Nạp THẬT qua mạng một lệnh, tới khi panel khởi động lại xong (14/10, DOP-110WS, bản máy điện) | 125 s (gồm 1 lần DIAScreen tự thoát → tự mở lại) |
| Dựng 22 màn bằng `ui_g2.py` (3.600 thao tác) | 34 s (trước khi có phiên sửa trong bộ nhớ: hơn 3 phút) |
| Lint điểm ảnh 22 màn × 2 ngôn ngữ | vài giây |
| Bật mô phỏng + chụp 1 màn | ~8 s |
| Dựng lại board ảo | 4–60 s |

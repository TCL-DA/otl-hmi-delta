---
name: dopsoft-dpa
description: Tra cứu tài liệu DIAScreen/DOPSoft và đọc, so sánh, sửa project HMI Delta .dpa bằng bộ parser/API/MCP cục bộ của O Tesla.
allowed-tools: Read, Bash, Glob, Grep, Write, Edit, mcp__dpa__*
---

# DOPSoft / DIAScreen — đọc, sửa và kiểm tra .dpa

## Nguồn mã và tài liệu

- Nguồn API/MCP đang dùng: `F:/Project/112_Quanly/mcp-dpa/`. `server.py` là MCP stdio; `dpa_parser.py` đọc, `dpa_writer.py` ghi/render, `dpa_core.py` đăng ký công cụ và dựng mô hình; `t_*.py` là các nhóm công cụ.
- Đây là API Python cục bộ xử lý file, không phải SDK điều khiển GUI do Delta cung cấp. Các khảo sát cũ chưa tìm thấy COM/SDK công khai trên phiên bản đã kiểm; không suy rộng thành không thể tự động hóa mọi phiên bản.
- `scripts/server.py` và `scripts/dpa_parser.py` chỉ chuyển tới nguồn chính trên máy này. Không phát triển bản sao API riêng trong skill.
- Nếu phiên không có MCP `dpa`, dùng Python trực tiếp với `sys.path.insert(0, r'F:/Project/112_Quanly/mcp-dpa')`. Không gọi Claude CLI/API để thay công cụ.
- Danh mục/schema hiện hành: `dpa_tools_catalog` và `tools/list`; không dựa vào số công cụ ghi trong lịch sử.
- Tra manual: [tài liệu và giới hạn phiên bản](references/diascreen/tai-lieu-quanly.md). Tìm bằng `rg` trong `F:/Project/112_Quanly/Manuals/_md/Delta/`, mở PDF gốc khi cần bảng/hình.
- Manual V1.6.1 không phải manual V1.8. Máy từng kiểm dùng DIAScreen 1.8.1.19; kiểm lại phiên bản khi vấn đề phụ thuộc phần mềm.

> **Đọc trước khi làm:** [sổ lỗi 2 ngày + luật tốc độ / tiết kiệm token](references/so-loi-va-luat-toc-do.md) và
> [sổ lỗi tuần 05–12/10/2026](references/so-loi-tuan-0510-1210.md) (panel thật ≠ HMIApp, vùng nhớ board ghi, Lua, bộ áo V7,
> bài thử; 685 lệnh lỗi + 1.531 lần đọc ảnh của tuần). Phần lớn đã được công cụ chặn sẵn — bảng D của mỗi file.

## Chọn đường làm nhanh

| Mục tiêu | Công cụ / tài liệu |
|---|---|
| Model, cấu trúc, màn phụ | `dpa_model(kiem_ky=true)`, `dpa_validate`, `dpa_screens` |
| Thuộc tính, vị trí, chữ, ảnh của đối tượng | `dpa_element_detail`, `dpa_list_elements` |
| Tìm khóa thật | `dpa_find_key` với regex; khi hết giới hạn phải thu hẹp/tăng limit |
| So sánh hai file | `dpa_diff`; không coi đây là kiểm tra toàn bộ hình học/nội dung |
| Soát trình bày | `dpa_soat_nhanh`, rồi kiểm riêng màn có lỗi |
| Nhiều thay đổi | Một `dpa_batch`, ra file mới; một bước lỗi thì không ghi |
| Alarm, địa chỉ, macro, Lua | `dpa_alarms`, `dpa_addresses`, `dpa_macros`, `dpa_lua` |
| Ảnh trong bank | `dpa_pic_list`, `dpa_pic_export`, `dpa_pic_add`, `dpa_el_set_picture` |
| Dữ liệu panel đang chạy | Đọc Modbus theo bảng map của đúng project; xem [HMI trực tuyến](references/hmi-truc-tuyen.md) |
| **Xem/bấm HMI THẬT không cần panel** (runtime Delta + firmware thật) | `emu\dia_compile.py` → `emu\run_system.py`; chạm/chụp/W-B-$M bằng `otl_emu.py` — xem [mô phỏng HMIApp](references/mo-phong-hmiapp.md) |
| Chiều khoá liên động, nút bấm có ăn không | `emu\probe_interlock.py` trên bản biên dịch — đo, đừng suy từ tên khóa |
| **Soát chữ/số/màu CHÍNH XÁC ĐIỂM ẢNH không chụp màn** (tràn, đè, tương phản, chữ đè icon, Gain/DotNum) | MCP `dpa_build` → `dpa_exact_lint` (**chạy cả `lang=0` và `lang=1`**, `value_ranges` dải thật) → `emu_*` xác nhận bằng giá trị thật — luật runtime + mã X1–X10 ở [mô phỏng HMIApp](references/mo-phong-hmiapp.md#soát-chính-xác-điểm-ảnh-không-cần-chụp--dpa_exact-v7-0203102026) |
| Thêm bảng lịch sử 9.2 / nhật ký thao tác 9.5 / phần tử chưa có trong project | `dpa_el_import` từ file mẫu (Delta Example hoặc project cũ) rồi sửa khoá — khoá, mã định dạng, bẫy ở [mô phỏng HMIApp](references/mo-phong-hmiapp.md#bảng-lịch-sử-92--nhật-ký-thao-tác-95--thêm-bằng-el_import-từ-file-mẫu-03102026-v25-otl-30a) |
| $M của bộ mô phỏng nhớ qua tắt/bật (như panel thật) | `emu_start` (m_profile auto) · `emu_state` show/save/reset/list — test dùng `state` riêng |
| **Dọn gọn**: màn không có đường vào, phần tử chết / trùng bị che (đối chiếu firmware) | Sao lưu trước → `dpa_lint_unused_screens` + `dpa_lint_dead_objects` → script ra file mới → so runtime từng điểm ảnh — xem [mô phỏng HMIApp](references/mo-phong-hmiapp.md) |
| **Đồ thị lịch sử 9.1** (kênh, màu vẽ, lưới, thu phóng, mốc rang) + bộ ghi History | `dpa_trend_get` / `dpa_trend_set` — luật panel thật ở [đồ thị lịch sử 9.1](references/do-thi-lich-su-9-1.md) |
| **Biên dịch hỏng** (không ra HMI.cin) | `dpa_build` tự bắt trong ~30 s: trả `loi_bien_dich` nguyên văn ô Output + ảnh, tự đóng DIAScreen không lưu |
| **Chữ có ĐỌC ĐƯỢC không trên màn đang chạy** (chữ đè mặt ảnh, mọi trạng thái) | `emu_start(dang_nhap=…)` → đưa máy vào từng trạng thái → `emu_lint_chu(screen_id)`: đo điểm ảnh, bỏ phần tử ẩn, trả hộp < 3 : 1. Ảnh đã chụp: `python emu\soi_chu.py <ảnh> <dpa> <màn>`. `dpa_lint_contrast` (so khoá màu) KHÔNG thay được |
| **Cả bộ bài thử OTL v28 + soi điểm ảnh, một lệnh** | `python AP4\chay_bai_thu.py <bản biên dịch> <thư mục>` — 9 bài, bài lỗi tự chạy lại một lần; `soi_ban_dung_emu.py` soi 5 trạng thái (rảnh, có mẻ, cảnh báo, bảng mở, thợ) |
| **Kiểm Lua trước khi dựng** | `dpa_lua_check`: biên dịch thật (lupa) + cảnh báo bẫy panel (`os.date`, `pcall`, ghi EM không chặn); logic thẻ nhớ: `AP4	hu_lua_vong.py` |
| **Bàn thử panel + board THẬT** | `rang-that\kiem_ban_thu.py` (chỉ đọc, 5 s) rồi tệp `NAP-CAI-NAY_…_HUONG-DAN.txt` của bản đang chạy — bẫy bàn thử ở [sổ lỗi tuần](references/so-loi-tuan-0510-1210.md) mục P |
| **RANG trên panel + board thật** (AUTO / lưu hồ sơ, có người bấm lửa) | `rang-that\rang_that.py` (đã có chọn ô bên cạnh khi $118 ≠ 1, giữ Start 2,0 s) — 8 luật ở sổ lỗi tuần mục F; tóm tắt ngay dưới "Các bẫy" |
| **NẠP panel THẬT qua dây mạng** (chủ máy đã bảo nạp) | MCP `dpa_nap_panel_mang(path, ip, xac_nhan='NAP')` hoặc `python AP4\nap_panel.py mang <file> [ip]` — một lệnh ~1-2 phút (thử khô 38 s, không có `NAP`/`--thu` thì chỉ dò panel). ⛔ KHÔNG sửa tay `DOPSoft.ini` — xem [sổ lỗi](references/so-loi-va-luat-toc-do.md) mục F. ⛔ Chủ máy (22/11) KHÔNG cho DIAScreen hiện lên màn hình → nạp bằng **`emu\nap_kin.py <file> <ip> [--thu|--nang_fw]`** (đã chạy thật 22/11); panel không thấy trên mạng, panel FW 1.0142 vs DIAScreen 1.9, gói `ScrDownload.exe` nạp ngầm, kho bản biên dịch sẵn → [nạp panel thật](references/nap-panel-that.md) |
| **Đồng bộ giao diện NHIỀU màn** (phong cách, cỡ chữ, vùng chạm) mà không đổi chức năng | Bộ gác `ui_guard.py` + bộ thành phần `ui_kit.py` + chạy theo đợt — quy trình, luật đo được và bẫy ở [đồng bộ giao diện bằng UI kit](references/dong-bo-giao-dien-ui-kit.md) |

Trước khi sửa thuộc tính, mở [bảng tra DIAScreen](references/diascreen/00-bang-tra.md), rồi đúng nhóm đối tượng và [khóa theo loại](references/diascreen/dpa-khoa-theo-loai.md). Không đoán nghĩa khóa.

## Quy trình sửa file

1. Xác định file nguồn, model panel, kích thước màn thật và đối tượng đích. Đọc quy ước thư mục đích; quyền/phạm vi người dùng đã cấp được giữ nguyên, không hỏi lại chỉ vì đường dẫn ngoài kho.
2. Đo thời gian khi tối ưu; phân biệt giải mã nguội, cache và dựng mô hình. Không áp dụng số đo cũ cho mọi file.
3. Gộp các thao tác liên quan vào `dpa_batch(path, out=<file mới>, steps=[...])`. `sid` là ID màn trong các bước batch.
4. Đọc lại file đã ghi: `dpa_validate` phải `ok:true`. `repack_identical` là kiểm tra khứ hồi từng byte, không chứng minh giao diện đúng; khác byte có thể do cách đóng gói nguồn khác.
5. So `dpa_diff` và các thuộc tính cụ thể với yêu cầu. Thay đổi bố cục phải kiểm nội bộ bằng preview; chỉ giao ảnh/video khi người dùng yêu cầu.
6. Trước nạp panel cần kiểm bằng DIAScreen/Compile phù hợp. Không nạp thiết bị hoặc điều khiển máy thật chỉ vì tác vụ cho phép sửa file.

Không ghi đè `.dpa` nguồn. Giữ bản gốc và bản dịch. Tài liệu/comment mới viết tiếng Việt có dấu, UTF-8; identifiers giữ nguyên.

## Các bẫy cần nhớ

- File là payload nhị phân có chuỗi và macro theo độ dài, không phải INI thuần. Regex thô có thể nhận section/khóa giả trong macro, XML hoặc ảnh. Dùng parser có bảo vệ vùng nhị phân.
- Không kết luận “không có khóa” chỉ từ một truy vấn trượt. Kiểm giới hạn, regex, section và dump section bằng parser nếu cần.
- Màn phụ có kích thước riêng: đọc `dpa_screens`, `Width/Height`; kích thước panel trong preview không thay thế kích thước màn.
- `CenterSubScreen=1` căn giữa cả hai chiều và bỏ qua `SubScreenX/Y`. Vị trí lệch có thể là chủ ý để không che nút nền.
- Chuỗi nhãn/cảnh báo là UTF-16LE, độ dài tính bằng byte gồm null cuối; macro là định dạng biên dịch riêng. Dùng setter, không thay byte tùy tiện.
- `set_text(en=...)` giữ khe VI; chỉ truyền `vi=` khi thực sự có bản dịch muốn thay.
- Màu Win32 COLORREF: `R | G<<8 | B<<16`. Setter nhận `#RRGGBB` phải chuẩn hóa cả khóa có sẵn và khóa mới; đọc lại giá trị sau ghi.
- `Style=3` là Invisible trong các loại nút đã kiểm; màu mặt nút không thể thay thế việc chọn Style phù hợp. Không đoán `FgFillType` gradient chưa xác minh.
- Dùng cỡ chữ chẵn. Đo chữ bằng font thật, kiểm cả hai ngôn ngữ; không chỉ dựa vào hệ số theo số ký tự.
- `FontAlign`: 33 trái, 34 giữa, 36 phải (giữa dọc). Renderer hiện đã hỗ trợ căn chữ và nhiều dòng, nhưng không mô phỏng đầy đủ Delta.
- Nút mang ảnh: kiểm kích thước ảnh và `PictureStretch` trước resize. Delta không trộn alpha như PIL; dùng màu nền đúng `TransColor` và ảnh trạng thái cùng cỡ.
- Nét chữ nhật mỏng từng không hiện ở 1 px; dùng ít nhất 2 px với trường hợp đã kiểm.
- Thứ tự lớp của preview là gần đúng. `hide_types`/`hide_indices` chỉ dùng để chẩn đoán, không phải bằng chứng màn thật không bị che.
- Bản sao giống hệt: thường giữ index lớn nhất để tránh bản còn lại bị nền che; phải kiểm kết quả hình ảnh, không tự xóa theo heuristic.
- Màn sinh đôi phải đối chiếu cả cặp; giữ khác biệt địa chỉ PLC.
- Gắn ảnh cho State vốn không có ảnh: khoá ảnh phải nằm trước `PictureAlign` (`dpa_writer.ensure_pic_keys`, đã có trong `dpa_el_set_picture`). Nối cuối khối làm DIAScreen báo thiếu kho ảnh `PicBank01` và sập ngẫu nhiên khi đóng.
- Viền hình 10.2 vẽ bằng `FontColor` của State. Khoá màu có số đuôi (`FgFillStopColor0`) cũng phải là COLORREF.
- `dpa_set_text` không truyền `state` thì mọi State nhận cùng chữ; đèn/nút mỗi State một chữ phải truyền `state`.
- Đèn `Twinkles=1` nhấp nháy bằng đảo màu: ảnh chụp một khung có thể trúng pha đảo, không phải lỗi màu.
- ⛔ **Panel thật ≠ HMIApp** (đo 07/10/2026 trên DOP-110WS): (1) panel không đọc `{Link2}` cho điều khiển History — chép sang ô `$` bằng macro đồng hồ; (2) **macro đồng hồ chạy ~1,95 lần/giây** — đếm nhịp không phải đếm giây; (3) HMIApp **không có `pcall`** trong Lua, panel có; (4) `os.date` làm máy Lua của panel **sập** (pcall không đỡ). Máy ảo đạt chưa phải panel đạt — xem [đồ thị lịch sử 9.1](references/do-thi-lich-su-9-1.md).
- Đồ thị 9.1: màu vẽ thật là `CurveGradColor<n>`; `MemPos<n>` là số word trong bản ghi History; `DataClearVarNN` phải là bit; thu phóng chỉ theo bội số nguyên, giữ bit ≥ 3 s.
- Lỗi biên dịch của DIAScreen không bật hộp hỏi gì ngoài "Find n error(s)!" và chỉ ghi vào ô Output; đừng chờ đủ thời gian — `dpa_build` đã tự bắt.
- ⛔ **Đổi màu một MẶT (nút, ô, thẻ — nhất là mặt ẢNH) thì phải đổi màu MỌI chữ / đèn / ô số nằm đè lên nó** (12/10/2026: bộ áo V7 để lại 'Gas shuts off' và mã cảnh báo tối trên đỏ suốt 4 bản dựng, 8 bài thử chức năng vẫn đạt). Liệt kê bằng `dpa_el_at`, kiểm bằng `emu_lint_chu` ở từng trạng thái. Ô hiện số chỉ có một màu chữ → nền đổi theo trạng thái thì dùng hai bản ẩn / hiện theo bit.
- ⛔ **Ảnh có mép cong không được đổi màu theo từng điểm ảnh** (nút gạt nhoè): vẽ lại thẳng bằng màu đích. Ảnh mới vẽ bằng hằng màu đích, không bằng token cũ rồi mong bước đổi màu quét tới.
- ⛔ **Panel dùng chung bộ nhớ `W400nn` ≡ `$(nn−1)`; board ghi `$0–$439` và `$600–$810`** — ô nội bộ mới lấy ở vùng trống ghi trong [sổ lỗi tuần](references/so-loi-tuan-0510-1210.md) mục P; coil `{Link2}B…` không dùng được cho đèn / ẩn hiện / khoá trên panel thật.
- ⛔ **Rang trên bàn thử thật (12/10/2026, 10/10 mẻ):** lửa THẬT là `$59` (chân CH1) — cột `lua` của `lo.csv` là lửa giả lập; `$1 = 1` (gas mở) thì báo Thành NGAY kèm giờ hạn = giờ mở + 75 s, quá hạn board báo 414 và huỷ mẻ (máy làm đúng, không phải lỗi). Đã nạp hồ sơ = `$118 = 1` (không phải mã 102); ô hồ sơ và nút chế độ là nút ĐẢO → đọc `$925` / `$118` trước khi bấm, nạp hụt thì chọn ô bên cạnh rồi quay về. Khôi phục sau 414: dừng kịch bản → `ghi 990 0` → chạy lại.
- ⛔ **Biến thể HMI sinh bằng script** (máy điện 14/10/2026): ô số mượn từ ô cũ mang theo `GainValue` (ô Gas 0,1 → 245,6 hiện '24.5'); nhãn dài hơn ('Gas'→'Heat'/'Nhiệt') phải nới khung theo `rong_chu` cả hai ngôn ngữ; đổi một chữ thì đổi CẢ LOẠI (≈40 nhãn 'gas' ở Cài đặt / thẻ giải thích / câu Auto); so `dpa_lint_text_fit` với bản gốc, chỉ xét dòng MỚI. Bản giao đóng ghi Modbus TCP → soi giả lập bằng bản bàn thử (`ban_thu_lo.py`).
- ⛔ **Nền là ẢNH (`PictureStretch=0`) không giãn khi kéo khung** — ảnh nằm giữa khung, mép thật không đổi (bảng Phụ trợ LO98: mép nút vẫn ló). Vẽ lại ảnh đúng cỡ khung.
- ⛔ **Nhãn ngôn ngữ khe 2–6 (24/11/2026):** MCP `set_text` chỉ ghi `en`/`vi`. `dpa_set_state` với khoá `wTextLen2..6` ghi chữ vào **Ô ĐỘ DÀI**
  → chữ cũ thành khoá rác, nhãn hỏng mà `dpa_validate` VẪN ok (repack_identical). Ghi bằng `dpa_writer.setstr(state, "wTextLenN", chu)` trong
  script Python (`sys.path` = `F:\Project\112_Quanly\mcp-dpa`) rồi `dpa_element_detail` đọc lại TỪNG khe. Kiểm tràn thẻ ở ngôn ngữ dài nhất
  (Filipino "Balbula ng hopper" tràn thẻ 132 px → dùng thuật ngữ Anh như file vẫn làm).
- Chép nút/thẻ có ảnh mang icon riêng (Hút liệu) cho chức năng mới → vẽ lại icon bằng PIL trên chính ảnh thẻ (giữ khung + công tắc), thêm vào bank.
- Dời bố cục thì sửa luôn TOẠ ĐỘ trong bài thử điểm ảnh (`soi_ban_dung_emu.py` S1/S2 cũ báo LOI giả sau Z61).
- "Bài thử chức năng đạt" chưa phải "giao diện đúng": trước khi báo xong phải soi ĐIỂM ẢNH ở các trạng thái ít gặp (đang có mẻ, cảnh báo chờ xác nhận, công nhân, bảng đang mở). Kết luận bằng số; chỉ mở ảnh khi có LOI (ảnh là thứ tốn token nhất của tuần 05–12/10).

## Mạng, editor và kiểm thử đăng nhập

- Cấu hình mạng có thể nằm cả INI và SQLite nhúng `100_SRAM_DATA`. Chỉ sửa INI chưa đủ trong trường hợp đã đo. Đọc đối chiếu cấu hình thực tế; không kết luận file luôn ghi đè hoặc luôn không ghi đè panel.
- Không in các bảng mật khẩu hoặc bí mật khi đọc cấu hình mạng. Tài khoản kiểm thử đã biết, do người dùng cho phép, có thể dùng để kiểm thử đăng nhập; không đồng nhất với dò/tìm thông tin đăng nhập.
- Auto mode Claude Code từng gắn nhầm `Credential Exploration` cho đăng nhập kiểm thử được phép. Báo đúng thao tác và lý do từ chối, không suy rộng thành cấm mọi thao tác nhập mật khẩu; không lách bộ phân loại.
- Map Modbus HMI và link PLC khác nhau. Địa chỉ truyền Modbus thường = số tài liệu − 1. Coil `$2000.0`/`$M200.0` không phải bit `{Link2}1@B6` trên STM32.
- VNC client không hỗ trợ TLS không chứng minh mật khẩu sai. Không tự đổi cấu hình bảo mật panel chỉ để tiện cho client.
- Chỉ một DIAScreen cùng lúc. ⛔ Sửa 02/10/2026: bản 1.8 **CÓ nạp** file truyền qua dòng lệnh (2–4 phút với file 10 MB); kết luận cũ "không nạp" là đo sai vì `GetWindowText` khung chính luôn trơ "DIAScreen" (tiêu đề có tên file do ribbon tự vẽ). Đã nạp ⇔ có cửa sổ con tên dạng "`<số> - <TÊN MÀN>`" (`dia_compile.loaded_window`). Lệnh ribbon gửi bằng `WM_COMMAND` vào đúng hwnd: `ID_COMPILE=50067`, `ID_OFFLINE_EMULATOR=50071` — không cần phím/chuột.
- Mở project/Compile/Download cần xác nhận kết quả thật. Các thao tác phím ở tiến trình nền từng đi nhầm ứng dụng; không dùng chúng làm đường tự động hóa tin cậy.

## Chi tiết theo nhu cầu

- [Lịch sử lỗi và số đo trước đợt cải tiến 02/10/2026](references/lich-su-loi-20261002.md): tư liệu lịch sử, có hướng dẫn đã bị thay thế; entrypoint này ưu tiên khi mâu thuẫn.
- [Danh mục công cụ](references/cong-cu.md), [lịch sử](references/lich-su.md), [chi tiết định dạng](references/chi-tiet-ky-thuat.md).
- [Phong cách HMI](references/phong-cach-hmi-delta.md), [quy trình bố cục](references/quy-trinh-lam-viec-sang.md): đọc khi thiết kế; chữ đổi ngôn ngữ giữ là phần tử Delta, không đặt trong ảnh.
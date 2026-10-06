# NHẬT KÝ — HMI OTL-30A v28 (chuẩn Đức)

Quy ước: chỉ **thêm** dòng mới, không xoá hay sửa dòng cũ. Giờ lấy theo đồng hồ máy; "~" là giờ ước theo thứ tự tin nhắn, còn lại lấy từ giờ ghi file. Mẫu dòng: `00_HO-SO-CHUAN-BI.md` §8.

## Trạng thái hiện tại

| | |
|---|---|
| Giai đoạn | **CHUẨN BỊ — XONG (Rev 1).** Chưa thi công. |
| Cho phép thi công | **KHÔNG** — chờ lệnh "làm" của chủ máy (`trang-thai.json`: `cho_phep_thi_cong=false`) |
| Quyết định chờ | D1–D11 (`00_HO-SO-CHUAN-BI.md` §4). AP0 không cần quyết định, chỉ cần lệnh. |
| File thật bị sửa | **Không có.** v26 `7351ef51…` và v27 `801db537…` giữ nguyên mã băm |
| Bản hiện hành | **Rev 2** (03/10 23:48) — đã tham khảo Codex. Xem mục "Phiên 03/10/2026 (tiếp)" và "Mốc gốc (Rev 2)". Quyết định chờ: D1–D17. |

---

## Phiên 03/10/2026 — phân tích, thử khả thi, lập hồ sơ

| Giờ | Lệnh / việc | Chi tiết | Kết quả | Bằng chứng |
|---|---|---|---|---|
| trước 22:26 | **L1** "dùng kỹ năng UI/UX phân tích kỹ phong cách icon, và nguyên lý của giao diện này, so sánh với giao diện dpa của mình" | Xem 11 ảnh tham chiếu + 4 màn v27 | Trả lời sơ bộ trong chat | — |
| ~22:26 | **L2** "kỹ hơn đi" | Nạp skill UI/UX Pro Max; chạy `--design-system` (HMI công nghiệp, mật độ 8) và `--domain ux/typography/color/style/chart`. Quét cỡ ảnh: 49 ảnh tham chiếu (16 ảnh 1280×800, còn lại là ảnh cắt hoặc phóng 1,35×); 22 ảnh v27 1024×600 | Xác định thiết kế gốc 1280×800 | `script/ui_scan.py` |
| 22:26–22:35 | Xem đủ 49/49 ảnh tham chiếu và 22/22 màn v27 | Nhận ra **WinCC Unified**: Report control, Parameter set control, "Incoming/Outgoing", `C:\Users\Public\Profile`; người vận hành "Nguyễn Hữu Sáng" | Phụ lục A §A.1 | — |
| 22:31 | Đo định lượng | Màu, tương phản WCAG (đo theo phân vị độ sáng để tránh ánh màu ClearType), cỡ chữ, độ dày nét icon, độ phủ mực, lưới | Phụ lục A §A.2–A.5 | `script/ui_measure.py`, `ui_measure2.py` |
| 22:33 | Bảng icon phóng to | Sáng 15 icon, v27 10 icon | — | `bang-chung/icon_*.png` |
| ~22:36 | **L3** "xác định kỹ lưỡng bên Sáng có bao nhiêu kỹ năng mà bên delta làm đc (cố gắng làm ở cấp độ binary, phân tích app ở cấp độ binary)" | — | — | — |
| 22:38 | Mổ `HMIApp.exe` (dòng 100) | Bảng import (24 DLL), 820 lớp RTTI, 5.956 khoá chuỗi, tham số tại chỗ gọi `setRenderHint`, `drawRoundedRect`, `setOpacity`, `QPen`, `drawArc/Pie`, `convertToFormat`… | Phụ lục B §B.3–B.5 | `script/bin_hmiapp.py` |
| 22:40 | Thống kê khoá hiển thị | v27 so với 3 project mẫu Delta | v27 tắt `antialiasing` (225 khung), `SmoothFont` (393 chữ), `ElementSmoothFont` | `script/dpa_feature_stats.py` |
| 22:43–22:44 | **Thử T1** (bản sao v27) | DIAScreen biên dịch 7 s; HMIApp chạy, state `thu-hieu-ung` (fresh) | Bo góc mịn ✓ · chữ tĩnh 2 → 46 màu ✓ · trong suốt trộn đúng ✓ · xoay 90° ✓ (bị cắt khung) · bóng ✓ · lộ ô màu sau nhãn | `bang-chung/T1_*.png`, `script/build_thu_hieu_ung.py` |
| ~22:45 | **L4** "lập kế hoạch chi tiết trước khi làm, nhớ là chuẩn Đức" | — | — | — |
| 22:47 | **L5** "khi thiết kế luôn dùng UI/UX promax để làm" | Lưu quy tắc vào bộ nhớ: `feedback_thiet_ke_dung_ui_ux_pro_max`, `feedback_ke_hoach_chi_tiet_chuan_duc` | — | Bộ nhớ |
| 22:47–22:48 | **Thử T2** | + `FillStyle=0` chữ tĩnh + `ElementSmoothFont=1` | Ô màu vẫn còn (SmoothFont tô kín BgColor) · số/ô nhập/nút/trục mượt (27–41 màu) | `bang-chung/T2_*.png`, `script/build_thu_T2.py` |
| 22:49–22:50 | **Thử T3** | Chỉ `antialiasing` + `ElementSmoothFont`; chữ tĩnh giữ `SmoothFont=0` | Số/nút/trục mượt ✓; chữ tĩnh vẫn 2 màu; không còn ô màu | `bang-chung/T3_*.png`, `script/build_thu_T3.py` |
| ~22:50 | **L6** "làm xong thì chờ lệnh của tôi mới dc phép bắt tay vào nâng cấp nhé" | Tắt mô phỏng (`emu_stop`) | — | — |
| ~22:52 | **L7** "đặt rule, auto mode và manual xài chung màn hình, chỉ đổi trạng thái cho firmware biết, đọc kỹ code firmware để hiểu nguyên lý" | Đọc firmware: `Modbus_Master.h` (đọc W40023, W40022, ghi W40015, trần gas), `Program.h` (`progStatus` ở START/nạp/FCs/xả, SCRNUM 6/12/13, FA_SUC), `AnalogConfig.h` (nguồn điều khiển), `PC_Link.h`, `Define.h`. Đọc HMI: macro nền/đồng hồ, macro START/chế độ, tham chiếu màn 2/3, khoá nút chế độ, so phần tử màn 2 với màn 3 | Phụ lục C. Phát hiện: nút MANUAL/AUTO màn 2 **không khoá**; macro nền khoá START theo số màn (lỗ hổng ở màn 2) | Phụ lục C |
| 23:01 | Lưu quy tắc | `feedback_auto_manual_chung_man_hinh` | — | Bộ nhớ |
| 23:01 | Lập thư mục hồ sơ | Chép 12 ảnh bằng chứng + 8 script | — | `bang-chung/`, `script/` |
| 23:05–23:11 | Viết kế hoạch | `KE-HOACH-v28.md` · Phụ lục A (23:08) · B (23:09) · C (23:11); cập nhật chỉ mục bộ nhớ | Rev 0 (dự thảo) | — |
| ~23:15 | **L8** "tổng hợp hết vô file và log đi để chuẩn bị làm, nhớ là tuân thủ nhé, làm xong 100% rồi mới sửa, chứ cấm vừa làm vừa sửa. khi nào tôi kêu làm thì mới làm" | — | — | — |
| 23:18 | Chốt mốc gốc | Ghi mã băm v26, v27, HMIApp, 5 file firmware, commit `9581e14` | **Phát hiện lệch:** kế hoạch Rev 0 ghi "dựng từ v27", trái quy tắc đã lưu "dựng lại từ v26, không sửa tay v27" | Mục "Mốc gốc" |
| 23:19 | **Hiệu chỉnh Rev 1** (trong giai đoạn chuẩn bị, trước khi chốt) | `KE-HOACH-v28.md`: (1) nguồn dựng = v26 qua `_script/ui_*.py`; (2) mỗi lần dựng đi từ v26, có danh sách đổi chức năng được phép; (3) đầu tài liệu thêm v26; (4) AP2: `ui_guard` v2 có danh sách cho phép R-MOD | — | Mục "Lịch sử bản hồ sơ" |
| 23:20 | Đối chiếu v26 ↔ v27 | 74/74 macro giống hệt; phần tử có địa chỉ màn 1/2/3 trùng 28/57/46 | Phân tích Phụ lục C đúng cho cả nguồn v26 | — |
| 23:21–23:25 | Tổng hợp hồ sơ | `00_HO-SO-CHUAN-BI.md` (điểm vào duy nhất: lệnh, quy trình Q1–Q8, quy tắc TK/DG/KT, sổ quyết định, sổ tay B0 + AP0–AP7, cổng, đặt tên, mẫu nhật ký); `trang-thai.json`; nhật ký này | **Chuẩn bị xong — Rev 1** | Mục "Mốc gốc" |

### Trạng thái môi trường khi đóng phiên

- Không có DIAScreen/HMIApp nào đang chạy (đã `emu_stop` sau T3).
- Bản biên dịch thử còn lại trong `F:\Project\112_Quanly\mcp-dpa\emu\builds\`: `OTL30A-thu-hieu-ung` (22:43), `OTL30A-thu-T2` (22:48), `OTL30A-thu-T3` (22:50). Bộ nhớ $M thử ở state `thu-hieu-ung` — tách khỏi máy thật. Xoá được sau G0, khi có lệnh.
- Ba `.dpa` thử nằm trong scratchpad của phiên (thư mục tạm) — không cần giữ; script dựng lại đã chép vào `script/`.
- **Không file thật nào bị sửa.**

---

## Mốc gốc (Rev 1)

16 ký tự đầu của SHA-256.

| Đối tượng | Mã băm |
|---|---|
| `OTL-30A-AI-1002-v26.dpa` (nguồn chức năng) | `7351ef51786ad029` |
| `OTL-30A-AI-1002-v27.dpa` (hiện trạng) | `801db5371e62a714` |
| `HMIApp.exe` (Emulator/100_Series/100) | `b13ad61ead3f9fec` |
| Firmware `feat/roast-lab-datasource` @ `9581e14` | Commit; có thay đổi chưa commit ở 3 file dưới |
| `include/Modbus_Master.h` (chưa commit) | `f2a323d80a9ae2f1` |
| `include/Program.h` (chưa commit) | `84bf548d8d43b2b7` |
| `include/Define.h` (chưa commit) | `4c10d6b085c27384` |
| `include/AnalogConfig.h` | `23b1655619d049eb` |
| `include/PC_Link.h` | `a261c9daf02770d8` |
| `00_HO-SO-CHUAN-BI.md` | `5a513b702f60dcd6` |
| `KE-HOACH-v28.md` | `055b623ada02f8ec` |
| `PHU-LUC-A_phan-tich-giao-dien-Sang.md` | `ed4a24d9295f641c` |
| `PHU-LUC-B_nang-luc-Delta-binary.md` | `d0cbbf1563d1ffd9` |
| `PHU-LUC-C_che-do-rang-man-chung.md` | `f26965cc3b99614b` |
| `trang-thai.json` | `bc54c4f50260c7c4` |

Bước B0 của mỗi phiên thi công phải so lại các mã băm này. Lệch là dừng.

## Lịch sử bản hồ sơ

| Rev | Giờ | Nội dung | Lý do |
|---|---|---|---|
| 0 | 23:11 | Dự thảo: kế hoạch + 3 phụ lục | Lệnh L4, L7 |
| 1 | 23:25 | Nguồn dựng v26 (4 chỗ sửa); thêm hồ sơ tổng hợp, `trang-thai.json`, nhật ký | Quy tắc DG1 đã lưu; lệnh L8 |
| 2 | 23:48 | Thêm Phụ lục D (ý kiến Codex + khách Ba Lan). KE-HOACH: R-SEM-01…06, R-CUS ×8, R-NAV-06, R-ALM-03, R-QA-04; sửa R-TXT-03, R-COL-05, R-NAV-04, R-MOD-04; AP0b + G0b; T-CURSOR; P16–P18; F11–F12; D12–D17; chuẩn EN ISO 13577-2 / 12100 / 14118 + bảng phiên bản. Hồ sơ tổng hợp: L9–L10, TK9, KT6–KT7, sổ tay AP0b, việc treo F-01/F-03. `trang-thai.json` rev 2 (thêm phát hiện F-01…F-05). | Lệnh L9, L10 |

---

## Phiên 03/10/2026 (tiếp) — tham khảo Codex, lên Rev 2

| Giờ | Lệnh / việc | Chi tiết | Kết quả | Bằng chứng |
|---|---|---|---|---|
| ~23:30 | **L9** "đọc lịch sử codex đi, tham khảo ý kiến của nó" | Quét `~/.codex/sessions` (1.846 phiên; 34 phiên từ 27/09 có chủ đề HMI). Trích 16 phiên bằng `script/codex_trich.py` | Tìm thấy: Codex phản biện chính hội thoại này (22:29–22:34); tác tử con "Curie" đối chiếu firmware; kế hoạch 261003 + reviewer "Russell"; hồ sơ khách Ba Lan 01–04 ("Noether", "Maxwell") | Phụ lục D.1 |
| 23:3x | Tự kiểm các khẳng định firmware của Codex | `Program.h:2316-2351` (autoOff); `MachineStatus.h` (bộ lọc 401–412); `Config.h:610` (AutoEscape); `IOConfig.h` (lệnh vs phản hồi); điểm phát mã 413–421 | **Cả 4 đúng (E2).** Mã 413 BÁO CHÁY bị lọc → F-01 | Phụ lục D.2 (C2–C4, C17) |
| 23:3x | Viết Phụ lục D | 20 ý kiến (C1–C20) + Lastenheft khách Ba Lan + các điểm khác nhau chờ quyết | — | `PHU-LUC-D_y-kien-Codex.md` |
| ~23:40 | **L10** "đọc tiếp cái này đi" | Đọc thêm hồ sơ Codex 03 (B7–B10, A4–A5, từ điển nhãn, đặc tả màn, ma trận trạng thái, phân quyền, cảnh báo, proof con trỏ, đo, trình tự, điểm mở) và 02 (§4, §6–§10). Phiên Codex không ghi thêm sau 23:05 | 15 điểm áp vào v28 (D.6); thêm D17 | Phụ lục D.6 |
| 23:40–23:48 | Cập nhật hồ sơ lên **Rev 2** | Chi tiết ở "Lịch sử bản hồ sơ", dòng Rev 2 | Rev 2 chốt 23:48 | "Mốc gốc (Rev 2)" |

Codex **không được gửi gì**; chỉ đọc lịch sử phiên. Nếu Codex sửa hồ sơ khách Ba Lan sau mốc dưới đây, phải đọc lại trước khi làm AP0b.

## Mốc gốc (Rev 2)

16 ký tự đầu của SHA-256.

| Đối tượng | Mã băm |
|---|---|
| `OTL-30A-AI-1002-v26.dpa` | `7351ef51786ad029` (không đổi) |
| `OTL-30A-AI-1002-v27.dpa` | `801db5371e62a714` (không đổi) |
| `00_HO-SO-CHUAN-BI.md` | `124c356c70d82fb9` |
| `KE-HOACH-v28.md` | `142d4a38a987747d` |
| `PHU-LUC-A_phan-tich-giao-dien-Sang.md` | `ed4a24d9295f641c` (không đổi) |
| `PHU-LUC-B_nang-luc-Delta-binary.md` | `d0cbbf1563d1ffd9` (không đổi) |
| `PHU-LUC-C_che-do-rang-man-chung.md` | `f26965cc3b99614b` (không đổi) |
| `PHU-LUC-D_y-kien-Codex.md` | `bfc8e2c99545340d` |
| `trang-thai.json` | `f970af9112a50b3b` |
| Tham chiếu ngoài (hồ sơ Codex) `01_CoSo_PhanTich_Va_QuyetDinh.md` (22:58) | `cade486dd6964308` |
| Tham chiếu ngoài `02_PhanTich_ThuatToan_Auto.md` (23:05) | `593b0c7ab030936a` |
| Tham chiếu ngoài `03_DacTa_HMI_Va_TuongTac.md` (23:04) | `ee121acde3258246` |
| Tham chiếu ngoài `04_KeHoach_FAT_SAT_Va_PhatHanh.md` (23:03) | `68ddd039676b693d` |
| PDF phản hồi khách `260921_TongHop_PhanHoi_KhachBaLan.pdf` | `7782fc4ab807e616` |

---

## Thi công — chưa bắt đầu

Chỉ ghi khi có lệnh "làm".

| Ngày giờ | Gói.Bước | Việc | Lệnh / script | Vào (hash) | Ra (hash) | Kết quả | Bằng chứng |
|---|---|---|---|---|---|---|---|

## Danh sách phát hiện — KHÔNG sửa trong lúc thi công (Q4)

| PH-xx | Gói.Bước | Mô tả | Mức (chặn / ghi nhận) | Loại lỗi | Bằng chứng | Xử lý ở vòng sửa |
|---|---|---|---|---|---|---|

## Đề nghị thay đổi kế hoạch

| ĐNTĐ-xx | Ngày | Nội dung | Lý do | Phương án | Quyết định chủ máy |
|---|---|---|---|---|---|

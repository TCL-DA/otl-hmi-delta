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
| Bản hiện hành (04/10) | **Rev 3** (04/10 00:41) — đã soát lại theo chuẩn Đức; **20 quyết định D1–D20 đã chốt và được chủ máy duyệt**. Vẫn **chưa thi công**: mỗi gói chờ lệnh "làm <gói>". Xem mục "Phiên 04/10/2026" và "Mốc gốc (Rev 3)". |
| Thi công (04/10, lưu phiên 19:02) | Lệnh L14 "làm hết, làm đi" cho 3 gói. **FW-01:** xong mã + mô phỏng, chưa nạp, chưa commit. **AP0b:** xong, chờ cổng G0b. **AP0:** đã chạy đủ 15 thử nghiệm, **còn nợ 15 biên bản + báo cáo G0** — tiếp tục từ `thu-nghiem\AP0_SO-DO-VA-KET-LUAN.md` mục 0. Chưa gói nào khác được phép. v26 và v27 không đổi mã băm. |
| Thi công (04/10, 19:36) | Lệnh L15 "làm tiếp đi". **AP0: XONG** — 15 biên bản `thu-nghiem\BB_T-*.md`, báo cáo `bao-cao\G0_kha-thi.md`, ĐNTĐ-01…09, PH-34 và PH-35. **Đang dừng ở cổng G0 (AP0) và G0b (AP0b), chờ chủ máy duyệt.** FW-01 vẫn chờ lệnh nạp và commit. Chưa gói nào khác được phép. v26 và v27 không đổi mã băm. |
| Bản hiện hành (04/10, 20:35) | **Rev 4** — lệnh L16 "ok cho phép đó, làm tiếp đi": **cổng G0 đạt**, ĐNTĐ-01…09 duyệt và đã áp vào hồ sơ (83 phép sửa; bộ kiểm đạt 46/46 mục). Xem mục "Mốc gốc (Rev 4)". **Đang dừng ở cổng G0b**; gói kế tiếp (AP1 hoặc AP0-P) chờ lệnh của chủ máy. FW-01 vẫn chờ lệnh nạp và commit. v26 và v27 không đổi mã băm. |
| Thi công (04/10, 22:35) | Lệnh L17: **cổng G0b đạt** ("Duyệt G0b, làm AP1"). **AP1: XONG** — biên bản `thu-nghiem\BB_T-FONT4.md`, 6 mockup `thiet-ke\mockup\`, `tokens.json`, bộ icon, `STYLEGUIDE.md`, `checklist-uiux.md`, báo cáo `bao-cao\G1_thiet-ke.md`; PH-37, PH-38; ĐNTĐ-12…14, ABW-02, ABW-03 và phần mở rộng ABW-01 chờ duyệt. **Đang dừng ở cổng G1, chờ chủ máy duyệt hình.** AP2 trở đi chờ lệnh. FW-01 vẫn chờ lệnh nạp và commit. v26 và v27 không đổi mã băm. |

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
| 3 | 04/10 00:41 | Soát lại Rev 2: 26 điểm (5 nặng, 13 vừa, 8 nhẹ) — `SOAT-KE-HOACH-Rev2.md`. KE-HOACH: sửa R-MOD-01/04/06/07, R-SEM-06, R-COL-01/07, R-TXT-01/04, R-NAV-01/04, R-QA-03; thêm R-SEM-07, R-NAV-07, R-SAF-04, R-SAF-05, R-ALM-04, R-QA-05 (58 → 64 yêu cầu); lưới 5.4 mới (ô chạm 70 px, khe 14 px, dải trạng thái góc phải); gói AP0-P, FW-01, FW-02; mục 7.1 nối hồ sơ Codex 04; ma trận tương thích 7.2; P19–P24 + bảng truy vết 8.1; FMEA thêm cột AP và F13–F17; sổ quyết định D1–D20 đã chốt. Hồ sơ tổng hợp: L11–L13, TK2/TK3/TK6/TK10/TK11, KT8, AP0 15 thử nghiệm, AP0-P, AP0b thêm 6 việc, tiêu chí cổng. Phụ lục C: C.1–C.7. `trang-thai.json` rev 3. | Lệnh L11, L12, L13 |
| 4 | 04/10 20:33 | Sau thử khả thi AP0, cổng G0 đạt: áp ĐNTĐ-01…09. KE-HOACH (38 phép sửa): bảng 51 kỹ thuật thành 34 / 8 / 7 / 2; sửa R-COL-06, R-SEM-07, R-CUS-B8, R-CUS-B9; thêm R-ALM-05 (64 → 65 yêu cầu); thang chữ 5.3 (bỏ cỡ 56, thêm cỡ 64, ghi số đo T-FONT); lưới 5.4 (chừa 40 px cho con trỏ đồ thị); §5.5 icon PNG; §5.6; §6; gói AP3, AP4, AP5; cổng G0; P20, P21; bảng truy vết; D15. Phụ lục B (29 phép): B.4, B.7, B.8, B.9. Hồ sơ tổng hợp (16 phép): L14–L16, B0 bước 3, sổ tay AP0–AP4, mốc gốc, mục lục. `trang-thai.json` rev 4. Không sửa: SOAT, Phụ lục A, C, D, `NGU-NGHIA.md`. | Lệnh L16; ĐNTĐ-01…09 |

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

## Phiên 04/10/2026 — quyết thay chủ máy, soát lại, lên Rev 3

Làm đúng quy trình Q5 cho chính bộ hồ sơ: soát xong 100 % → ghi biên bản → chủ máy duyệt và ra lệnh sửa → sửa một lượt bằng script → kiểm lại toàn bộ.

| Giờ | Lệnh / việc | Chi tiết | Kết quả | Bằng chứng |
|---|---|---|---|---|
| ~00:05 | **L11** "quyết giùm luôn đi, đọc lại kế hoạch 1 lần nữa đi xem có gì bất ổn ko, chuẩn đức" | Kiểm mã băm 8 file hồ sơ, v26, v27, 5 file firmware với mốc gốc Rev 2 | Khớp toàn bộ | Mốc gốc (Rev 2) |
| ~00:10 | Đọc lại hồ sơ | `KE-HOACH-v28.md` (521 dòng), `00_HO-SO-CHUAN-BI.md` (293 dòng), Phụ lục C; trích Phụ lục D; hồ sơ Codex 04 (§9, §10, §15–§19) | 26 điểm | `SOAT-KE-HOACH-Rev2.md` §2 |
| ~00:15 | Đối chiếu firmware (mức E2) | `Modbus_Master.h:14-82, 530-560, 663-679, 739-922`; `Program.h:467-490, 1840-1950, 2314-2358`; tìm `FA_SUC`, `START_BTN_R`, nhịp tim | S-02, S-03, S-05, S-06, S-07 | SOAT §2.1, §2.2 |
| ~00:20 | Tra nguồn chuẩn | VDI/VDE 3850 Blatt 3:2015 §6.2/§6.4/§6.5 + DIN EN ISO 9241-410:2012 (đọc bảng kiểm PDF); DIN EN 60204-1:2026-06; DIN EN ISO 13577-2 | S-01, S-10, S-19, S-23 | SOAT §6 |
| ~00:22 | UI/UX Pro Max `--domain ux`, `color`, `chart` | Skill khuyên ô chạm 44 px / khe 8 px (chuẩn điện thoại) → theo TK1, chuẩn máy thắng | Lấy 15 mm / 3 mm | SOAT §2 |
| ~00:25 | **L12** "tiếp đi" | Viết biên bản soát + sổ quyết định D1–D20, **trước khi sửa** hồ sơ | `SOAT-KE-HOACH-Rev2.md` | — |
| ~00:33 | **L13** "bắt tay vào sửa đi, duyệt" | Chủ máy duyệt biên bản và 20 quyết định; ra lệnh sửa **hồ sơ**. Không phải lệnh thi công gói nào (Q1) | Bắt đầu vòng sửa | — |
| 00:34–00:38 | Vòng sửa | Sao lưu Rev 2 vào `luu-tru\Rev2\` (mã băm khớp mốc gốc Rev 2). `sua_rev3_kehoach.py`: 50 phép sửa. `sua_rev3_hoso_plc.py`: 38 phép (00) + 16 phép (Phụ lục C). Mỗi phép sửa phải khớp đúng một vị trí | Rev 3 | `script\` |
| 00:39 | Kiểm lại lần 1 — `kiem_rev3.py` (28 mục) | 1 lỗi: P09 thiếu R-CUS-B7. Bộ kiểm còn cho thấy D13 "lùi về cỡ 40" trượt ngưỡng: cỡ 40 chỉ đạt 14,2′ ở 1,5 m | 2 điểm phải sửa — do chính vòng sửa đưa vào | — |
| 00:40–00:41 | Sửa bổ sung + kiểm lại | `sua_rev3_bo_sung.py` (7 phép), `sua_rev3_bo_sung2.py` (11 phép: chữ còn sót theo cách nói Rev 2) | **Đạt toàn bộ 28 mục** | `kiem_rev3.py` |

Không mở DIAScreen/HMIApp, không tạo bản dựng thử, không sửa firmware. v26, v27, HMIApp và 10 file firmware giữ nguyên mã băm.

**Việc Claude tự bắt lỗi mình trong phiên:** quyết định D13 ban đầu cho lùi BT về cỡ 40. Bộ kiểm tính góc nhìn cho thấy cỡ 40 không đạt 16′ ở 1,5 m, nên D13 đổi thành "không hạ BT; nới ô BT và hạ ET".

## Mốc gốc (Rev 3)

16 ký tự đầu của SHA-256. Tính bằng `script\ghi_nhat_ky_rev3.py`.

| Đối tượng | Mã băm |
|---|---|
| `OTL-30A-AI-1002-v26.dpa` | `7351ef51786ad029` (không đổi) |
| `OTL-30A-AI-1002-v27.dpa` | `801db5371e62a714` (không đổi) |
| `00_HO-SO-CHUAN-BI.md` | `cc46bd460d8bf64f` |
| `KE-HOACH-v28.md` | `749c5ee10e529603` |
| `SOAT-KE-HOACH-Rev2.md` | `ff7e9786f3770d54` (mới ở Rev 3) |
| `PHU-LUC-A_phan-tich-giao-dien-Sang.md` | `ed4a24d9295f641c` (không đổi) |
| `PHU-LUC-B_nang-luc-Delta-binary.md` | `d0cbbf1563d1ffd9` (không đổi) |
| `PHU-LUC-C_che-do-rang-man-chung.md` | `2c94e2e52171734f` |
| `PHU-LUC-D_y-kien-Codex.md` | `bfc8e2c99545340d` (không đổi) |
| `trang-thai.json` | `93eee51bfdc3e6e4` |
| Firmware `include/Modbus_Master.h` | `f2a323d80a9ae2f1` (không đổi) |
| Firmware `include/Program.h` | `84bf548d8d43b2b7` (không đổi) |
| Firmware `include/AnalogConfig.h` | `23b1655619d049eb` (không đổi) |
| Firmware `include/Define.h` | `4c10d6b085c27384` (không đổi) |
| Firmware `include/PC_Link.h` | `a261c9daf02770d8` (không đổi) |
| Firmware `include/MachineStatus.h` | `9dec939794433eb7` (bổ sung vào mốc gốc ở Rev 3) |
| Firmware `include/Config.h` | `ef22d9ed572958a3` (bổ sung vào mốc gốc ở Rev 3) |
| Firmware `include/Preheat.h` | `abe663f66148285e` (bổ sung vào mốc gốc ở Rev 3) |
| Firmware `include/IOConfig.h` | `fa32a2afeda14771` (bổ sung vào mốc gốc ở Rev 3) |
| Firmware `include/PC_Link_Map.h` | `e2c6cc0ef5218f98` (bổ sung vào mốc gốc ở Rev 3) |
| `script\rev3_lib.py` | `9a57d5ed4b365201` |
| `script\sua_rev3_kehoach.py` | `9728b2bd14dc859c` |
| `script\sua_rev3_hoso_plc.py` | `4cd719bf146d103c` |
| `script\sua_rev3_bo_sung.py` | `0ff443654c6689f2` |
| `script\sua_rev3_bo_sung2.py` | `588fc95f65b3cbaf` |
| `script\kiem_rev3.py` | `a467515fa010b762` |

Tham chiếu ngoài (hồ sơ Codex 01–04, PDF phản hồi khách): như mốc gốc Rev 2; phiên này chỉ đọc thêm hồ sơ 04.

Bước B0 của mỗi phiên thi công so với **mốc gốc Rev 3**. Lệch là dừng.

---

## Mốc gốc (Rev 4)

16 ký tự đầu của SHA-256, tính lúc chốt Rev 4 (04/10/2026 20:35). Kiểm bằng `script\b0_kiem_moc_goc.py` (20/20 khớp) và `script\kiem_rev4.py` (46/46 mục đạt).

| Đối tượng | Mã băm |
|---|---|
| `OTL-30A-AI-1002-v26.dpa` | `7351ef51786ad029` (không đổi) |
| `OTL-30A-AI-1002-v27.dpa` | `801db5371e62a714` (không đổi) |
| `00_HO-SO-CHUAN-BI.md` | `06e3b4002852a724` (Rev 3: `cc46bd460d8bf64f`) |
| `KE-HOACH-v28.md` | `1ba7341df5bd3d76` (Rev 3: `749c5ee10e529603`) |
| `PHU-LUC-B_nang-luc-Delta-binary.md` | `ffbc62a009e1856e` (Rev 3: `d0cbbf1563d1ffd9`) |
| `SOAT-KE-HOACH-Rev2.md` | `ff7e9786f3770d54` (không đổi) |
| `PHU-LUC-A_phan-tich-giao-dien-Sang.md` | `ed4a24d9295f641c` (không đổi) |
| `PHU-LUC-C_che-do-rang-man-chung.md` | `2c94e2e52171734f` (không đổi) |
| `PHU-LUC-D_y-kien-Codex.md` | `bfc8e2c99545340d` (không đổi) |
| `trang-thai.json` | `a96c70d049776c69` |
| `bao-cao\G0_kha-thi.md` | `3546cebdae3524b1` |
| `thiet-ke\NGU-NGHIA.md` | `329ab978ce314650` (không đổi — chờ cổng G0b; xem PH-36) |
| Firmware, 10 file `include\*.h` | như `trang-thai.json`, mục `moc_goc.firmware` — trạng thái sau FW-01, 10/10 khớp |
| `script\sua_rev4.py` | `ae5d6d8fff88b87f` |
| `script\kiem_rev4.py` | `e9b7b2e38595cf55` |
| `script\rev3_lib.py` | `9a57d5ed4b365201` (không đổi) |
| `luu-tru\Rev3\` | 5 file; 3 file hồ sơ khớp mốc gốc Rev 3 |

Từ Rev 4, bước B0 của mỗi phiên thi công so với **mốc gốc Rev 4**. Lệch là dừng.

---

## Thi công — chưa bắt đầu

Chỉ ghi khi có lệnh "làm".

| Ngày giờ | Gói.Bước | Việc | Lệnh / script | Vào (hash) | Ra (hash) | Kết quả | Bằng chứng |
|---|---|---|---|---|---|---|---|
| 04/10 00:51 | B0.1 | **Lệnh L14 của chủ máy: "làm hết, làm đi"** → hiểu là cả 3 gói vừa đề nghị: FW-01, AP0, AP0b. Không gồm: nạp board/panel thật, commit, AP0-P, AP1 trở đi | `trang-thai.json`: `cho_phep_thi_cong=true`, `goi_duoc_phep=[FW-01, AP0, AP0b]` | — | — | Bắt đầu phiên thi công | `trang-thai.json` |
| 04/10 00:51 | B0.2 | Kiểm mã băm mốc gốc Rev 3 (v26, v27, HMIApp, 10 file firmware, 7 file hồ sơ) | `script\b0_kiem_moc_goc.py FW-01 AP0 AP0b` | — | — | KHỚP toàn bộ; 3 gói được phép | đầu ra script |
| 04/10 00:51 | B0.3 | Đọc `so-loi-va-luat-toc-do.md`, `dong-bo-giao-dien-ui-kit.md`, `mo-phong-hmiapp.md` | Read | — | — | Đã đọc trong phiên | — |
| 04/10 00:51 | B0.4 | Test công cụ `mcp-dpa` | `test_cau_truc.py`, `test_v7.py` | — | — | 3/3 dạng hỏng bị bắt; 15 đạt / 0 hỏng (12 s) | đầu ra test |
| 04/10 00:51 | B0.5 | Kiểm không có DIAScreen/HMIApp/board ảo đang chạy | `Get-Process` | — | — | Không có | — |
| 04/10 01:50 | FW-01.1 | Sao lưu trước khi sửa: 5 file `.h`, bản vá so với `9581e14`, bản build 03/10 | `_backup\261004_FW-01_truoc-khi-sua\` | MachineStatus `9dec9397…` · Define `4c10d6b0…` · Config `ef22d9ed…` | — | Xong; mã băm khớp mốc gốc Rev 3 | thư mục sao lưu |
| 04/10 01:50 | FW-01.2 | Đối chiếu mã firmware ↔ chữ HMI | `script\ma_chu.py` trên v27 | — | — | 290 mã định nghĩa, 100 mã có chỗ phát; HMI có 275 dòng; **thiếu đúng 15 mã: 45–50, 413–421** | đầu ra script |
| 04/10 01:50 | FW-01.3 | Viết test PC trước khi sửa (RED) | `tools\fw_sim\test_stt_queue.py` trên mã cũ | — | — | 7 mục hỏng đúng dự kiến | đầu ra test |
| 04/10 01:50 | FW-01.4 | Sửa `MachineStatus.h` (bộ lọc + hàng đợi ưu tiên), `Define.h` (`enDebug = 0`), `Config.h` (`#ifndef` cờ `$M53` + ghi chú phiên bản) | Edit | như FW-01.1 | MachineStatus `7e5d38a4…` · Define `0b4854c2…` · Config `d0dfb1db…` | Test PC 13/13 đạt (GREEN) | `fw-01\BAO-CAO_FW-01.md` §2 |
| 04/10 01:50 | FW-01.5 | Build 3 bản (mốc gốc dựng lại, FW-01 HMI cũ, FW-01 HMI có `$M53`) | `script\fw01_build2.ps1` (bản `fw01_build.ps1` hỏng vì `2>&1` trong PowerShell 5.1; cây mã đã được trả lại nguyên, có so mã băm) | — | bin `964a5eb3…` (HMI cũ) · `5e715bd0…` (HMI có `$M53`) | Không lỗi. Flash 105.624 B (40,3 %), RAM 35.860 B (73,0 %) | `_backup\…\build\` |
| 04/10 01:50 | FW-01.6 | Board ảo, kịch bản AC (làm nóng, mất lửa, BT tăng vọt) | `script\fw01_thu_board_ao.py … AC` | — | — | Không ra 413/49/50 → phát hiện PH-01 (kiểu làm nóng PID, `Preheat.h` không biên dịch) | `fw-01\board-ao\fw01_AC` |
| 04/10 01:50 | FW-01.7 | Board ảo, kịch bản B (lửa không lên 60 s), mốc gốc và FW-01 | `… B` | — | — | Mốc gốc: 410. FW-01: 410 rồi 414. Lần chạy đầu đứng im vì `$M23` của máy ảo sai thang (PH-08) | `fw-01\board-ao\mocgoc_B`, `fw01_B` |
| 04/10 01:50 | FW-01.8 | Bản HMI thử: v26 + 15 dòng cảnh báo; DIAScreen biên dịch | `thu-nghiem\build_T-ALM15.py`; `dpa_build` | v26 `7351ef51…` | `OTL30A-T-ALM15.dpa` | 290 dòng, validate ok, biên dịch 11 s không sập | `emu\builds\OTL30A-T-ALM15` |
| 04/10 01:50 | FW-01.9 | Đo HMI cần mã đứng bao lâu mới ghi nhận | `thu-nghiem\do_thoi_gian_ghi_nhan.py` trên v27 | — | — | ≤ 1,0 s: không; ≥ 1,2 s: có → thêm luật giữ mã nghiêm trọng 3 s (viết test T12, T13 trước) | `thu-nghiem\T-ALM_thoi-gian-ghi-nhan\` |
| 04/10 01:50 | FW-01.10 | Dựng lại + chạy lại kịch bản B với HMI thử và v27, chụp dòng trạng thái | `fw01_build2.ps1`; `… B` | — | — | Test PC 15/15. HMI thử: 410 rồi 414 (đỏ). v27: giữ 410 như trước, không thụt lùi | `fw-01\board-ao\to_dong-trang-thai_FW-01.png` |
| 04/10 01:50 | FW-01.11 | Hồi quy: rang bình thường 68 s rồi STOP, mốc gốc và FW-01 | `… N` | — | — | Dãy mã giống hệt; B2 = 0 nghỉ / 1 rang / 0 sau STOP; log FW-01 không còn dòng debug | `fw-01\board-ao\mocgoc_N`, `fw01_N` |
| 04/10 01:50 | FW-01.12 | Đóng gói bản ứng viên v3.13.0-rc1 + báo cáo | — | — | `43_Update_CMS_26\041026\` (2 bin, 2 elf, Config.h, README) | **Xong phần mã và mô phỏng. CHƯA nạp, CHƯA commit. Dừng chờ duyệt** | `fw-01\BAO-CAO_FW-01.md` |
| 04/10 06:22 | AP0b.1 | Kiểm kê mọi phần tử có địa chỉ hoặc hành động của HMI v26 | `script\kiem_ke_hmi.py` | v26 `7351ef51…` | `thiet-ke\kiem-ke\phan-tu.csv` `210e0058…` | 597 phần tử trên 22 màn; 132 địa chỉ ghi, 351 địa chỉ đọc | `script\tom_tat_khoa.py` |
| 04/10 06:22 | AP0b.2 | Ghép địa chỉ HMI với tên và chỗ dùng trong firmware | `script\bang_lenh.py` | `phan-tu.csv`; `include\*.h` | `dia-chi.csv` `0b86312d…` | 414 địa chỉ; 4 địa chỉ lệnh chỉ thuộc HMI (W40150, W40152, `$10`, `$777`); W40151 có tên firmware `warnDeleteProfile` nhưng script không bắt được vì tên không có đuôi `_W` | `dia-chi.csv` cột `fw_cho_dung` |
| 04/10 06:22 | AP0b.3 | Từ điển số liệu: mọi ô hiển thị và ô nhập số | `script\tu_dien_so_lieu.py` | v26; `Define.h`; `Modbus_Master.h` | `tu-dien-so-lieu.csv` `40ae4d57…` | 417 ô (81 nhập, 336 hiện); cả 51 ô nhập số đều có min–max | CSV |
| 04/10 06:22 | AP0b.4 | Xuất toàn bộ macro của v26 ra chữ để đọc luật khoá | công cụ `dpa_macro_export_text` | v26 | `kiem-ke\macro-v26.txt` `f76a50a5…` | 77 macro (nền 59 dòng, đồng hồ 143 dòng, 1 macro màn, 1 macro con, còn lại của phần tử) | `macro-v26.txt` |
| 04/10 06:22 | AP0b.5 | Đọc firmware và mở lại từng số dòng định dẫn: `IOConfig.h`, `Program.h` (76–91, 262–335, 455–504, 862–951, 1078–1133, 1655–2400, 2590–2982), `Modbus_Master.h` (20–115, 236–270, 396–420, 484–505, 540–900), `AnalogConfig.h` 244–374, `PC_Link.h` 404–480, `Modbus_Slave.h` 36–60 và 300–344, `RoR_Control.h` 128–167, `Define.h` 676–735 | Read, Grep | cây mã sau FW-01 | — | Bản nháp đầu có 9 chỗ lệch với mã, đã sửa trước khi chốt: cửa mở từ PC/app có tự đóng; mở khay tay ở bản M03 không tự đóng; bước chờ nạp khi `$M23` = 0; luật B3 theo màn; `$M13` không phải mã; không có chỗ kẹp `$M48`; `$M15`, `$M16` không có ô; công tắc `$M53` bản khách có tiêu đề; số ĐNTĐ | `thiet-ke\NGU-NGHIA.md` dòng "Cách kiểm" |
| 04/10 06:22 | AP0b.6 | Chạy lại đối chiếu mã trạng thái ↔ dòng cảnh báo trên v26, v27 và bản thử T-ALM15 | `script\ma_chu.py <file.dpa>` | `MachineStatus.h` `7e5d38a4…` | — | Script vỡ sau FW-01 (hàm `sttIsCritical` chen ngay sau bộ lọc; 3 hằng `STT_QUEUE_LEN`, `STT_FLUSH_MS`, `STT_CRIT_HOLD_MS` bị đếm là mã) → sửa script của hồ sơ (cắt thân hàm bằng đếm ngoặc; loại 3 hằng). Kết quả: 290 mã, 100 có phát, 16 bị chặn có chủ ý, thiếu chữ đúng 15 mã (45–50, 413–421); bản T-ALM15 không còn mã thiếu | `script\ma_chu.py` `df98f052…` |
| 04/10 06:22 | AP0b.7 | Đối chiếu bản HMI đã giao khách và v27 ở các điểm nghi ngờ (ô cân, cân đích, công tắc `$M53`) | `dpa_writer` đọc 3 file | v26, v27, `43_Update_CMS_26\100926\OTL-30H-100926_CMS.dpa` | — | Cả ba bản: ô cân 3+1, `$M32` 0…7. Bản khách: `$M53` ở màn 1, tiêu đề "Auto escape" | `NGU-NGHIA.md` mục 2.3, 6 |
| 04/10 06:22 | AP0b.8 | Viết đặc tả ngữ nghĩa 14 mục; kiểm v26/v27 không đổi | Write; sha256 | 4 file kiểm kê; firmware; từ điển LBL của Codex | `thiet-ke\NGU-NGHIA.md` `c2cb7a33…` | v26 `7351ef51…` và v27 `801db537…` không đổi. **Xong AP0b. Dừng ở cổng G0b chờ chủ máy duyệt.** Còn E1 ở 3 chỗ: khối cân/hút liệu, `Preheat_PID.h`, nghĩa của `$M24` | `NGU-NGHIA.md` mục 14 |
| 04/10 06:23 | AP0b.9 | Soát lại theo danh mục 12 việc của gói: bổ sung mục 4 (hàm `updateRoastPhaseFlags`, `autoEscapeEnabled`, `coolStep`, `abStep`) và nút chạy/dừng (W40151) | Read, Grep; đếm chuỗi trong v26, v27 | `Program.h:1638-1672`; `main.cpp:145` | `thiet-ke\NGU-NGHIA.md` `329ab978…` (thay cho `c2cb7a33…`) | Firmware đã gửi sẵn 3 cờ giai đoạn bền W40094 (đã nạp), W40095 (đã qua DE), W40096 (đã qua FCs); v26 và v27 chưa dùng → thanh tiến trình v28 làm được không cần sửa firmware. Thêm PH-22 | `NGU-NGHIA.md` mục 4, mục 1.1 |
| 04/10 19:02 | AP0.0 | Kiểm mốc gốc trước khi thử và lúc lưu phiên | `script\b0_kiem_moc_goc.py`; sha256 | v26, v27 | — | v26 `7351ef51…` và v27 `801db537…` không đổi ở cả hai thời điểm | `trang-thai.json` mục `moc_goc` |
| 04/10 19:02 | AP0.1 | Khảo sát 14 project mẫu (Delta, của Sáng, v26) tìm phần tử và khoá cho từng thử nghiệm | `thu-nghiem\khao_sat_mau.py`, `xem_mau.py`, `xem_khoi.py` | 14 file `.dpa` | `thu-nghiem\khao-sat-mau.json` | Có mẫu cho pie 13.2, đồng hồ 4.x, bảng 11.2/11.3/11.4, hình động 7.2, X-Y 8.2; không project nào dùng `CtrlCurve*` trên phần tử | `khao-sat-mau.json` |
| 04/10 19:02 | AP0.2 | Dựng 34 bản thử từ v26 và biên dịch bằng DIAScreen 1.8 | `build_T.py`, `bien_dich.py`, `dia_loi_bien_dich.py` | v26 | 34 file `thu-nghiem\OTL30A-T-*.dpa` + `.json` mã băm; bản dịch ở `mcp-dpa\emu\builds\OTL30A-T-*` | Cả 34 qua `validate`. 4 bản không biên dịch được, đều là kết quả thử: POS1, POS2 (không ra kết quả), POS3 (model không hỗ trợ đặt địa chỉ vị trí), MODEB (địa chỉ khoá liên động không hợp lệ) | `bien-dich_*.json`; `T-POS\`; `T-POS3_bien-dich-do\` |
| 04/10 19:02 | AP0.3 | T-SVG: kho ảnh có vẽ vector không | `chay_T.py SVG` | OTL30A-T-SVG `ab7736c2…` | `T-SVG\` | KHÔNG ĐẠT vector gốc (kho ảnh chỉ chứa bitmap). Vẽ sẵn đúng cỡ 0,178 và nguồn lớn thu nhỏ 0,181 sắc như nhau; kéo giãn lên 0,376 (mờ). Lần 1 hỏng do `PictureOffset` (PH-23) | `T-SVG\ket-qua.json`, `to_icon_phong-to.png` |
| 04/10 19:02 | AP0.4 | T-DASH: nét đứt, nét chấm | `chay_T.py DASH DASH2` | DASH `425f45e0…`, DASH2 `fb8d63ca…` | `T-DASH\`, `T-DASH2\` | KHÔNG ĐẠT. 36 khung viền liền 1 px, 6 khung `BorderType=6` không viền; mọi đường 10.1 liền. Đo được nghĩa của `Style` (hướng, bề dày) và `LineStyle` (đầu mút) | `ket-qua.json`, `man90.png` của hai thư mục |
| 04/10 19:02 | AP0.5 | T-FONT: nhúng TTF, dấu Việt và Ba Lan, đậm 40/48, "215.0" cỡ 48 trong ô 138 px, dấu thập phân | `chay_T.py FONT FONT2 FONT3`, `lay_fonts.py` | FONT `fd690385…`, FONT3 `5fac40a5…` | `T-FONT\` | ĐẠT. "215.0" Arial đậm 48 rộng 117 px, cao 35 px (17,3 phút cung ở 1,5 m). Cỡ lớn rời rạc 40/48/64/72/96, không có 56. DIAScreen tự đóng gói 8 TTF. DeltaSans không có trên máy | `ket-qua_mac-dinh.json`, `ket-qua_them-font.json`, `ket-qua_font3.json`, `fonts-dong-goi.json` |
| 04/10 19:02 | AP0.6 | T-SCRIM: nền mờ sau hộp thoại | `chay_T.py SCRIM` | SCRIM `3d828674…` | `T-SCRIM\` | KHÔNG ĐẠT. Màn phụ vẽ đặc: 9/9 điểm mẫu về (118,119,120) | `ket-qua.json`, `to_truoc-sau.png` |
| 04/10 19:02 | AP0.7 | T-POS: toạ độ phần tử theo địa chỉ | `bien_dich.py --cho`, `dia_loi_bien_dich.py` | POS1 `2a2f5b0f…`, POS2 `71559845…`, POS3 `ee90a916…` | `T-POS\`, `T-POS3_bien-dich-do\` | KHÔNG ĐẠT. Trình biên dịch báo model DOP-110WS không hỗ trợ đặt địa chỉ vị trí | `bien-dich_071157.json`; bảng Output đọc bằng `dia_loi_bien_dich.py` |
| 04/10 19:02 | AP0.8 | T-ARC: vòng đếm ngược bằng Pie 13.2 | `chay_T.py ARC` | ARC `8d6878ed…` | `T-ARC\` | ĐẠT. 0/25/50/75/100 % cho 0 / 9 496 / 18 992 / 28 488 / 37 984 điểm, sai số 0 | `ket-qua.json`, `to_5-gia-tri.png` |
| 04/10 19:02 | AP0.9 | T-CURVE: bật/tắt kênh và đường nền trên đồ thị | `chay_T.py CURSOR CURVE2 CURVE3 CURVE4 CURVE7`, `do_co_xy.py` | CURVE2 `d4f043d0…`, CURVE3 `505f49e3…`, CURVE4 `ad0d6a98…`, CURVE5 `e5f658e3…`, CURVE6 `a504781e…`, CURVE7 `293c4c31…` | `T-CURVE\` | KHÔNG ĐẠT cả hai trên đồ thị 9.1. W40052/W40053, `OffsetVar`, `VisibleVar` chèn tay, `EnableTimeLapseCurve` đều không có tác dụng. Đồ thị X-Y 8.2 vẽ được mảng tham chiếu nhưng nền đặc, che đường rang | `ket-qua_offset.json`, `ket-qua_timelapse.json`, `ket-qua_xy.json`, `ket-qua_co-xy_CURVE4.json`, `ket-qua_visible.json` |
| 04/10 19:02 | AP0.10 | T-ALM: màu theo mức, bảng nhiều dòng, cảnh báo bền | `chay_T.py ALM ALM2` | ALM `5285d86e…`, ALM2 `88044314…` | `T-ALM\` | ĐẠT. Macro chốt `$990` + dòng cảnh báo riêng giữ mã nghiêm trọng tới khi xác nhận, không cần firmware. Lọc ngày và sắp xếp không thử (AP4b) | `ket-qua.json`, `ket-qua_alm2.json`, `to_chuoi-ma.png`, `to_alm2.png` |
| 04/10 19:02 | AP0.11 | T-MODE: khoá đổi chế độ bằng coil riêng, ẩn/hiện, khoá ô gas, Đảo/Làm nguội khi tự động, macro C.5 | `chay_T.py MODE MODE2`, `chay_mode_d.py` (board ảo firmware sau FW-01) | MODE `6064ee8c…`, MODEB `18319baf…`, MODE2 `92350ab1…` | `T-MODE\` | ĐẠT a, b, c2, d, e. KHÔNG ĐẠT c1 (khoá liên động bằng bit của word bị trình biên dịch từ chối). Firmware không ghi đè Đảo/Làm nguội ở 3 trạng thái | `ket-qua.json`, `ket-qua_mode2.json`, `ket-qua_d_board-ao.json` |
| 04/10 19:02 | AP0.12 | T-USER: tên và cấp người đăng nhập | `chay_T.py USER USER2 USER3` | USER `8b170d69…`, USER2 `92003514…`, USER3 `7e0c36d5…` | `T-USER\` | ĐẠT bằng biến hệ thống của macro (`CurrentUserLevel`, `ACCOUNT`); màn 2 hiện "Default user". Lua không tạo/đăng nhập tài khoản được. Nhánh tài khoản thật mới ở mức E2 | `ket-qua.json`, `ket-qua_user2.json`, `ket-qua_user3.json`, `user3_zoom_o-ten.png` |
| 04/10 19:02 | AP0.13 | T-BTN: chữ nút trên nền đen | `chay_T.py BTN` | BTN `6527097f…`, BTN0 `fcfce428…` | `T-BTN\` | ĐẠT. `UseBMPText=0` + `ElementSmoothFont=1` cho 23–45 màu, vẫn đậm; các tổ hợp khác chỉ 2 màu | `ket-qua.json`, `to_nut.png` |
| 04/10 19:02 | AP0.14 | T-PERF: thời gian đổi màn v27 so với bản bật mượt (chỉ tham khảo) | `chay_T.py PERF PERF2` | bản dịch v27 và bản T3 | `T-PERF\` | Chạm: trung vị 32 ms ở cả hai bản. Qua khối điều khiển W40050: khoảng 2,3 s ở cả hai bản. Trên PC không thấy khác biệt; số thật chờ AP0-P | `ket-qua.json`, `ket-qua_cham.json` |
| 04/10 19:02 | AP0.15 | T-CURSOR: con trỏ đồ thị native theo 20 bước của Codex | `chay_T.py CURSOR CURSOR2 CURSOR3` | CURSOR `c16fa43b…`, CURSORB `f15ac877…`, CURSORV `2bc21891…` | `T-CURSOR\` | ĐẠT, không cần firmware. Giá trị chép khớp ở 5/5 vị trí và ở bản `ShowDTBar=1`. Lớp phủ gốc ở x tới 310, y 37…72. Chưa làm bước 04 (cấm bấm giao diện), 13 (bộ mô phỏng không đổi ngôn ngữ), 17 và 18 (để AP2) | `ket-qua.json`, `ket-qua_lop-phu.json`, `ket-qua_proof-12-13.json`, `to_cham.png` |
| 04/10 19:02 | AP0.16 | T-HB: HMI tự biết board ngừng gửi không | `chay_T.py HB HB2` | HB `bb18f3b0…`, HB2a `d7afa9d8…`, HB2 `0c7852cb…` | `T-HB\` | ĐẠT MỘT PHẦN. Macro dùng giờ hệ thống bật cờ sau 3,09 s kể từ lúc giây rang đứng, chỉ trong khoảng nạp tới xả. Bản đếm số lần chạy macro không dùng được (PH-27) | `ket-qua.json`, `ket-qua_HB2.json` |
| 04/10 19:02 | AP0.17 | T-KPD: vị trí và cỡ bàn phím số; kiểm lại PH-12, 13, 14, 16 bằng mô phỏng | `chay_T.py KPD1 KPD2 KPD3 KPD4` | KPD `ce4b0240…`; bản dịch v26 | `T-KPD\` | ĐẠT. Đặt khung (60,120)–(420,560) được; mặc định x 258…768, y 100…497. PH-12, 13, 14, 16 đều tái hiện được ở mức E3 | `ket-qua_pha1..4.json`, `to_ban-phim.png` |
| 04/10 19:02 | AP0.18 | Lưu phiên theo lệnh chủ máy "lưu hết lại, tôi sẽ tạo session mới" | Write | toàn bộ số đo trên | `thu-nghiem\AP0_SO-DO-VA-KET-LUAN.md` | Đã chạy đủ 15 thử nghiệm. CÒN NỢ: 15 biên bản `BB_T-*.md`, `bao-cao\G0_kha-thi.md`, ghi ĐNTĐ-01…09. Không còn DIAScreen, HMIApp, board ảo đang chạy | `AP0_SO-DO-VA-KET-LUAN.md` mục 0 |
| 04/10 19:36 | B0.1 | **Lệnh L15 của chủ máy (phiên mới): "làm tiếp đi"**, kèm ảnh chụp phần tóm tắt lúc lưu phiên → làm 4 việc còn nợ của AP0: 15 biên bản, báo cáo G0, ghi 9 ĐNTĐ, báo cáo rồi dừng ở cổng G0 và G0b. Không gồm: nạp board/panel, commit, bản HMI vá 15 dòng cảnh báo, AP0-P, AP1 trở đi, FW-02 | `trang-thai.json`: `goi_duoc_phep` giữ nguyên [FW-01, AP0, AP0b] | — | — | Bắt đầu phiên | tin nhắn chủ máy |
| 04/10 19:36 | B0.2 | Kiểm mã băm: v26, v27; 5 file lưu phiên (`AP0_SO-DO-VA-KET-LUAN.md`, `NGU-NGHIA.md`, `NHAT-KY.md`, `build_T.py`, `chay_T.py`); 3 file hồ sơ (`00_HO-SO-CHUAN-BI.md`, `KE-HOACH-v28.md`, `PHU-LUC-B`); 33 bản thử có trong bản lưu | `Get-FileHash` | — | — | KHỚP toàn bộ với `trang-thai.json` (mục `luu_phien_04_10` và `moc_goc`) | đầu ra lệnh |
| 04/10 19:36 | B0.3 | Đọc `so-loi-va-luat-toc-do.md`, `dong-bo-giao-dien-ui-kit.md`, `mo-phong-hmiapp.md` | — | — | — | KHÔNG đọc lại. Lý do: phiên này không dựng, không sửa, không biên dịch `.dpa` và không chạy mô phỏng; chỉ viết biên bản từ số đo đã có | — |
| 04/10 19:36 | B0.4 | Test công cụ `mcp-dpa` | `test_cau_truc.py`, `test_v7.py` | — | — | 3/3 dạng hỏng bị bắt; 15 đạt / 0 hỏng | đầu ra test |
| 04/10 19:36 | B0.5 | Kiểm không có DIAScreen/HMIApp/board ảo đang chạy | `Get-Process` | — | — | Không có | — |
| 04/10 19:36 | AP0.19 | Đối chiếu bản lưu số đo với số đo gốc và ảnh trước khi viết biên bản | Đọc 37 file JSON số đo trong `T-*\` và 15 file `bien-dich_*.json`; soi 20 ảnh; `dpa_addr_usage` cho B12, B13 trên v26; đọc `Define.h:907-936` | `AP0_SO-DO-VA-KET-LUAN.md` `9aa827d8…` | `T-FONT\zoom_dau-kep_x5.png` `5f5be28f…` | Số đo khớp. Bốn chỗ lệch về bằng chứng, không đổi kết luận nào → PH-34. Một quan sát chưa giải thích → PH-35. B12 và B13 chưa có chỗ dùng trong v26; firmware chỉ định nghĩa coil 1–7 | các biên bản, mục "Bằng chứng" |
| 04/10 19:36 | AP0.20 | Viết 15 biên bản thử nghiệm | Write | `AP0_SO-DO-VA-KET-LUAN.md` §2; `T-*\ket-qua*.json` | 15 file `thu-nghiem\BB_T-*.md` (mã băm ở báo cáo G0 mục 8) | Đủ 15: SVG, DASH, FONT, SCRIM, POS, ARC, CURVE, ALM, MODE, USER, BTN, PERF, CURSOR, HB, KPD. Mỗi biên bản có mục tiêu, cách làm, số đo, bằng chứng, kết luận, ảnh hưởng tới kế hoạch, giới hạn | `thu-nghiem\BB_T-*.md` |
| 04/10 19:36 | AP0.21 | Viết báo cáo cổng G0: bảng 15 thử nghiệm, bảng 51 kỹ thuật, 9 đề nghị thay đổi | Write | 15 biên bản | `bao-cao\G0_kha-thi.md` `3546cebd…` | 8 đạt, 1 đạt một phần, 5 không đạt, 1 chỉ tham khảo. Bảng 51 kỹ thuật: ✅ 31 → 34, 🟨 7 → 8, ❌ 3 → 7, 🔷 10 → 2. Không kết quả nào chặn v28 | `bao-cao\G0_kha-thi.md` |
| 04/10 19:36 | AP0.22 | Ghi ĐNTĐ-01…09 và PH-34, PH-35 | `script\nk.py` | — | `NHAT-KY.md` | 9 đề nghị thay đổi chờ chủ máy quyết; chưa sửa file hồ sơ nào | mục "Đề nghị thay đổi kế hoạch" |
| 04/10 19:36 | AP0.23 | Cập nhật `trang-thai.json`; kiểm v26, v27 lần cuối | Edit; sha256 | — | `trang-thai.json` | v26 `7351ef51…` và v27 `801db537…` không đổi. **Xong AP0. Dừng ở cổng G0 (và G0b của AP0b) chờ chủ máy duyệt.** Không còn DIAScreen, HMIApp, board ảo đang chạy | `bao-cao\G0_kha-thi.md` mục 9 |
| 04/10 20:35 | G0.1 | **Lệnh L16 của chủ máy: "ok cho phép đó, làm tiếp đi"** → hiểu là: duyệt cổng G0, duyệt cả 9 đề nghị ĐNTĐ-01…09 (Claude đã đề nghị duyệt cả 9), cho sửa hồ sơ thành Rev 4. Lệnh không nêu tên gói kế tiếp nên không mở gói nào (Q1) | `trang-thai.json`: `cong.G0` = đạt; `goi_duoc_phep` giữ nguyên [FW-01, AP0, AP0b] | — | — | **Cổng G0 ĐẠT.** ĐNTĐ-01…09: duyệt | tin nhắn chủ máy |
| 04/10 20:35 | REV4.1 | Đọc tiền lệ lập Rev 3 và quét mọi chỗ trong hồ sơ dính tới 9 đề nghị (KE-HOACH, 00, Phụ lục A, B, C, `NGU-NGHIA.md`) | Read; quét từ khoá | hồ sơ Rev 3 | — | Lập danh sách phép sửa trên 3 file. Không sửa: SOAT và Phụ lục D (biên bản gốc), Phụ lục A và C (không dính ĐNTĐ nào), `NGU-NGHIA.md` (đang chờ cổng G0b → PH-36) | — |
| 04/10 20:35 | REV4.2 | Sao lưu bản Rev 3 | Copy-Item | 00 `cc46bd46…` · KE-HOACH `749c5ee1…` · PHU-LUC-B `d0cbbf15…` | `luu-tru\Rev3\` (5 file) | Mã băm 3 file hồ sơ khớp mốc gốc Rev 3 | `luu-tru\Rev3\` |
| 04/10 20:35 | REV4.3 | Vòng sửa: mỗi phép sửa phải khớp đúng một vị trí; chỉ ghi file khi mọi phép sửa đều khớp | `script\sua_rev4.py` `ae5d6d8f…` (dùng `rev3_lib.py`) | như REV4.2 | KE-HOACH `1ba7341d…` · PHU-LUC-B `ffbc62a0…` · 00 `06e3b400…` | 83 phép sửa trong một lượt: KE-HOACH 38, Phụ lục B 29, 00 16. Yêu cầu 64 → 65 (thêm R-ALM-05 theo ĐNTĐ-08); 24 ca kiểm giữ nguyên (P21 mở rộng) | đầu ra script |
| 04/10 20:35 | REV4.4 | Kiểm lại toàn bộ | `script\kiem_rev4.py` `e9b7b2e3…`; so từng chỗ sửa với bản Rev 3 đã lưu; `script\b0_kiem_moc_goc.py` | — | — | Lần 1: 3 mục báo lỗi, đều do bộ kiểm không xử lý dấu gạch đứng đã thoát ở dòng K31 của Phụ lục B (dòng có từ Rev 1, hồ sơ không sai) → sửa bộ kiểm. Lần 2: **đạt 46/46 mục**. `kiem_rev3.py` chỉ còn báo "64 yêu cầu" (đúng dự kiến). B0: 20/20 mã băm khớp; gói AP1 báo "chưa được phép" | đầu ra script |
| 04/10 20:35 | REV4.5 | Ghi mốc gốc Rev 4; cập nhật `trang-thai.json` (rev 4, cổng G0, quyết định 9 ĐNTĐ, L16) | Edit | — | `trang-thai.json` (mã băm ở mục "Mốc gốc (Rev 4)") | v26 `7351ef51…` và v27 `801db537…` không đổi. **Hồ sơ Rev 4 chốt. Đang dừng ở cổng G0b; gói kế tiếp (AP1 hoặc AP0-P) chờ lệnh của chủ máy.** | mục "Mốc gốc (Rev 4)" |
| 04/10 21:21 | G0b.1 | **Lệnh L17 của chủ máy: "hỏi đi"** → Claude hỏi 7 câu của `NGU-NGHIA.md` mục 7 và câu quyết cổng, qua 3 lượt hỏi. Trả lời: (1) có sửa ngưỡng DE/FCs giữa mẻ · (2) đứng đọc cách khoảng 1,5 m · (3) không đeo găng · (4) hiếm khi hoặc không chỉnh nhiệt nạp giữa hai mẻ · (5) không thêm bước xác nhận · (6) "Tay đảo", "Làm nóng lồng", "Buồng đốt khói" · (7) nguyên văn "như cũ, ko sửa gì thêm" · cổng: **"Duyệt G0b, làm AP1"** | `trang-thai.json`: `cong.G0b` = đạt; `goi_duoc_phep` thêm AP1 | — | — | **Cổng G0b ĐẠT. Mở gói AP1** (thiết kế + mockup; không đụng file `.dpa` thật; dừng ở cổng G1) | câu trả lời của chủ máy trong phiên |
| 04/10 21:21 | G0b.2 | Ghi 7 câu trả lời và hệ quả vào đặc tả ngữ nghĩa; sửa dòng B8 (xử lý PH-36) | Edit | `NGU-NGHIA.md` `329ab978…` (lưu ở `luu-tru\G0b\`) | `thiet-ke\NGU-NGHIA.md` (mã băm ở dòng B0.2 dưới) | Sửa mục 5 (ba nhãn), mục 6 (B8), thêm mục 7.1, sửa mục 14.2. Câu 7: Claude hiểu là giữ ô cân, đèn cân thấp và macro kẹp cân đích như v26, PH-12 không xử lý ở v28 — đã ghi rõ là cách hiểu. PH-13, PH-14 còn chờ | `NGU-NGHIA.md` mục 7.1 |
| 04/10 22:35 | B0.2 | Mở gói AP1 theo lệnh L17 ("Duyệt G0b, làm AP1"). B0: so mốc gốc Rev 4 lúc mở gói (21:19) và kiểm lại lúc đóng gói (22:18). Ghi mã băm đặc tả ngữ nghĩa sau G0b | `script\b0_kiem_moc_goc.py AP1`; sha256 | mốc gốc Rev 4; `NGU-NGHIA.md` trước G0b `329ab978…` | `thiet-ke\NGU-NGHIA.md` sau G0b `e325d53a9332ad97` | 20/20 mã băm khớp; rev 4; AP1 nằm trong `goi_duoc_phep` → B0 ĐẠT. Không có DIAScreen, HMIApp chạy | đầu ra script |
| 04/10 22:35 | AP1.0 | Thử T-FONT4: quét cỡ chữ 12…36 trên HMIApp (Rev 4, ĐNTĐ-06) | `thu-nghiem\ap1_font4.py` `4cac7224…` dung → `bien_dich.py FONT4` (31,4 s) → `ap1_font4.py do` | v26 `7351ef51…` | `OTL30A-T-FONT4.dpa` `49574d83…`; `T-FONT4\ket-qua.json` `4beabce8…`; 3 ảnh | Có thật 12, 14, 16, 18, 20, 22, 24, 28, 32, 36; khai 26 và 30 ra 28, khai 34 ra 36. Đậm thật mọi cỡ; dấu tiếng Việt đủ ở 16–24. Cỡ 18 thường trông như đậm (PH-38). Bảng 5.3 không phải đổi | `thu-nghiem\BB_T-FONT4.md` `67057a32…` |
| 04/10 22:35 | AP1.1 | Chạy UI/UX Pro Max: design-system + 8 lượt theo miền (ux ×4, color, typography, chart, style) | `.claude\skills\ui-ux-pro-max\scripts\search.py` | — | `thiet-ke\uiux-promax\` 9 file, gộp `78eb4a85…` | Gợi ý "Dark Mode OLED", ô chạm 44 / khe 8, nút xoá đỏ, nền mờ hộp thoại không dùng — chuẩn máy thắng (`checklist-uiux.md` mục 5) | 9 file |
| 04/10 22:35 | AP1.2 | Token màu, thang chữ, lưới | `thiet-ke\tokens.py` `13b5bd29…` | KE-HOACH §5.2–5.4; T-FONT; T-FONT4 | `thiet-ke\tokens.json` `4651f18b…` | 20 màu; 23 cặp tương phản đạt (thấp nhất: chữ `muted`/thẻ 4,93; viền `line-ctrl`/nền 3,42); thang chữ chỉ gồm cỡ có thật | đầu ra script |
| 04/10 22:35 | AP1.3 | Bộ icon 35 icon × 3 cỡ × 2 màu (22 Lucide + 13 tự vẽ). Sửa trong gói: nét phóng theo cỡ (cỡ 40 dày 3,3 px, vượt 2 ± 0,5) → đặt nét 2 px ở mọi cỡ. Đo nét và phủ mực | `icons\ve_icon.py` `327954d1…`; `icons\do_icon.py` `04150d42…` | 13 SVG tự vẽ gộp `b46a4883…` | 210 PNG gộp `f34abcff…`; `to-tong-hop.png` `a646c45a…`; `do-icon.json` `6bd1ba95…` | Thước chuẩn 2,0 px ở 24 / 28 / 40. Phủ mực ngoài 0,12–0,25 ở 18/35 icon cỡ 24 → ĐNTĐ-13. Đã soi tờ tổng hợp | `do-icon.json`; `to-tong-hop.png` |
| 04/10 22:35 | AP1.4 | Bảng toạ độ một nguồn + bộ vẽ mockup; lệnh `ghi` bị chặn tới AP3 | `_script\v28_layout.py` `f36a89e3…` | KE-HOACH §5.4; ĐNTĐ-04, 05, 09, 10, 11; `NGU-NGHIA.md` | — | Tự từ chối khi chữ tràn ô, nhãn và nguồn sát nhau, Arial Narrow cho chữ có dấu. Mỗi lần vẽ kiểm thêm 2 tổ hợp không lưu ảnh (VI rang tự động, EN rang thường): đạt | — |
| 04/10 22:35 | AP1.5 | 6 mockup 1024×600 | `v28_layout.py ve` | — | `thiet-ke\mockup\` 6 PNG + 6 JSON, gộp `75802a73…` | 01 vận hành VI rang thường · 02 vận hành EN rang tự động + con trỏ · 03 cài đặt 5 · 04 hồ sơ 6 · 05 hộp xác nhận xoá · 06 cảnh báo. Đã soi cả 6 sau lần vẽ cuối | `thiet-ke\mockup\*.png` |
| 04/10 22:35 | AP1.6 | Kiểm mockup K1–K12 và bảng kiểm UI/UX Pro Max (§1–§3 + Pre-Delivery). Bộ kiểm nâng trong gói: K5 đo vị trí chữ thật, K10 mù màu đỏ–lục, K11 dải 40 px của con trỏ, K12 lề chữ R-QA-04; thử bằng lỗi cài sẵn: bắt đủ | `thiet-ke\kiem_mockup.py` `c3a39f36…` | 6 JSON mockup | `kiem-mockup.json` `219fdbd6…`; `checklist-uiux.md` `05250ea7…` | Bộ kiểm mới bắt và đã sửa: chữ "%" đè số 100 ở trục phải; đơn vị trục nằm trong dải con trỏ; 33 chỗ chữ cách khung < 8 px; nhãn nguồn gió/trống lệch bảng nghĩa; nhãn tự đặt "Operator" (đổi "Hand" theo bảng AP0b); nút xoá đỏ (đổi trung tính theo D1); tab cảnh báo cỡ 18 thường. Kết quả cuối: đạt cả 6; 2 chỗ chờ ĐNTĐ-14; không còn mục CRITICAL / HIGH | `kiem-mockup.json`; `checklist-uiux.md` |
| 04/10 22:35 | AP1.7 | Viết styleguide | Write | — | `thiet-ke\STYLEGUIDE.md` `8a6d4973…` | 11 mục; biên bản lệch chuẩn ABW-01 (đề nghị mở rộng), ABW-02, ABW-03 | `STYLEGUIDE.md` |
| 04/10 22:35 | AP1.8 | Báo cáo cổng G1; dừng | Write; sha256 | — | `bao-cao\G1_thiet-ke.md` `2c05475b…`; `trang-thai.json` | **Xong AP1. Dừng ở cổng G1 chờ chủ máy duyệt** hình 6 mockup, ĐNTĐ-12…14, ABW-01 mở rộng, ABW-02, ABW-03, chữ mới (phụ lục A). v26 và v27 không đổi; không có DIAScreen, HMIApp chạy | `bao-cao\G1_thiet-ke.md` |

## Danh sách phát hiện — KHÔNG sửa trong lúc thi công (Q4)

| PH-xx | Gói.Bước | Mô tả | Mức (chặn / ghi nhận) | Loại lỗi | Bằng chứng | Xử lý ở vòng sửa |
|---|---|---|---|---|---|---|
| PH-01 | FW-01.6 | F-01 viết mã 413 "báo cháy" có phát; với `PREHEAT_USE_PID = 1` (máy M03 và các bản đã giao 080926, 100926) `Preheat.h` không biên dịch → 413, 48, 49, 50 không bao giờ phát. Mã bị lọc thật sự có phát: 414–421 | ghi nhận — sửa hồ sơ | Nhận định chưa kiểm cấu hình build | `Program.h:1-5`; `Config.h:301` | Sửa câu chữ F-01/F12/SOAT; nêu 414, 417 |
| PH-02 | FW-01.6 | F-03 gắn cờ `$M53` = 0 với phàn nàn B4 của khách Ba Lan; bản giao khách có cờ = 1 | ghi nhận — sửa hồ sơ | Nhận định chưa kiểm bản đã giao | `43_Update_CMS_26\100926\Config.h:598` | AP0b tìm nguyên nhân B4 thật |
| PH-03 | FW-01.2 | HMI v26/v27 thiếu dòng cảnh báo cho 15 mã (45–50, 413–421) → FW-01 một mình không hiện chữ | chặn phát hành riêng lẻ | Thiếu đối chiếu mã ↔ chữ | `script\ma_chu.py` | R-ALM-04; cân nhắc bản HMI vá sớm |
| PH-04 | FW-01.9 | HMI chỉ ghi nhận mã đứng ≥ ~1,2 s; firmware ghi mã thường cách 1,0 s → mã thường có thể bị bỏ sót | ghi nhận | Nhịp ghi sát ngưỡng lấy mẫu | `thu-nghiem\T-ALM_thoi-gian-ghi-nhan\` | FW-02; đo lại trên panel thật |
| PH-05 | FW-01.10 | Màn 1 chỉ hiện một dòng cảnh báo mới nhất; mã nghiêm trọng bị mã thường đẩy khỏi tầm nhìn | ghi nhận | Luồng sự kiện thay cho trạng thái bền | `to_dong-trang-thai.png` | R-ALM-02 nên vào v28 |
| PH-06 | FW-01.6 | Kiểu làm nóng cũ: cắt lửa do RoR báo nhầm nguyên nhân 264; ngưỡng 413 thực tế 50 °C/phút, không phải 500 | ghi nhận | Thang đơn vị ×100 / nhánh else thiếu điều kiện | `Program.h:1699-1704`; `Preheat.h:168` | Sửa khi dùng `PREHEAT_USE_PID = 0` |
| PH-07 | FW-01.8 | `dpa_alarm_add` từ chối project này (thiếu `AlarmGroup`) và không đặt giá trị kích hoạt | ghi nhận — công cụ | Công cụ giả định cấu trúc | `t_alarm_macro.py:18-27, 95-112` | AP4 dùng script theo mẫu `build_T-ALM15.py` |
| PH-08 | FW-01.7 | Máy ảo: `$M23 = 200` trong bộ cài giả định; firmware đọc thang ×10 → rang thường đứng im | ghi nhận — máy ảo | Sai thang dữ liệu thử | `Modbus_Master.h:256` | Sửa 2000 trong `m_profile_30kg.json` |
| PH-09 | FW-01.6 | Mất lửa lúc làm nóng PID chỉ ra mã 164, không có mã riêng; 20 s không thấy mồi lại | ghi nhận | Chưa rõ | `fw-01\board-ao\fw01_AC` | AP0b đọc `Preheat_PID.h` |
| PH-10 | FW-01.9 | Sau khi dòng 401 hiện, ghi lại mã 21 trong 4 s có lần không lên dòng mới nhất | ghi nhận | Chưa rõ thứ tự hiển thị bảng 11.1 | `to_dong-trang-thai.png` | Thử kỹ ở T-ALM (AP0) |
| PH-11 | FW-01.5 | `CLAUDE.md` và skill `memory-check`/`release-check` ghi RAM 20 KB; PlatformIO báo 49.152 B | ghi nhận — tài liệu repo | Tài liệu cũ | log build | Sửa tài liệu khi chủ máy cho |
| PH-12 | AP0b.5 | Khối lượng cân W40084: firmware gửi thang ×100 từ commit `60bed05` (22/07/2026); HMI v26, v27 và bản đã giao 100926 vẫn coi là ×10 ở ba chỗ: ô hiển thị (3 số + 1 lẻ → hiện gấp 10), đèn cân thấp (macro nền: W40084 < 45), macro kẹp cân đích (`$M32 ≥ W40084`) | ghi nhận — số liệu sai, nặng | Đổi thang ở firmware mà không đổi HMI | `Modbus_Master.h:868-871`; `macro-v26.txt:57-61, 254-257`; ảnh mô phỏng "300.0" | Hỏi chủ máy số trên máy thật; sửa ở AP1/AP4 hoặc vá riêng |
| PH-13 | AP0b.4 | Nút "Đồng ý" ở màn 8 (xoá một hồ sơ) luôn xoá 30 ô tên từ `$M100` — là tên của ô 1 — không phải tên ô đang chọn | ghi nhận — nghi lỗi | Macro viết cứng địa chỉ | `macro-v26.txt:387-389, 664-727` | Xác nhận bằng mô phỏng ở T-KPD; sửa ở AP4 |
| PH-14 | AP0b.4 | Ô nhập mốc DE và FCs của hồ sơ (W40107, W40110; màn 6, 12, 13) có macro `if $M5>0 → $M4=0` → sửa mốc là trần bù gas trước DE về 0 → rang tự động không bù gas ở vùng TP→DE cho tới khi nhập lại `$M4` ở màn 5 | ghi nhận — nghi lỗi, ảnh hưởng chất lượng mẻ | Macro cũ còn sót sau khi `$M4` đổi nghĩa | `macro-v26.txt:342-349, 415-422`; `Program.h:879-881, 926-927` | Xác nhận bằng mô phỏng ở T-KPD; hỏi chủ máy; sửa ở AP4 hoặc vá riêng |
| PH-15 | AP0b.1 | Nút Delete ở màn 12 và 13 không đặt cấp 2 như ở màn 6; Delete all chỉ có ở màn 6 | ghi nhận | Chép màn không đồng bộ thuộc tính | `phan-tu.csv` (6/212, 12/213, 13/124) | AP4 hoặc gói quyền |
| PH-16 | AP0b.3 | Cân đích `$M32`: khoảng nhập 0…7 trên máy 30 kg, có ở cả bản đã giao | ghi nhận | Giới hạn chép từ máy nhỏ | `tu-dien-so-lieu.csv` | Kiểm đơn vị ở T-KPD; sửa ở AP1/AP4 |
| PH-17 | AP0b.3 | Áp hút đặt `$M48`: màn 2 cho 50…250, màn 3 cho 80…200; firmware không kẹp; mã 134 "kẹp 90–250 Pa" có định nghĩa nhưng không có chỗ phát | ghi nhận | Giới hạn không thống nhất giữa màn và firmware | CSV; `MachineStatus.h:149`; `Modbus_Master.h:409-412` | Chốt một khoảng ở AP1; FW-02 nếu cần kẹp |
| PH-18 | AP0b.4 | Luật "premix thì trần gas `$M28` ≤ 50 %" chỉ nằm trong macro nền HMI; firmware không tự chặn (PC/app và hồ sơ tự động ghi `$M28` trực tiếp) | ghi nhận — đề nghị FW-02 | Luật bảo vệ đặt ở lớp hiển thị | `macro-v26.txt:52-56`; `Program.h:1777-1779` | Giữ nguyên luật khi sửa macro ở AP3; đưa vào FW-02 |
| PH-19 | AP0b.5 | Tài liệu và chú thích sai: `registers-M.md` ghi `$M13` là "mã" (firmware dùng tốc độ thật); chú thích đầu macro đồng hồ về B10/B11 ngược với lệnh; `Define.h:687` ("Sample"), `:705` ("$M5"), chú thích "40013" ở `PC_CONTROL` và `CONTROL_NAVI` | ghi nhận — tài liệu | Chú thích không cập nhật theo mã | `Modbus_Slave.h:39-44`; `macro-v26.txt:63-84` | Sửa tài liệu khi chủ máy cho |
| PH-20 | AP0b.5 | "Xoá hồ sơ" (W40018) thực chất là xoá file rồi tạo lại file khung chỉ có tiêu đề; đường xoá hẳn file trong firmware không có chỗ nào gọi | ghi nhận — ngữ nghĩa nút | Dùng chung đường "bắt đầu ghi" cho việc xoá | `Modbus_Master.h:641-646`; `Program.h:267-323` | Ghi đúng nghĩa trên nút hoặc FW-02 |
| PH-21 | AP0b.5 | `PC_Link.h:465, 474` in ra cổng PC không qua `enDebug`, chữ không phải tiếng Anh — lệch quy tắc dự án về `SerialComputer` | ghi nhận — ngoài phạm vi HMI | Dòng in còn sót | `PC_Link.h:465, 474` | Vòng sửa firmware, khi chủ máy cho |
| PH-22 | AP0b.5 | Nút chạy/dừng trên HMI là công tắc W40151; firmware chỉ trả W40151 về 0 ở ba chỗ (xả ở rang thường, hết vòng mẻ, hút liệu lỗi). Khi tự dừng vì hết giờ chờ lửa (414) hoặc cửa xả kẹt (417) thì không trả → nút vẫn hiện "STOP · DỪNG" dù chương trình đã dừng, phải bấm hai lần mới chạy lại | ghi nhận — hiển thị sai trạng thái | Hai thanh ghi cho một trạng thái, đồng bộ thiếu nhánh | `Program.h:1897, 2160` (thiếu) so với `:2112, 2122, 2267` (có); `macro-v26.txt:206-223` | v28: chữ nút lấy theo W40001, macro nền trả W40151; hoặc FW-02 |
| PH-23 | AP0.3 | Công cụ `dpa_el_set_picture` chỉ đổi tên và kích thước ảnh, để nguyên `PictureOffset` cũ nên DIAScreen vẽ ảnh cũ (nó đọc theo offset) | ghi nhận — công cụ | Công cụ cập nhật thiếu một khoá | `OTL30A-T-SVG1_sai-offset-anh.dpa`; `T-SVG\lan1_anh-cu\` | AP2 dùng `gan_anh()` trong `build_T.py`; sửa công cụ khi chủ máy cho |
| PH-24 | AP0.16 | Bộ biên dịch macro của công cụ ghi sai 1 byte cờ ở dòng `CALL` khi dịch lại cả macro đồng hồ | ghi nhận — công cụ | Giới hạn bộ biên dịch | so byte macro đồng hồ trước/sau trong `build_T.py` (`_noi_macro_dong_ho`) | Không dịch lại macro có `CALL`; chỉ nối bản ghi vào cuối. Sửa công cụ khi chủ máy cho |
| PH-25 | AP0.7 | `dpa_build` không lấy được chữ lỗi biên dịch: chờ hết 420 s rồi để DIAScreen mở. Máy này cũng không có file thư viện ảnh `.pib` nên phần tử mẫu Delta dùng ảnh thư viện không biên dịch được | ghi nhận — công cụ | Công cụ chỉ chờ file kết quả | `bien-dich_070523.json`; `T-POS\Screen_00090.ip` 0 byte | Dùng `dia_loi_bien_dich.py` và `bien_dich.py --cho`; gộp vào công cụ khi chủ máy cho |
| PH-26 | AP0.2 | DIAScreen báo khi biên dịch v26: mật khẩu VNC và eServer đang để mặc định, không đạt chuẩn an ninh mạng; tổng 119 cảnh báo, trong đó 101 là chữ rộng hơn phần tử | ghi nhận — bảo mật và trình bày | Cài đặt project để mặc định | bảng Output đọc bằng `dia_loi_bien_dich.py` | Đổi hai mật khẩu trước khi phát hành (AP7); chữ tràn xử lý ở AP2 |
| PH-27 | AP0.16 | Macro đồng hồ chạy khoảng 0,65 s một lần trên bộ mô phỏng, không phải 100 ms như `ClockMacroDelayTime`; mọi phép đếm thời gian theo số lần chạy macro đều sai | ghi nhận | Chu kỳ thực khác cấu hình | `T-HB\ket-qua.json` (đếm 1, 2, 4, 5, 7, 8, 10 sau mỗi giây) | Đếm thời gian bằng `GETSYSTEMTIME`; đo lại chu kỳ trên panel thật ở AP0-P |
| PH-28 | AP0.14 | Khối điều khiển phản hồi chậm trên bộ mô phỏng: đổi màn qua W40050 mất khoảng 2,3 s, cờ đồ thị W40052 mất 0,4…2,6 s; chạm trực tiếp chỉ khoảng 32 ms | ghi nhận | Chưa rõ; có thể do khối điều khiển rời rạc 6 địa chỉ | `T-PERF\ket-qua.json`; `T-CURVE\ket-qua_xy.json` | Đo trên panel thật ở AP0-P; firmware đổi màn qua W40050 có thể chậm tương tự |
| PH-29 | AP0.4 | PHU-LUC-B có 4 chỗ sai với runtime: `Style=770` không phải nét đứt (là ngang, dày 2 px); DeltaSans không có sẵn trên máy này; toạ độ theo địa chỉ không dùng được trên DOP-110WS; `CtrlCurve` là từ điều khiển của đồ thị 8.x, không bật/tắt kênh của 9.1 | ghi nhận — sửa hồ sơ | Suy từ chuỗi trong binary mà chưa chạy thử | `T-DASH2\`, `T-FONT\`, `T-POS3_bien-dich-do\`, `T-CURVE\` | Sửa PHU-LUC-B và KE-HOACH §6 qua ĐNTĐ ở báo cáo G0 |
| PH-30 | AP0.10 | Lặp lại PH-10: dòng mã thường (023) ngay sau mã nghiêm trọng (401) không lên bảng lịch sử trong 3 s giữ mã, tới bước sau mới thấy | ghi nhận | Chưa rõ | `T-ALM\to_chuoi-ma.png` ô c và d | Đo trên panel thật; FW-02 xem lại nhịp ghi mã |
| PH-31 | AP0.17 | Đặt khung bàn phím số mà để `TitleHeight=0` thì chữ tiêu đề bàn phím bị cắt | ghi nhận | Thiếu một khoá đi kèm | `T-KPD\to_ban-phim.png` | AP2 đặt cả `TitleHeight` khi dời bàn phím |
| PH-32 | AP0.5 | Bahnschrift đậm được DIAScreen đóng gói thành "Bahnschrift Regular" (font biến thiên) nên không bảo đảm đậm trên panel; DeltaSans không cài trên máy này | ghi nhận | Font không có bản đậm riêng / không có trên máy | `T-FONT\fonts-dong-goi.json` | AP1 không chọn hai font này |
| PH-33 | AP0.15 | Bộ mô phỏng không đổi được ngôn ngữ lúc chạy (`DefaultLanguage=1` vẫn hiện tiếng Anh) nên tiếng Việt và ngôn ngữ thứ ba chỉ kiểm được bằng exact lint, chưa kiểm được lúc chạy ở mức E3 | ghi nhận — độ phủ kiểm thử | Giới hạn công cụ thử | `T-CURSOR\p_CURSORV_sau-cham-x62.png`; `mo-phong-hmiapp.md` dòng 159–160 | Ca kiểm song ngữ lúc chạy đặt ở panel thật (AP0-P, G5) |
| PH-34 | AP0.19 | Bằng chứng AP0 lệch ở bốn chỗ, không đổi kết luận nào: (1) `T-DASH\ket-qua.json` ghi "KHONG VE" cho 22 đường và `T-USER\ket-qua_user3.json` ghi ô tên không có mực, vì script đo tìm điểm tối trong khi nét và chữ màu trắng; (2) dòng lỗi biên dịch của POS3 và MODEB chỉ được chép vào nhật ký, không lưu thành file; (3) nhật ký AP0.7 dẫn `bien-dich_071157.json`, file đúng là `bien-dich_070523.json`; (4) bản lưu `AP0_SO-DO-VA-KET-LUAN.md` ghi "42/42 khung viền liền" (đúng: 36 liền + 6 không viền) và "9 màu khác nhau" ở T-SCRIM (đúng: 7) | ghi nhận — bằng chứng | Script đo giả định mực tối; thiếu bước lưu bảng Output; chép số bằng tay | `T-DASH\man90.png`; `T-USER\user3_zoom_o-ten.png`; `bien-dich_070523.json`; `bien-dich_073052.json`; `T-DASH2\ket-qua.json`; `T-SCRIM\ket-qua.json` | Biên bản đã ghi số đúng. Khi chủ máy cho: sửa `chay_T.py` đo theo độ lệch so với nền; cho `dia_loi_bien_dich.py` lưu bảng Output ra file; biên dịch lại POS3 và MODEB để có file lỗi gốc |
| PH-35 | AP0.17 | Ô nhiệt nạp `$M23` trên bản T-KPD: nhập 200 được 2000; nhập 300 bị từ chối (giới hạn 250.0); nhập 25.5 ngay sau đó thì `$M23` vẫn 2000 | ghi nhận — chưa rõ | Chưa rõ: hộp báo lỗi của lần nhập trước còn mở, hay phím chấm | `T-KPD\ket-qua_pha2.json` khoá `M23`; `T-KPD\2_M23_nhap-300.png` | Thử lại nhập số lẻ ở AP2 khi dựng ô nhập mới |
| PH-36 | REV4.1 | `thiet-ke\NGU-NGHIA.md` mục 6, dòng B8 còn ghi "Chờ T-CURSOR (AP0)" trong khi T-CURSOR đã đạt và B8 đã vào v28 (ĐNTĐ-09) | ghi nhận — hồ sơ | File là đầu ra của AP0b, đang chờ duyệt cổng G0b với mã băm `329ab978…` nên không sửa ở Rev 4 | `NGU-NGHIA.md` dòng 265 | Cập nhật khi chủ máy duyệt G0b |
| PH-37 | AP1.5 | Arial Narrow trên máy dựng chỉ có 656 ký tự, thiếu chữ có dấu tiếng Việt (ư, ở, ờ, ả, ạ, ầ, ố, ệ, ộ, ẻ, ữ hiện thành ô vuông ở lần vẽ mockup đầu) | ghi nhận — font | Font thiếu bộ ký tự | mockup 01 lần vẽ đầu; đếm bảng ký tự của font | Chỉ dùng cho chuỗi Latin-1: `v28_layout.py` (`hep_duoc`) và K7 chặn; STYLEGUIDE §3 |
| PH-38 | AP1.0 | Cỡ 18 kiểu thường trên HMIApp trông gần như đậm, trong khi 16 và 20 kiểu thường mảnh; số nét trung vị (2 px ở cả 16, 18, 20) không bắt được | ghi nhận — font | Chưa rõ: cách làm mượt chữ ở cỡ 18 | `T-FONT4\zoom_luoi.png` hàng 2 và 4, cột 4; `zoom_cau.png` dòng 2 | Cỡ 18 chỉ dùng kiểu đậm; K2 chặn; xem lại trên panel thật (G5) |

## Đề nghị thay đổi kế hoạch

| ĐNTĐ-xx | Ngày | Nội dung | Lý do | Phương án | Quyết định chủ máy |
|---|---|---|---|---|---|
| ĐNTĐ-01 | 04/10 | Bỏ "nét đứt" khỏi R-COL-06, R-CUS-B9 và K28 | T-DASH không đạt: 0/47 khung và 0/28 đường ra nét đứt | Đường nền và đường REF vẽ nét liền màu nhạt; đường nối thẻ ↔ thiết bị dùng PNG hoặc nét liền; phân biệt đường đồ thị bằng độ sáng và bề dày. Sửa KE-HOACH dòng 207, 291, 413 và PHU-LUC-B (B.4, K28) | chờ chủ máy |
| ĐNTĐ-02 | 04/10 | Bỏ dòng "SVG gốc" ở KE-HOACH §5.5 | T-SVG không đạt: kho ảnh chỉ chứa bitmap | Icon PNG vẽ sẵn đúng cỡ từng ô, hoặc nguồn 4× thu nhỏ; cấm kéo giãn lên. Sửa KE-HOACH dòng 393 và PHU-LUC-B (B.4, K25) | chờ chủ máy |
| ĐNTĐ-03 | 04/10 | Hộp xác nhận không có nền mờ (K09) | T-SCRIM không đạt: màn phụ vẽ đặc | Màn phụ nhỏ, đặt tránh BT, ET, đồng hồ mẻ, chế độ, huy hiệu cảnh báo (R-NAV-07). Sửa PHU-LUC-B K09 | chờ chủ máy |
| ĐNTĐ-04 | 04/10 | Không có nhãn mốc chạy theo đường (K40) | T-POS không đạt: model không hỗ trợ đặt địa chỉ vị trí | Hàng mốc cố định + thanh tiến trình theo cờ W40094–96. Sửa PHU-LUC-B (B.4, K40) | chờ chủ máy |
| ĐNTĐ-05 | 04/10 | Chú giải đồ thị không bấm được (K42); đường nền B9 phải thiết kế lại (K39) | T-CURVE không đạt cả hai trên đồ thị 9.1 | v28: chú giải chỉ hiển thị. AP5: thử riêng phương án đồ thị X-Y trước khi nhận lời với khách. Sửa KE-HOACH dòng 291 và PHU-LUC-B (B.4, K39, K42) | chờ chủ máy |
| ĐNTĐ-06 | 04/10 | Font và thang chữ | T-FONT: DeltaSans không có trên máy; cỡ lớn chỉ có 40 / 48 / 64 / 72 / 96 | Bỏ DeltaSans; AP1 chọn Arial hoặc Noto Sans; quét cỡ dưới 40 ngay đầu AP1. Sửa KE-HOACH dòng 303 và PHU-LUC-B K22 | chờ chủ máy |
| ĐNTĐ-07 | 04/10 | Báo mất nhịp board tạm bằng macro HMI | T-HB đạt một phần: cờ bật trong 2,06–3,09 s, chỉ giữa nạp và xả | Đưa macro HB2 vào AP3; đo lại để chắc ≤ 3 s; phần còn lại chờ FW-02 | chờ chủ máy |
| ĐNTĐ-08 | 04/10 | Giữ cảnh báo nghiêm trọng tới khi thợ xác nhận, bằng macro HMI | T-ALM đạt (ô chốt `$990`); PH-05 | Đưa vào AP4, không chờ firmware; thiết kế chi tiết làm ở AP4 | chờ chủ máy |
| ĐNTĐ-09 | 04/10 | Con trỏ đồ thị (B8) vào v28 | T-CURSOR đạt: giá trị chép khớp 5/5 vị trí | `EnableAnchorLine` + `ValueCopyAddr` + thẻ số riêng; chừa 40 px trên cùng của đồ thị. Sửa KE-HOACH dòng 288 | chờ chủ máy |
| ĐNTĐ-01…09 | 04/10 | Quyết định của chủ máy cho cả 9 đề nghị | Lệnh L16 "ok cho phép đó, làm tiếp đi" sau khi đọc báo cáo G0; Claude đã đề nghị duyệt cả 9 | Áp vào hồ sơ Rev 4 bằng `script\sua_rev4.py` | **DUYỆT cả 9** (04/10/2026, L16) |
| ĐNTĐ-10 | 04/10 | Ô ngưỡng DE/FCs (`$M20`, `$M21`) phải chạm được trên màn vận hành: lưới 5.4 theo phương án hàng mốc cao 70 px; vùng vẽ đồ thị có thể nhỏ hơn v27 tới 8,4 % — lệch D10 (±1 %) | Câu trả lời 1 của cổng G0b: thợ có sửa ngưỡng giữa mẻ | Áp vào thiết kế AP1; bố cục cụ thể chốt bằng mockup ở G1; KE-HOACH §5.4 sửa khi lên Rev kế tiếp | **DUYỆT** (04/10/2026, L17) |
| ĐNTĐ-11 | 04/10 | Ô nhập nhiệt nạp `$M23` rời màn vận hành sang màn hồ sơ; màn vận hành chỉ hiển thị nhiệt nạp | Câu trả lời 4 của cổng G0b: thợ hiếm khi hoặc không chỉnh nhiệt nạp giữa hai mẻ | Áp vào thiết kế AP1; chốt ở G1 | **DUYỆT** (04/10/2026, L17) |
| ĐNTĐ-12 | 04/10 | Nhãn nguồn của gió, trống khi rang tự động: "Hồ sơ" / "Profile" thay cho "Tự động (theo hồ sơ)" của `NGU-NGHIA.md` mục 8 | Chữ gốc rộng khoảng 150 px; ô giá trị rộng 116 px và còn chứa nhãn trục | Ghi "Hồ sơ" / "Profile"; gas giữ "Tự động" / "Auto" kèm khoá. Claude đề nghị duyệt | chờ chủ máy (G1) |
| ĐNTĐ-13 | 04/10 | R-ICO-01: (a) ô lệnh máy dùng icon 24 thay vì 40; (b) bỏ tiêu chí số "phủ mực 0,12–0,25", thay bằng soát độ đậm đều trên tờ tổng hợp | (a) ô 88×70 phải chứa nhãn 2 dòng và đèn lệnh; (b) phủ mực phụ thuộc hình vẽ: 18/35 icon cỡ 24 ngoài khoảng (ký hiệu đơn 0,05–0,10; icon nhiều chi tiết 0,26–0,39) dù nét đúng 2 px | Giữ tiêu chí nét 2 ± 0,5 px; `do_icon.py` vẫn đo phủ mực. Claude đề nghị duyệt cả hai | chờ chủ máy (G1) |
| ĐNTĐ-14 | 04/10 | R-QA-04: 2 chỗ chữ cách biên khung dưới 8 px — mục "Cảnh báo" đang mở (6 px) và "Thực 48.5 rpm" (5 px) | Nhãn tiếng Việt cỡ tối thiểu 16 trên nút 86 px và ô 116 px; R-NAV-03 đòi chữ đậm cho mục đang mở | "Cảnh báo": chấp nhận 6 px (hoặc bỏ đậm, hoặc thu dock 88 → 86 px). Tốc độ trống: hiện số nguyên nếu AP2 làm được, không thì chấp nhận 5 px. Chi tiết: báo cáo G1 mục 5 | chờ chủ máy (G1) |

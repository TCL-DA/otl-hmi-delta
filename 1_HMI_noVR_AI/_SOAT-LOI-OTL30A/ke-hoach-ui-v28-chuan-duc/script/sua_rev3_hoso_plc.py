# -*- coding: utf-8 -*-
"""Rev 2 -> Rev 3 cho 00_HO-SO-CHUAN-BI.md va PHU-LUC-C (theo SOAT-KE-HOACH-Rev2.md). Chay 1 lan tren ban Rev 2."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rev3_lib import Doc

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ======================================================================== 00_HO-SO-CHUAN-BI.md
h = Doc(os.path.join(HS, '00_HO-SO-CHUAN-BI.md'))

h.thay_dong('| **Trạng thái** |', r'''| **Trạng thái** | ✅ **Chuẩn bị tài liệu: XONG (Rev 3 — đã soát lại theo chuẩn Đức; 20 quyết định đã chốt và được chủ máy duyệt 04/10/2026)** · ⛔ **CHƯA THI CÔNG — chỉ làm khi chủ máy ra lệnh "làm <gói>"** |''')
h.thay_dong('| Bản hồ sơ |', r'''| Bản hồ sơ | **Rev 3** — chốt 04/10/2026. Rev 2 → Rev 3: soát lại 26 điểm ([biên bản](SOAT-KE-HOACH-Rev2.md)), quyết định D1–D20, yêu cầu 58 → 64, lưới ô chạm 70 px, gói AP0-P / FW-01 / FW-02. Bản Rev 2 lưu ở `luu-tru\Rev2\`. Mã băm từng file ghi ở `NHAT-KY.md` mục "Mốc gốc (Rev 3)". Đổi hồ sơ sau mốc này phải lên Rev mới và ghi lý do. |''')
h.thay_dong('| Tài liệu chi tiết |', r'''| Tài liệu chi tiết | [KE-HOACH-v28.md](KE-HOACH-v28.md) (yêu cầu, thiết kế, gói việc, kiểm, rủi ro) · [Biên bản soát + sổ quyết định](SOAT-KE-HOACH-Rev2.md) · [Phụ lục A](PHU-LUC-A_phan-tich-giao-dien-Sang.md) · [Phụ lục B](PHU-LUC-B_nang-luc-Delta-binary.md) · [Phụ lục C](PHU-LUC-C_che-do-rang-man-chung.md) · [Phụ lục D](PHU-LUC-D_y-kien-Codex.md) · [NHAT-KY.md](NHAT-KY.md) · [trang-thai.json](trang-thai.json) |''')

# ---- 1. lenh
h.thay_dong('| # | Giờ (03/10/2026) | Lệnh |', '| # | Giờ (03/10/2026 nếu không ghi ngày) | Lệnh | Hệ quả trong hồ sơ |')
h.chen_sau('| L10 |', r'''| L11 | 04/10 | "quyết giùm luôn đi, đọc lại kế hoạch 1 lần nữa đi xem có gì bất ổn ko, chuẩn đức" | Biên bản soát 26 điểm; sổ quyết định D1–D20 |
| L12 | 04/10 | "tiếp đi" | Làm tiếp việc soát |
| L13 | 04/10 | "bắt tay vào sửa đi, duyệt" | Chủ máy duyệt biên bản soát và 20 quyết định; ra lệnh sửa **hồ sơ** thành Rev 3. Không phải lệnh thi công gói nào (Q1) |''')

# ---- 3. quy tac ky thuat
h.thay_dong('| TK2 |', r'''| TK2 | **Chuẩn Đức:** EN 60204-1 §7.5/§10.2.1/§10.3.2/§10.3.3 · EN 60073 · EN ISO 9241-110/112/125/210/303 · **VDI/VDE 3850 Blatt 3:2015 §6.2/§6.4/§6.5 + DIN EN ISO 9241-410** (ô chạm) · VDI 3699 · EN 62682 · EN ISO 12100/14118 · ranh giới an toàn EN ISO 13850/13849-1/**EN ISO 13577-2** (thay EN 746-2 từ 09/2024) | Lệnh L4; KE-HOACH §3 |''')
h.thay_dong('| TK3 |', r'''| TK3 | **AUTO và MANUAL dùng chung một màn vận hành.** Đổi chế độ chỉ ghi W40023. Ẩn/khoá theo trạng thái firmware (B5/B8; W40015 **chỉ cho gas**; W40001), không theo số màn. Khoá đổi chế độ khi đang có mẻ bằng **coil riêng tính từ W40001** — không dùng B2/B3. | Lệnh L7; Phụ lục C; D18 |''')
h.thay_dong('| TK6 |', r'''| TK6 | Bảng màu XÁM–ĐỎ–ĐEN đã duyệt ở màn 1. Bỏ "đỏ = đang bật"; đỏ thương hiệu chỉ ở logo và màn 1 (D1 đã quyết). | `project_hmi_otl30_man1_thiet_ke_lai`; D1 |''')
h.chen_sau('| TK9 |', r'''| TK10 | **Ô chạm ≥ 70 × 70 px (15 mm), khe ≥ 14 px (3 mm)** trên màn vận hành và hộp lệnh máy. Phần tử nhỏ hơn chỉ hiển thị. Ngoại lệ phải có biên bản ABW. UI/UX Pro Max khuyên 44/8 px (chuẩn điện thoại) — chuẩn máy thắng. (Rev 3) | VDI/VDE 3850 Blatt 3:2015 §6.2; D19 |
| TK11 | **Ba luật macro:** macro nền không tự ghi W40001 (không tự tắt mẻ đang chạy) · nút dừng mẻ luôn bấm được khi mẻ đang chạy · không khoá ô ± trống/gió theo nguồn gas. (Rev 3) | D18; S-02, S-03, S-07 |''')
h.chen_sau('| KT7 |', r'''| KT8 | **Quyết định không thay cho lệnh "làm".** D1–D20 đã chốt, nhưng mỗi gói (kể cả FW-01, FW-02, AP0-P) chỉ bắt đầu khi chủ máy gọi đúng tên gói. Lệch chuẩn có chủ đích ghi thành ABW-xx (mẫu §8). (Rev 3) | Q1; L13 |''')

# ---- 4. so quyet dinh
h.thay_khoi('## 4. Sổ quyết định — chờ chủ máy', '## 5. Sổ tay thi công từng bước', r'''## 4. Sổ quyết định — đã chốt (Rev 3)

Chủ máy uỷ quyền cho Claude quyết (L11) và duyệt (L13) ngày 04/10/2026. Lý do từng quyết định: [biên bản soát §3](SOAT-KE-HOACH-Rev2.md). Chủ máy đổi được bất kỳ quyết định nào trước cổng liên quan; sau cổng thì qua ĐNTĐ.

| Mã | Đã quyết | Áp vào gói |
|---|---|---|
| D1 | "Đang chạy" = xanh lá; đỏ chỉ cho lỗi/dừng; đỏ thương hiệu chỉ ở logo và màn 1 | AP1 |
| D2 | v28 = mức lõi + thử với người (P14, P17); AP4b sang v28.1 | AP1, AP6 |
| D3 | Dock lệnh máy cố định ở thanh dưới | AP1 |
| D4 | Xoá màn 3 ở v28 · khoá "AUTO chưa nạp hồ sơ" mọi màn, kiểm lúc bấm START · Đảo/Làm nguội hiện ở cả hai chế độ | AP3 |
| D5 | AP4b để v28.1; v28 bắt buộc R-ALM-04 (đủ chữ cho mọi mã) | AP4 |
| D6 | AP5 sau v28 | — |
| D7 | Không làm tiếng Đức; khe 3 cho ngôn ngữ nước dùng máy (tiếng Ba Lan khi giao khách) | AP0 (T-FONT), AP7 |
| D8 | Nền `#DADDE1` + thẻ trắng | AP1 |
| D9 | Đóng — gộp vào D13 | — |
| D10 | Nhấp nháy cùng màu · vùng vẽ đồ thị bằng v27 · chữ trục 12 có ABW-01 · nghĩa nhãn tra firmware | AP0b, AP1 |
| D11 | Mở gói FW-02 (đi cùng v28) | FW-02 |
| D12 | Ngữ nghĩa trước: AP0b → G0b → AP1 | AP0b |
| D13 | BT/ET cỡ 48 đậm (lùi 40 nếu lề < 8 px); đồng hồ mẻ 32 | AP0 (T-FONT), AP1 |
| D14 | Dải trạng thái 40 px ở góc trên phải, chỉ hiển thị; không có header ngang toàn màn | AP1 |
| D15 | B5, B6, B7, B10 vào v28; B8 nếu T-CURSOR đạt; B4 phần hiển thị; B9 theo AP5 | AP0b, AP1 |
| D16 | Mở gói FW-01 (khẩn) — **ưu tiên cao nhất** | FW-01 |
| D17 | v28 chỉ ghi chú "Cần quyền dịch vụ" + kiểm kê tham số nhóm bảo vệ | AP0b |
| D18 | Ba luật macro (TK11) + khoá đổi chế độ bằng coil riêng | AP0 (T-MODE), AP3 |
| D19 | Ô chạm ≥ 70 px, khe ≥ 14 px (TK10) | AP1, AP2 |
| D20 | Thử sớm trên panel thật (AP0-P) trước AP2 | AP0-P |

**Mọi gói đều chỉ còn cần lệnh "làm <gói>".** Gợi ý thứ tự: FW-01 (khẩn, độc lập) · AP0 song song AP0b · AP0-P khi có panel · rồi AP1.
''')

# ---- 5. so tay: AP0
h.thay_dong('   | T-FONT |', r'''   | T-FONT | (a) DeltaSans; (b) nhúng TTF (nếu DIAScreen có chỗ nhập); (c) đậm thật ở cỡ 40/48/56; (d) Rev 3: ký tự Ba Lan ą ć ę ł ń ó ś ź ż; (e) Rev 3: dấu thập phân của phần tử số; (f) Rev 3: bề rộng "215.0" cỡ 48 đậm | Đủ dấu chuỗi "Nhiệt độ hạt – Rang thường – Đầu đốt"; đậm thật; đủ ký tự Ba Lan; "215.0" cỡ 48 vừa ô 138 px với lề ≥ 8 px |''')
h.thay_dong('   | T-MODE |', r'''   | T-MODE | (a) Rev 3: nút W40023 khoá bằng **coil riêng do macro nền tính từ W40001** — chọn coil trống bằng `dpa_addr_free` + grep firmware; **không dùng B2/B3**; (b) ẩn/hiện theo B5; (c) khoá ô **gas** theo W40015 — dùng bit của word, hoặc coil phản chiếu qua macro; (d) Đảo/Làm nguội khi AUTO trên board ảo; (e) Rev 3: macro C.5 mới — nút dừng bấm được khi cửa xả mở, macro nền không ghi W40001 | (a) có biển cấm, W40023 không đổi, đúng cả khi B2 đảo chiều; (b)(c) đúng; (d) ghi lại hành vi; (e) đúng đặc tả C.5 |''')
h.chen_sau('   | T-CURSOR (Rev 2) |', r'''   | T-HB (Rev 3) | Dừng board ảo trong lúc HMIApp chạy: HMI có thanh ghi/bit hệ thống nào báo "không còn bị hỏi/ghi" không; macro so giây rang 3 s không đổi | Tìm ra cách báo mất board không cần firmware, hoặc kết luận phải chờ nhịp tim của FW-02 |
   | T-KPD (Rev 3) | Bàn phím số và popup xác nhận: vị trí, kích thước, có đặt được toạ độ không | Bàn phím/popup không che BT, ET, đồng hồ mẻ; nếu không đặt được thì ghi phương án lặp số trong hộp |''')
h.thay_chuoi('bảng **13** thử nghiệm', 'bảng **15** thử nghiệm')
h.chen_truoc('### AP0b — Đặc tả ngữ nghĩa', r'''### AP0-P — Thử sớm trên panel thật (cổng G0-P) — Rev 3

Chỉ làm khi có lệnh riêng "làm AP0-P" (D20). Cần một panel DOP-110CS không đang chạy sản xuất; nếu dùng panel của máy thì sao lưu project đang chạy trước và khôi phục ngay sau khi đo.

1. Nạp bản thử làm mượt (T3) và bản v27 lên panel.
2. Đo 10 lần mỗi bản: thời gian đổi màn 1 → 2, thời gian số BT cập nhật, độ trễ khi chạm.
3. Chụp ảnh màn hình thật: sọc màu ở viền mượt; độ chói nền `#DADDE1` dưới ánh xưởng.
4. Biên bản `thu-nghiem\BB_AP0-P.md`, mức bằng chứng E4. Khôi phục panel; kiểm mã băm project đã khôi phục.
5. **Dừng — chờ G0-P.**
''')

# ---- 5. so tay: AP0b
h.thay_dong('7. **Dừng — chờ G0b.**', r'''7. **Nguồn điều khiển từng cơ cấu** (§8, Rev 3): bảng giai đoạn (rảnh · làm nóng · START → trước nạp · đang rang · sau xả) × cơ cấu (gas, gió, trống) × chế độ, có dẫn dòng mã. Chỉ ra tín hiệu HMI nào dùng được để biết giai đoạn.
8. **Panel khởi động lại** (§9, Rev 3): W40001 và W40023 có nhớ qua tắt/bật không; firmware làm gì khi đọc thấy giá trị mặc định (dẫn dòng mã).
9. **Hồ sơ đổi giữa mẻ và khoá nút dừng** (§10, Rev 3): `sdRead` có chạy khi mẻ đang chạy không; có lý do nào buộc khoá START/STOP khi cửa xả mở không. Nếu có, lập ĐNTĐ cho D18.
10. **Mã ↔ chữ** (§11, Rev 3): danh sách mọi mã firmware có thể phát ↔ bảng chữ HMI; liệt kê mã thiếu chữ.
11. **Tham số nhóm bảo vệ** (§12, Rev 3): tham số ảnh hưởng tới bảo vệ (ngưỡng báo cháy, thời gian chờ lửa, giới hạn nhiệt…); ô nào đang sửa được mà không cần mật khẩu.
12. **Đối chiếu hồ sơ Codex 04** (§13, Rev 3): ca thử FAT 3 / SAT-12 nào phần HMI phải cấp đầu vào.
13. **Dừng — chờ G0b.**''')

# ---- 5. so tay: AP1..AP6
h.thay_dong('Cần qua G0b; cần D1, D2, D3, D7, D8, D12, D13, D14, D15 và 3 việc đầu của D10.', r'''Cần qua G0b. Các quyết định đã chốt ở §4. **Mọi chữ trên mockup lấy từ bảng AP0b** — không tự đặt nhãn mới khi vẽ. Lưới theo KE-HOACH §5.4 (ô chạm 70 px, khe 14 px).''')
h.thay_dong(r'3. `_script\ui_guard2.py` = `ui_guard` + danh sách cho phép', r'''3. `_script\ui_guard2.py` = `ui_guard` + danh sách cho phép `thiet-ke\cho-phep-doi-chuc-nang.json` (R-MOD và R-SAF-04, liệt kê `sid:nPartsID` + khoá/macro) + kiểm `BgColor`/`FontSize`/màu trạng thái/khoá chế độ/**ô chạm ≥ 70 px, khe ≥ 14 px**.''')
h.thay_dong('Cần D4.', 'D4 và D18 đã quyết (§4).')
h.thay_chuoi('xử lý màn 3 theo D4', 'xoá màn 3 sau khi kiểm 0 tham chiếu (D4)')
h.thay_chuoi('`ui_smoke` → 8 kịch bản C.6', '`ui_smoke` → 13 kịch bản C.6')
h.thay_dong(r'2. Báo cáo `bao-cao\G4_22-man.md`', r'''2. Báo cáo `bao-cao\G4_21-man.md` kèm bảng 21 màn × hạng mục kiểm (22 màn nguồn trừ màn 3) và bảng mã ↔ chữ của R-ALM-04.''')
h.thay_dong('4. AP4b (cần D5) và AP5 (cần D6, D11) chỉ làm khi có lệnh riêng.', '4. AP4b (v28.1) và AP5 (sau v28) chỉ làm khi có lệnh riêng.')
h.thay_dong('1. Chạy đủ P01–P15 (KE-HOACH §8).', '1. Chạy đủ P01–P24 (KE-HOACH §8) và điền bảng truy vết 8.1. Phần trên panel thật (P13, P14) chỉ làm khi có lệnh.')
h.thay_dong(r'2. Báo cáo `bao-cao\G5_tong-ket.md`', r'''2. Báo cáo `bao-cao\G5_tong-ket.md`: bảng 21 màn × hạng mục + bảng truy vết 64 yêu cầu + **toàn bộ** danh sách PH và ABW.''')

# ---- 5. so tay: AP7 + FW
h.thay_khoi('### AP7 — Phát hành (nghiệm thu)', '## 6. Tiêu chí ra của từng cổng', r'''### AP7 — Phát hành (nghiệm thu)

1. Gói phát hành đồng bộ: `OTL-30A-AI-<MMDD>-v28.dpa` + danh sách file kèm SHA-256 + phiên bản firmware tối thiểu (KE-HOACH §7.2).
2. `v28_THAY-DOI.md` (kèm 3 điểm đổi hành vi so với v27 — Phụ lục C.5) và `STYLEGUIDE.md`.
3. Trang manual đổi theo màn mới; tờ hướng dẫn 1 trang cho thợ; hướng dẫn hoàn tác theo bộ (HMI + firmware + tham số); mục cập nhật đánh giá rủi ro.
4. Cập nhật skill `dopsoft-dpa` (luật đo được ở Phụ lục B và ở AP0).
5. Biên bản nghiệm thu. Nạp panel chỉ khi có lệnh.

### FW-01 và FW-02 — gói firmware (ngoài v28, mỗi gói một lệnh) — Rev 3

Nội dung: KE-HOACH §7.2. Quy trình Q1–Q8 áp dụng như gói HMI, thêm:

1. **Trước khi sửa:** cây mã phải sạch. Hiện còn thay đổi chưa commit ở `Config.h`, `Define.h`, `Modbus_Master.h`, `Program.h` → hỏi chủ máy cho commit mốc gốc (không `git add -A`).
2. Sửa xong: build → `/memory-check` (RAM 20 KB) → board ảo (`tools/fw_sim`) phát từng mã/kịch bản → HMIApp xem hiển thị.
3. `enDebug = 0` trước khi phát hành. Không nạp board thật nếu không có lệnh riêng.
4. Ghi phiên bản firmware mới vào ma trận tương thích §7.2.

''')

# ---- 6. cong
h.thay_khoi('## 6. Tiêu chí ra của từng cổng', '## 7. Đặt tên và nơi lưu', r'''## 6. Tiêu chí ra của từng cổng

| Cổng | Đạt khi | Kiểm (KE-HOACH §8) |
|---|---|---|
| G0 | Đủ 15 biên bản thử nghiệm; bảng 51 kỹ thuật cập nhật; có ĐNTĐ cho mọi kết quả ❌ làm đổi kế hoạch | — |
| G0-P | Có số đo panel thật cho bản bật và bản tắt làm mượt; panel đã khôi phục đúng mã băm; quyết bật/tắt từng nhóm làm mượt | P13 (phần panel) |
| G0b | Bảng nghĩa lệnh + từ điển số liệu phủ 100 % nút/ô; quy tắc nguồn từng cơ cấu; bảng mã ↔ chữ; mỗi dòng có dẫn mã và mức E; truy vết B4–B10 đủ; các ĐNTĐ cho D18 (nếu có) đã được quyết | P16 |
| G1 | Mockup đạt R-COL-04, R-TXT-01, R-NAV-04 (70/14 px) theo script; checklist UI/UX Pro Max §1–§3 không còn mục High; chủ máy duyệt hình | P05, P07, P08, P11 trên mockup; P24 phần G1 |
| G2 | Test thư viện xanh; Codex không còn lỗi chặn | P15 |
| G3 | Màn 2 đạt P01–P04, P06, P09, P10, P12 (13/13 kịch bản), P19, P20, P23 | Như cột trái |
| G4 | Cả 21 màn, EN và VI, đạt P01–P11, P21, P24 | Như cột trái |
| G5 | P01–P24 (phần được phép) đạt; bảng truy vết 8.1 không còn dòng trống; vòng sửa xong; hồi quy sạch | Toàn bộ |

''')

# ---- 8. mau nhat ky
h.chen_sau('| ĐNTĐ-xx | Ngày | Nội dung | Lý do | Phương án | Quyết định chủ máy |', r'''
Biên bản lệch chuẩn (lệch có chủ đích so với một yêu cầu R-xx):
| ABW-xx | Ngày | Yêu cầu bị lệch | Lệch thế nào | Lý do | Biện pháp bù | Người duyệt |''')

# ---- 9. moc goc
h.thay_dong('| Firmware |', r'''| Firmware | `feat/roast-lab-datasource` @ `9581e14` + thay đổi **chưa commit** ở `Config.h`, `Define.h`, `Modbus_Master.h`, `Program.h` (đọc ở trạng thái đó). Rev 3 ghi mã băm 10 file đã dùng làm bằng chứng — xem nhật ký |''')
h.thay_dong('| Hồ sơ |', r'''| Hồ sơ | Mã băm các file hồ sơ Rev 3: `NHAT-KY.md`, mục "Mốc gốc (Rev 3)". Bản Rev 2 lưu ở `luu-tru\Rev2\` |''')

# ---- 10. viec treo
h.thay_dong('- Bản vá chiều khoá 02/10:', r'''- Bản vá chiều khoá 02/10: mã nguồn đã sửa 03/10, **chưa nạp**. `enDebug=1` chưa tắt (`project_ban_giao_otl30_0210`). **Rev 3: cả hai việc đưa vào FW-01; v28 không phát hành được trên firmware 02/10** (KE-HOACH §7.2).''')
h.thay_dong('- **(Rev 2) Firmware F-01 — nghiêm trọng:**', r'''- **Firmware F-01 — nghiêm trọng:** `MachineStatus.h` chỉ cho mã 401–412 lên HMI. Bị chặn: **413 BÁO CHÁY** (`Preheat.h:172`), 414 chờ lửa quá lâu/đã cắt gas (`Program.h:1891`), 417 cửa xả kẹt mở (`Program.h:2158`) và 415/416/418–421. Đã kiểm mã nguồn (E2). **Rev 3: đã quyết mở gói FW-01 (D16) — chờ lệnh "làm FW-01".**''')
h.thay_dong('- **(Rev 2) Firmware F-03:**', r'''- **Firmware F-03:** `Config.h:610` đặt `MACHINE_HAS_AUTO_ESCAPE_SWITCH 0` → công tắc `$M53` trên HMI v27 không có tác dụng (đúng điều khách Ba Lan B4 phàn nàn). Thuộc FW-01.''')
h.chen_sau('- **(Rev 2) Hồ sơ phản hồi khách Ba Lan của Codex**', r'''- **(Rev 3) Việc cần người hoặc thiết bị thật** (biên bản soát §4): thợ trả lời về ngưỡng DE/FCs và khoảng cách đọc số; panel thật cho AP0-P; khách xác nhận ngôn ngữ màn hình; đối chiếu bảng AP với sổ tay AIAG-VDA.''')

# ---- 11. muc luc
h.thay_dong('| `KE-HOACH-v28.md` |', r'''| `KE-HOACH-v28.md` | Mục tiêu, hiện trạng, cơ sở chuẩn, **64 yêu cầu** R-xx (Rev 3 thêm R-SEM-07, R-NAV-07, R-SAF-04, R-SAF-05, R-ALM-04, R-QA-05), thiết kế, gói việc, ma trận tương thích firmware, 24 ca kiểm + bảng truy vết, rủi ro, sổ quyết định |''')
h.thay_dong('| `PHU-LUC-C_che-do-rang-man-chung.md` |', r'''| `PHU-LUC-C_che-do-rang-man-chung.md` | Nguyên lý chế độ trong firmware, HMI hiện tại, ánh xạ gộp màn, macro mới (Rev 3: ba luật D18), 13 kịch bản thử, gói firmware FW-01/FW-02 |''')
h.chen_sau('| `PHU-LUC-D_y-kien-Codex.md` |', r'''| `SOAT-KE-HOACH-Rev2.md` | (Rev 3) Biên bản soát Rev 2: 26 điểm (5 nặng, 13 vừa, 8 nhẹ), sổ quyết định D1–D20 kèm lý do, việc còn mở, nguồn tra cứu chuẩn |
| `luu-tru\Rev2\` | Bản Rev 2 của các file đã sửa ở Rev 3 |''')
h.luu()

# ======================================================================== PHU-LUC-C
c = Doc(os.path.join(HS, 'PHU-LUC-C_che-do-rang-man-chung.md'))

c.chen_sau('Nguồn đã đọc:', r'''
**Rev 3 (04/10/2026):** sửa C.1–C.7 theo [biên bản soát](SOAT-KE-HOACH-Rev2.md) — các điểm S-02, S-03, S-04, S-06, S-07.''')
c.thay_dong('| Coil B2 |', r'''| Coil B2 | `LOCK_BUTTON_W` = 2 | Khoá lưu/chọn — đang khoá nút "Switch to AUTO" ở màn 1. **Chiều khoá phụ thuộc bản firmware:** máy thật đang chạy bản 02/10 bị ngược (rảnh = 1, đang rang = 0); bản sửa 03/10 chưa nạp. v28 không dùng B2 cho khoá chế độ (Rev 3, S-04) | Firmware |''')
c.thay_dong('⇒ **Giao diện đúng nguyên lý:**', r'''⇒ **Giao diện đúng nguyên lý:** khoá/mở ô ± **gas** theo nguồn firmware báo về (W40015), không theo chế độ và càng không theo màn. Ô ± trống/gió **không** được khoá theo W40015 (Rev 3, S-02).''')
c.thay_dong('Hạn chế hiện tại: firmware chỉ báo nguồn **gas**.', r'''Hạn chế hiện tại: firmware chỉ báo nguồn **gas** (`Modbus_Master.h:663-665`). Nguồn trống/gió chỉ trùng với gas từ lúc nạp tới lúc xả:

| Giai đoạn | Gas | Trống | Gió | `W40015` | Mã nguồn |
|---|---|---|---|---|---|
| Làm nóng (theo bản đọc 03/10) | Tự động | Thợ | Tự động | 2 | — |
| START → trước nạp, cả hai chế độ | Tự động | Không đổi (thợ) | Không đổi (thợ) | 2 | `Program.h:1845-1908` |
| Nạp → xả, rang thường | Thợ | Thợ | Thợ | 0 | `Program.h:1937-1941` |
| Nạp → xả, rang tự động | Tự động | Tự động | Tự động | 2 | `Program.h:1943-1947` |
| Sau xả hoặc huỷ mẻ | Thợ | Thợ | Thợ | 0 | `Program.h:2283-2286, 2349-2351` |

Hệ quả (Rev 3, S-02): nếu khoá ô ± trống/gió theo `W40015` thì ở hai dòng đầu thợ mất quyền chỉnh trống/gió dù firmware vẫn nghe thợ. Muốn khoá chính xác từng trục cần firmware báo thêm — FW-02 mục 3 (C.7).''')
c.chen_sau('- **Firmware phụ thuộc số màn ở đúng 1 chỗ:**', r'''- **(Rev 3, S-03) Macro nền tự tắt mẻ đang chạy.** Nhánh `W40001 = 0` chạy mỗi khi AUTO mà `W40119 ≠ 1`, không xét mẻ đang chạy. Firmware hạ `W40119` về 0 khi ô chọn không hợp lệ (`Program.h:474-482`) hoặc nạp lỗi/không có file (`:691, :802, :815-818`). START = 0 lúc đang rang là huỷ mẻ; gas còn cháy nếu `autoOff` = 0.
- **(Rev 3, S-07) Nút dừng mẻ bị khoá khi cửa xả mở.** START/STOP là một phần tử khoá bằng B3, mà `B3 = (W40008 ≠ 0)` — kể cả khi mẻ đang chạy (vòng mẻ tự động vẫn START = 1 lúc xả).
- **(Rev 3, S-04) B2 đang ngược chiều trên máy thật** (firmware 02/10): rảnh B2 = 1, đang rang B2 = 0. Mọi khoá dựa B2 chạy ngược cho tới khi nạp firmware đã sửa.''')

# ---- C.4
c.thay_dong('| Chỉ màn 3 | Chữ "AUTO" |', r'''| Chỉ màn 3 | Chữ "AUTO" | Thay bằng **chip chế độ** trên dải trạng thái (góc trên phải, chỉ hiển thị), đọc W40023 | — |''')
c.thay_dong('| Chỉ màn 3 | Tên hồ sơ', r'''| Chỉ màn 3 | Tên hồ sơ (5.2 `$M1000`) | Hàng mốc trong khung đồ thị | Luôn hiện |''')
c.thay_dong('| Chỉ màn 2 | Nút "MANUAL/AUTO"', r'''| Chỉ màn 2 | Nút "MANUAL/AUTO" (1.5 W40023) | **Nút chế độ 100 × 70 px cạnh START** (chip trên dải trạng thái chỉ hiển thị) | **Khoá khi `W40001` = 1 bằng coil riêng** (R-MOD-04, Rev 3) |''')
c.thay_dong('| Chỉ màn 2 | Số vòng mẻ', r'''| Chỉ màn 2 | Số vòng mẻ (6.1 `$M11`) | Hàng mốc "Mẻ x/y" + chỉnh ở Cài đặt | — |''')
c.thay_dong('| Chỉ màn 2 | Cài gas/trống/gió/chân không', r'''| Chỉ màn 2 | Cài gas/trống/gió/chân không (6.1 + 1.8/1.9 `$M36/$M34/$M35/$M48`) | Khối ± (nút 70 × 70 px) | **Gas:** khoá có biển cấm khi W40015 = 2. **Trống/gió/chân không:** không khoá theo W40015; chờ FW-02 báo nguồn riêng (R-MOD-06, Rev 3) |''')
c.thay_dong('| Chỉ màn 2 | Đảo (1.5 W40004)', r'''| Chỉ màn 2 | Đảo (1.5 W40004), Làm nguội (1.5 W40005) | Dock lệnh máy | Hiện ở cả hai chế độ; chỉ khoá kèm lý do nếu T-MODE cho thấy firmware tự động ghi đè (D4) |''')
c.thay_dong('| Màn 3 (5.1) + màn 2 (6.1) | Nhiệt nạp', r'''| Màn 3 (5.1) + màn 2 (6.1) | Nhiệt nạp `$M23` | Một ô 6.1. Trên màn vận hành hiện giá trị; vị trí ô nhập chốt ở G1 | Khoá bằng B8 khi AUTO (giữ logic cũ) |''')
c.thay_dong('| Cả hai | START/STOP', r'''| Cả hai | START/STOP (1.5 W40151, khoá B3) | Giữ, 170 × 70 px | Macro START viết lại (C.5); B3 chỉ chặn chiều bật (R-SAF-04) |''')

# ---- C.5
c.thay_khoi('## C.5 Logic macro sau khi gộp', '## C.6 Kịch bản thử', r'''## C.5 Logic macro sau khi gộp

Đây là đặc tả, **chưa làm**. Rev 3 viết lại theo ba luật của D18.

```
# Macro nền — dựa CHẾ ĐỘ, không dựa số màn. CHỈ TÍNH KHOÁ, KHÔNG BAO GIỜ ghi W40001.
IF W40001 == 0                                   # chưa có mẻ
   IF W40023 == 1 AND W40119 != 1  →  B3 = 1     # AUTO mà hồ sơ chưa nạp: khoá chiều BẬT (mọi màn)
   ELSE                            →  B3 = (W40008 != 0)   # như cũ: không cho bật khi cửa xả mở
ELSE                                             # đang có mẻ
   B3 = 0                                        # nút dừng mẻ luôn bấm được (R-SAF-04)
B5 = (W40023 == 1)                               # giữ
Bm = (W40001 == 1)                               # coil MỚI: khoá đổi chế độ (R-MOD-04)
# Macro đồng hồ: B8 = (W40023 == 1)              # giữ

# Nút START (một phần tử duy nhất) — điều kiện kiểm NGAY LÚC BẤM
IF W40151 == 1
   IF W40023 == 1 AND W40119 != 1                # AUTO mà hồ sơ chưa nạp → từ chối bật
      W40151 = 0
   ELSE IF W40023 == 0 AND W40016 > 0 AND W40001 == 0   # rang thường + có ô hồ sơ → hỏi ghi đè
      OPENSCREEN(16) ; W40151 = 0
   ELSE
      W40001 = 1
IF W40151 == 0 → W40001 = 0                      # người bấm dừng
```

`Bm` là một coil trống, chọn ở AP0 (T-MODE) bằng `dpa_addr_free` + grep firmware để chắc firmware không ghi vào.

**Khác hành vi v27 ở 3 điểm — đã duyệt (D4, D18):**

1. Khoá "AUTO chưa nạp hồ sơ" áp ở mọi màn (trước chỉ áp khi không đứng ở màn 2) — vá lỗ hổng nêu ở C.3.
2. Macro nền không còn tự ghi `W40001 = 0` → mẻ đang chạy không bị huỷ khi `W40119` về 0. Chống đổi ô hồ sơ giữa mẻ là việc của khoá chọn (B2, cần firmware đã sửa chiều khoá) và của firmware (FW-02 mục 5).
3. Khi mẻ đang chạy, nút START/STOP không bị khoá bởi trạng thái cửa xả.

AP0b phải xác minh firmware không có lý do buộc giữ hành vi cũ ở điểm 2 và 3. Nếu có, lập ĐNTĐ trước khi làm AP3.

''')

# ---- C.6
c.thay_khoi('## C.6 Kịch bản thử', '## C.7 Đề xuất sửa firmware', r'''## C.6 Kịch bản thử

Chạy trên HMIApp + board ảo firmware (`run_system.py`), bộ nhớ $M riêng. Rev 3: 13 kịch bản.

| # | Kịch bản | Kỳ vọng |
|---|---|---|
| 1 | Rang thường: chọn ô hồ sơ → START → hỏi ghi đè → nạp → xả | Như v27; log SD bắt đầu/kết thúc; không đổi màn |
| 2 | Chuyển sang tự động khi máy rảnh | W40023 = 1; `progStatus` = 2; chip đổi; popup 17; **vẫn màn 2** |
| 3 | Tự động, chưa nạp hồ sơ (W40119 = 0) → bấm START, thử ở màn 2 và ở một màn khác | START bị từ chối (W40001 vẫn = 0) + khoá B3 = 1 |
| 4 | Tự động, nạp hồ sơ OK → START → tới bước nạp | W40015 = 2 → ô ± **gas** khoá có biển cấm; % thực chạy theo hồ sơ |
| 5 | Đang có mẻ (START = 1) → chạm nút chế độ ở màn 2 và nút "Switch to AUTO" ở màn 1 | Biển cấm + lý do; W40023 không đổi. Lặp lại với B2 = 0 và B2 = 1 để chứng minh không phụ thuộc chiều khoá của firmware |
| 6 | Tự động → BT tới nhiệt xả | Tự xả; sang vòng mẻ; nguồn trả về thợ (W40015 = 0) → ô ± gas mở lại |
| 7 | Mở màn hồ sơ 6/12/13 | Firmware vẫn đọc danh sách SD (SCRNUM đúng) |
| 8 | PC_Link đổi chế độ từ app | HMI khớp W40023; chip đổi; không đổi màn. Khi đang có mẻ: ghi lại hành vi (firmware hiện vẫn nhận — chờ FW-02 mục 1) |
| 9 | (Rev 3) Tắt rồi bật lại HMIApp giữa mẻ, board ảo vẫn chạy | Ghi W40001, W40023, `progStep`, lệnh gas trước và sau. Đạt khi: HMI không tự phát lệnh nào; không cơ cấu nào tự chạy lại; màn hiện đúng trạng thái firmware. Hành vi firmware (huỷ mẻ, cắt gas) ghi thành bảng để quyết FW-02 mục 4 |
| 10 | (Rev 3) Tự động đang chạy → `W40119` về 0 (ghi qua `emu_write`, và bằng cách chọn ô hồ sơ trống) | W40001 giữ nguyên = 1; macro không huỷ mẻ; màn báo hồ sơ không hợp lệ |
| 11 | (Rev 3) Dừng board ảo khi đang rang và khi máy rảnh | Đang rang: lớp "MẤT KẾT NỐI BOARD" hiện ≤ 3 s (nhịp tạm bằng giây rang). Máy rảnh: ghi "chờ FW-02" |
| 12 | (Rev 3) Vòng mẻ tự động, cửa xả đang mở (W40008 ≠ 0, START = 1) → bấm STOP | Bấm được; W40001 = 0 |
| 13 | (Rev 3) Cả hai chế độ: từ START tới trước khi nạp (W40015 = 2) → chỉnh ô ± trống và gió | Chỉnh được; firmware nhận giá trị (trống/gió vẫn nguồn thợ) |

''')

# ---- C.7
c.thay_khoi('## C.7 Đề xuất sửa firmware', None, r'''## C.7 Sửa firmware — chia hai gói (Rev 3)

Mỗi gói cần lệnh riêng; nạp board chỉ khi có lệnh. Bảng đầy đủ và ma trận tương thích: KE-HOACH mục 7.2.

**FW-01 — khẩn (D16):** bộ lọc mã 413–421 · công tắc `$M53` · bản sửa chiều khoá 03/10 · `enDebug = 0` · commit mốc gốc.

**FW-02 — đi cùng v28 (D11):**

1. **Từ chối đổi chế độ khi đang có mẻ:** trong `Modbus_Master.h:671`, nếu `progStep > 0` thì ghi trả W40023 về giá trị cũ và đặt mã trạng thái báo HMI. HMI đã khoá (R-MOD-04); firmware khoá thêm một lớp để chặn cả đường PC_Link.
2. **Nhịp tim board → HMI:** một thanh ghi tăng mỗi giây, ghi vô điều kiện (R-SEM-07).
3. **Báo nguồn trống và gió riêng:** thanh ghi (hoặc bit) báo `naviSourceDRUM` và `naviSourceAIR` để khoá ô ± chính xác từng trục (R-MOD-06).
4. **Panel khởi động lại:** không coi thanh ghi HMI về mặc định là lệnh dừng mẻ hay đổi chế độ. Phương án chốt sau AP0b (R-SAF-05).
5. **Bỏ qua đổi ô hồ sơ** (`SELECT_FILE`) khi mẻ đang chạy.
6. **Sửa chú thích** `CONTROL_NAVI_W 15 //40013` → `//40015`.
''')
c.luu()

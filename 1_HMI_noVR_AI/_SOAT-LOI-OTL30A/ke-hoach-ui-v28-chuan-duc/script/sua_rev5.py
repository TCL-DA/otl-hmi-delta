# -*- coding: utf-8 -*-
"""Rev 4 -> Rev 5: cong G1 dat 04/10/2026 (lenh L18 "duyet G1"); ap 5 de nghi DNTD-10..14 vao ho so.
   DNTD-10, 11 da duyet o G0b (L17) nhung chua sua KE-HOACH ("chot o G1"); DNTD-12..14 duyet o G1.
   Sua 3 file: KE-HOACH-v28.md, 00_HO-SO-CHUAN-BI.md, thiet-ke/NGU-NGHIA.md.
   Moi phep sua phai khop DUNG MOT vi tri (rev3_lib). Chi ghi file khi MOI phep sua deu khop."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rev3_lib import Doc

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# =====================================================================================
# 1. KE-HOACH-v28.md
# =====================================================================================
k = Doc(os.path.join(HS, 'KE-HOACH-v28.md'))

k.thay_dong('| **Trạng thái** | **Rev 4 —',
            '| **Trạng thái** | **Rev 5 — CỔNG G1 ĐẠT (04/10/2026).** Rev 5 chốt thiết kế AP1 ([báo cáo G1](bao-cao/G1_thiet-ke.md)) và áp 5 đề nghị thay đổi ĐNTĐ-10…14. Rev 4 áp ĐNTĐ-01…09 sau thử khả thi AP0 ([báo cáo G0](bao-cao/G0_kha-thi.md)). Rev 3 đã soát lại 26 điểm theo [biên bản soát](SOAT-KE-HOACH-Rev2.md); 20 quyết định D1–D20 đã chốt và được chủ máy duyệt. Chưa sửa file `.dpa` thật nào. Chỉ thi công khi chủ máy ra lệnh "làm <gói>". |')
k.thay_dong('| Ngày lập | 03/10/2026', '| Ngày lập | 03/10/2026 · Rev 3: 04/10/2026 · Rev 4: 04/10/2026 · Rev 5: 04/10/2026 |')

# --- muc 0: them muc 11 ---
k.chen_sau('    Các quyết định D13, D18 và D4 giữ nguyên',
           '''
11. **Rev 5 — sau thiết kế AP1** ([báo cáo G1](bao-cao/G1_thiet-ke.md)): cổng G0b đạt (lệnh L17), cổng G1 đạt 04/10/2026 (lệnh L18); 5 đề nghị thay đổi đã duyệt và áp vào bản này:
    - ngưỡng DE/FCs chạm được ngay trên màn vận hành: hàng mốc cao 70 px, phần tử đồ thị 710×422, nhỏ hơn v27 8,4 % (ĐNTĐ-10, lệch D10 đã duyệt); ô nhập nhiệt nạp chuyển sang màn hồ sơ (ĐNTĐ-11);
    - nhãn nguồn gió, trống khi máy chạy theo hồ sơ ghi "Hồ sơ" / "Profile" (ĐNTĐ-12);
    - icon ô lệnh máy cỡ 24; tiêu chí phủ mực icon thay bằng soát độ đậm đều (ĐNTĐ-13);
    - hai ngoại lệ lề chữ của R-QA-04 (ĐNTĐ-14); ba biên bản lệch chuẩn: ABW-01 mở rộng, ABW-02, ABW-03;
    - thang chữ đã quét đủ (T-FONT4): cỡ 18 chỉ dùng kiểu đậm; Arial Narrow chỉ cho chuỗi Latin-1 (PH-37, PH-38).

    Thiết kế đóng băng: mã băm ở `NHAT-KY.md` mục "Mốc thiết kế G1"; quy cách ở `thiet-ke\\STYLEGUIDE.md`.''')

# --- muc 2: bang so sanh ---
k.thay_chuoi('Vùng vẽ 710×460, bằng v27 trong 0,2 % (lưới 5.4)',
             'Phần tử đồ thị 710×422, nhỏ hơn v27 8,4 % vì hàng mốc cao 70 px để ngưỡng chạm được (lưới 5.4; Rev 5, ĐNTĐ-10)')

# --- muc 4: yeu cau ---
k.thay_chuoi('ghi thành biên bản lệch chuẩn ABW-01. (Rev 3, S-20, S-26)',
             'ghi thành biên bản lệch chuẩn ABW-01 (Rev 5: gồm cả 3 chữ đơn vị trục, duyệt ở G1). (Rev 3, S-20, S-26)')
k.thay_dong('| R-TXT-05 | Chữ đậm chỉ dùng',
            '| R-TXT-05 | Chữ đậm thật ở mọi cỡ có trên panel (T-FONT, T-FONT4). **Cỡ 18 chỉ dùng kiểu đậm**: kiểu thường trông gần như đậm (PH-38); cần chữ thường thì dùng 16 hoặc 20. Arial Narrow chỉ cho chuỗi Latin-1: font trên máy dựng thiếu chữ có dấu tiếng Việt (PH-37). (Rev 5) | Luật đo v27; T-FONT4 | Ảnh runtime | T |')
k.thay_dong('| R-ICO-01 | Một họ icon nét',
            '| R-ICO-01 | Một họ icon nét: lưới 24, nét 2 px đầu tròn ở mọi cỡ, một màu mực. Cỡ 24 (thẻ, ô lệnh máy), 28 (điều hướng, nút ±), 40 (ô thiết bị lớn, nếu có). Icon thiết bị tự vẽ cùng nét. (Rev 5, ĐNTĐ-13) | UI/UX Pro Max `icon-style-consistent`; Sáng | Đo nét 2 ± 0,5 px bằng thước chuẩn; độ đậm đều — soát trên tờ tổng hợp (Rev 5: bỏ tiêu chí số phủ mực) | A |')
k.thay_chuoi('Phần tử nhỏ hơn 70 px (dải trạng thái, hàng mốc) chỉ hiển thị, không nhận chạm.',
             'Phần tử nhỏ hơn 70 px (dải trạng thái, ô mốc) chỉ hiển thị, không nhận chạm; giếng ngưỡng DE/FCs trong hàng mốc là ô chạm 70 × 70 (Rev 5, ĐNTĐ-10).')
k.thay_chuoi('không nơi nào dưới 44 px. (Rev 3, S-01, D19)',
             'không nơi nào dưới 44 px. Ngoại lệ đã duyệt ở G1: ABW-02 (vùng chạm đồ thị cách giếng ngưỡng 8 px), ABW-03 (ô tên hồ sơ 44 px). (Rev 3, S-01, D19; Rev 5)')
k.thay_dong('| R-QA-04 | Mọi kết quả ghi',
            '| R-QA-04 | Mọi kết quả ghi **mức bằng chứng E0–E5** (Phụ lục D). Chữ cách biên khung ≥ 8 px ngang, ≥ 4 px dọc; ngoại lệ đã duyệt ở G1: mục điều hướng "Cảnh báo" khi đang mở 6 px, "Thực 48.5 rpm" 5 px nếu AP2 không hiện được số nguyên (Rev 5, ĐNTĐ-14). Kiểm chữ ở **mọi State**, không chỉ State 0 (giới hạn của `dpa_exact_lint`). (Rev 2) | Codex C16; hồ sơ 03 MEAS-005; reviewer Russell | Báo cáo + script (K12 của `thiet-ke\\kiem_mockup.py`) | A |')

# --- muc 5: khai niem thiet ke ---
k.thay_dong('## 5. Khái niệm thiết kế', '## 5. Khái niệm thiết kế — qua UI/UX Pro Max (đã chốt ở G1, Rev 5)')
k.thay_chuoi('Cỡ dưới 40 chưa quét (cỡ 16 và 24 đã thấy chạy): AP1 quét cỡ 12…36 trước khi lập token; các dòng 12–32 của bảng trên chờ kết quả đó.',
             'Rev 5 (T-FONT4, AP1): cỡ có thật dưới 40 là 12, 14, 16, 18, 20, 22, 24, 28, 32, 36 (khai 26 hay 30 ra 28, khai 34 ra 36); mọi dòng của bảng trên đều có thật. Cỡ 18 chỉ dùng kiểu đậm (R-TXT-05).')
k.thay_dong('Rev 3 — dựng lại theo ô chạm 70 px',
            'Rev 3 — dựng lại theo ô chạm 70 px / khe 14 px (R-NAV-04) và dải trạng thái ở góc trên phải (D14). **Rev 5: chốt ở G1 (04/10/2026)** theo mockup `thiet-ke\\mockup\\` và bảng toạ độ `_script\\v28_layout.py` — nguồn duy nhất; bảng dưới chỉ tóm tắt.')
k.thay_dong('| Khung đồ thị |',
            '| Hàng mốc | x 8–718, y 8–78 | Ô đầu: tên hồ sơ · đồng hồ mẻ cỡ 32 · chế độ hoặc mẻ x/y. Các ô Charge · TP · DE · FCs · DEV · DROP (nhiệt và giờ ghi "Đã ghi nhận"; chấm đặc = đã qua). Giếng ngưỡng DE/FCs 70 × 70 ghi "Ngưỡng". Thanh tiến trình 3 đoạn y 80–84 theo cờ W40094–96 (Rev 5, ĐNTĐ-10, ĐNTĐ-04) | Chỉ 2 giếng ngưỡng |\n'
            '| Đồ thị (phần tử 9.1) | x 8–718, y 86–508 | Vùng vẽ x 54–678, y 101–480. Lớp phủ số gốc của đồ thị chiếm 40 px trên cùng (y 86–126): không đặt phần tử khác chồng lên dải đó; giá trị tại con trỏ hiện ở thẻ số riêng (Rev 4, ĐNTĐ-09) | Cả phần tử (đặt con trỏ, T-CURSOR đạt); cách giếng ngưỡng 8 px — ABW-02 |')
k.thay_dong('| Chế độ · START/STOP |',
            '| Chế độ · START/STOP | y 406–476 | Nút chế độ 112 × 70 (khoá khi đang có mẻ) · khe 14 · START/STOP 158 × 70 (Rev 5) | Có |')
k.thay_dong('| Nhiệt nạp | y 476',
            '| Thẻ số con trỏ | y 482–508 | 4 giá trị tại con trỏ đồ thị (ĐNTĐ-09). Nhiệt nạp hiện ở ô Charge của hàng mốc; ô nhập nhiệt nạp ở màn hồ sơ (Rev 5, ĐNTĐ-11) | Không |')
k.thay_chuoi('Trái: 3 mục điều hướng 84 px (Cài đặt · Hồ sơ · Cảnh báo/Nhật ký). Vạch chia.',
             'Trái: 3 mục điều hướng 86 px (Cài đặt · Hồ sơ · Cảnh báo/Nhật ký). Vạch chia nằm giữa khe 14 px (Rev 5).')
k.thay_dong('- Cột phải: 48 → 56 →',
            '- Cột phải: 48 → 56 → 140 → 154 → 224 → 238 → 308 → 322 → 392 → 406 → 476; thẻ con trỏ 482–508 ≤ 508 ✓.')
k.thay_dong('- Bề ngang cột phải:',
            '- Bề ngang cột phải: 70 + 14 + 116 + 14 + 70 = 284 ✓; hàng nút 112 + 14 + 158 = 284 ✓ (Rev 5).')
k.thay_dong('- Thanh dưới: 3 × 84',
            '- Thanh dưới: 3 × 86 + 2 × 14 = 286; khe 14 có vạch chia; 7 × 88 + 6 × 14 = 700; tổng 1.000 ≤ 1.008 ✓ (Rev 5).')
k.thay_dong('| **Rev 3 (dải trạng thái góc phải, ô chạm 70 px)** |',
            '| Rev 3 (dải trạng thái góc phải, ô chạm 70 px; hàng mốc 32 px chỉ hiển thị) | 710×460 | 326.600 px² | −0,2 % |')
k.thay_dong('| Rev 3 nếu thợ cần sửa ngưỡng DE/FCs giữa mẻ',
            '| **Rev 5 — chốt ở G1:** thợ sửa ngưỡng DE/FCs giữa mẻ (G0b câu 1) → hàng mốc cao 70 px để chạm được (ĐNTĐ-10) | 710×422 | 299.620 px² | **−8,4 %** |')
k.thay_dong('Ngưỡng DE/FCs hiện trong hàng mốc.',
            'Ngưỡng DE/FCs nằm trong hàng mốc. Chủ máy trả lời ở G0b: thợ có sửa ngưỡng giữa mẻ → dùng dòng cuối bảng; lệch D10 (±1 %) đã duyệt qua ĐNTĐ-10 (Rev 5).')
k.chen_sau('**Rev 4 (sau AP0):** hộp xác nhận',
           '\n**Rev 5 (G1):** quy cách từng thành phần chốt ở `thiet-ke\\STYLEGUIDE.md` mục 6; toạ độ ở `_script\\v28_layout.py`.')

# --- muc 7: goi va cong ---
k.chen_sau('Rev 4: AP0 xong, cổng G0 đạt 04/10/2026.',
           '\nRev 5: AP0b và AP1 xong; cổng G0b và G1 đạt 04/10/2026. AP2 nhận thêm việc: luật chữ đo ở AP1 vào bộ gác, thử hiện tốc độ trống bằng số nguyên (ĐNTĐ-14) — sổ tay ở `00_HO-SO-CHUAN-BI.md` §5.')
k.thay_dong('| G0b | Bảng nghĩa lệnh',
            '| G0b | Bảng nghĩa lệnh, từ điển số liệu, quy tắc nguồn từng cơ cấu, nhãn song ngữ, truy vết yêu cầu khách. **Đạt 04/10/2026** (lệnh L17) — 7 câu trả lời ở `thiet-ke\\NGU-NGHIA.md` mục 7.1; ĐNTĐ-10, ĐNTĐ-11 duyệt |')
k.thay_dong('| G1 | Mockup + token',
            '| G1 | Mockup + token — chỗ chủ máy chốt "nhìn". **Đạt 04/10/2026** (lệnh L18) — báo cáo `bao-cao\\G1_thiet-ke.md`; ĐNTĐ-12…14, ABW-01 (mở rộng), ABW-02, ABW-03 đã duyệt (Rev 5) |')

# --- muc 10: so quyet dinh ---
k.thay_dong('| D10 | 4 việc treo từ v27 |',
            '| D10 | 4 việc treo từ v27 | Nhấp nháy cùng màu, 1–2 lần/giây · vùng vẽ đồ thị bằng v27 (±1 %) — **Rev 5: phần tử đồ thị 710×422 (−8,4 %) theo ĐNTĐ-10** · chữ trục cỡ 12 có biên bản ABW-01 · nghĩa nhãn tra firmware ở AP0b |')

# --- muc 11: ho so ---
k.thay_dong('  bao-cao\\', '  bao-cao\\      ← báo cáo cổng: G0_kha-thi.md (Rev 4), G1_thiet-ke.md (Rev 5)')
k.thay_dong('  thu-nghiem\\', '  thu-nghiem\\   ← AP0: bản thử, số đo, 15 biên bản BB_T-*.md · AP1: T-FONT4, BB_T-FONT4.md')
k.thay_dong('  thiet-ke\\', '  thiet-ke\\     ← AP0b: NGU-NGHIA.md · AP1: tokens, icons, mockup, STYLEGUIDE.md, checklist-uiux.md, kiem_mockup.py (đóng băng ở G1)')
k.thay_dong('  luu-tru\\', '  luu-tru\\      ← bản Rev 2, Rev 3, Rev 4 của các file đã sửa; G0b: NGU-NGHIA trước G0b')
k.chen_sau('| `sua_rev4.py`, `kiem_rev4.py` |',
           '| `sua_rev5.py`, `kiem_rev5.py` | Các phép sửa Rev 4 → Rev 5 theo ĐNTĐ-10…14 sau cổng G1 và bộ kiểm |')

# =====================================================================================
# 2. 00_HO-SO-CHUAN-BI.md
# =====================================================================================
h = Doc(os.path.join(HS, '00_HO-SO-CHUAN-BI.md'))

h.thay_dong('| **Trạng thái** | **Rev 4 (04/10/2026)',
            '| **Trạng thái** | **Rev 5 (04/10/2026) — thi công theo từng lệnh.** Xong: FW-01 (mã + mô phỏng; chưa nạp, chưa commit) · AP0 (cổng G0 đạt) · AP0b (cổng G0b đạt) · AP1 (cổng G1 đạt; thiết kế đóng băng). ⛔ Gói kế tiếp (AP2, AP0-P…) chỉ làm khi chủ máy ra lệnh "làm <gói>". Trạng thái mới nhất: `trang-thai.json` và `NHAT-KY.md` |')
h.thay_dong('| Bản hồ sơ | **Rev 4**',
            '| Bản hồ sơ | **Rev 5** — chốt 04/10/2026. Rev 4 → Rev 5: cổng G1 đạt, áp 5 đề nghị ĐNTĐ-10…14 ([báo cáo G1](bao-cao/G1_thiet-ke.md)); sửa KE-HOACH (lưới 5.4, R-TXT-05, R-ICO-01, R-NAV-04, R-QA-04, cổng), sổ tay B0 / AP1 / AP2 và `thiet-ke\\NGU-NGHIA.md` mục 8; số yêu cầu giữ 65. Bản Rev 4 lưu ở `luu-tru\\Rev4\\`. Rev 3 → Rev 4: áp ĐNTĐ-01…09 sau thử khả thi AP0 ([báo cáo G0](bao-cao/G0_kha-thi.md)); yêu cầu 64 → 65 (thêm R-ALM-05); bản Rev 3 ở `luu-tru\\Rev3\\`. Rev 2 → Rev 3: soát lại 26 điểm ([biên bản](SOAT-KE-HOACH-Rev2.md)), quyết định D1–D20, yêu cầu 58 → 64; bản Rev 2 ở `luu-tru\\Rev2\\`. Mã băm từng file ghi ở `NHAT-KY.md` mục "Mốc gốc (Rev 5)". Đổi hồ sơ sau mốc này phải lên Rev mới và ghi lý do. |')
h.chen_sau('| L16 | 04/10 |',
           '| L17 | 04/10 | "hỏi đi", rồi trả lời 7 câu hỏi cổng G0b và chọn "Duyệt G0b, làm AP1" | Cổng G0b đạt; mở gói AP1 (thiết kế + mockup, không đụng `.dpa` thật, dừng ở G1). Câu 7 ("như cũ, ko sửa gì thêm"): Claude hiểu là giữ phần cân như v26 |\n'
           '| L18 | 04/10 | "duyệt G1" | Chủ máy duyệt cổng G1: 6 mockup, ĐNTĐ-12…14 theo phương án Claude đề nghị, ABW-01 (mở rộng), ABW-02, ABW-03, chữ mới ở phụ lục A báo cáo G1; cho đóng băng thiết kế và sửa **hồ sơ** thành Rev 5. Lệnh không nêu gói kế tiếp nên chưa mở AP2 |')
h.thay_dong('| D10 | Nhấp nháy cùng màu',
            '| D10 | Nhấp nháy cùng màu · vùng vẽ đồ thị bằng v27 (Rev 5: 710×422, −8,4 % theo ĐNTĐ-10) · chữ trục 12 có ABW-01 · nghĩa nhãn tra firmware | AP0b, AP1 |')
h.chen_sau('3. Đọc `so-loi-va-luat-toc-do.md`',
           '3a. (Rev 5) Từ AP2 đọc thêm `thiet-ke\\STYLEGUIDE.md` (đóng băng ở G1). Từ Rev 5, `script\\b0_kiem_moc_goc.py` kiểm cả mã băm thiết kế G1 (`moc_goc.thiet_ke_G1`); lệch là dừng, đổi thiết kế phải qua ĐNTĐ.')
h.chen_sau('8. **Dừng — chờ G1.**',
           '\n   **Kết quả (Rev 5):** AP1 xong 04/10/2026; cổng G1 đạt (lệnh L18). Báo cáo `bao-cao\\G1_thiet-ke.md`; mockup `thiet-ke\\mockup\\`; `thiet-ke\\STYLEGUIDE.md`; `thiet-ke\\checklist-uiux.md`; biên bản `thu-nghiem\\BB_T-FONT4.md`. Thiết kế đóng băng: mã băm ở `NHAT-KY.md` mục "Mốc thiết kế G1". Đổi thiết kế từ đây phải qua ĐNTĐ.')
h.chen_sau('3a. (Rev 4, ĐNTĐ-09) Thành phần đồ thị',
           '3b. (Rev 5, G1) Bộ gác `ui_guard2.py` thêm các luật đã đo ở AP1: chữ cách biên khung ≥ 8 px ngang / ≥ 4 px dọc, trừ 2 ngoại lệ ĐNTĐ-14; cỡ 18 chỉ kiểu đậm; Arial Narrow chỉ cho chuỗi Latin-1; dải 40 px trên cùng của đồ thị không có phần tử khác. Chữ thường trên HMIApp rộng hơn chữ đậm (T-FONT4) → đo lại các ô sát lề trên runtime.\n'
           '3c. (Rev 5, ĐNTĐ-14) Thử phần tử số Delta hiện tốc độ trống thực bằng số nguyên ("Thực 48 rpm"). Làm được thì bỏ ngoại lệ 5 px; không thì giữ ngoại lệ.\n'
           '3d. (Rev 5) Toạ độ lấy từ `_script\\v28_layout.py` (đóng băng ở G1); không gõ lại toạ độ bằng tay.')
h.thay_dong('| Hồ sơ | Mã băm các file hồ sơ Rev 4',
            '| Hồ sơ | Mã băm các file hồ sơ Rev 5: `NHAT-KY.md`, mục "Mốc gốc (Rev 5)". Bản Rev 4 lưu ở `luu-tru\\Rev4\\`, Rev 3 ở `luu-tru\\Rev3\\`, Rev 2 ở `luu-tru\\Rev2\\` |\n'
            '| Thiết kế (G1) | Mã băm token, bảng toạ độ, bộ icon, mockup, styleguide: `NHAT-KY.md` mục "Mốc thiết kế G1"; B0 kiểm tự động (`moc_goc.thiet_ke_G1`) |')
h.thay_chuoi('thợ trả lời về ngưỡng DE/FCs và khoảng cách đọc số; panel thật cho AP0-P',
             'panel thật cho AP0-P (câu hỏi cho thợ về ngưỡng DE/FCs và khoảng cách đọc số đã trả lời ở G0b — Rev 5)')
h.chen_sau('| `luu-tru\\Rev3\\` |', '| `luu-tru\\Rev4\\` | Bản Rev 4 của các file đã sửa ở Rev 5 |')
h.thay_dong('| `bao-cao\\` |', '| `bao-cao\\` | Báo cáo cổng: `G0_kha-thi.md` (Rev 4), `G1_thiet-ke.md` (Rev 5) |')
h.thay_dong('| `thu-nghiem\\` |', '| `thu-nghiem\\` | Bản thử AP0 và AP1 (T-FONT4), số đo, 16 biên bản `BB_T-*.md` |')
h.thay_dong('| `thiet-ke\\` |', '| `thiet-ke\\` | `NGU-NGHIA.md` (AP0b); AP1: `tokens.json`, `icons\\`, `mockup\\`, `STYLEGUIDE.md`, `checklist-uiux.md`, `kiem_mockup.py` — đóng băng ở G1 (Rev 5) |')

# =====================================================================================
# 3. thiet-ke/NGU-NGHIA.md (DNTD-12)
# =====================================================================================
n = Doc(os.path.join(HS, 'thiet-ke', 'NGU-NGHIA.md'))
n.thay_chuoi('**Cổng G0b ĐẠT — chủ máy duyệt 04/10/2026 (lệnh L17).**',
             '**Cổng G0b ĐẠT — chủ máy duyệt 04/10/2026 (lệnh L17).** Rev 5 (cổng G1, lệnh L18): mục 8 đổi nhãn nguồn gió, trống theo ĐNTĐ-12.')
n.thay_chuoi('- **Gas:** khoá ô ± và ghi "Tự động" khi W40015 = 2; "PC" khi = 1; "Thợ" khi = 0.',
             '- **Gas:** khoá ô ± và ghi "Tự động" khi W40015 = 2; "PC" khi = 1; "Thợ" khi = 0 (tiếng Anh: Auto / PC / Hand, theo dòng W40015).')
n.thay_chuoi('Ghi "Tự động (theo hồ sơ)" chỉ khi W40023 = 1', 'Ghi "Hồ sơ" / "Profile" chỉ khi W40023 = 1')
n.thay_chuoi('Khi FW-02 gửi nguồn riêng thì khoá theo nguồn thật.',
             'Khi FW-02 gửi nguồn riêng thì khoá theo nguồn thật. (Rev 5, ĐNTĐ-12: chữ cũ "Tự động (theo hồ sơ)" rút thành "Hồ sơ" vì không vừa ô 116 px; nghĩa: máy đang chạy theo hồ sơ, thợ sửa sẽ bị ghi lại sau tối đa 1 giây.)')

# ghi chi khi moi phep sua deu khop (Doc da dung han neu co phep khong khop)
k.luu()
h.luu()
n.luu()

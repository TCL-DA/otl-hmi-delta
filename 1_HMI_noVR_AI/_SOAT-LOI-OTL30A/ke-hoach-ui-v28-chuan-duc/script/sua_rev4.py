# -*- coding: utf-8 -*-
"""Rev 3 -> Rev 4: ap 9 de nghi thay doi DNTD-01..09 (cong G0 dat 04/10/2026, lenh L16) vao ho so.
   Sua 3 file: KE-HOACH-v28.md, PHU-LUC-B_nang-luc-Delta-binary.md, 00_HO-SO-CHUAN-BI.md.
   Moi phep sua phai khop DUNG MOT vi tri (rev3_lib). Chi ghi file khi MOI phep sua deu khop."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rev3_lib import Doc

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# =====================================================================================
# 1. KE-HOACH-v28.md
# =====================================================================================
k = Doc(os.path.join(HS, 'KE-HOACH-v28.md'))

k.thay_dong('| **Trạng thái** | **Rev 3 —',
            '| **Trạng thái** | **Rev 4 — CỔNG G0 ĐẠT (04/10/2026).** Rev 4 áp 9 đề nghị thay đổi ĐNTĐ-01…09 sau thử khả thi AP0 ([báo cáo G0](bao-cao/G0_kha-thi.md)). Rev 3 đã soát lại 26 điểm theo [biên bản soát](SOAT-KE-HOACH-Rev2.md); 20 quyết định D1–D20 đã chốt và được chủ máy duyệt. Chưa sửa file `.dpa` thật nào. Chỉ thi công khi chủ máy ra lệnh "làm <gói>". |')
k.thay_dong('| Ngày lập | 03/10/2026', '| Ngày lập | 03/10/2026 · Rev 3: 04/10/2026 · Rev 4: 04/10/2026 |')

# --- muc 0: bang 51 ky thuat ---
k.thay_dong('   | Ngay bằng phần tử gốc, đã chứng minh |', '   | Ngay bằng phần tử gốc, đã chứng minh | **34** |')
k.thay_dong('   | Có sẵn trong binary, chưa chạy thử |', '   | Có sẵn trong binary, chưa chạy thử | **2** |')
k.thay_dong('   | Làm bằng cách khác (ảnh, macro) |', '   | Làm bằng cách khác (ảnh, macro) | **8** |')
k.thay_dong('   | Không làm được |', '   | Không làm được | **7** |')
k.thay_dong('   Ba kỹ thuật không làm được là',
            '   Số liệu sau thử khả thi AP0 (Rev 4; trước AP0 là 31 / 10 / 7 / 3). Bảy kỹ thuật không làm được: xuất Excel, hiệu ứng trượt/chuyển cảnh, nền mờ kiểu kính, nền mờ sau popup, đường nền hồ sơ trên đồ thị hiện tại, chú thích mốc chạy theo đường, bật/tắt từng đường trong chú giải. Bốn mục sau đã có cách thay trong v28 hoặc nằm ngoài v28 ([báo cáo G0](bao-cao/G0_kha-thi.md) mục 4).')
k.chen_sau('   **v28 chỉ phát hành được khi firmware đã có gói FW-01**',
           '''
10. **Rev 4 — sau thử khả thi AP0** ([báo cáo G0](bao-cao/G0_kha-thi.md)): 15 thử nghiệm, cổng G0 đạt 04/10/2026, 9 đề nghị thay đổi ĐNTĐ-01…09 đã duyệt và áp vào bản này:
    - bỏ nét đứt, icon SVG gốc, nền mờ sau hộp xác nhận, nhãn mốc chạy theo đường, chú giải bấm được;
    - đường nền hồ sơ (yêu cầu khách B9) không làm được trên đồ thị hiện tại — AP5 phải thử riêng phương án đồ thị X-Y trước khi nhận lời với khách;
    - font Arial hoặc Noto Sans; cỡ chữ lớn chỉ có 40 / 48 / 64 / 72 / 96;
    - thêm ba việc làm bằng HMI, không chờ firmware: báo mất nhịp board giữa nạp và xả (AP3), giữ cảnh báo nghiêm trọng tới khi xác nhận (R-ALM-05, AP4), con trỏ đồ thị (R-CUS-B8).

    Các quyết định D13, D18 và D4 giữ nguyên: thử nghiệm xác nhận làm được như đã quyết.''')

# --- muc 2: bang hien trang ---
k.thay_chuoi('lưới nhạt; mốc/đường nền nếu làm AP5 |',
             'lưới nhạt; mốc ở hàng mốc cố định; đường nền chỉ có nếu AP5 đổi sang đồ thị X-Y (Rev 4) |')

# --- muc 4: yeu cau ---
k.thay_chuoi('và ghi rõ giới hạn trong ghi chú phát hành. (Rev 3, S-05)',
             'và ghi rõ giới hạn trong ghi chú phát hành. (Rev 3, S-05) **Rev 4 (ĐNTĐ-07):** nhịp tạm làm bằng macro HMI so giây rang với giờ hệ thống (`GETSYSTEMTIME`), có hiệu lực từ nạp tới xả; T-HB đo cờ bật trong 2,06–3,09 s nên AP3 phải đo lại và chỉnh ngưỡng để ≤ 3 s.')
k.thay_dong('| R-COL-06 | Đường đồ thị',
            '| R-COL-06 | Đường đồ thị phân biệt được với người mù màu đỏ–lục bằng độ sáng và bề dày nét. DOP-110 không vẽ được nét đứt (T-DASH), nên không dựa vào kiểu nét. Đường nền, nếu có ở AP5, vẽ nét liền màu nhạt. (Rev 4, ĐNTĐ-01) | VDI 3699-4; UI/UX Pro Max `color-guidance` | Mô phỏng mù màu trên ảnh | A |')
k.thay_dong('### 4.8 Cảnh báo', '### 4.8 Cảnh báo (R-ALM-01/02: AP4b, v28.1 · R-ALM-03/04/05: v28)')
k.chen_sau('| R-ALM-04 | **Mỗi mã firmware',
           '| R-ALM-05 | **Cảnh báo nghiêm trọng đứng trên màn tới khi thợ xác nhận.** Macro HMI chốt mã nghiêm trọng; dòng cảnh báo của mã đó còn trong bảng "đang có" kể cả khi firmware đã gửi mã khác, và chỉ mất khi thợ bấm xác nhận. Không cần firmware. Danh sách mã nghiêm trọng chốt ở AP4 theo `sttIsCritical` của firmware (bản thử dùng mã ≥ 401). (Rev 4, ĐNTĐ-08, PH-05) | EN 62682; T-ALM (AP0) | Phát mã nghiêm trọng rồi mã thường: dòng nghiêm trọng còn đứng; bấm xác nhận thì mất | T |')
k.thay_dong('| R-CUS-B8 | Giá trị con trỏ',
            '| R-CUS-B8 | Giá trị con trỏ đồ thị đè số | Con trỏ native của đồ thị (`EnableAnchorLine` + `ValueCopyAddr`) → thẻ số riêng; chừa 40 px trên cùng của phần tử đồ thị cho lớp phủ số gốc. T-CURSOR đạt ở AP0 (Rev 4, ĐNTĐ-09) | Có |')
k.thay_dong('| R-CUS-B9 | Hồ sơ tham chiếu',
            '| R-CUS-B9 | Hồ sơ tham chiếu trên nền | Đường REF nét liền màu nhạt, căn tại Charge. Đồ thị 9.1 không vẽ được đường nền và không bật/tắt được kênh (T-CURVE): AP5 phải thay bằng đồ thị X-Y 8.2 và thử riêng trước khi nhận lời với khách (Rev 4, ĐNTĐ-01, ĐNTĐ-05) | Chờ AP5 (D6) |')

# --- muc 5: thiet ke ---
k.thay_chuoi('Delta chắc chắn có Arial/Tahoma/Verdana/DeltaSans. Nhúng font riêng: thử ở AP0 (T-FONT). Không được thì dùng Arial (chữ số đều rộng).',
             'Dùng Arial (số: Arial Bold) hoặc Noto Sans — DIAScreen tự đóng gói TTF vào bản dịch (T-FONT). Không dùng DeltaSans (không có trên máy dựng) và Bahnschrift (bản đậm bị đóng gói thành Regular). Cỡ lớn chỉ có 40 / 48 / 64 / 72 / 96. (Rev 4, ĐNTĐ-06)')
k.thay_dong('| 56 | 8,67 mm',
            '| 64 | 9,91 mm | 68,1′ | 22,7′ | 2,13 / 1,70 m | Bậc kế tiếp sau 48 (không có cỡ 56). "215.0" rộng khoảng 155 px, không vừa ô 138 px (T-FONT) |')
k.thay_chuoi('cỡ nhỏ nhất đạt 16′ ở 1,5 m là 46.',
             '''cỡ nhỏ nhất đạt 16′ ở 1,5 m là 46.

**Rev 4 (T-FONT, ĐNTĐ-06):** panel không có mọi cỡ chữ. Cỡ lớn chỉ có 40 / 48 / 64 / 72 / 96; khai 44, 52 hay 56 đều ra cỡ 48. Đo trên HMIApp: "215.0" Arial đậm cỡ 48 rộng 117 px, cao 35 px (7,57 mm, 17,3′ ở 1,5 m), vừa ô 138 px với lề 10,5 px — D13 giữ nguyên. Cỡ dưới 40 chưa quét (cỡ 16 và 24 đã thấy chạy): AP1 quét cỡ 12…36 trước khi lập token; các dòng 12–32 của bảng trên chờ kết quả đó. Dấu thập phân của phần tử số là dấu chấm (R-TXT-04).''')
k.thay_chuoi('| Chỉ con trỏ đồ thị, nếu T-CURSOR đạt |',
             '| Chỉ con trỏ đồ thị (T-CURSOR đạt). Lớp phủ số gốc của đồ thị chiếm 40 px trên cùng của phần tử 9.1: không đặt hàng mốc hay phần tử khác chồng lên dải đó; giá trị tại con trỏ hiện ở thẻ số riêng (Rev 4, ĐNTĐ-09) |')
k.thay_dong('- **SVG:** dùng SVG gốc',
            '- **Định dạng:** PNG vẽ sẵn đúng cỡ từng ô, hoặc nguồn 4× thu nhỏ; cấm kéo giãn lên. Kho ảnh của `.dpa` không chứa vector (T-SVG không đạt; Rev 4, ĐNTĐ-02).')
k.chen_sau('Dải trạng thái · chip chế độ',
           '''
**Rev 4 (sau AP0):** hộp xác nhận là màn phụ nhỏ, không có nền mờ (ĐNTĐ-03) · mục chú giải chỉ hiển thị, không bấm (ĐNTĐ-05) · ô mốc rang nằm ở hàng mốc cố định, kèm thanh tiến trình theo cờ W40094–96 (ĐNTĐ-04) · thêm thẻ số con trỏ đồ thị (ĐNTĐ-09) · vòng đếm ngược bằng Pie 13.2 · nút xác nhận cảnh báo nghiêm trọng (ĐNTĐ-08).''')

# --- muc 6: nang luc Delta ---
k.thay_dong('  - nét đứt và đầu nét tròn;',
            '  - nét đứt và đầu nét tròn (hằng số có trong binary; runtime không vẽ nét đứt qua `Style`, `LineStyle`, `BdrDashType` — T-DASH, Rev 4);')
k.thay_dong('  - GIF (`QMovie`), SVG',
            '  - GIF (`QMovie`), SVG (`QSvgRenderer`; kho ảnh của `.dpa` chỉ chứa bitmap — T-SVG, Rev 4), PDF (pdfium/poppler), Lua 5.3.6.')
k.chen_sau('  - bán trong suốt đúng phép trộn ✓',
           '''- **Thử khả thi AP0** (Rev 4; 15 thử nghiệm trên bản sao v26, mức E3; báo cáo `bao-cao\\G0_kha-thi.md`):
  - làm được: font tự đóng gói, vòng tiến độ Pie 13.2, cảnh báo nghiêm trọng bền bằng macro, khoá bằng coil riêng, tên người đăng nhập bằng biến macro, chữ nút mượt, con trỏ đồ thị native, dời bàn phím số;
  - không làm được: vector trong kho ảnh, nét đứt, nền mờ sau màn phụ, toạ độ phần tử theo địa chỉ, bật/tắt kênh và đường nền trên đồ thị 9.1.''')
k.thay_dong('- **51 kỹ thuật của Sáng:**',
            '- **51 kỹ thuật của Sáng (sau AP0, Rev 4):** 34 làm bằng phần tử gốc · 8 cách khác · 7 không làm được · 2 chưa thử (K41, K44). Bảng đầy đủ ở Phụ lục B.8.')

# --- muc 7: goi viec, cong ---
k.chen_sau('Rev 3: thêm AP0-P, FW-01, FW-02;',
           '''
Rev 4: AP0 xong, cổng G0 đạt 04/10/2026. AP1–AP4 nhận thêm việc từ ĐNTĐ-06…09 (sổ tay ở `00_HO-SO-CHUAN-BI.md` §5).''')
k.thay_chuoi('Thử 13 kịch bản C.6 trên mô phỏng có board ảo. |',
             'Thử 13 kịch bản C.6 trên mô phỏng có board ảo. Rev 4: thêm macro báo mất nhịp board giữa nạp và xả (ĐNTĐ-07) và con trỏ đồ thị kèm thẻ số (ĐNTĐ-09). |')
k.thay_chuoi('Kèm R-ALM-04: đủ chữ cho mọi mã firmware. |',
             'Kèm R-ALM-04: đủ chữ cho mọi mã firmware. Rev 4: kèm R-ALM-05 — giữ cảnh báo nghiêm trọng tới khi xác nhận (ĐNTĐ-08). |')
k.thay_chuoi('Đồ thị nâng cao: đường nền hồ sơ, chú thích mốc, dải pha. Cần firmware. |',
             'Đồ thị nâng cao: đường nền hồ sơ, dải pha. Cần firmware. Rev 4 (T-CURVE, T-POS): đồ thị 9.1 không vẽ được đường nền; chú thích mốc chạy theo đường không làm được trên model này. Phải thử riêng phương án đồ thị X-Y 8.2 trước khi nhận lời với khách (ĐNTĐ-04, ĐNTĐ-05). |')
k.thay_dong('| G0 | 15 biên bản khả thi',
            '| G0 | 15 biên bản khả thi; chọn phương án cho các mục 🔷. **Đạt 04/10/2026** — báo cáo `bao-cao\\G0_kha-thi.md`; ĐNTĐ-01…09 đã duyệt (Rev 4) |')

# --- muc 8: ca kiem, truy vet ---
k.thay_chuoi('Trước FW-02: chỉ kiểm lúc đồng hồ rang chạy, phần còn lại ghi "chờ FW-02" |',
             'Trước FW-02: chỉ kiểm lúc đồng hồ rang chạy, phần còn lại ghi "chờ FW-02". Rev 4: đọc cờ với chu kỳ ≤ 0,2 s, vì T-HB (đọc mỗi giây) chỉ khoanh được 2,06–3,09 s |')
k.thay_dong('| P21 | Đủ chữ cho mọi mã',
            '| P21 | Đủ chữ cho mọi mã; cảnh báo nghiêm trọng bền | Script đối chiếu mã firmware ↔ bảng chữ HMI; sau FW-01 phát từng mã ưu tiên trên board ảo; phát mã nghiêm trọng rồi mã thường, rồi bấm xác nhận (Rev 4) | 0 mã thiếu chữ EN/VI; mã 413, 414, 417 hiện đúng; dòng mã nghiêm trọng còn đứng tới khi xác nhận | R-ALM-03, R-ALM-04, R-ALM-05, R-CUS-B4 |')
k.chen_sau('| R-ALM-04 | P21 | G4 |', '| R-ALM-05 | P21 | G4 |')
k.thay_dong('| R-CUS-B8 | T-CURSOR, P24 | G0 |', '| R-CUS-B8 | T-CURSOR (đạt ở AP0), P24 | G0 (đạt); trên màn 2: G3 |')

# --- muc 10: so quyet dinh ---
k.thay_chuoi('B5, B6, B7, B10; B8 nếu T-CURSOR đạt; B4 phần hiển thị;',
             'B5, B6, B7, B10; B8 (T-CURSOR đạt ở AP0 — vào v28, Rev 4); B4 phần hiển thị;')

# --- muc 11: danh muc file ---
k.chen_sau('  SOAT-KE-HOACH-Rev2.md',
           '''  bao-cao\\      ← Rev 4: báo cáo cổng (G0_kha-thi.md)
  thu-nghiem\\   ← AP0: bản thử, số đo, 15 biên bản BB_T-*.md
  thiet-ke\\     ← AP0b: NGU-NGHIA.md
  luu-tru\\      ← bản Rev 2 và Rev 3 của các file đã sửa''')
k.chen_sau('| `rev3_lib.py`, `sua_rev3_kehoach.py`',
           '| `sua_rev4.py`, `kiem_rev4.py` | Các phép sửa Rev 3 → Rev 4 theo ĐNTĐ-01…09 và bộ kiểm (dùng `rev3_lib.py`) |')
k.thay_dong('Chưa có thay đổi nào trên file thật.',
            'Chưa có thay đổi nào trên file thật (v26, v27). Mọi thử nghiệm làm trên bản sao: T1/T2/T3 với bộ nhớ $M riêng `thu-hieu-ung`, AP0 với `v28-thu`.')

# =====================================================================================
# 2. PHU-LUC-B_nang-luc-Delta-binary.md
# =====================================================================================
b = Doc(os.path.join(HS, 'PHU-LUC-B_nang-luc-Delta-binary.md'))

b.chen_sau('Mục đích: xác định **mỗi kỹ thuật giao diện của Sáng**',
           '''
**Rev 4 (04/10/2026):** cập nhật theo kết quả 15 thử nghiệm AP0 ([báo cáo G0](bao-cao/G0_kha-thi.md); biên bản `thu-nghiem\\BB_T-*.md`) ở các bảng B.4, B.7 (luật 8, 9), B.8 và B.9. Phần mổ binary và số liệu T1/T2/T3 giữ nguyên.''')

# --- B.4 ---
b.thay_chuoi('| Ví dụ Delta: đường `Style=770` | 🔷 (thử T-DASH) |',
             '| **T-DASH (AP0):** 0/47 khung và 0/28 đường ra nét đứt. `Style` của đường 10.1 = hướng × 256 + bề dày (770 = ngang, dày 2 px — không phải nét đứt); `LineStyle` = kiểu đầu mút; `BdrDashType` không đổi viền | ❌ nét đứt bằng phần tử gốc (hằng `QPen` có trong binary nhưng không khoá nào đã thử dẫn tới) · 🟨 PNG tĩnh |')
b.thay_chuoi('| — | 🔷 vòng tiến độ / đồng hồ (thử T-ARC) |',
             '| **T-ARC (AP0):** Pie 13.2 vẽ đúng 0–100 %, sai số 0 điểm ảnh; đồng hồ kim 4.1 / 4.2 / 4.3 chạy | ✅ |')
b.thay_chuoi('| — | 🔷 có vẽ vector lúc chạy không (thử T-SVG) |',
             '| **T-SVG (AP0):** bản ghi kho ảnh là DIB 32 bit, không có chỗ chứa vector; ảnh kéo giãn lên thì mờ (tỉ lệ điểm trung gian 0,376 so với 0,178) | ❌ vector trong kho ảnh · 🟨 PNG vẽ sẵn đúng cỡ |')
b.thay_chuoi('| Sách: X/Y/W/H lấy từ địa chỉ | 🔷 (thử T-POS) |',
             '''| Sách: X/Y/W/H lấy từ địa chỉ. **T-POS (AP0):** DIAScreen từ chối biên dịch — "This model doesn't support setting the Location address" | ❌ toạ độ theo địa chỉ trên model này · kích thước và màu theo địa chỉ: chưa thử |''')
b.thay_chuoi('| v27 dùng 9.1 | 🔷 đường nền, ẩn/hiện kênh (thử T-CURVE) |',
             '| v27 dùng 9.1. **T-CURVE (AP0):** 9.1 không ẩn/hiện kênh lúc chạy và không có đường nền; `CtrlCurve` là từ điều khiển của đồ thị 8.x; `EnableTimeLapseCurve` là nén điểm mẫu; `RefereceCurve` là vạch giới hạn. **T-CURSOR (AP0):** con trỏ native + `ValueCopyAddr` chạy | ❌ đường nền và ẩn/hiện kênh trên 9.1 · ✅ con trỏ native |')
b.thay_chuoi('| — | 🔷 (thử T-ALM) |',
             '| **T-ALM (AP0):** bảng 11.1 / 11.2 cơ bản đã có màu theo từng dòng và nhiều dòng; giữ cảnh báo nghiêm trọng bằng macro chốt. Phần tử nâng cao (lọc ngày, sắp xếp) chưa thử | ✅ bảng cơ bản · 🔷 phần tử nâng cao (AP4b) |')

# --- B.7 ---
b.thay_dong('8. Nút bấm 1.5 trên nền đen',
            '''8. Nút bấm 1.5 trên nền đen (START) vẫn 2 màu ở T2/T3. **T-BTN (AP0):** chữ nút chỉ mượt khi vẽ lúc chạy (`UseBMPText=0`) và project bật `ElementSmoothFont=1` — khi đó 23–45 màu.
9. (Rev 4) Luật runtime đo thêm ở AP0: `thu-nghiem\\AP0_SO-DO-VA-KET-LUAN.md` mục 3 và từng biên bản `thu-nghiem\\BB_T-*.md`.''')

# --- B.8 ---
b.thay_dong('| K02 |', '| K02 | Tên người đăng nhập trên header | ✅ | Biến macro `CurrentUserLevel`, `ACCOUNT` → ô chữ 5.2 (T-USER; nhánh tài khoản thật mới ở mức E2). Lua không làm được |')
b.thay_dong('| K09 |', '| K09 | Nền mờ phía sau popup | ❌ | Màn phụ vẽ đặc; lớp `opacity` chỉ trộn với nền của chính màn phụ (T-SCRIM). v28: hộp nhỏ, không nền mờ |')
b.thay_dong('| K22 |', '| K22 | Font sans hiện đại nhúng vào panel | ✅ | DIAScreen tự đóng gói TTF vào bản dịch; Arial và Noto Sans đủ dấu Việt và Ba Lan. DeltaSans không có trên máy dựng; cỡ lớn chỉ có 40 / 48 / 64 / 72 / 96 (T-FONT) |')
b.thay_dong('| K25 |', '| K25 | Icon nét mảnh một màu trong ô nền nhạt | 🟨 | PNG vẽ sẵn đúng cỡ, hoặc nguồn 4× thu nhỏ; cấm kéo giãn lên. SVG gốc ❌ (T-SVG) |')
b.thay_dong('| K28 |', '| K28 | Đường nét đứt nối thẻ ↔ thiết bị | 🟨 | Nét đứt bằng phần tử gốc ❌ (T-DASH; `Style=770` là ngang, dày 2 px). Dùng PNG tĩnh hoặc nét liền |')
b.thay_dong('| K39 |', '| K39 | Đường nền hồ sơ cũ (nhạt) | ❌ | Không làm được trên đồ thị 9.1 (T-CURVE). Hướng thay 9.1 bằng X-Y 8.2: chưa chứng minh, thử riêng ở AP5; cần firmware cấp mảng |')
b.thay_dong('| K40 |', '| K40 | Chú thích điểm mốc trên đồ thị | ❌ | Model không hỗ trợ đặt địa chỉ vị trí (T-POS). v28: hàng mốc cố định + thanh tiến trình theo cờ W40094–96 |')
b.thay_dong('| K41 |', '| K41 | Dải pha màu phía trên đồ thị | 🔷 | `SizeVary` theo địa chỉ + Text: chưa thử ở AP0 (AP5). v28 dùng thanh 3 đoạn theo cờ W40094–96 |')
b.thay_dong('| K42 |', '| K42 | Bật/tắt từng đường trong chú giải | ❌ | Đồ thị 9.1 không ẩn/hiện kênh lúc chạy; `CtrlCurve` là từ điều khiển của đồ thị 8.x (T-CURVE). v28: chú giải chỉ hiển thị |')
b.thay_dong('| K43 |', '| K43 | Vòng đếm ngược tròn | ✅ | Pie 13.2 + đĩa che giữa, sai số 0 điểm ảnh (T-ARC) |')
b.thay_dong('| K44 |', '| K44 | Bảng cảnh báo lọc ngày ← → / Hôm nay, sắp xếp | 🔷 | Lọc ngày, sắp xếp (`HMIAdvAlarm0..4`): chưa thử, AP4b. Bảng 11.1 / 11.2 cơ bản ✅ có màu theo dòng; cảnh báo nghiêm trọng bền bằng macro ✅ (T-ALM) |')
b.thay_dong('**Tổng: 51 kỹ thuật**', '**Tổng: 51 kỹ thuật** (Rev 4 — sau AP0; trước AP0: 31 / 10 / 7 / 3)')
b.thay_dong('| ✅ Làm ngay bằng phần tử gốc |', '| ✅ Làm ngay bằng phần tử gốc | 34 |')
b.thay_dong('| 🔷 Có trong binary/định dạng, chờ thử |', '| 🔷 Có trong binary/định dạng, chưa thử (K41, K44) | 2 |')
b.thay_dong('| 🟨 Cách khác |', '| 🟨 Cách khác | 8 |')
b.thay_dong('| ❌ Không làm được |', '| ❌ Không làm được | 7 |')
b.thay_dong('→ **48/51 (94 %)',
            '→ Sau AP0: **42/51 (82 %) đã chứng minh làm được**; 2 mục chưa thử; 7 mục không làm được. Trước AP0 hồ sơ ước 48/51 với giả định cả 10 mục 🔷 đều đạt. Bốn mục mới chuyển sang ❌: K09, K40, K42 đã có cách thay trong v28; K39 thuộc AP5.')

# --- B.9 ---
b.thay_dong('## B.9 Chưa chứng minh', '## B.9 Chưa chứng minh — phải làm ở AP0-P hoặc G5 (Rev 4)')
b.thay_dong('- Tất cả các mục 🔷 trong B.8.',
            '- Hai mục 🔷 còn lại trong B.8 (K41, K44) và các phần phụ chưa thử: độ mờ động, màu và kích thước theo địa chỉ, công tắc trượt, tìm kiếm trong danh sách, xuất PDF.')
b.thay_dong('- Đậm thật ở cỡ 40/48; font nhúng',
            '- Font đóng gói trên panel thật; tiếng Việt và ngôn ngữ thứ ba lúc chạy (bộ mô phỏng không đổi được ngôn ngữ). Đậm thật ở cỡ 40 / 48 và dấu tiếng Việt, Ba Lan đã chứng minh trên bộ mô phỏng (T-FONT).')
b.chen_sau('- Emulator ghi tiêu đề',
           '- Chu kỳ macro đồng hồ và thời gian phản hồi của khối điều khiển trên panel thật (PH-27, PH-28).')

# =====================================================================================
# 3. 00_HO-SO-CHUAN-BI.md
# =====================================================================================
h = Doc(os.path.join(HS, '00_HO-SO-CHUAN-BI.md'))

h.thay_dong('| **Trạng thái** | ✅ **Chuẩn bị tài liệu: XONG (Rev 3',
            '| **Trạng thái** | **Rev 4 (04/10/2026) — thi công theo từng lệnh.** Xong: FW-01 (mã + mô phỏng; chưa nạp, chưa commit) · AP0 (cổng G0 đạt) · AP0b (chờ cổng G0b). ⛔ Gói kế tiếp chỉ làm khi chủ máy ra lệnh "làm <gói>". Trạng thái mới nhất: `trang-thai.json` và `NHAT-KY.md` |')
h.thay_dong('| Bản hồ sơ | **Rev 3**',
            '''| Bản hồ sơ | **Rev 4** — chốt 04/10/2026. Rev 3 → Rev 4: áp 9 đề nghị thay đổi ĐNTĐ-01…09 sau thử khả thi AP0 ([báo cáo G0](bao-cao/G0_kha-thi.md)); yêu cầu 64 → 65 (thêm R-ALM-05); sửa KE-HOACH, Phụ lục B và sổ tay AP1–AP4. Bản Rev 3 lưu ở `luu-tru\\Rev3\\`. Rev 2 → Rev 3: soát lại 26 điểm ([biên bản](SOAT-KE-HOACH-Rev2.md)), quyết định D1–D20, yêu cầu 58 → 64, lưới ô chạm 70 px, gói AP0-P / FW-01 / FW-02; bản Rev 2 lưu ở `luu-tru\\Rev2\\`. Mã băm từng file ghi ở `NHAT-KY.md` mục "Mốc gốc (Rev 4)". Đổi hồ sơ sau mốc này phải lên Rev mới và ghi lý do. |''')
h.chen_sau('| L13 | 04/10 | "bắt tay vào sửa đi, duyệt"',
           '''| L14 | 04/10 | "làm hết, làm đi" | Lệnh thi công cho 3 gói vừa đề nghị: FW-01, AP0, AP0b. Không gồm nạp board/panel, commit, AP0-P, AP1 trở đi |
| L15 | 04/10 | "làm tiếp đi" | Làm phần còn nợ của AP0: 15 biên bản, báo cáo G0, ghi 9 ĐNTĐ; dừng ở cổng G0 và G0b |
| L16 | 04/10 | "ok cho phép đó, làm tiếp đi" | Chủ máy duyệt cổng G0 và 9 đề nghị ĐNTĐ-01…09 (Claude đã đề nghị duyệt cả 9), cho sửa **hồ sơ** thành Rev 4. Lệnh không nêu tên gói kế tiếp nên chưa mở gói nào (Q1) |''')
h.thay_dong('3. Đọc `so-loi-va-luat-toc-do.md`',
            '''3. Đọc `so-loi-va-luat-toc-do.md`, `dong-bo-giao-dien-ui-kit.md`, `mo-phong-hmiapp.md` và §2–§3 hồ sơ này. Từ Rev 4 đọc thêm luật runtime và bẫy công cụ đo được ở AP0: `bao-cao\\G0_kha-thi.md` mục 6 và `thu-nghiem\\AP0_SO-DO-VA-KET-LUAN.md` mục 3.''')
h.thay_chuoi('| D15 | B5, B6, B7, B10 vào v28; B8 nếu T-CURSOR đạt; B4 phần hiển thị; B9 theo AP5 |',
             '| D15 | B5, B6, B7, B10 vào v28; B8 vào v28 (T-CURSOR đạt ở AP0 — Rev 4); B4 phần hiển thị; B9 theo AP5 |')
h.chen_sau('5. **Dừng — chờ G0.**',
           '''
   **Kết quả (Rev 4):** AP0 xong 04/10/2026 — 8 đạt, 1 đạt một phần, 5 không đạt, 1 chỉ tham khảo. Cổng G0 đạt (lệnh L16). Báo cáo `bao-cao\\G0_kha-thi.md`, 15 biên bản `thu-nghiem\\BB_T-*.md`. 9 đề nghị ĐNTĐ-01…09 đã duyệt và áp vào Rev 4.''')

# --- so tay AP1 ---
h.chen_sau('Cần qua G0b. Các quyết định đã chốt ở §4.',
           '''
**Ràng buộc từ AP0 (Rev 4, ĐNTĐ-01…06 và 09):** font Arial (số dùng Arial Bold) hoặc Noto Sans, không dùng DeltaSans và Bahnschrift · cỡ lớn chỉ có 40 / 48 / 64 / 72 / 96 · icon PNG vẽ sẵn đúng cỡ từng ô, cấm kéo giãn lên · không nét đứt · hộp xác nhận là màn phụ nhỏ, không nền mờ · không nhãn mốc chạy theo đường: hàng mốc cố định + thanh tiến trình theo cờ W40094–96 · chú giải đồ thị chỉ hiển thị · đồ thị chừa 40 px trên cùng của phần tử 9.1 cho lớp phủ con trỏ, giá trị con trỏ hiện ở thẻ số riêng · dấu thập phân là dấu chấm.''')
h.chen_truoc('1. Chạy UI/UX Pro Max `--design-system',
             '''0. (Rev 4, ĐNTĐ-06) Quét cỡ chữ 12…36 trên HMIApp bằng một bản thử kiểu T-FONT (chỉ trên bản sao, đủ bước B0) để biết cỡ nào có thật; cập nhật bảng 5.3 của KE-HOACH qua ĐNTĐ nếu lệch, rồi mới lập token thang chữ.''')

# --- so tay AP2 ---
h.chen_sau(r'3. `_script\ui_guard2.py` = `ui_guard`',
           '''3a. (Rev 4, ĐNTĐ-09) Thành phần đồ thị: bật `EnableAnchorLine`, đặt `ValueCopyAddr` cho từng đường đang bật, thêm thẻ số đọc các ô chép; làm bước 17 và 18 của CURSOR-PROOF (hồ sơ Codex 03). Bộ gác kiểm 40 px trên cùng của phần tử 9.1 không bị phần tử khác chồng lên.''')

# --- so tay AP3 ---
h.chen_sau(r'1. `_script\ui_g3.py` đợt M:',
           '''1a. (Rev 4, ĐNTĐ-07) Nối macro báo mất nhịp board vào **cuối** macro đồng hồ — không dịch lại cả macro (PH-24). Mẫu: bản thử HB2 (so giây rang với giờ hệ thống `GETSYSTEMTIME`; chỉ xét khi W40001 = 1, đã nạp, chưa xả). Đo lại thời gian bật cờ với chu kỳ đọc ≤ 0,2 s và chỉnh ngưỡng để tổng ≤ 3 s (P20). Máy rảnh và trước khi nạp: ghi "chờ FW-02".''')

# --- so tay AP4 ---
h.chen_sau('   Mỗi đợt làm như bước 2–3 của AP3.',
           '''
   **(Rev 4, ĐNTĐ-08, R-ALM-05)** Giữ cảnh báo nghiêm trọng tới khi thợ xác nhận: macro chốt mã nghiêm trọng vào một ô `$` còn trống, dòng cảnh báo kích theo ô chốt, nút xác nhận xoá ô chốt. Mẫu: bản thử T-ALM2. Danh sách mã nghiêm trọng lấy theo `sttIsCritical` của firmware. Thử theo P21: phát mã nghiêm trọng, rồi mã thường, rồi bấm xác nhận.''')

h.thay_chuoi('bảng truy vết 64 yêu cầu', 'bảng truy vết 65 yêu cầu')
h.thay_dong('| Hồ sơ | Mã băm các file hồ sơ Rev 3',
            '''| Hồ sơ | Mã băm các file hồ sơ Rev 4: `NHAT-KY.md`, mục "Mốc gốc (Rev 4)". Bản Rev 3 lưu ở `luu-tru\\Rev3\\`, bản Rev 2 ở `luu-tru\\Rev2\\` |''')
h.thay_chuoi('**64 yêu cầu** R-xx (Rev 3 thêm R-SEM-07, R-NAV-07, R-SAF-04, R-SAF-05, R-ALM-04, R-QA-05)',
             '**65 yêu cầu** R-xx (Rev 3 thêm R-SEM-07, R-NAV-07, R-SAF-04, R-SAF-05, R-ALM-04, R-QA-05; Rev 4 thêm R-ALM-05)')
h.thay_dong('| `PHU-LUC-B_nang-luc-Delta-binary.md` | Mổ HMIApp.exe',
            '| `PHU-LUC-B_nang-luc-Delta-binary.md` | Mổ HMIApp.exe, thử T1/T2/T3, luật mới, bảng 51 kỹ thuật (Rev 4: cập nhật theo kết quả AP0) |')
h.chen_sau(r'| `luu-tru\Rev2\` |',
           '''| `luu-tru\\Rev3\\` | Bản Rev 3 của các file đã sửa ở Rev 4 |
| `bao-cao\\` | Báo cáo cổng. Rev 4: `G0_kha-thi.md` |
| `thu-nghiem\\` | Bản thử AP0, số đo, 15 biên bản `BB_T-*.md` |
| `thiet-ke\\` | `NGU-NGHIA.md` (AP0b) và các file thiết kế từ AP1 |''')

# =====================================================================================
# Chi ghi khi moi phep sua deu khop
# =====================================================================================
for d in (k, b, h):
    d.luu()
print('TONG: %d phep sua' % (k.n + b.n + h.n))

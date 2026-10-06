# HỒ SƠ CHUẨN BỊ THI CÔNG — HMI OTL-30A v28 (chuẩn Đức)

| | |
|---|---|
| **Trạng thái** | **Rev 5 (04/10/2026) — thi công theo từng lệnh.** Xong: FW-01 (mã + mô phỏng; chưa nạp, chưa commit) · AP0 (cổng G0 đạt) · AP0b (cổng G0b đạt) · AP1 (cổng G1 đạt; thiết kế đóng băng). ⛔ Gói kế tiếp (AP2, AP0-P…) chỉ làm khi chủ máy ra lệnh "làm <gói>". Trạng thái mới nhất: `trang-thai.json` và `NHAT-KY.md` |
| Bản hồ sơ | **Rev 5** — chốt 04/10/2026. Rev 4 → Rev 5: cổng G1 đạt, áp 5 đề nghị ĐNTĐ-10…14 ([báo cáo G1](bao-cao/G1_thiet-ke.md)); sửa KE-HOACH (lưới 5.4, R-TXT-05, R-ICO-01, R-NAV-04, R-QA-04, cổng), sổ tay B0 / AP1 / AP2 và `thiet-ke\NGU-NGHIA.md` mục 8; số yêu cầu giữ 65. Bản Rev 4 lưu ở `luu-tru\Rev4\`. Rev 3 → Rev 4: áp ĐNTĐ-01…09 sau thử khả thi AP0 ([báo cáo G0](bao-cao/G0_kha-thi.md)); yêu cầu 64 → 65 (thêm R-ALM-05); bản Rev 3 ở `luu-tru\Rev3\`. Rev 2 → Rev 3: soát lại 26 điểm ([biên bản](SOAT-KE-HOACH-Rev2.md)), quyết định D1–D20, yêu cầu 58 → 64; bản Rev 2 ở `luu-tru\Rev2\`. Mã băm từng file ghi ở `NHAT-KY.md` mục "Mốc gốc (Rev 5)". Đổi hồ sơ sau mốc này phải lên Rev mới và ghi lý do. |
| Dùng để | Chỗ **duy nhất** để bắt đầu thi công: lệnh chủ máy · quy trình bắt buộc · quy tắc kỹ thuật · sổ quyết định · sổ tay từng bước · tiêu chí vào/ra · đặt tên · mẫu nhật ký · mốc gốc |
| Tài liệu chi tiết | [KE-HOACH-v28.md](KE-HOACH-v28.md) (yêu cầu, thiết kế, gói việc, kiểm, rủi ro) · [Biên bản soát + sổ quyết định](SOAT-KE-HOACH-Rev2.md) · [Phụ lục A](PHU-LUC-A_phan-tich-giao-dien-Sang.md) · [Phụ lục B](PHU-LUC-B_nang-luc-Delta-binary.md) · [Phụ lục C](PHU-LUC-C_che-do-rang-man-chung.md) · [Phụ lục D](PHU-LUC-D_y-kien-Codex.md) · [NHAT-KY.md](NHAT-KY.md) · [trang-thai.json](trang-thai.json) |

---

## 1. Lệnh của chủ máy — nguyên văn, theo thứ tự (ràng buộc)

| # | Giờ (03/10/2026 nếu không ghi ngày) | Lệnh | Hệ quả trong hồ sơ |
|---|---|---|---|
| L1 | trước 22:26 | "dùng kỹ năng UI/UX phân tích kỹ phong cách icon, và nguyên lý của giao diện này, so sánh với giao diện dpa của mình" | Phụ lục A |
| L2 | ~22:26 | "kỹ hơn đi" | Đo định lượng màu, chữ, icon, lưới (Phụ lục A) |
| L3 | ~22:36 | "xác định kỹ lưỡng bên Sáng có bao nhiêu kỹ năng mà bên delta làm đc (cố gắng làm ở cấp độ binary, phân tích app ở cấp độ binary)" | Phụ lục B: mổ HMIApp.exe + thử runtime T1/T2/T3 |
| L4 | ~22:45 | "lập kế hoạch chi tiết trước khi làm, nhớ là chuẩn Đức" | KE-HOACH-v28.md theo EN/IEC/ISO/VDI |
| L5 | ~22:47 | "khi thiết kế luôn dùng UI/UX promax để làm" | Quy tắc TK1 |
| L6 | ~22:50 | "làm xong thì chờ lệnh của tôi mới dc phép bắt tay vào nâng cấp nhé" | Quy trình Q1 |
| L7 | ~22:52 | "đặt rule, auto mode và manual xài chung màn hình, chỉ đổi trạng thái cho firmware biết, đọc kỹ code firmware để hiểu nguyên lý" | Quy tắc TK3, yêu cầu R-MOD, Phụ lục C |
| L8 | ~23:15 | "tổng hợp hết vô file và log đi để chuẩn bị làm, nhớ là tuân thủ nhé, làm xong 100% rồi mới sửa, chứ cấm vừa làm vừa sửa. khi nào tôi kêu làm thì mới làm" | Hồ sơ này + nhật ký + quy trình Q2–Q8 |
| L9 | ~23:30 | "đọc lịch sử codex đi, tham khảo ý kiến của nó" | Phụ lục D; Rev 2 |
| L10 | ~23:45 | "đọc tiếp cái này đi" | Đọc thêm hồ sơ Codex 02–03 → Phụ lục D.6 |
| L11 | 04/10 | "quyết giùm luôn đi, đọc lại kế hoạch 1 lần nữa đi xem có gì bất ổn ko, chuẩn đức" | Biên bản soát 26 điểm; sổ quyết định D1–D20 |
| L12 | 04/10 | "tiếp đi" | Làm tiếp việc soát |
| L13 | 04/10 | "bắt tay vào sửa đi, duyệt" | Chủ máy duyệt biên bản soát và 20 quyết định; ra lệnh sửa **hồ sơ** thành Rev 3. Không phải lệnh thi công gói nào (Q1) |
| L14 | 04/10 | "làm hết, làm đi" | Lệnh thi công cho 3 gói vừa đề nghị: FW-01, AP0, AP0b. Không gồm nạp board/panel, commit, AP0-P, AP1 trở đi |
| L15 | 04/10 | "làm tiếp đi" | Làm phần còn nợ của AP0: 15 biên bản, báo cáo G0, ghi 9 ĐNTĐ; dừng ở cổng G0 và G0b |
| L16 | 04/10 | "ok cho phép đó, làm tiếp đi" | Chủ máy duyệt cổng G0 và 9 đề nghị ĐNTĐ-01…09 (Claude đã đề nghị duyệt cả 9), cho sửa **hồ sơ** thành Rev 4. Lệnh không nêu tên gói kế tiếp nên chưa mở gói nào (Q1) |
| L17 | 04/10 | "hỏi đi", rồi trả lời 7 câu hỏi cổng G0b và chọn "Duyệt G0b, làm AP1" | Cổng G0b đạt; mở gói AP1 (thiết kế + mockup, không đụng `.dpa` thật, dừng ở G1). Câu 7 ("như cũ, ko sửa gì thêm"): Claude hiểu là giữ phần cân như v26 |
| L18 | 04/10 | "duyệt G1" | Chủ máy duyệt cổng G1: 6 mockup, ĐNTĐ-12…14 theo phương án Claude đề nghị, ABW-01 (mở rộng), ABW-02, ABW-03, chữ mới ở phụ lục A báo cáo G1; cho đóng băng thiết kế và sửa **hồ sơ** thành Rev 5. Lệnh không nêu gói kế tiếp nên chưa mở AP2 |

## 2. Quy trình thi công bắt buộc

| Mã | Quy tắc |
|---|---|
| **Q1** | **Chỉ bắt đầu khi chủ máy ra lệnh "làm"**, ghi rõ gói nào. Lệnh cho gói nào chỉ có hiệu lực cho gói đó. Chưa có lệnh thì chỉ được đọc, không tạo/sửa bản thử hay bản thật. |
| **Q2** | **Điều kiện vào** — đủ cả 5 mới bắt đầu gói: (a) có lệnh; (b) các quyết định gói đó cần đã có câu trả lời (§4); (c) mã băm nguồn v26 và hồ sơ khớp mốc gốc; (d) đã đọc trong phiên: `so-loi-va-luat-toc-do.md`, `dong-bo-giao-dien-ui-kit.md`, `mo-phong-hmiapp.md` (skill `dopsoft-dpa`) và §2–§3 hồ sơ này; (e) `test_v7.py` và `test_cau_truc.py` của `mcp-dpa` chạy xanh. |
| **Q3** | Làm đúng sổ tay §5, **đúng thứ tự bước**. Mỗi bước ghi 1 dòng nhật ký theo mẫu §8. |
| **Q4** | **CẤM VỪA LÀM VỪA SỬA.** Trong khi thi công: (1) không đổi thiết kế, kế hoạch, thứ tự bước, không "tiện tay" sửa thêm; (2) thấy lỗi hay thiếu sót → ghi **PH-xx** vào nhật ký, **không sửa**, làm tiếp các bước không bị ảnh hưởng; (3) **lỗi chặn** (biên dịch hỏng · DIAScreen/HMIApp sập · bộ gác báo đổi chức năng ngoài danh sách · ghi sai địa chỉ) → **DỪNG gói**, ghi nhật ký, báo chủ máy, không tự sửa rồi chạy tiếp; (4) thấy phải lệch kế hoạch → ghi **ĐNTĐ-xx** (đề nghị thay đổi) kèm lý do và phương án, dừng hạng mục đó, hỏi chủ máy. |
| **Q5** | **LÀM XONG 100% RỒI MỚI SỬA.** Gói xong đủ mọi bước → chạy đủ kiểm của cổng (§6) → báo cáo cổng (kết quả + toàn bộ PH) → chủ máy duyệt danh sách sửa **và ra lệnh sửa** → vòng sửa. Trong vòng sửa: sửa trong script, không sửa tay `.dpa`; mỗi PH xử lý như một **loại lỗi**, quét mọi màn; dựng lại từ v26 → chạy lại **toàn bộ** kiểm (hồi quy) → báo cáo. |
| **Q6** | Dừng ở **mỗi cổng** G0–G5 chờ duyệt. Không tự sang gói sau. |
| **Q7** | Không ghi đè nguồn. Mọi bản ra có tên phiên bản và mã băm trong nhật ký. Không nạp panel/board thật nếu không có lệnh riêng. Mô phỏng dùng bộ nhớ $M riêng `v28-thi-cong` (thử khả thi: `v28-thu`). |
| **Q8** | Chỉ nói "xong" bằng **kết quả đo trên từng màn** (bảng màn × hạng mục kiểm), không bằng việc đã làm. Việc còn dở nói ở **đầu** báo cáo. |

## 3. Quy tắc kỹ thuật bắt buộc

Tổng hợp từ bộ nhớ, skill và kết quả đo. Nguồn ghi trong ngoặc.

### 3.1 Thiết kế

| Mã | Quy tắc | Nguồn |
|---|---|---|
| TK1 | Mọi bước thiết kế chạy qua **UI/UX Pro Max** (`--design-system`, `--domain`, checklist Pre-Delivery §1–§3). Khi đụng chuẩn máy công nghiệp thì chuẩn máy thắng, ghi lý do. | Lệnh L5 |
| TK2 | **Chuẩn Đức:** EN 60204-1 §7.5/§10.2.1/§10.3.2/§10.3.3 · EN 60073 · EN ISO 9241-110/112/125/210/303 · **VDI/VDE 3850 Blatt 3:2015 §6.2/§6.4/§6.5 + DIN EN ISO 9241-410** (ô chạm) · VDI 3699 · EN 62682 · EN ISO 12100/14118 · ranh giới an toàn EN ISO 13850/13849-1/**EN ISO 13577-2** (thay EN 746-2 từ 09/2024) | Lệnh L4; KE-HOACH §3 |
| TK3 | **AUTO và MANUAL dùng chung một màn vận hành.** Đổi chế độ chỉ ghi W40023. Ẩn/khoá theo trạng thái firmware (B5/B8; W40015 **chỉ cho gas**; W40001), không theo số màn. Khoá đổi chế độ khi đang có mẻ bằng **coil riêng tính từ W40001** — không dùng B2/B3. | Lệnh L7; Phụ lục C; D18 |
| TK4 | Bố cục **thẻ có tiêu đề**. Nhãn tiếng Anh đủ nghĩa + đơn vị trong ngoặc; khe 1 là **tiếng Việt có dấu**. Chữ đen, to, đọc được cho người 70 tuổi. | bộ nhớ `feedback_hmi_bo_cuc_the_va_nhan_en` |
| TK5 | Đẹp = vẽ PIL ở 4× rồi dán ảnh, **chỉ cho** mặt nút, icon, hình thiết bị, khung bo. Chữ tĩnh, đường kẻ, số vẫn là phần tử Delta. Chữ đổi theo ngôn ngữ không bao giờ nằm trong ảnh. | `feedback_hmi_dep_phai_ve_bang_pil` |
| TK6 | Bảng màu XÁM–ĐỎ–ĐEN đã duyệt ở màn 1. Bỏ "đỏ = đang bật"; đỏ thương hiệu chỉ ở logo và màn 1 (D1 đã quyết). | `project_hmi_otl30_man1_thiet_ke_lai`; D1 |
| TK7 | Chỉ hai chế độ: "rang thường" / "rang tự động". Không tạo chế độ thứ ba dưới bất kỳ tên nào. | `feedback_hai_che_do_rang` |
| TK8 | Nghĩa thanh ghi và nhãn kỹ thuật **tra nguồn** (`Define.h`, skill `rang-ca-phe/references/registers-M.md`). Không đoán. | `feedback_hmi_bo_cuc_the_va_nhan_en` |
| TK9 | **Ngữ nghĩa trước, hình thức sau.** Chữ trên nút/ô phải nói đúng tác dụng firmware. Bit lệnh không được gọi là "đang chạy / đã mở". Mỗi số có tên, đơn vị, nguồn, quyền sửa. (Rev 2) | Codex — Phụ lục D, C1–C3, C6 |
| TK10 | **Ô chạm ≥ 70 × 70 px (15 mm), khe ≥ 14 px (3 mm)** trên màn vận hành và hộp lệnh máy. Phần tử nhỏ hơn chỉ hiển thị. Ngoại lệ phải có biên bản ABW. UI/UX Pro Max khuyên 44/8 px (chuẩn điện thoại) — chuẩn máy thắng. (Rev 3) | VDI/VDE 3850 Blatt 3:2015 §6.2; D19 |
| TK11 | **Ba luật macro:** macro nền không tự ghi W40001 (không tự tắt mẻ đang chạy) · nút dừng mẻ luôn bấm được khi mẻ đang chạy · không khoá ô ± trống/gió theo nguồn gas. (Rev 3) | D18; S-02, S-03, S-07 |

### 3.2 Dựng file `.dpa`

| Mã | Quy tắc | Nguồn |
|---|---|---|
| DG1 | Nguồn chức năng là **v26** (`7351ef51786ad029…`). Dựng bằng script, không sửa tay v27/v28. **Không sửa script của v27** (`ui_kit.py`, `ui_parts.py`, `ui_g1.py`, `ui_g2.py`); v28 dùng bản riêng (§7). | `project_hmi_otl30_ui_v27` |
| DG2 | Thứ tự bắt buộc: bộ gác trước, biên dịch sau. Một nguồn token, một hàm cho mỗi thành phần. Màn dày phần tử thì nhận vai trò theo toạ độ nguồn, dừng nếu còn phần tử chưa xếp. `Kit` giữ phiên sửa trong bộ nhớ. | `dong-bo-giao-dien-ui-kit.md` |
| DG3 | Cỡ màn thật lấy từ `dpa_screens` (`size`, `is_sub`). `dpa_preview` luôn báo 1024×600 — không tin. | `feedback_hmi_bo_cuc_the_va_nhan_en` |
| DG4 | 7 khoá ảnh của State nằm **trước** `PictureAlign`; tính lại `PictureOffset`. Màu ghi số COLORREF, kể cả `FgFillStopColor0/1`. `FgFillType=1` để tô phẳng. Viền 10.2 là `FontColor`. Chữ đậm thật ở 16/18/24/28/32. Khung ≥ 2 px. `FontSize` chẵn. `FontAlign` 33/34/36. | Skill `dopsoft-dpa`; bộ nhớ màn 1 |
| DG5 | Khoá mới (`opacity`, `nAngle`…) chèn **ngay trước `antialiasing=`**, như Delta tự lưu. | Phụ lục B, T1 |
| DG6 | (Rev 6, ĐNTĐ-15) Chữ tĩnh 10.6 **vẽ lúc chạy**: `UseBMPText=0`, mượt nhờ `ElementSmoothFont=1` (cùng cơ chế với số, ô nhập, nút, trục). Không dùng ảnh chữ `SmoothFont=1`; nếu buộc phải dùng thì dải nền của ảnh chữ sơn bằng `FgColor` (không phải `BgColor`) và cả 6 khoá màu phải bằng màu nền ngay dưới (PH-40). Không đặt `Twinkles` trên màn v28 (ĐNTĐ-19). | Phụ lục B, T2/T3; AP2 PH-40…PH-45, PH-57 (PH-58 rút lại ở Rev 8 — PH-68) |
| DG7 | Không dùng `dpa_el_delete_where` theo type (bỏ qua SubType → xoá cả loại). Xoá màn bằng `dpa_delete_screen`, rồi `dpa_diff` xem có mất địa chỉ không. | `feedback_dpa_el_delete_where_xoa_nham_ca_loai` |
| DG8 | `dpa_set_text` nhận `en`/`vi`. Kết quả có `null` là **chưa đổi**. Sau mỗi lần ghi chữ phải đọc lại bằng `dpa_element_detail` (đã từng mất bản dịch VI). `set_text` không truyền `state` thì mọi State nhận cùng chữ. | `feedback_dpa_set_text_tham_so_im_lang`; kit doc |
| DG9 | Khoá `Level` là cấp bảo mật — không dùng vào việc khác. | `reference_dpa_khoa_level_la_cap_bao_mat` |
| DG10 | Script có `\`, `'` hoặc tiếng Việt: ghi ra file bằng Write rồi chạy, luôn `PYTHONIOENCODING=utf-8`. Đường dẫn Windows trong Python viết bằng `/`. | `feedback_so_loi_ai_da_mac`; `feedback_dpa_so_loi_va_toc_do` |
| DG11 | Không đổi số các màn hồ sơ 6/12/13 (firmware đọc thẻ SD theo SCRNUM). | Phụ lục C |

### 3.3 Mô phỏng, kiểm, phối hợp

| Mã | Quy tắc | Nguồn |
|---|---|---|
| KT1 | Kiểm bằng runtime HMIApp: `dpa_build` → `dpa_exact_lint` lang 0 **và** 1 → ghi giá trị qua `emu_*` **sau** khi đổi màn → xem ảnh. Sập thì dùng `emu_debug.py` lấy chứng cứ, đừng đoán. | `project_mo_phong_hmi_binary` |
| KT2 | Mỗi lúc chỉ một DIAScreen. Không bấm đúp `.dpa` (Windows mở nhầm DIAScreen 1.7). **Cấm tự bấm chuột/gõ phím vào GUI** — chỉ dùng lệnh WM_COMMAND/BM_CLICK của công cụ. | `reference_diascreen_lien_ket_file_1_7`; `feedback_khong_tu_bam_chuot_phim` |
| KT3 | Codex review ở G2 và trước phát hành; Claude viết code. Cấm `git add -A`. | `feedback_lam_chung_voi_codex` |
| KT4 | Trong vòng sửa (Q5): một PH = một **loại** lỗi → liệt kê mọi dạng → quét mọi màn → thêm chốt tự động → thử chốt trên dữ liệu cũ. Chữ đè/thiếu mô tả là việc AI tự sửa trong vòng sửa; chỉ hỏi khi là quyết định thiết kế. | `feedback_sua_ca_loai_loi`; `feedback_khong_day_viec_tu_sua_sang_vang` |
| KT5 | Nhanh và ít token: gộp chuỗi dựng → gác → biên dịch → lint → chụp vào một lệnh; ghép ảnh thành tờ rồi mới xem; không in log dài. | `feedback_nhanh_va_it_token`; `feedback_dpa_so_loi_va_toc_do` |
| KT6 | Mọi kết quả ghi **mức bằng chứng E0–E5** (E2 cấu trúc/mã · E3 HMIApp · E4 panel · E5 máy). Không gọi E3 là "đã kiểm trên panel". Con số tổng hợp phải loại trùng và xác minh trước khi báo. (Rev 2) | Codex — Phụ lục D, C16, D.5 |
| KT7 | `dpa_exact_lint` chỉ kiểm chữ State 0, font PIL sai ±2 px → kiểm chữ **mọi State** bằng ảnh runtime. Ảnh render (`dpa_preview`) không phải bằng chứng panel. (Rev 2) | Reviewer Russell (Codex) |
| KT8 | **Quyết định không thay cho lệnh "làm".** D1–D20 đã chốt, nhưng mỗi gói (kể cả FW-01, FW-02, AP0-P) chỉ bắt đầu khi chủ máy gọi đúng tên gói. Lệch chuẩn có chủ đích ghi thành ABW-xx (mẫu §8). (Rev 3) | Q1; L13 |

## 4. Sổ quyết định — đã chốt (Rev 3)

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
| D10 | ~~Nhấp nháy cùng màu~~ không nhấp nháy (Rev 7, ĐNTĐ-19, 20) · vùng vẽ đồ thị bằng v27 (Rev 5: 710×422, −8,4 % theo ĐNTĐ-10) · chữ trục 12 có ABW-01 · nghĩa nhãn tra firmware | AP0b, AP1 |
| D11 | Mở gói FW-02 (đi cùng v28) | FW-02 |
| D12 | Ngữ nghĩa trước: AP0b → G0b → AP1 | AP0b |
| D13 | BT/ET cỡ 48 đậm; không vừa ô thì nới ô BT và hạ ET xuống 40, không hạ BT; đồng hồ mẻ 32 | AP0 (T-FONT), AP1 |
| D14 | Dải trạng thái 40 px ở góc trên phải, chỉ hiển thị; không có header ngang toàn màn | AP1 |
| D15 | B5, B6, B7, B10 vào v28; B8 vào v28 (T-CURSOR đạt ở AP0 — Rev 4); B4 phần hiển thị; B9 theo AP5 | AP0b, AP1 |
| D16 | Mở gói FW-01 (khẩn) — **ưu tiên cao nhất** | FW-01 |
| D17 | v28 chỉ ghi chú "Cần quyền dịch vụ" + kiểm kê tham số nhóm bảo vệ | AP0b |
| D18 | Ba luật macro (TK11) + khoá đổi chế độ bằng coil riêng | AP0 (T-MODE), AP3 |
| D19 | Ô chạm ≥ 70 px, khe ≥ 14 px (TK10) | AP1, AP2 |
| D20 | Thử sớm trên panel thật (AP0-P) trước AP2 | AP0-P |

**Mọi gói đều chỉ còn cần lệnh "làm <gói>".** Gợi ý thứ tự: FW-01 (khẩn, độc lập) · AP0 song song AP0b · AP0-P khi có panel · rồi AP1.

## 5. Sổ tay thi công từng bước

### B0 — Đầu mỗi phiên thi công (bắt buộc)

1. Ghi nhật ký: lệnh của chủ máy (nguyên văn) và gói được phép.
2. Kiểm mã băm: v26 = `7351ef51786ad029…`; hồ sơ khớp Rev hiện hành trong `NHAT-KY.md`. Lệch thì **dừng**.
3. Đọc `so-loi-va-luat-toc-do.md`, `dong-bo-giao-dien-ui-kit.md`, `mo-phong-hmiapp.md` và §2–§3 hồ sơ này. Từ Rev 4 đọc thêm luật runtime và bẫy công cụ đo được ở AP0: `bao-cao\G0_kha-thi.md` mục 6 và `thu-nghiem\AP0_SO-DO-VA-KET-LUAN.md` mục 3.
3a. (Rev 5) Từ AP2 đọc thêm `thiet-ke\STYLEGUIDE.md` (đóng băng ở G1). Từ Rev 5, `script\b0_kiem_moc_goc.py` kiểm cả mã băm thiết kế G1 (`moc_goc.thiet_ke_G1`); lệch là dừng, đổi thiết kế phải qua ĐNTĐ.
4. Chạy `test_v7.py` và `test_cau_truc.py` (`F:\Project\112_Quanly\mcp-dpa`). Đỏ thì **dừng**.
5. Kiểm không có DIAScreen/HMIApp nào đang mở.
6. Ghi dòng "Bắt đầu phiên" vào nhật ký.

### AP0 — Thử khả thi (cổng G0)

Chỉ trên bản sao; nguồn v26; nơi làm `thu-nghiem\`.

1. Viết `thu-nghiem\build_T.py`: mỗi thử nghiệm một hàm, **chỉ một thay đổi**, đọc v26, ghi `thu-nghiem\OTL30A-T-<mã>.dpa`.
2. Mỗi thử nghiệm đi đủ: dựng → `dpa_validate` → `dpa_build` → `emu_start` (state `v28-thu`, fresh) → `emu_screen`/`emu_write` → `emu_shot` → đo bằng script → biên bản `thu-nghiem\BB_T-<mã>.md` (mục tiêu · cách làm · số đo · ảnh · ✅/❌ · ảnh hưởng tới kế hoạch).
3. Danh sách thử nghiệm:

   | Mã | Thử gì | Đạt khi |
   |---|---|---|
   | T-SVG | Icon Lucide `.svg` vào Picture Bank, gán cho 1 nút ở cỡ 40 px và 80 px | Phóng 4× không vỡ hạt ở cả hai cỡ (vẽ vector) |
   | T-DASH | Line 10.1 `Style` 0x302 / 0x303 / 0x304 | Ra nét đứt / chấm / đứt-chấm |
   | T-FONT | (a) DeltaSans; (b) nhúng TTF (nếu DIAScreen có chỗ nhập); (c) đậm thật ở cỡ 40/48/56; (d) Rev 3: ký tự Ba Lan ą ć ę ł ń ó ś ź ż; (e) Rev 3: dấu thập phân của phần tử số; (f) Rev 3: bề rộng "215.0" cỡ 48 đậm | Đủ dấu chuỗi "Nhiệt độ hạt – Rang thường – Đầu đốt"; đậm thật; đủ ký tự Ba Lan; "215.0" cỡ 48 vừa ô 138 px với lề ≥ 8 px |
   | T-SCRIM | Màn phụ 1024×600 + khung đen `opacity` 128 + hộp thoại | Màn nền nhìn xuyên mờ |
   | T-POS | Chữ + chấm có toạ độ theo địa chỉ `$M` | Di chuyển đúng toạ độ khi ghi giá trị |
   | T-ARC | Pie/Meter hiển thị % | Vẽ được vòng tiến độ 0–100 % |
   | T-CURVE | `CtrlCurveVar` ẩn/hiện kênh 9.1 (đường nền chỉ khảo sát) | Ẩn/hiện đúng kênh |
   | T-ALM | Phần tử cảnh báo nâng cao (nếu có trong bảng chọn DIAScreen) | Màu/ký hiệu theo mức |
   | T-MODE | (a) Rev 3: nút W40023 khoá bằng **coil riêng do macro nền tính từ W40001** — chọn coil trống bằng `dpa_addr_free` + grep firmware; **không dùng B2/B3**; (b) ẩn/hiện theo B5; (c) khoá ô **gas** theo W40015 — dùng bit của word, hoặc coil phản chiếu qua macro; (d) Đảo/Làm nguội khi AUTO trên board ảo; (e) Rev 3: macro C.5 mới — nút dừng bấm được khi cửa xả mở, macro nền không ghi W40001 | (a) có biển cấm, W40023 không đổi, đúng cả khi B2 đảo chiều; (b)(c) đúng; (d) ghi lại hành vi; (e) đúng đặc tả C.5 |
   | T-USER | Địa chỉ hệ thống chứa tên người đăng nhập | Hiện đúng tên ở chỗ hiển thị người dùng |
   | T-BTN | Chữ nút nền đen (START) vẫn 2 màu → thử `UseBMPText`/font | ≥ 10 màu vùng chữ |
   | T-PERF | Thời gian đổi màn v27 vs bản bật làm mượt, 10 lần trên mô phỏng | Chỉ tham khảo; số thật đo ở G0-P/G5 |
   | T-CURSOR (Rev 2) | Con trỏ đồ thị native (Monitoring Line / Write Address) theo đúng 20 bước CURSOR-PROOF trong hồ sơ Codex 03 | Giá trị con trỏ vào vùng đọc riêng, không đè dải trạng thái/nút; khớp mẫu đã biết ở 5 vị trí X |
   | T-HB (Rev 3) | Dừng board ảo trong lúc HMIApp chạy: HMI có thanh ghi/bit hệ thống nào báo "không còn bị hỏi/ghi" không; macro so giây rang 3 s không đổi | Tìm ra cách báo mất board không cần firmware, hoặc kết luận phải chờ nhịp tim của FW-02 |
   | T-KPD (Rev 3) | Bàn phím số và popup xác nhận: vị trí, kích thước, có đặt được toạ độ không | Bàn phím/popup không che BT, ET, đồng hồ mẻ; nếu không đặt được thì ghi phương án lặp số trong hộp |
4. Báo cáo `bao-cao\G0_kha-thi.md`: bảng **15** thử nghiệm + cập nhật bảng 51 kỹ thuật (🔷 → ✅/❌) + các ĐNTĐ nếu có.
5. **Dừng — chờ G0.**

   **Kết quả (Rev 4):** AP0 xong 04/10/2026 — 8 đạt, 1 đạt một phần, 5 không đạt, 1 chỉ tham khảo. Cổng G0 đạt (lệnh L16). Báo cáo `bao-cao\G0_kha-thi.md`, 15 biên bản `thu-nghiem\BB_T-*.md`. 9 đề nghị ĐNTĐ-01…09 đã duyệt và áp vào Rev 4.

### AP0-P — Thử sớm trên panel thật (cổng G0-P) — Rev 3

Chỉ làm khi có lệnh riêng "làm AP0-P" (D20). Cần một panel DOP-110CS không đang chạy sản xuất; nếu dùng panel của máy thì sao lưu project đang chạy trước và khôi phục ngay sau khi đo.

1. Nạp bản thử làm mượt (T3) và bản v27 lên panel.
2. Đo 10 lần mỗi bản: thời gian đổi màn 1 → 2, thời gian số BT cập nhật, độ trễ khi chạm.
3. Chụp ảnh màn hình thật: sọc màu ở viền mượt; độ chói nền `#DADDE1` dưới ánh xưởng.
4. Biên bản `thu-nghiem\BB_AP0-P.md`, mức bằng chứng E4. Khôi phục panel; kiểm mã băm project đã khôi phục.
5. **Dừng — chờ G0-P.**

### AP0b — Đặc tả ngữ nghĩa và hợp đồng HMI–firmware (cổng G0b) — Rev 2, mở rộng ở Rev 3

Chỉ đọc mã + viết tài liệu, không tạo `.dpa`. Nguồn: firmware (mã băm ở mốc gốc), v26, hồ sơ Codex 01–04.

1. **Bảng nghĩa lệnh** (`thiet-ke\NGU-NGHIA.md` §1): mọi nút/lệnh trên 22 màn. Mỗi lệnh ghi: địa chỉ ghi, tác dụng thật trong firmware (dẫn file:dòng), có phản hồi hay không, cần xác nhận/giữ hay không, nhãn EN/VI đề xuất, mức bằng chứng. Bắt buộc có: huỷ chương trình (`autoOff`), Drop, Escape, Charge, mồi lửa, buồng đốt khói, làm nguội, đảo, chế độ.
2. **Từ điển số liệu** (§2): mọi ô số. Mỗi ô ghi: tên, đơn vị, thang (×10, 0,1 °C…), nguồn (W/`$M`), quyền sửa, hiệu lực (ngay / mẻ sau), min–max. Nhãn chưa rõ nghĩa ghi "chờ xác minh" — không dịch đoán.
3. **Bảng lý do khoá** (§3) và **nguồn tín hiệu tiến trình** (§4): kiểm hàm `updateRoastPhaseFlags`, `autoEscapeEnabled`, `coolStep`, `abStep`.
4. **Nhãn song ngữ** (§5): dựa từ điển LBL-001…055 của Codex, đối chiếu lại với firmware.
5. **Truy vết khách Ba Lan** (§6): B4–B10, Q01 → R-CUS → yêu cầu v28 → ca thử.
6. **Câu hỏi cho thợ** (§7): có sửa ngưỡng DE/FCs giữa mẻ không; khoảng cách đứng đọc số.
7. **Nguồn điều khiển từng cơ cấu** (§8, Rev 3): bảng giai đoạn (rảnh · làm nóng · START → trước nạp · đang rang · sau xả) × cơ cấu (gas, gió, trống) × chế độ, có dẫn dòng mã. Chỉ ra tín hiệu HMI nào dùng được để biết giai đoạn.
8. **Panel khởi động lại** (§9, Rev 3): W40001 và W40023 có nhớ qua tắt/bật không; firmware làm gì khi đọc thấy giá trị mặc định (dẫn dòng mã).
9. **Hồ sơ đổi giữa mẻ và khoá nút dừng** (§10, Rev 3): `sdRead` có chạy khi mẻ đang chạy không; có lý do nào buộc khoá START/STOP khi cửa xả mở không. Nếu có, lập ĐNTĐ cho D18.
10. **Mã ↔ chữ** (§11, Rev 3): danh sách mọi mã firmware có thể phát ↔ bảng chữ HMI; liệt kê mã thiếu chữ.
11. **Tham số nhóm bảo vệ** (§12, Rev 3): tham số ảnh hưởng tới bảo vệ (ngưỡng báo cháy, thời gian chờ lửa, giới hạn nhiệt…); ô nào đang sửa được mà không cần mật khẩu.
12. **Đối chiếu hồ sơ Codex 04** (§13, Rev 3): ca thử FAT 3 / SAT-12 nào phần HMI phải cấp đầu vào.
13. **Dừng — chờ G0b.**

### AP1 — Thiết kế qua UI/UX Pro Max (cổng G1)

Cần qua G0b. Các quyết định đã chốt ở §4. **Mọi chữ trên mockup lấy từ bảng AP0b** — không tự đặt nhãn mới khi vẽ. Lưới theo KE-HOACH §5.4 (ô chạm 70 px, khe 14 px).

**Ràng buộc từ AP0 (Rev 4, ĐNTĐ-01…06 và 09):** font Arial (số dùng Arial Bold) hoặc Noto Sans, không dùng DeltaSans và Bahnschrift · cỡ lớn chỉ có 40 / 48 / 64 / 72 / 96 · icon PNG vẽ sẵn đúng cỡ từng ô, cấm kéo giãn lên · không nét đứt · hộp xác nhận là màn phụ nhỏ, không nền mờ · không nhãn mốc chạy theo đường: hàng mốc cố định + thanh tiến trình theo cờ W40094–96 · chú giải đồ thị chỉ hiển thị · đồ thị chừa 40 px trên cùng của phần tử 9.1 cho lớp phủ con trỏ, giá trị con trỏ hiện ở thẻ số riêng · dấu thập phân là dấu chấm.

0. (Rev 4, ĐNTĐ-06) Quét cỡ chữ 12…36 trên HMIApp bằng một bản thử kiểu T-FONT (chỉ trên bản sao, đủ bước B0) để biết cỡ nào có thật; cập nhật bảng 5.3 của KE-HOACH qua ĐNTĐ nếu lệch, rồi mới lập token thang chữ.
1. Chạy UI/UX Pro Max `--design-system ... --density 8 -f markdown` → `thiet-ke\uiux-promax\design-system.md`. Chạy `--domain ux|color|typography|chart|style` cho từng thành phần → mỗi lần lưu một file.
2. `thiet-ke\tokens.py` sinh `thiet-ke\tokens.json`: màu, thang chữ (KE-HOACH §5.3), lưới (§5.4), bán kính, khoảng cách. Script tự tính tương phản và **từ chối** token dưới ngưỡng.
3. Icon: lập danh mục từ 22 màn → `thiet-ke\icons\danh-muc.csv`. Vẽ PIL 4× (Lucide + icon thiết bị) → `thiet-ke\icons\*.png` + một tờ tổng hợp.
4. Một bảng toạ độ nguồn `_script\v28_layout.py` (lệnh `ve` sinh mockup; lệnh `ghi` dùng ở AP3).
5. 6 mockup PNG 1024×600 trong `thiet-ke\mockup\`: màn vận hành chung (rang thường + nguồn thợ; rang tự động + nguồn tự động; bản VI và EN), cài đặt 5, hồ sơ 6, hộp xác nhận, cảnh báo.
6. Kiểm mockup: tương phản (script), cỡ chữ, vùng chạm, checklist Pre-Delivery §1–§3 → `thiet-ke\checklist-uiux.md`.
7. Viết `thiet-ke\STYLEGUIDE.md`.
8. **Dừng — chờ G1.** Duyệt xong thì đóng băng: ghi mã băm `tokens.json`, `v28_layout.py`, bộ icon vào nhật ký. Sau đó muốn đổi thiết kế phải qua ĐNTĐ.

   **Kết quả (Rev 5):** AP1 xong 04/10/2026; cổng G1 đạt (lệnh L18). Báo cáo `bao-cao\G1_thiet-ke.md`; mockup `thiet-ke\mockup\`; `thiet-ke\STYLEGUIDE.md`; `thiet-ke\checklist-uiux.md`; biên bản `thu-nghiem\BB_T-FONT4.md`. Thiết kế đóng băng: mã băm ở `NHAT-KY.md` mục "Mốc thiết kế G1". Đổi thiết kế từ đây phải qua ĐNTĐ.

### AP2 — Thư viện thành phần (cổng G2)

1. Tạo `_script\ui_kit_v28.py` và `_script\ui_parts_v28.py`. **Không sửa** file của v27.
2. Hàm tự tính `BgColor` cho chữ mượt: tìm khung chứa theo toạ độ + thứ tự lớp.
3. `_script\ui_guard2.py` = `ui_guard` + danh sách cho phép `thiet-ke\cho-phep-doi-chuc-nang.json` (R-MOD và R-SAF-04, liệt kê `sid:nPartsID` + khoá/macro) + kiểm `BgColor`/`FontSize`/màu trạng thái/khoá chế độ/**ô chạm ≥ 70 px, khe ≥ 14 px**.
3a. (Rev 4, ĐNTĐ-09) Thành phần đồ thị: bật `EnableAnchorLine`, đặt `ValueCopyAddr` cho từng đường đang bật, thêm thẻ số đọc các ô chép; làm bước 17 và 18 của CURSOR-PROOF (hồ sơ Codex 03). Bộ gác kiểm 40 px trên cùng của phần tử 9.1 không bị phần tử khác chồng lên.
3b. (Rev 5, G1) Bộ gác `ui_guard2.py` thêm các luật đã đo ở AP1: chữ cách biên khung ≥ 8 px ngang / ≥ 4 px dọc, trừ 2 ngoại lệ ĐNTĐ-14; cỡ 18 chỉ kiểu đậm; Arial Narrow chỉ cho chuỗi Latin-1; dải 40 px trên cùng của đồ thị không có phần tử khác. Chữ thường trên HMIApp rộng hơn chữ đậm (T-FONT4) → đo lại các ô sát lề trên runtime.
3c. (Rev 5, ĐNTĐ-14) Thử phần tử số Delta hiện tốc độ trống thực bằng số nguyên ("Thực 48 rpm"). Làm được thì bỏ ngoại lệ 5 px; không thì giữ ngoại lệ.
3d. (Rev 5) Toạ độ lấy từ `_script\v28_layout.py` (đóng băng ở G1); không gõ lại toạ độ bằng tay.
4. `_script\test_v28.py` chạy trên bản sao v26.
5. Gửi Codex review (danh sách file + tiêu chí) → `bao-cao\G2_review-codex.md`.
6. **Dừng — chờ G2.**

### AP3 — Màn vận hành chung (cổng G3)

D4 và D18 đã quyết (§4).

1. `_script\ui_g3.py` đợt M: từ v26 → áp thư viện cho màn 2 + ánh xạ Phụ lục C.4 + macro C.5 + đổi đích điều hướng màn 1 → 2 + xoá màn 3 sau khi kiểm 0 tham chiếu (D4).
1a. (Rev 4, ĐNTĐ-07) Nối macro báo mất nhịp board vào **cuối** macro đồng hồ — không dịch lại cả macro (PH-24). Mẫu: bản thử HB2 (so giây rang với giờ hệ thống `GETSYSTEMTIME`; chỉ xét khi W40001 = 1, đã nạp, chưa xả). Đo lại thời gian bật cờ với chu kỳ đọc ≤ 0,2 s và chỉnh ngưỡng để tổng ≤ 3 s (P20). Máy rảnh và trước khi nạp: ghi "chờ FW-02".
2. Ra `OTL-30A-AI-<MMDD>-v28-AP3.dpa` → `dpa_validate` → `ui_guard2` → `dpa_build` → `dpa_exact_lint` 0+1 → chụp 2 chế độ × 3 nguồn × EN/VI → `ui_smoke` → 13 kịch bản C.6 (`run_system` + board ảo, state `v28-thi-cong`).
3. Mỗi bước một dòng nhật ký. Phát hiện ghi PH, **không sửa** (Q4).
4. Báo cáo `bao-cao\G3_man-van-hanh.md`.
5. **Dừng — chờ G3.**

### AP4 — 20 màn còn lại (cổng G4)

1. Chạy theo đợt, cộng dồn trên cùng chuỗi từ v26:

   | Đợt | Màn |
   |---|---|
   | A | 5, 24, 25, 9, 30 |
   | B | 6, 12, 13, 19 |
   | C | 10, 23 |
   | D | 8, 11, 14, 15, 16, 17, 18, 20 |
   | E | 1 |

   Mỗi đợt làm như bước 2–3 của AP3.

   **(Rev 4, ĐNTĐ-08, R-ALM-05)** Giữ cảnh báo nghiêm trọng tới khi thợ xác nhận: macro chốt mã nghiêm trọng vào một ô `$` còn trống, dòng cảnh báo kích theo ô chốt, nút xác nhận xoá ô chốt. Mẫu: bản thử T-ALM2. Danh sách mã nghiêm trọng lấy theo `sttIsCritical` của firmware. Thử theo P21: phát mã nghiêm trọng, rồi mã thường, rồi bấm xác nhận.
2. Báo cáo `bao-cao\G4_21-man.md` kèm bảng 21 màn × hạng mục kiểm (22 màn nguồn trừ màn 3) và bảng mã ↔ chữ của R-ALM-04.
3. **Dừng — chờ G4.**
4. AP4b (v28.1) và AP5 (sau v28) chỉ làm khi có lệnh riêng.

### AP6 — Kiểm chứng toàn bộ (cổng G5) và vòng sửa

1. Chạy đủ P01–P24 (KE-HOACH §8) và điền bảng truy vết 8.1. Phần trên panel thật (P13, P14) chỉ làm khi có lệnh.
2. Báo cáo `bao-cao\G5_tong-ket.md`: bảng 21 màn × hạng mục + bảng truy vết 65 yêu cầu + **toàn bộ** danh sách PH và ABW.
3. **Dừng — chờ lệnh sửa.** Có lệnh thì làm vòng sửa theo Q5 + KT4 → hồi quy toàn bộ → báo cáo vòng sửa.

### AP7 — Phát hành (nghiệm thu)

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


## 6. Tiêu chí ra của từng cổng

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


## 7. Đặt tên và nơi lưu

| Thứ | Nơi / tên |
|---|---|
| Hồ sơ, nhật ký | `ke-hoach-ui-v28-chuan-duc\` (thư mục này) |
| Thử khả thi | `ke-hoach-ui-v28-chuan-duc\thu-nghiem\` (script, `.dpa` thử, ảnh, `BB_T-*.md`) |
| Thiết kế | `ke-hoach-ui-v28-chuan-duc\thiet-ke\` (`NGU-NGHIA.md` (AP0b), `uiux-promax\`, `tokens.json`, `icons\`, `mockup\`, `STYLEGUIDE.md`, `cho-phep-doi-chuc-nang.json`) |
| Báo cáo cổng | `ke-hoach-ui-v28-chuan-duc\bao-cao\` |
| Ảnh runtime | `ke-hoach-ui-v28-chuan-duc\bang-chung\<gói>\` |
| Script v28 | `F:\Project\113_HMI\1_HMI_noVR_AI\_script\`: `ui_kit_v28.py`, `ui_parts_v28.py`, `ui_guard2.py`, `ui_g3.py`, `v28_layout.py`, `test_v28.py` — **không sửa** script của v27 |
| Bản ra | `F:\Project\113_HMI\1_HMI_noVR_AI\OTL-30A-AI-<MMDD>-v28-<gói>.dpa`; bản phát hành `OTL-30A-AI-<MMDD>-v28.dpa` (MMDD = ngày thi công). Bản trung gian chỉ xoá khi có lệnh. |
| Bản biên dịch | `F:\Project\112_Quanly\mcp-dpa\emu\builds\<tên bản>` |

## 8. Mẫu ghi nhật ký khi thi công

Ghi vào `NHAT-KY.md`, chỉ thêm dòng mới, **không xoá dòng cũ**.

```
| Ngày giờ | Gói.Bước | Việc | Lệnh / script | Vào (hash) | Ra (hash) | Kết quả | Bằng chứng |

Danh sách phát hiện (KHÔNG sửa trong lúc thi công):
| PH-xx | Gói.Bước | Mô tả | Mức (chặn / ghi nhận) | Loại lỗi | Bằng chứng | Xử lý ở vòng sửa |

Đề nghị thay đổi:
| ĐNTĐ-xx | Ngày | Nội dung | Lý do | Phương án | Quyết định chủ máy |

Biên bản lệch chuẩn (lệch có chủ đích so với một yêu cầu R-xx):
| ABW-xx | Ngày | Yêu cầu bị lệch | Lệch thế nào | Lý do | Biện pháp bù | Người duyệt |
```

## 9. Mốc gốc (tóm tắt)

| Mục | Giá trị |
|---|---|
| Nguồn chức năng | `OTL-30A-AI-1002-v26.dpa` — SHA-256 `7351ef51786ad029…` |
| Hiện trạng giao diện | `OTL-30A-AI-1002-v27.dpa` — SHA-256 `801db5371e62a714…` (macro và địa chỉ màn 1/2/3 trùng v26: 74/74 macro; 28/57/46 phần tử có địa chỉ) |
| Firmware | `feat/roast-lab-datasource` @ `9581e14` + thay đổi **chưa commit** ở `Config.h`, `Define.h`, `Modbus_Master.h`, `Program.h` (đọc ở trạng thái đó). Rev 3 ghi mã băm 10 file đã dùng làm bằng chứng — xem nhật ký |
| Runtime | `HMIApp.exe` dòng 100 — SHA-256 `b13ad61ead3f9fec…` (DIAScreen 1.8, Qt 5.5.1) |
| Hồ sơ | Mã băm các file hồ sơ Rev 9: `NHAT-KY.md`, mục "Mốc gốc (Rev 9)". Bản Rev 8 lưu ở `luu-tru\Rev8\`, Rev 7 ở `luu-tru\Rev7\`, Rev 6 ở `luu-tru\Rev6\`, Rev 5 ở `luu-tru\Rev5\`, Rev 4 ở `luu-tru\Rev4\`, Rev 3 ở `luu-tru\Rev3\`, Rev 2 ở `luu-tru\Rev2\` |
| Thiết kế (G1) | Mã băm token, bảng toạ độ, bộ icon, mockup, styleguide: `NHAT-KY.md` mục "Mốc thiết kế G1"; B0 kiểm tự động (`moc_goc.thiet_ke_G1`) |

## 10. Việc đang treo ngoài phạm vi v28 — để không lẫn

- Bản vá chiều khoá 02/10: mã nguồn đã sửa 03/10, **chưa nạp**. `enDebug=1` chưa tắt (`project_ban_giao_otl30_0210`). **Rev 3: cả hai việc đưa vào FW-01; v28 không phát hành được trên firmware 02/10** (KE-HOACH §7.2).
- Rang thử trên mô phỏng 03/10 dừng ở phút 16:58; phải sửa máy ảo (áp suất, nhiễu) rồi rang lại (`project_rang_thu_mo_phong_0310`).
- HMI v27 chưa nạp panel; 4 việc v27 chờ quyết (đã gộp vào D10).
- Bản biên dịch thử `mcp-dpa\emu\builds\OTL30A-thu-*` (T1/T2/T3) và bản sao trong scratchpad: xoá được sau G0, khi có lệnh.
- **Firmware F-01 — nghiêm trọng:** `MachineStatus.h` chỉ cho mã 401–412 lên HMI. Bị chặn: **413 BÁO CHÁY** (`Preheat.h:172`), 414 chờ lửa quá lâu/đã cắt gas (`Program.h:1891`), 417 cửa xả kẹt mở (`Program.h:2158`) và 415/416/418–421. Đã kiểm mã nguồn (E2). **Rev 3: đã quyết mở gói FW-01 (D16) — chờ lệnh "làm FW-01".**
- **Firmware F-03:** `Config.h:610` đặt `MACHINE_HAS_AUTO_ESCAPE_SWITCH 0` → công tắc `$M53` trên HMI v27 không có tác dụng (đúng điều khách Ba Lan B4 phàn nàn). Thuộc FW-01.
- **(Rev 2) Hồ sơ phản hồi khách Ba Lan của Codex** (`F:\Project\112_Quanly\134_HoTro_KhachHang\260921_PhanHoi_KhachBaLan\261003_PhanTich_HMI_Auto_v1\`, 01–04, có bản nháp thư EN **chưa gửi**) — phần HMI đã truy vết vào v28 (R-CUS). Phần cơ khí/cyclone theo hồ sơ đó.
- **(Rev 3) Việc cần người hoặc thiết bị thật** (biên bản soát §4): panel thật cho AP0-P (câu hỏi cho thợ về ngưỡng DE/FCs và khoảng cách đọc số đã trả lời ở G0b — Rev 5); khách xác nhận ngôn ngữ màn hình; đối chiếu bảng AP với sổ tay AIAG-VDA.

## 11. Mục lục hồ sơ

| File | Nội dung |
|---|---|
| `00_HO-SO-CHUAN-BI.md` | Tài liệu này — điểm vào duy nhất |
| `KE-HOACH-v28.md` | Mục tiêu, hiện trạng, cơ sở chuẩn, **65 yêu cầu** R-xx (Rev 3 thêm R-SEM-07, R-NAV-07, R-SAF-04, R-SAF-05, R-ALM-04, R-QA-05; Rev 4 thêm R-ALM-05), thiết kế, gói việc, ma trận tương thích firmware, 24 ca kiểm + bảng truy vết, rủi ro, sổ quyết định |
| `PHU-LUC-A_phan-tich-giao-dien-Sang.md` | Phân tích giao diện tham chiếu: nguồn gốc, icon, 12 nguyên lý, số đo, điểm yếu, đối chiếu chuẩn, ánh xạ màn |
| `PHU-LUC-B_nang-luc-Delta-binary.md` | Mổ HMIApp.exe, thử T1/T2/T3, luật mới, bảng 51 kỹ thuật (Rev 4: cập nhật theo kết quả AP0) |
| `PHU-LUC-C_che-do-rang-man-chung.md` | Nguyên lý chế độ trong firmware, HMI hiện tại, ánh xạ gộp màn, macro mới (Rev 3: ba luật D18), 13 kịch bản thử, gói firmware FW-01/FW-02 |
| `PHU-LUC-D_y-kien-Codex.md` | (Rev 2) 20 ý kiến Codex + kiểm lại + cách tiếp nhận; Lastenheft khách Ba Lan; 6 điểm khác nhau chờ quyết; 15 điểm đọc thêm từ hồ sơ Codex 02–03 |
| `SOAT-KE-HOACH-Rev2.md` | (Rev 3) Biên bản soát Rev 2: 26 điểm (5 nặng, 13 vừa, 8 nhẹ), sổ quyết định D1–D20 kèm lý do, việc còn mở, nguồn tra cứu chuẩn |
| `luu-tru\Rev2\` | Bản Rev 2 của các file đã sửa ở Rev 3 |
| `luu-tru\Rev3\` | Bản Rev 3 của các file đã sửa ở Rev 4 |
| `luu-tru\Rev4\` | Bản Rev 4 của các file đã sửa ở Rev 5 |
| `luu-tru\Rev5\` | Bản Rev 5 của các file đã sửa ở Rev 6 |
| `bao-cao\` | Báo cáo cổng: `G0_kha-thi.md` (Rev 4), `G1_thiet-ke.md` (Rev 5), `G2_review-codex.md` + `G2_phan-hoi-Codex_2026-10-05.md` + `G2_tra-loi-Codex_2026-10-05.md` (Rev 6) |
| `thu-nghiem\` | Bản thử AP0 và AP1 (T-FONT4), số đo, 16 biên bản `BB_T-*.md` |
| `thiet-ke\` | `NGU-NGHIA.md` (AP0b); AP1: `tokens.json`, `icons\`, `mockup\`, `STYLEGUIDE.md`, `checklist-uiux.md`, `kiem_mockup.py` — đóng băng ở G1 (Rev 5) |
| `NHAT-KY.md` | Nhật ký công việc + mốc gốc (mã băm) |
| `trang-thai.json` | Trạng thái máy đọc được: cho phép thi công, quyết định, gói, cổng, mốc gốc |
| `bang-chung\` | Ảnh runtime T1/T2/T3, ảnh phóng, bảng icon hai bên |
| `script\` | Script đã chạy để ra mọi số liệu |

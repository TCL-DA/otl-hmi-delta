# HỒ SƠ CHUẨN BỊ THI CÔNG — HMI OTL-30A v28 (chuẩn Đức)

| | |
|---|---|
| **Trạng thái** | ✅ **Chuẩn bị tài liệu: XONG (Rev 2 — đã tham khảo Codex)** · ⛔ **CHƯA THI CÔNG — chỉ làm khi chủ máy ra lệnh "làm"** · 17 quyết định đang chờ (§4) |
| Bản hồ sơ | **Rev 2** — chốt 03/10/2026. Rev 1 → Rev 2: thêm ý kiến Codex (Phụ lục D), gói AP0b, quyết định D12–D17. Mã băm từng file ghi ở `NHAT-KY.md` mục "Mốc gốc". Đổi hồ sơ sau mốc này phải lên Rev mới và ghi lý do. |
| Dùng để | Chỗ **duy nhất** để bắt đầu thi công: lệnh chủ máy · quy trình bắt buộc · quy tắc kỹ thuật · sổ quyết định · sổ tay từng bước · tiêu chí vào/ra · đặt tên · mẫu nhật ký · mốc gốc |
| Tài liệu chi tiết | [KE-HOACH-v28.md](KE-HOACH-v28.md) (yêu cầu, thiết kế, gói việc, kiểm, rủi ro) · [Phụ lục A](PHU-LUC-A_phan-tich-giao-dien-Sang.md) · [Phụ lục B](PHU-LUC-B_nang-luc-Delta-binary.md) · [Phụ lục C](PHU-LUC-C_che-do-rang-man-chung.md) · [NHAT-KY.md](NHAT-KY.md) · [trang-thai.json](trang-thai.json) |

---

## 1. Lệnh của chủ máy — nguyên văn, theo thứ tự (ràng buộc)

| # | Giờ (03/10/2026) | Lệnh | Hệ quả trong hồ sơ |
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

## 2. Quy trình thi công bắt buộc

| Mã | Quy tắc |
|---|---|
| **Q1** | **Chỉ bắt đầu khi chủ máy ra lệnh "làm"**, ghi rõ gói nào. Lệnh cho gói nào chỉ có hiệu lực cho gói đó. Chưa có lệnh thì chỉ được đọc, không tạo/sửa bản thử hay bản thật. |
| **Q2** | **Điều kiện vào** — đủ cả 5 mới bắt đầu gói: (a) có lệnh; (b) các quyết định gói đó cần đã có câu trả lời (§4); (c) mã băm nguồn v26 và hồ sơ khớp mốc gốc; (d) đã đọc trong phiên: `so-loi-va-luat-toc-do.md`, `dong-bo-giao-dien-ui-kit.md`, `mo-phong-hmiapp.md` (skill `dopsoft-dpa`) và §2–§3 hồ sơ này; (e) `test_v7.py` và `test_cau_truc.py` của `mcp-dpa` chạy xanh. |
| **Q3** | Làm đúng sổ tay §5, **đúng thứ tự bước**. Mỗi bước ghi 1 dòng nhật ký theo mẫu §8. |
| **Q4** | **CẤM VỪA LÀM VỪA SỬA.** Trong khi thi công: (1) không đổi thiết kế, kế hoạch, thứ tự bước, không "tiện tay" sửa thêm; (2) thấy lỗi hay thiếu sót → ghi **PH-xx** vào nhật ký, **không sửa**, làm tiếp các bước không bị ảnh hưởng; (3) **lỗi chặn** (biên dịch hỏng · DIAScreen/HMIApp sập · bộ gác báo đổi chức năng ngoài danh sách · ghi sai địa chỉ) → **DỪNG gói**, ghi nhật ký, báo chủ máy, không tự sửa rồi chạy tiếp; (4) thấy phải lệch kế hoạch → ghi **ĐNTĐ-xx** (đề nghị thay đổi) kèm lý do và phương án, dừng hạng mục đó, hỏi chủ máy. |
| **Q5** | **LÀM XONG 100% RỒI MỚI SỬA.** Gói xong đủ mọi bước → chạy đủ kiểm của cổng (§6) → báo cáo cổng (kết quả + toàn bộ PH) → chủ máy duyệt danh sách sửa **và ra lệnh sửa** → vòng sửa. Trong vòng sửa: sửa trong script, không sửa tay `.dpa`; mỗi PH xử lý như một **loại lỗi**, quét cả 22 màn; dựng lại từ v26 → chạy lại **toàn bộ** kiểm (hồi quy) → báo cáo. |
| **Q6** | Dừng ở **mỗi cổng** G0–G5 chờ duyệt. Không tự sang gói sau. |
| **Q7** | Không ghi đè nguồn. Mọi bản ra có tên phiên bản và mã băm trong nhật ký. Không nạp panel/board thật nếu không có lệnh riêng. Mô phỏng dùng bộ nhớ $M riêng `v28-thi-cong` (thử khả thi: `v28-thu`). |
| **Q8** | Chỉ nói "xong" bằng **kết quả đo trên từng màn** (bảng màn × hạng mục kiểm), không bằng việc đã làm. Việc còn dở nói ở **đầu** báo cáo. |

## 3. Quy tắc kỹ thuật bắt buộc

Tổng hợp từ bộ nhớ, skill và kết quả đo. Nguồn ghi trong ngoặc.

### 3.1 Thiết kế

| Mã | Quy tắc | Nguồn |
|---|---|---|
| TK1 | Mọi bước thiết kế chạy qua **UI/UX Pro Max** (`--design-system`, `--domain`, checklist Pre-Delivery §1–§3). Khi đụng chuẩn máy công nghiệp thì chuẩn máy thắng, ghi lý do. | Lệnh L5 |
| TK2 | **Chuẩn Đức:** EN 60204-1 §10.2.1/§10.3.2 · EN 60073 · EN ISO 9241-110/112/125/303 · VDI/VDE 3850 · VDI 3699 · EN 62682 · ranh giới an toàn EN ISO 13850/13849-1/EN 746-2 | Lệnh L4; KE-HOACH §3 |
| TK3 | **AUTO và MANUAL dùng chung một màn vận hành.** Đổi chế độ chỉ ghi W40023. Ẩn/khoá theo trạng thái firmware (B5/B8, W40015, W40001), không theo số màn. Khoá đổi chế độ khi đang có mẻ. | Lệnh L7; Phụ lục C |
| TK4 | Bố cục **thẻ có tiêu đề**. Nhãn tiếng Anh đủ nghĩa + đơn vị trong ngoặc; khe 1 là **tiếng Việt có dấu**. Chữ đen, to, đọc được cho người 70 tuổi. | bộ nhớ `feedback_hmi_bo_cuc_the_va_nhan_en` |
| TK5 | Đẹp = vẽ PIL ở 4× rồi dán ảnh, **chỉ cho** mặt nút, icon, hình thiết bị, khung bo. Chữ tĩnh, đường kẻ, số vẫn là phần tử Delta. Chữ đổi theo ngôn ngữ không bao giờ nằm trong ảnh. | `feedback_hmi_dep_phai_ve_bang_pil` |
| TK6 | Bảng màu XÁM–ĐỎ–ĐEN đã duyệt ở màn 1. Chỉ bỏ "đỏ = đang bật" nếu D1 được duyệt. | `project_hmi_otl30_man1_thiet_ke_lai` |
| TK7 | Chỉ hai chế độ: "rang thường" / "rang tự động". Không tạo chế độ thứ ba dưới bất kỳ tên nào. | `feedback_hai_che_do_rang` |
| TK8 | Nghĩa thanh ghi và nhãn kỹ thuật **tra nguồn** (`Define.h`, skill `rang-ca-phe/references/registers-M.md`). Không đoán. | `feedback_hmi_bo_cuc_the_va_nhan_en` |
| TK9 | **Ngữ nghĩa trước, hình thức sau.** Chữ trên nút/ô phải nói đúng tác dụng firmware. Bit lệnh không được gọi là "đang chạy / đã mở". Mỗi số có tên, đơn vị, nguồn, quyền sửa. (Rev 2) | Codex — Phụ lục D, C1–C3, C6 |

### 3.2 Dựng file `.dpa`

| Mã | Quy tắc | Nguồn |
|---|---|---|
| DG1 | Nguồn chức năng là **v26** (`7351ef51786ad029…`). Dựng bằng script, không sửa tay v27/v28. **Không sửa script của v27** (`ui_kit.py`, `ui_parts.py`, `ui_g1.py`, `ui_g2.py`); v28 dùng bản riêng (§7). | `project_hmi_otl30_ui_v27` |
| DG2 | Thứ tự bắt buộc: bộ gác trước, biên dịch sau. Một nguồn token, một hàm cho mỗi thành phần. Màn dày phần tử thì nhận vai trò theo toạ độ nguồn, dừng nếu còn phần tử chưa xếp. `Kit` giữ phiên sửa trong bộ nhớ. | `dong-bo-giao-dien-ui-kit.md` |
| DG3 | Cỡ màn thật lấy từ `dpa_screens` (`size`, `is_sub`). `dpa_preview` luôn báo 1024×600 — không tin. | `feedback_hmi_bo_cuc_the_va_nhan_en` |
| DG4 | 7 khoá ảnh của State nằm **trước** `PictureAlign`; tính lại `PictureOffset`. Màu ghi số COLORREF, kể cả `FgFillStopColor0/1`. `FgFillType=1` để tô phẳng. Viền 10.2 là `FontColor`. Chữ đậm thật ở 16/18/24/28/32. Khung ≥ 2 px. `FontSize` chẵn. `FontAlign` 33/34/36. | Skill `dopsoft-dpa`; bộ nhớ màn 1 |
| DG5 | Khoá mới (`opacity`, `nAngle`…) chèn **ngay trước `antialiasing=`**, như Delta tự lưu. | Phụ lục B, T1 |
| DG6 | Chữ tĩnh `SmoothFont=1` ⇒ `BgColor` **bằng màu nền ngay dưới** (runtime tô kín `BgColor`). `ElementSmoothFont=1` lo phần số, ô nhập, nút, trục. | Phụ lục B, T2/T3 |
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
| KT4 | Trong vòng sửa (Q5): một PH = một **loại** lỗi → liệt kê mọi dạng → quét cả 22 màn → thêm chốt tự động → thử chốt trên dữ liệu cũ. Chữ đè/thiếu mô tả là việc AI tự sửa trong vòng sửa; chỉ hỏi khi là quyết định thiết kế. | `feedback_sua_ca_loai_loi`; `feedback_khong_day_viec_tu_sua_sang_vang` |
| KT5 | Nhanh và ít token: gộp chuỗi dựng → gác → biên dịch → lint → chụp vào một lệnh; ghép ảnh thành tờ rồi mới xem; không in log dài. | `feedback_nhanh_va_it_token`; `feedback_dpa_so_loi_va_toc_do` |
| KT6 | Mọi kết quả ghi **mức bằng chứng E0–E5** (E2 cấu trúc/mã · E3 HMIApp · E4 panel · E5 máy). Không gọi E3 là "đã kiểm trên panel". Con số tổng hợp phải loại trùng và xác minh trước khi báo. (Rev 2) | Codex — Phụ lục D, C16, D.5 |
| KT7 | `dpa_exact_lint` chỉ kiểm chữ State 0, font PIL sai ±2 px → kiểm chữ **mọi State** bằng ảnh runtime. Ảnh render (`dpa_preview`) không phải bằng chứng panel. (Rev 2) | Reviewer Russell (Codex) |

## 4. Sổ quyết định — chờ chủ máy

Chi tiết và đề xuất: KE-HOACH §10.

| Mã | Quyết định | Đề xuất | Chặn gói | Trạng thái |
|---|---|---|---|---|
| D1 | Màu "đang bật": giữ đỏ hay đổi theo EN 60204-1? | Xanh lá cho "đang chạy"; đỏ chỉ cho lỗi/dừng + thương hiệu | AP1 | ⏳ CHỜ |
| D2 | Mức chuẩn cho v28: (a) cốt lõi, (b) đầy đủ | (a) cho v28, (b) cho v28.1 | AP1 (phạm vi) | ⏳ CHỜ |
| D3 | Lệnh máy: dock dưới, hay ngăn kéo như Sáng | Dock | AP1 | ⏳ CHỜ |
| D4 | Gộp màn: số phận màn 3; khoá "AUTO chưa nạp hồ sơ" áp mọi nơi; Đảo/Làm nguội khi AUTO | Giữ màn 3 một bản rồi xoá · khoá mọi nơi · Đảo/Làm nguội theo kết quả T-MODE | AP3 | ⏳ CHỜ |
| D5 | Làm cảnh báo theo EN 62682 (AP4b) trong v28? | Để v28.1 | AP4b | ⏳ CHỜ |
| D6 | Đồ thị nâng cao (AP5, cần sửa firmware)? | Sau v28 | AP5 | ⏳ CHỜ |
| D7 | Thêm tiếng Đức làm ngôn ngữ thứ 3? | Chuẩn bị khe, dịch khi có khách | AP1 | ⏳ CHỜ |
| D8 | Nền `#DADDE1` + thẻ trắng, hay giữ `#C9CCD0` + `#ECEEEF`? | Sáng hơn, chốt ở mockup | AP1 | ⏳ CHỜ |
| D9 | Khoảng cách đọc thực tế → BT/ET cỡ 48 hay 56 | Gộp vào D13 (Rev 2) | AP1 | ⏳ CHỜ |
| D10 | 4 việc treo từ v27: đèn đỏ↔xanh lơ · biểu đồ nhỏ đi · chữ trục 12 · nghĩa nhãn `Loop.`/`W ThresHigh`/`DifHigh`/`MinPT` | Nhấp nháy cùng màu · lấy lại ~69 % chiều cao · giữ 12 · tra firmware | AP1 (3 việc đầu), AP4 (nghĩa nhãn) | ⏳ CHỜ |
| D11 | Cho phép đề xuất sửa firmware (từ chối đổi chế độ giữa mẻ; báo nguồn trống/gió) | Có, làm gói riêng sau v28 | AP5 | ⏳ CHỜ |
| D12 | Thứ tự làm: ngữ nghĩa trước (AP0b) hay thiết kế trước (Rev 2) | Ngữ nghĩa trước, theo Codex | AP1 | ⏳ CHỜ |
| D13 | Cỡ số BT/ET: 48 (đọc 1,5 m) hay 28 (giữ diện tích đồ thị) (Rev 2) | Mockup 32/40/48, thợ đứng thử; chọn cỡ nhỏ nhất đạt | AP1 | ⏳ CHỜ |
| D14 | Header màn rang: gọn hay bỏ hẳn (Rev 2) | Gọn 40 px, so trên mockup | AP1 | ⏳ CHỜ |
| D15 | Yêu cầu khách Ba Lan nào vào v28 (Rev 2) | B5, B6, B7, B10; B4/B9/Q01 chờ firmware | AP0b, AP1 | ⏳ CHỜ |
| D16 | **Gói firmware khẩn:** sửa bộ lọc mã 413–421 (có mã 413 báo cháy) + đồng bộ cờ AutoEscape `$M53` (Rev 2) | **Có, ưu tiên cao**, tách khỏi v28 | Gói firmware riêng | ⏳ CHỜ |
| D17 | Phân quyền theo vai trò cho ô cài đặt (Rev 2) | v28 chỉ ghi chú "Cần quyền dịch vụ" | AP0b | ⏳ CHỜ |

**AP0 và AP0b không cần quyết định nào — chỉ cần lệnh "làm AP0" / "làm AP0b".** AP0b chỉ đọc mã và viết tài liệu.

## 5. Sổ tay thi công từng bước

### B0 — Đầu mỗi phiên thi công (bắt buộc)

1. Ghi nhật ký: lệnh của chủ máy (nguyên văn) và gói được phép.
2. Kiểm mã băm: v26 = `7351ef51786ad029…`; hồ sơ khớp Rev hiện hành trong `NHAT-KY.md`. Lệch thì **dừng**.
3. Đọc `so-loi-va-luat-toc-do.md`, `dong-bo-giao-dien-ui-kit.md`, `mo-phong-hmiapp.md` và §2–§3 hồ sơ này.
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
   | T-FONT | (a) DeltaSans; (b) nhúng TTF (nếu DIAScreen có chỗ nhập); (c) đậm thật ở cỡ 40/48/56 | Đủ dấu chuỗi "Nhiệt độ hạt – Rang thường – Đầu đốt"; đậm thật |
   | T-SCRIM | Màn phụ 1024×600 + khung đen `opacity` 128 + hộp thoại | Màn nền nhìn xuyên mờ |
   | T-POS | Chữ + chấm có toạ độ theo địa chỉ `$M` | Di chuyển đúng toạ độ khi ghi giá trị |
   | T-ARC | Pie/Meter hiển thị % | Vẽ được vòng tiến độ 0–100 % |
   | T-CURVE | `CtrlCurveVar` ẩn/hiện kênh 9.1 (đường nền chỉ khảo sát) | Ẩn/hiện đúng kênh |
   | T-ALM | Phần tử cảnh báo nâng cao (nếu có trong bảng chọn DIAScreen) | Màu/ký hiệu theo mức |
   | T-MODE | (a) Nút W40023 khoá B2/B3 khi START = 1; (b) ẩn/hiện theo B5; (c) khoá theo W40015 — dùng bit của word, hoặc coil phản chiếu qua macro (kiểm coil trống bằng `dpa_addr_free` + grep firmware); (d) Đảo/Làm nguội khi AUTO trên board ảo | (a) có biển cấm, W40023 không đổi; (b)(c) đúng; (d) ghi lại hành vi để quyết D4 |
   | T-USER | Địa chỉ hệ thống chứa tên người đăng nhập | Hiện đúng tên trên header |
   | T-BTN | Chữ nút nền đen (START) vẫn 2 màu → thử `UseBMPText`/font | ≥ 10 màu vùng chữ |
   | T-PERF | Thời gian đổi màn v27 vs bản bật làm mượt, 10 lần trên mô phỏng | Chỉ tham khảo; số thật đo ở G5 |
   | T-CURSOR (Rev 2) | Con trỏ đồ thị native (Monitoring Line / Write Address) theo đúng 20 bước CURSOR-PROOF trong hồ sơ Codex 03 | Giá trị con trỏ vào vùng đọc riêng, không đè header/nút; khớp mẫu đã biết ở 5 vị trí X |
4. Báo cáo `bao-cao\G0_kha-thi.md`: bảng **13** thử nghiệm + cập nhật bảng 51 kỹ thuật (🔷 → ✅/❌) + các ĐNTĐ nếu có.
5. **Dừng — chờ G0.**

### AP0b — Đặc tả ngữ nghĩa và hợp đồng HMI–firmware (cổng G0b) — Rev 2

Chỉ đọc mã + viết tài liệu, không tạo `.dpa`. Nguồn: firmware (mã băm ở mốc gốc), v26, hồ sơ Codex 01–03.

1. **Bảng nghĩa lệnh** (`thiet-ke\NGU-NGHIA.md` §1): mọi nút/lệnh trên 22 màn. Mỗi lệnh ghi: địa chỉ ghi, tác dụng thật trong firmware (dẫn file:dòng), có phản hồi hay không, cần xác nhận/giữ hay không, nhãn EN/VI đề xuất, mức bằng chứng. Bắt buộc có: huỷ chương trình (`autoOff`), Drop, Escape, Charge, mồi lửa, buồng đốt khói, làm nguội, đảo, chế độ.
2. **Từ điển số liệu** (§2): mọi ô số. Mỗi ô ghi: tên, đơn vị, thang (×10, 0,1 °C…), nguồn (W/`$M`), quyền sửa, hiệu lực (ngay / mẻ sau), min–max. Nhãn chưa rõ nghĩa ghi "chờ xác minh" — không dịch đoán.
3. **Bảng lý do khoá** (§3) và **nguồn tín hiệu tiến trình** (§4): kiểm hàm `updateRoastPhaseFlags`, `autoEscapeEnabled`, `coolStep`, `abStep`.
4. **Nhãn song ngữ** (§5): dựa từ điển LBL-001…055 của Codex, đối chiếu lại với firmware.
5. **Truy vết khách Ba Lan** (§6): B4–B10, Q01 → R-CUS → yêu cầu v28 → ca thử.
6. **Câu hỏi cho thợ** (§7): có sửa ngưỡng DE/FCs giữa mẻ không; khoảng cách đứng đọc số.
7. **Dừng — chờ G0b.**

### AP1 — Thiết kế qua UI/UX Pro Max (cổng G1)

Cần qua G0b; cần D1, D2, D3, D7, D8, D12, D13, D14, D15 và 3 việc đầu của D10. **Mọi chữ trên mockup lấy từ bảng AP0b** — không tự đặt nhãn mới khi vẽ.

1. Chạy UI/UX Pro Max `--design-system ... --density 8 -f markdown` → `thiet-ke\uiux-promax\design-system.md`. Chạy `--domain ux|color|typography|chart|style` cho từng thành phần → mỗi lần lưu một file.
2. `thiet-ke\tokens.py` sinh `thiet-ke\tokens.json`: màu, thang chữ (KE-HOACH §5.3), lưới (§5.4), bán kính, khoảng cách. Script tự tính tương phản và **từ chối** token dưới ngưỡng.
3. Icon: lập danh mục từ 22 màn → `thiet-ke\icons\danh-muc.csv`. Vẽ PIL 4× (Lucide + icon thiết bị) → `thiet-ke\icons\*.png` + một tờ tổng hợp.
4. Một bảng toạ độ nguồn `_script\v28_layout.py` (lệnh `ve` sinh mockup; lệnh `ghi` dùng ở AP3).
5. 6 mockup PNG 1024×600 trong `thiet-ke\mockup\`: màn vận hành chung (rang thường + nguồn thợ; rang tự động + nguồn tự động; bản VI và EN), cài đặt 5, hồ sơ 6, hộp xác nhận, cảnh báo.
6. Kiểm mockup: tương phản (script), cỡ chữ, vùng chạm, checklist Pre-Delivery §1–§3 → `thiet-ke\checklist-uiux.md`.
7. Viết `thiet-ke\STYLEGUIDE.md`.
8. **Dừng — chờ G1.** Duyệt xong thì đóng băng: ghi mã băm `tokens.json`, `v28_layout.py`, bộ icon vào nhật ký. Sau đó muốn đổi thiết kế phải qua ĐNTĐ.

### AP2 — Thư viện thành phần (cổng G2)

1. Tạo `_script\ui_kit_v28.py` và `_script\ui_parts_v28.py`. **Không sửa** file của v27.
2. Hàm tự tính `BgColor` cho chữ mượt: tìm khung chứa theo toạ độ + thứ tự lớp.
3. `_script\ui_guard2.py` = `ui_guard` + danh sách cho phép `thiet-ke\cho-phep-doi-chuc-nang.json` (chỉ R-MOD, liệt kê `sid:nPartsID` + khoá/macro) + kiểm `BgColor`/`FontSize`/màu trạng thái/khoá chế độ.
4. `_script\test_v28.py` chạy trên bản sao v26.
5. Gửi Codex review (danh sách file + tiêu chí) → `bao-cao\G2_review-codex.md`.
6. **Dừng — chờ G2.**

### AP3 — Màn vận hành chung (cổng G3)

Cần D4.

1. `_script\ui_g3.py` đợt M: từ v26 → áp thư viện cho màn 2 + ánh xạ Phụ lục C.4 + macro C.5 + đổi đích điều hướng màn 1 → 2 + xử lý màn 3 theo D4.
2. Ra `OTL-30A-AI-<MMDD>-v28-AP3.dpa` → `dpa_validate` → `ui_guard2` → `dpa_build` → `dpa_exact_lint` 0+1 → chụp 2 chế độ × 3 nguồn × EN/VI → `ui_smoke` → 8 kịch bản C.6 (`run_system` + board ảo, state `v28-thi-cong`).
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
2. Báo cáo `bao-cao\G4_22-man.md` kèm bảng 22 màn × hạng mục kiểm.
3. **Dừng — chờ G4.**
4. AP4b (cần D5) và AP5 (cần D6, D11) chỉ làm khi có lệnh riêng.

### AP6 — Kiểm chứng toàn bộ (cổng G5) và vòng sửa

1. Chạy đủ P01–P15 (KE-HOACH §8). Phần P13/P14 trên panel thật chỉ làm khi có lệnh.
2. Báo cáo `bao-cao\G5_tong-ket.md`: bảng 22 màn × hạng mục + **toàn bộ** danh sách PH.
3. **Dừng — chờ lệnh sửa.** Có lệnh thì làm vòng sửa theo Q5 + KT4 → hồi quy toàn bộ → báo cáo vòng sửa.

### AP7 — Phát hành (nghiệm thu)

`v28_THAY-DOI.md`, `STYLEGUIDE.md`, cập nhật skill `dopsoft-dpa` (luật đo được ở Phụ lục B), biên bản nghiệm thu. Nạp panel chỉ khi có lệnh.

## 6. Tiêu chí ra của từng cổng

| Cổng | Đạt khi | Kiểm (KE-HOACH §8) |
|---|---|---|
| G0 | Đủ 13 biên bản thử nghiệm; bảng 51 kỹ thuật cập nhật; có ĐNTĐ cho mọi kết quả ❌ làm đổi kế hoạch | — |
| G0b | Bảng nghĩa lệnh + từ điển số liệu phủ 100 % nút/ô của 22 màn; mỗi dòng có dẫn mã và mức E; truy vết B4–B10 đủ | P16 |
| G1 | Mockup đạt R-COL-04, R-TXT-01, R-NAV-04 theo script; checklist UI/UX Pro Max §1–§3 không còn mục High; chủ máy duyệt hình | P05, P07, P08 trên mockup |
| G2 | Test thư viện xanh; Codex không còn lỗi chặn | P15 |
| G3 | P01–P04 · P06 · P09 · P10 · P12 đạt cho màn 2; 8/8 kịch bản C.6 | P01–P12 |
| G4 | P01–P11 đạt cho cả 22 màn, EN và VI | P01–P11 |
| G5 | P01–P15 (phần được phép) đạt; vòng sửa xong; hồi quy sạch | Toàn bộ |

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
```

## 9. Mốc gốc (tóm tắt)

| Mục | Giá trị |
|---|---|
| Nguồn chức năng | `OTL-30A-AI-1002-v26.dpa` — SHA-256 `7351ef51786ad029…` |
| Hiện trạng giao diện | `OTL-30A-AI-1002-v27.dpa` — SHA-256 `801db5371e62a714…` (macro và địa chỉ màn 1/2/3 trùng v26: 74/74 macro; 28/57/46 phần tử có địa chỉ) |
| Firmware | `feat/roast-lab-datasource` @ `9581e14` + thay đổi **chưa commit** ở `Define.h`, `Modbus_Master.h`, `Program.h` (đọc ở trạng thái đó; mã băm từng file trong nhật ký) |
| Runtime | `HMIApp.exe` dòng 100 — SHA-256 `b13ad61ead3f9fec…` (DIAScreen 1.8, Qt 5.5.1) |
| Hồ sơ | Mã băm các file hồ sơ (Rev 2 có thêm Phụ lục D): `NHAT-KY.md`, mục "Mốc gốc" |

## 10. Việc đang treo ngoài phạm vi v28 — để không lẫn

- Bản vá chiều khoá 02/10: mã nguồn đã sửa 03/10, **chưa nạp**. `enDebug=1` chưa tắt (`project_ban_giao_otl30_0210`).
- Rang thử trên mô phỏng 03/10 dừng ở phút 16:58; phải sửa máy ảo (áp suất, nhiễu) rồi rang lại (`project_rang_thu_mo_phong_0310`).
- HMI v27 chưa nạp panel; 4 việc v27 chờ quyết (đã gộp vào D10).
- Bản biên dịch thử `mcp-dpa\emu\builds\OTL30A-thu-*` (T1/T2/T3) và bản sao trong scratchpad: xoá được sau G0, khi có lệnh.
- **(Rev 2) Firmware F-01 — nghiêm trọng:** `MachineStatus.h` chỉ cho mã 401–412 lên HMI. Bị chặn: **413 BÁO CHÁY** (`Preheat.h:172`), 414 chờ lửa quá lâu/đã cắt gas (`Program.h:1891`), 417 cửa xả kẹt mở (`Program.h:2158`) và 415/416/418–421. Đã kiểm mã nguồn (E2). Cần gói firmware khẩn (D16).
- **(Rev 2) Firmware F-03:** `Config.h:610` đặt `MACHINE_HAS_AUTO_ESCAPE_SWITCH 0` → công tắc `$M53` trên HMI v27 không có tác dụng (đúng điều khách Ba Lan B4 phàn nàn). Thuộc D16.
- **(Rev 2) Hồ sơ phản hồi khách Ba Lan của Codex** (`F:\Project\112_Quanly\134_HoTro_KhachHang\260921_PhanHoi_KhachBaLan\261003_PhanTich_HMI_Auto_v1\`, 01–04, có bản nháp thư EN **chưa gửi**) — phần HMI đã truy vết vào v28 (R-CUS). Phần cơ khí/cyclone theo hồ sơ đó.

## 11. Mục lục hồ sơ

| File | Nội dung |
|---|---|
| `00_HO-SO-CHUAN-BI.md` | Tài liệu này — điểm vào duy nhất |
| `KE-HOACH-v28.md` | Mục tiêu, hiện trạng, cơ sở chuẩn, 58 yêu cầu R-xx (gồm 6 R-SEM và 8 yêu cầu khách R-CUS), thiết kế, gói việc, kiểm, rủi ro, quyết định |
| `PHU-LUC-A_phan-tich-giao-dien-Sang.md` | Phân tích giao diện tham chiếu: nguồn gốc, icon, 12 nguyên lý, số đo, điểm yếu, đối chiếu chuẩn, ánh xạ màn |
| `PHU-LUC-B_nang-luc-Delta-binary.md` | Mổ HMIApp.exe, thử T1/T2/T3, luật mới, bảng 51 kỹ thuật |
| `PHU-LUC-C_che-do-rang-man-chung.md` | Nguyên lý chế độ trong firmware, HMI hiện tại, ánh xạ gộp màn, macro mới, 8 kịch bản thử, đề xuất firmware |
| `PHU-LUC-D_y-kien-Codex.md` | (Rev 2) 20 ý kiến Codex + kiểm lại + cách tiếp nhận; Lastenheft khách Ba Lan; 6 điểm khác nhau chờ quyết; 15 điểm đọc thêm từ hồ sơ Codex 02–03 |
| `NHAT-KY.md` | Nhật ký công việc + mốc gốc (mã băm) |
| `trang-thai.json` | Trạng thái máy đọc được: cho phép thi công, quyết định, gói, cổng, mốc gốc |
| `bang-chung\` | Ảnh runtime T1/T2/T3, ảnh phóng, bảng icon hai bên |
| `script\` | Script đã chạy để ra mọi số liệu |

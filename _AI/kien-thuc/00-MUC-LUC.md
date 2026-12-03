# Kiến thức HMI — ghi chú của Claude qua các phiên làm việc

Mỗi file = một điều đã học hoặc một việc đã làm, có ngày. Liên kết `[[ten]]` trỏ sang file cùng tên.
Sổ mật khẩu / tài khoản panel KHÔNG có ở đây (xem `00_DOC-TRUOC.md` ở gốc repo).

## Luật chủ máy đã chốt (làm sai là bị la)

| Ngày sửa | Ghi chú | Tóm tắt |
|---|---|---|
| 2026-11-28 | [feedback_nap_hmi_khong_hien_diascreen](feedback_nap_hmi_khong_hien_diascreen.md) | ⛔ Nạp HMI panel thật thì KHÔNG để cửa sổ DIAScreen bật lên màn hình chủ máy — 22/11/2026 chủ máy ngắt lệnh nạp giữa chừng: 'tìm cách nạp mà ko cần mở dia screen' |
| 2026-11-23 | [feedback_dpa_set_text_tham_so_im_lang](feedback_dpa_set_text_tham_so_im_lang.md) | dpa_set_text dùng en/vi — đưa sai tên tham số thì tool báo thành công nhưng KHÔNG đổi gì |
| 2026-11-10 | [feedback_kho_nap_may_mot_cho](feedback_kho_nap_may_mot_cho.md) | ⛔ Mọi bản nạp máy (firmware .bin + HMI .dpa) phải nằm ở KHO 1 CHỖ 43_Update_CMS_26\\00_NAP-MAY_BAN-MOI-NHAT\\<máy>\\ (1_FIRMWARE + 2_HMI + HUONG-DAN), tên ghi rõ MÃ MÁY + KHÁCH + PHIÊN BẢN — chủ máy 10/11: 'nãy t kiếm mu |
| 2026-10-21 | [feedback_ban_thu_chi_ban_moi_nhat](feedback_ban_thu_chi_ban_moi_nhat.md) | ⛔ Bàn thử (panel + board thật) CHỈ để thử bản MỚI NHẤT đang làm; không tự nạp HMI / firmware đời cũ của máy khách lên bàn thử |
| 2026-10-12 | [feedback_bao_co_lua_phai_ro](feedback_bao_co_lua_phai_ro.md) | HMI / web / app máy rang: trạng thái CÓ LỬA / KHÔNG LỬA là thông tin rất quan trọng — phải hiện rõ bằng chữ + mặt đổi màu, không chỉ icon nhỏ |
| 2026-10-12 | [feedback_cau_chu_ky_thuat_va_vai_chuyen_gia](feedback_cau_chu_ky_thuat_va_vai_chuyen_gia.md) | Câu chữ trên HMI / web / app: chuẩn kỹ thuật, đanh thép, dứt khoát; KHÔNG gọi 'chủ xưởng' / 'thợ vận hành' / 'công nhân' — dùng chế độ Chuyên gia / Tiêu chuẩn |
| 2026-10-12 | [feedback_web_khong_lap_so_cua_hmi](feedback_web_khong_lap_so_cua_hmi.md) | Web 6081 đang hiện màn panel thì KHÔNG lặp lại số liệu đã có trên màn đó (BT, ET, RoR, lửa, gas, gió, trống) |
| 2026-10-11 | [feedback_bo_ao_otl_do_xanh_den_xam](feedback_bo_ao_otl_do_xanh_den_xam.md) | Bộ áo giao diện OTL (chốt 10/10/2026): đỏ · ĐEN NHÁM · xám · nâu · xanh dương cho TOÀN app (HMI + web 6081); icon khối đặc ít nét; không đèn LED/màu mè; không ghi model máy; tên 'OTL Roast Lab' |
| 2026-10-11 | [feedback_cam_vach_mau_mep_nut](feedback_cam_vach_mau_mep_nut.md) | ⛔ CẤM TUYỆT ĐỐI dải/vạch màu nhấn gắn ở MÉP nút hay thẻ (vạch đỏ cạnh trên, gạch chân màu, sọc màu cạnh trái…) trong TOÀN BỘ sản phẩm OTL — chủ máy 11/10/2026 'cực ghét' |
| 2026-10-11 | [feedback_dpa_so_loi_va_toc_do](feedback_dpa_so_loi_va_toc_do.md) | Làm .dpa / HMI: ĐỌC hai sổ lỗi trong skill dopsoft-dpa trước khi đụng (02–03/10 và TUẦN 05–12/10/2026); lỗi đã đóng vào MCP / kit / bài thử; soi ĐIỂM ẢNH mọi trạng thái bằng emu_lint_chu + chay_bai_thu trước khi báo xong |
| 2026-10-11 | [feedback_thiet_ke_dung_ui_ux_pro_max](feedback_thiet_ke_dung_ui_ux_pro_max.md) | Mọi việc THIẾT KẾ giao diện (HMI Delta, app Roast Lab, web, popup…) LUÔN chạy qua skill ui-ux-pro-max — lệnh chủ máy 03/10/2026 |
| 2026-10-10 | [feedback_khong_khoa_may_rang_lau](feedback_khong_khoa_may_rang_lau.md) | HMI máy rang: KHÔNG khoá màn lâu khi sai PIN (chốt 10/10/2026: khoá 30 s, đang có mẻ / làm nóng thì không khoá) |
| 2026-10-09 | [feedback_che_thong_so_bang_muc_va_giai_doan](feedback_che_thong_so_bang_muc_va_giai_doan.md) | Giấu công thức với thợ = THAY số bằng MỨC (5 mức) + GIAI ĐOẠN rang sinh động, KHÔNG che tấm trắng 100 % — chủ máy 09/10/2026 |
| 2026-10-09 | [feedback_luu_hmi_113](feedback_luu_hmi_113.md) | File HMI .dpa làm mới/sửa phải lưu vào F:\\Project\\113_HMI (repo git), mỗi dòng máy một thư mục <N>_HMI_..., không chỉ để trong 43_Update_CMS_26 |
| 2026-10-08 | [feedback_go_phim_ao_nhanh](feedback_go_phim_ao_nhanh.md) | Thử HMI trên HMIApp gõ mật khẩu/số ở 0,25 s/phím (chủ máy 08/10/2026 bảo nhanh gấp đôi 0,5 s) — đã ghi vào skill dopsoft-dpa |
| 2026-10-08 | [feedback_mo_phong_dung_nguyen_ly](feedback_mo_phong_dung_nguyen_ly.md) | Mô phỏng/rang thử: không đặt cứng nhiệt, theo đúng quy trình + nguyên lý thiết bị (bếp premix), tra firmware/ghi chú TRƯỚC khi hỏi, thợ chỉnh gas ít, không bấm dồn |
| 2026-10-07 | [feedback_test_bam_nhieu_nhanh](feedback_test_bam_nhieu_nhanh.md) | Thử nút HMI (gas/air ±…) phải bấm NHIỀU và NHANH liên tục như thợ thật, không chạm thưa từng cái |
| 2026-10-06 | [feedback_quay_clip_tu_kiem_hmi](feedback_quay_clip_tu_kiem_hmi.md) | Sau khi nạp / sửa HMI trên panel thật: TỰ quay clip ~5 s màn chính qua VNC rồi tự soi (nhấp nháy, nhảy số, vẽ dở, chữ đè, đơ) — không đợi nhắc |
| 2026-10-03 | [feedback_auto_manual_chung_man_hinh](feedback_auto_manual_chung_man_hinh.md) | RULE HMI — rang thường (MANUAL) và rang tự động (AUTO) dùng CHUNG MỘT màn vận hành; đổi chế độ chỉ ghi trạng thái cho firmware (W40023), không chuyển màn |
| 2026-10-02 | [feedback_hmi_dep_phai_ve_bang_pil](feedback_hmi_dep_phai_ve_bang_pil.md) | Muốn màn HMI Delta ĐẸP thì vẽ sẵn bằng PIL rồi dán ảnh, đừng cố bắt bộ vẽ của Delta làm đẹp |
| 2026-10-01 | [feedback_dpa_el_delete_where_xoa_nham_ca_loai](feedback_dpa_el_delete_where_xoa_nham_ca_loai.md) | dpa_el_delete_where lọc type chỉ khớp Type, BỎ QUA SubType — gõ \"10.1\" là xoá sạch mọi type 10 |
| 2026-10-01 | [feedback_hmi_bo_cuc_the_va_nhan_en](feedback_hmi_bo_cuc_the_va_nhan_en.md) | Màn HMI phải dựng kiểu THẺ có tiêu đề (không rải ô trên nền trơn); nhãn tham số phải tiếng Anh rõ nghĩa + đơn vị |
| 2026-07-22 | [feedback_no_gradient_buttons](feedback_no_gradient_buttons.md) | CẤM TUYỆT ĐỐI nút gradient xanh→đỏ (kiểu cầu vồng) trên app OTL Roast Lab — CTA dùng màu đặc accent |
|  | [feedback_an_thiet_bi_khong_lap](feedback_an_thiet_bi_khong_lap.md) | Thiết bị máy KHÔNG lắp thì ẨN hẳn nút / công tắc của nó (HMI, app, web) — không dùng biển cấm / icon chặn |

## Việc đã làm / đang làm (lịch sử)

| Ngày sửa | Ghi chú | Tóm tắt |
|---|---|---|
| 2026-12-01 | [project_may_6kg_110cs_nap_mai](project_may_6kg_110cs_nap_mai.md) | M10 = máy 6 kg CÀ KỂ (mã đặt 10/11), panel DOP-110CS, board V300, áp hút qua biến tần TRỐNG (v3.15.2), KHÔNG cắm USB. FW v3.15.2 ĐÃ NẠP 10/11 16:56; HMI v28.114.4 chờ chủ máy bấm Download. Hồ sơ cũ .TXT trên thẻ SD → đã  |
| 2026-11-29 | [project_do_thi_hmi_gian_phut_20](project_do_thi_hmi_gian_phut_20.md) | Đồ thị HMI v28: rang 20:00 mới giãn, khung 24 → 25 phút (29/11, trước 35); 3 trục số kiểu Artisan (°C / RoR / giờ rang 00:00·02:00…); lúc nạp vẽ lại cho mốc nạp đứng yên; Delta xếp điểm cách đều 4 px. Đã vá 4 máy, CHƯA N |
| 2026-11-29 | [project_preheat_con_lai_hmi](project_preheat_con_lai_hmi.md) | HMI v28 preheat hiện 'Còn lại mm:ss' (chủ máy 29/11) — Lua tính $M51×60 − W40068/69, $522..$525; đã vá M11 v28.114.7 / M10 v28.114.8 / cacao v28.113.2 / VX4 v28.99.2, CHƯA NẠP máy nào |
| 2026-10-21 | [project_ban_thu_board_panel_that](project_ban_thu_board_panel_that.md) | 09/10/2026 xưởng: bàn thử board + panel THẬT + lò ảo PC — cách dựng, MỌI LỖI tìm được (firmware + HMI + bàn thử) và trạng thái sửa; firmware đã nạp board, chưa commit |
| 2026-10-21 | [project_hmi_z64_z65_14_ngon_ngu](project_hmi_z64_z65_14_ngon_ngu.md) | HMI OTL-30 đa ngôn ngữ: Z64 dịch + Z65 cửa sổ cờ. 06/11/2026 CẮT CÒN 7 tiếng (EN VI AR PL FIL ID MS) = LO113, bỏ fr/ko/km/th/zh_TW/zh_CN/ja và hết cần phông cắt OTL*; LO113 chưa nạp panel |
| 2026-10-21 | [project_soat_tinh_nang_hmi_that_2110](project_soat_tinh_nang_hmi_that_2110.md) | 21/10/2026 soát tính năng panel thật -> chủ máy 'sửa đi, toàn bộ': ĐÃ SỬA 9 mục + 3 lỗi lộ thêm; firmware ĐÃ NẠP board bàn thử, HMI LO109 ĐÃ NẠP panel, đo lại đạt hết (kể cả chép SD lúc nạp hạt); CHƯA commit |
| 2026-10-20 | [project_hmi_z63_the_rong_num](project_hmi_z63_the_rong_num.md) | Z63 (20/10/2026) thẻ rộng + thước 0–100 % khi theo núm vặn (màn 2) — bản ZOOM100 / LO100 ĐÃ NẠP panel bàn thử, chưa commit; số lớn = mức ra W40067/65/66, KHÔNG phải $M36; bẫy mô phỏng W ≠ $ |
| 2026-10-19 | [project_3kg_hmi_cu_may3kg](project_3kg_hmi_cu_may3kg.md) | 19/10/2026 ĐÃ NẠP máy 3 kg HMI đời cũ (không màn $M62) bằng env may3kg — MACHINE_OPT_FIXED ghim cấu hình; Artisan ô 21 = mixer mới |
| 2026-10-19 | [project_hmi_1410_z56_z59](project_hmi_1410_z56_z59.md) | 14/10/2026 — HMI v28 ZOOM93/LO93 (Z56 giờ rang con trỏ, Z57 thẻ 2 dòng, Z58 ô hồ sơ chọn đảo màu, Z59 boot logo DIB) + fw SD bắt buộc / hồ sơ 50 phút / mã 96 |
| 2026-10-14 | [project_doi_mau_hmi_theo_web](project_doi_mau_hmi_theo_web.md) | VIỆC CHỜ: đổi màu chú giải / đồ thị trên HMI .dpa cho khớp bộ màu chung web 6081 đã chốt 14/10/2026 (gas cam, RoR tím, pha xanh lá / vàng nghệ / nâu) |
| 2026-10-14 | [project_ket_noi_tu_xa_ban_may](project_ket_noi_tu_xa_ban_may.md) | KẾ HOẠCH chờ làm (chốt 13/10/2026, \"mai làm\"): web tên .local + thẻ QR/IP trên HMI + bộ mini PC giao kèm máy bán cho khách |
| 2026-10-12 | [project_code_30kg_khong_vr_110ws_cacao_ca_phe](project_code_30kg_khong_vr_110ws_cacao_ca_phe.md) | Bộ code đang làm (firmware repo 100 nhánh feat/roast-lab-datasource + HMI v28 trong 113_HMI/1_HMI_noVR_AI) là của MÁY RANG 30 KG, bản KHÔNG VR, màn DOP-110WS, rang CACAO và CÀ PHÊ, máy màu ĐỎ, bán đi Long An |
| 2026-10-11 | [project_ao_v7_hmi_web_app](project_ao_v7_hmi_web_app.md) | Bộ áo V7 (11/10/2026, không đen, xám đá + đỏ) đã áp vào HMI v28 — bản mới nhất LO68 12/10 (mô phỏng, CHƯA nạp/commit; file nạp bàn thử NAP-CAI-NAY_BAN-THU_v28-LO68_1012.dpa), web 6081 (ui.html — CÓ HIỆU LỰC NGAY) và Roas |
| 2026-10-08 | [project_goi_r0_khoa_co_ban](project_goi_r0_khoa_co_ban.md) | Gói R0 Khoá Cơ Bản (bắt đầu 08/10/2026): web 6081 tài khoản theo người + cầu VNC phía máy chủ + một người giữ quyền — ĐÃ CHẠY trên 6081 từ 08/10 11:34 (chế độ cũ, chưa tạo tài khoản); HMI v28-R0 dựng + thử HMIApp đạt, ch |
| 2026-10-08 | [project_hmi_font_noto_r0](project_hmi_font_noto_r0.md) | 08/10/2026 tối: HMI OTL-30A v28-R0 đổi font Arial -> Noto Sans (chủ máy: 'font méo mó, chưa đẹp') + UI/UX gộp một lượt — ĐÃ NẠP panel thật 20:02, commit 113_HMI 132d768; còn 2 lỗi chỉ panel thật thấy — chủ máy về, 'xíu l |
| 2026-10-08 | [project_modbus_tcp_lo_thong_so_board](project_modbus_tcp_lo_thong_so_board.md) | ⛔ OTL-30A (08/10/2026): bảng Modbus TCP 502 của HMI TRÙNG HỆT bảng nối tiếp board đọc ($0..$1023, $M0..) → mạng đổi được thông số bảo vệ board ($M28 max gas, $M22 làm nguội); chưa sửa |
| 2026-10-08 | [project_rang_qua_web_6081](project_rang_qua_web_6081.md) | Khách (cả chủ lẫn thợ) THƯỜNG XUYÊN rang bằng web 6081 — bấm thẳng màn panel nhúng noVNC từ máy văn phòng; tính năng chính, không được cắt. Quyền bấm hiện chỉ là cờ ?dk=1 trên trình duyệt + mật khẩu VNC lộ trong panel.ht |
| 2026-10-07 | [project_hmi_otl30_v28_ke_hoach](project_hmi_otl30_v28_ke_hoach.md) | Hồ sơ HMI OTL-30A v28 chuẩn Đức — AP4 A–G XONG ở nhà (G = sửa theo chấm UI/UX 83/100, commit f5a9190, gác 0/0/0, don-vi 326/326); 07/10 THỬ XƯỞNG theo bao-cao/AP4G_phieu-thu-xuong.md |
| 2026-10-03 | [project_hmi_otl30_ui_v27](project_hmi_otl30_ui_v27.md) | HMI OTL-30A v27 (03/10/2026): đồng bộ giao diện 22 màn theo XÁM–ĐỎ–ĐEN, 0 đổi chức năng — CHƯA NẠP panel; 4 việc chờ Thành quyết |
| 2026-10-03 | [project_hmi_soat_loi_truc_tuyen](project_hmi_soat_loi_truc_tuyen.md) | Soát lỗi HMI OTL-30A: 02/10 đếm ~1.941 (THỔI PHỒNG); 03/10 sửa ra v24 rồi v25 (AB thanh dưới, bảng History/OpLog, màn 19 so sánh có dữ liệu, trống 49 rpm) — CHƯA NẠP panel |
| 2026-10-02 | [project_hmi_otl30_ket_noi_mang](project_hmi_otl30_ket_noi_mang.md) | Nối mạng panel DOP-110WS OTL-30A: IP thật, bẫy link-local, Modbus TCP đọc được, VNC chưa bật |
| 2026-10-02 | [project_mo_phong_hmi_binary](project_mo_phong_hmi_binary.md) | Mô phỏng HMI Delta THẬT (HMIApp.exe) + board ảo firmware + soát CHÍNH XÁC ĐIỂM ẢNH dpa_exact (X1–X10, cả VI) — dựng 02–03/10/2026 |
| 2026-10-01 | [project_hmi_dpa_ghi_duoc](project_hmi_dpa_ghi_duoc.md) | Ghi được file .dpa Delta; MCP dpa v6.1 = 210 công cụ (thêm ảnh/bank, thư viện đối tượng, điều khiển cửa sổ DIAScreen) |
| 2026-10-01 | [project_hmi_otl30_ban_1001_final](project_hmi_otl30_ban_1001_final.md) | Bản HMI OTL-30A-AI-1001-FINAL.dpa — làm gì rồi, còn nợ gì, chưa nạp máy |
| 2026-10-01 | [project_hmi_otl30_man1_thiet_ke_lai](project_hmi_otl30_man1_thiet_ke_lai.md) | Thiết kế lại màn 1 SELECT của HMI OTL-30A — v19 khớp bản thiết kế 56/56 khung, sinh từ MỘT file v18.py, chờ chủ máy duyệt |
| 2026-10-01 | [project_hmi_otl30_man_chet_dieu_huong](project_hmi_otl30_man_chet_dieu_huong.md) | HMI OTL-30A-AI-0926 có 8/27 màn không mở được, gồm cả PROGRAM AUTO; mode chỉ báo tin chứ không nhảy màn |
| 2026-07-22 | [project_hmi_touch_app](project_hmi_touch_app.md) | App HMI cảm ứng vanilla HTML + vỏ pywebview exe cho máy rang; trạng thái, PIN, việc dở |
|  | [project_hmi_roadmap](project_hmi_roadmap.md) | Lộ trình app OTL Roast Lab HMI — GĐ1 sản xuất-first là trọng tâm hiện tại; roadmap đầy đủ ở docs/plan |
|  | [project_mot_ban_nhieu_may](project_mot_ban_nhieu_may.md) | Mục tiêu 13/10/2026 — 1 firmware + 1 nguồn HMI cho mọi biến thể (VR, vacuum, loader, cân, 110CS/110WS), chọn trên màn ẩn Master |
|  | [project_status_mc_flag](project_status_mc_flag.md) | STATUS_MC_W (reg 92) cờ ready/not-ready máy đẩy lên HMI, ghi qua setStatusMC() change-gated |

## Tra cứu: bẫy DIAScreen, runtime, nạp panel

| Ngày sửa | Ghi chú | Tóm tắt |
|---|---|---|
| 2026-11-29 | [reference_dpa_visiblecondition_nguoc](reference_dpa_visiblecondition_nguoc.md) | ⛔ Delta .dpa: VisibleCondition=0 nghĩa là HIỆN KHI BIT BẬT, =1 là hiện khi bit TẮT (ngược cảm giác) — đặt sai thì đối tượng ẩn đúng lúc cần hiện |
| 2026-11-10 | [reference_diascreen_nap_qua_mang](reference_diascreen_nap_qua_mang.md) | Nạp HMI xuống panel QUA DÂY MẠNG bằng DIAScreen 1.8 không chuột/phím — Environment 50086, hộp HMI Selection (Qt) qua UI Automation + PostMessage; CẤM sửa tay DOPSoft.ini |
| 2026-10-11 | [reference_web_voi_mo_phong](reference_web_voi_mo_phong.md) | Web 6081 / bản thử 6092 với bộ mô phỏng (ở nhà, không panel): 3 thứ phải chạy cùng lúc; bố cục hai ray dọc; cách KIỂM sau mỗi lần sửa web (soi_bo_cuc_web.py 20 bước, pytest phải tắt 6092); 2 việc chờ chủ máy quyết |
| 2026-10-10 | [reference_delta_luat_runtime_ap2](reference_delta_luat_runtime_ap2.md) | Luật runtime Delta DOP-110 / DIAScreen 1.8 ĐO ĐƯỢC ở AP2 (05/10/2026): chữ tĩnh dạng ảnh vs vẽ lúc chạy, FgColor là khoá dải nền, ngắt dòng theo ký tự, \\r\\n, Arial Narrow, ảnh chữ dùng chung, kiểu bit/word của đèn, biể |
| 2026-10-10 | [reference_panel_w_trung_o_noi_bo](reference_panel_w_trung_o_noi_bo.md) | Panel Delta RTU Slave — word board W400nn CHÍNH LÀ ô nội bộ $(nn-1); board ghi $0–$439 và $600–$810 → cấm cấp ô $ của HMI trong hai vùng đó |
| 2026-10-08 | [reference_delta_history_kich_bit_va_macro_chia](reference_delta_history_kich_bit_va_macro_chia.md) | Delta .dpa đo 08/10/2026: bộ ghi History kích 1 dòng theo bit = Trigger<nn>=1 + DataSamplingVar<nn>; macro chia số thực, cắt khi gán; trend không vẽ chấm; Modbus TCP chỉ mở $0..$1023 |
| 2026-10-06 | [reference_panel_that_coil_link2](reference_panel_that_coil_link2.md) | ⛔ Panel DOP-110WS thật đọc coil {Link2}1@B… SAI cho đèn (luôn 0) và ẩn/hiện (nhấp nháy / sai) — HMIApp không lộ; dùng bit nội bộ $ do macro tính |
| 2026-10-03 | [reference_vdi_3850_o_cham_15mm](reference_vdi_3850_o_cham_15mm.md) | Chuẩn Đức cho màn cảm ứng máy: ô chạm > 15×15 mm, khe ≥ 3 mm (VDI/VDE 3850 Blatt 3:2015 §6.2 + DIN EN ISO 9241-410:2012) — KHÁC chuẩn điện thoại 44 px / 8 px của UI/UX Pro Max |
| 2026-10-02 | [reference_diascreen_lien_ket_file_1_7](reference_diascreen_lien_ket_file_1_7.md) | Bấm đúp file .dpa mở nhầm DIAScreen 1.7 nên báo \"not compatible\"; bản 1.8 lại không nhận đường dẫn dòng lệnh |
| 2026-10-01 | [reference_dpa_khoa_level_la_cap_bao_mat](reference_dpa_khoa_level_la_cap_bao_mat.md) | Trong file .dpa Delta, khoá Level của đối tượng là CẤP BẢO MẬT người dùng 0-10, không phải thứ tự lớp |
|  | [reference_hmi_graph_window](reference_hmi_graph_window.md) | Công thức chỉnh Sampling Cycle (ms) trên HMI Delta để đặt cửa sổ đồ thị theo phút |

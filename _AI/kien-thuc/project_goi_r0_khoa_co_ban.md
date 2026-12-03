---
name: project-goi-r0-khoa-co-ban
description: "Gói R0 Khoá Cơ Bản (bắt đầu 08/10/2026): web 6081 tài khoản theo người + cầu VNC phía máy chủ + một người giữ quyền — ĐÃ CHẠY trên 6081 từ 08/10 11:34 (chế độ cũ, chưa tạo tài khoản); HMI v28-R0 dựng + thử HMIApp đạt, chưa nạp"
metadata:
  node_type: memory
  type: project
  modified: 2026-10-08T04:31:05.889Z
---

Chủ máy 08/10/2026: "làm phần quản lý trước" → bắt đầu gói R0 (kế hoạch tài khoản Rev 15, `113_HMI\…\bao-cao\DE-XUAT_quan-ly-tai-khoan_chuan-EU.md`).

**Đã làm (08/10):**
- T-ACC-15 trên HMIApp (`thu-nghiem/AP4/thi_nghiem_acc15_vung_tcp.py`, commit 113_HMI 0e335cd): bảng Modbus TCP 4 dòng DataMode 4 —
  `301/100→$300`, `501/16→$500`, `601/27→$600`, `2033/1→$M32` → web đủ, ghi `$M28`/`$M22`/coil → ngoại lệ 2. **DataMode 3 = tắt cả dòng**
  (không có kiểu "chỉ đọc") → vùng $600 vẫn ghi được từ mạng (chỉ làm sai số hiển thị web). Bản phát hành cần dòng 3 dài **28** (thêm `$627` khoá web).
- Web `112_Quanly\noVNC` (KHÔNG có git; sao lưu `_luu-tru/truoc-R0-0810/`): `cau_vnc.py` mới (WebSocket /vnc → máy chủ tự xác thực VNC DES,
  lọc gói chuột/phím/dán của phiên không giữ quyền, một người giữ quyền, để yên 120 s người khác bấm lấy được); `bao_ve.py` viết lại = tài khoản
  theo người (`tai_khoan.json`, vai trò dieu_khien / chi_xem, ≥10 ký tự, khoá 5 lần sai theo máy + theo tài khoản, nhật ký `nhat-ky-web.csv`);
  `panel_web.py` thêm /vnc, /panel/ (chỉ panel.html, core/, vendor/), /api/quyen, /dang-xuat, chống CSRF (Origin), đọc `$627` khoá web mỗi 0,5 s;
  `panel.html` hết mật khẩu VNC; `ui.html` thanh "Bạn đang điều khiển / Đang do X / Xin quyền / Trả quyền"; `giu_web_song.pyw` bỏ websockify 6080.
  Mật khẩu VNC phía máy chủ: `bi_mat.json {"vnc_mk"}` hoặc env `OTL_VNC_MK`, mặc định 12345678.
- Chưa có `tai_khoan.json` = **chế độ cũ** (cho_bam.txt) — cài mã không đổi gì tới khi tạo tài khoản đầu tiên.
- Kiểm: pytest `kiem` 24/24 (VNC giả + web thử 6092); Chrome headless xem màn panel thật qua cầu, tài khoản chỉ xem, không bấm; bandit 0 mức cao (3 chỗ ghi nosec vì giao thức bắt buộc).

**Đã bật trên 6081** (chủ máy cho phép 08/10, chế độ cũ): 6080 đóng, kiểm sau khi bật: ws 101, panel 1024×600, CSRF 403, trang không có mật khẩu VNC.
**HMI R0 XONG (08/10, 113_HMI b5c15e3):** `_script/ui_r0.py` nối sau đợt I -> `OTL-30A-AI-1008-v28-R0.dpa`; bảng TCP 4 dòng ($600×28 gồm $627); nút Lock 9:31 (goto 15) -> nút Khoá web 9:900 ghi **$M1500** (KHÔNG dùng $M1000..$M1029: vùng đệm hồ sơ BMOV/FILL đè — $M1020 đo bị về 0), nhãn đèn 9:901 Web/Locked, viền + icon đỏ khi khoá; macro đồng hồ `$627 = $M1500`; THU_TU_GOI thêm R0; khai cho-phep R0-KHOA-WEB / R0-XOA-LOCK / DH-R0 / TCP-R0 (tep_mau nap/T-R0.dpa); bộ gác 0/0. HMIApp: TCP chặn ghi $M/coil; chạm đổi 0/1; web 6092 báo khoá tức thì + xin quyền 423. Chữ báo trên màn 2 BỎ (dải 40 px đồ thị). ⚠ HMIApp xoá trạng thái khi bật -> CHƯA kiểm "giữ khi mất điện" (phải thử panel thật). ⚠ Bản TCP hẹp làm hỏng bộ thử đọc $M qua TCP (kiem_be emu_read) -> bản thử sau dùng biến thể mở rộng bảng.
**Chưa làm:** tạo tài khoản (chủ máy tự gõ mật khẩu); nạp bản R0 lên panel (chờ chủ máy); DIAScreen tại xưởng: đổi mật khẩu VNC/eRemote, tắt dịch vụ, CyberSecurity=1, cấm tải ngược; bản tin + manual.

**Why:** gói R0 là gói bán đầu tiên ("Khoá Cơ Bản"); trạng thái nằm rải ở 2 thư mục, một thư mục không có git.
**How to apply:** thử web mới luôn ở cổng 6092 với `OTL_WEB_TK`/`OTL_WEB_NHAT_KY`/`OTL_WEB_DATA` trỏ thư mục tạm, `OTL_PANEL_IP=127.0.0.9` + `OTL_VNC_IP` panel thật nếu chỉ xem. Không dùng tài khoản điều khiển để bấm panel thật khi chưa được phép.
Liên quan: [[project-rang-qua-web-6081]] · [[project-modbus-tcp-lo-thong-so-board]] · [[project_che_do_van_hanh_an_thong_so]]

---
name: project-hmi-otl30-ui-v27
description: "HMI OTL-30A v27 (03/10/2026): đồng bộ giao diện 22 màn theo XÁM–ĐỎ–ĐEN, 0 đổi chức năng — CHƯA NẠP panel; 4 việc chờ Thành quyết"
metadata:
  node_type: memory
  type: project
  modified: 2026-10-03T09:47:28.243Z
---

**Bản mới nhất của HMI OTL-30A là `F:\Project\113_HMI\1_HMI_noVR_AI\OTL-30A-AI-1002-v27.dpa`** (SHA-256 `801db537…`), dựng từ v26 bằng `_script\ui_g2.py E`. CHƯA nạp panel. Thay cho ghi chú "mới nhất v26" ở [[project_hmi_soat_loi_truc_tuyen]].

**Kết quả đo:** 22 màn một phong cách (màn 1 đã duyệt, xem [[project_hmi_otl30_man1_thiet_ke_lai]]); chữ dưới 14 px từ 157 phần tử còn 0; 11 cỡ chữ còn 6; 0 vùng chạm dưới 44 px; lint điểm ảnh EN + VI sạch; `ui_guard.py` 0 vi phạm trên 1.222 phần tử nguồn; DIAScreen biên dịch sạch; chạm thử 11/11 ở màn 2.

**Tài liệu:** `_SOAT-LOI-OTL30A\v27_THAY-DOI.md` (kết quả), `ke-hoach-ui-261003\DIEU-CHINH-KHI-LAM.md` (khác gì so với kế hoạch của Codex), ảnh `anh-ket-qua-261003\08_v27_UI-moi\` và `09_so-sanh_v26-v27\`.

**Why:** Thành bảo "làm đi" theo kế hoạch UI của Codex, target là 22 màn đồng bộ, chữ đủ lớn, vùng chạm ≥ 44, không đổi chức năng. Bảng màu XÁM–ĐỎ–ĐEN là của màn 1 Thành đã duyệt, không dùng xanh PRIMARY của kế hoạch.

**How to apply:**
- Sửa giao diện tiếp thì sửa script trong `_script\ui_*.py` rồi dựng lại từ v26, không sửa tay v27. Chạy `ui_guard.py` trước khi biên dịch.
- Bài học kỹ thuật (khoá ảnh sai vị trí làm DIAScreen sập, viền = FontColor, cỡ chữ đậm, đèn Twinkles đảo màu, lề vùng vẽ biểu đồ…) nằm ở skill `dopsoft-dpa`, file `references/dong-bo-giao-dien-ui-kit.md`.
- Chưa kiểm: VI trên runtime (mô phỏng luôn mở EN), máy thật, ma trận trạng thái khoá liên động.
- **4 việc chờ Thành quyết:** (1) đèn lửa / Invalid nhấp nháy đỏ ↔ xanh lơ là hành vi có sẵn, giữ hay tắt; (2) biểu đồ nhỏ đi 17 %; (3) chữ trục biểu đồ vẫn cỡ 12; (4) nghĩa các nhãn `Loop.`, `W ThresHigh`, `DifHigh`, `MinPT`.
- Việc ngoài UI vẫn treo: nạp firmware sửa chiều khoá, tắt `enDebug` — xem [[project_ban_giao_otl30_0210]].

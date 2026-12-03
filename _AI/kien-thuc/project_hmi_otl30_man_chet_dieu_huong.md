---
name: project-hmi-otl30-man-chet-dieu-huong
description: "HMI OTL-30A-AI-0926 có 8/27 màn không mở được, gồm cả PROGRAM AUTO; mode chỉ báo tin chứ không nhảy màn"
metadata:
  node_type: memory
  type: project
  modified: 2026-10-01T09:38:53.084Z
---

Soát 01/10/2026 trên `F:\Project\113_HMI\1_HMI_noVR_AI\OTL-30A-AI-0926-EURO-1001-v3.dpa`:
**8/27 màn KHÔNG có đường nào mở được** — không nút goto, không macro `OPENSCREEN`, và
`CtrlScreenVar = None` nên PLC cũng không đổi màn được:
`3 (PROGRAM AUTO)` · `7 (SAVE PROFILE)` · `4` · `19 (Comparator)` · `21` · `22` · `30` · `31`.

Màn 3 là màn vận hành THẬT (117 đối tượng, đồ thị xu hướng, 29 thanh ghi đọc) — không phải màn nháp.

**Vì sao đứt:** nút gạt chế độ (màn 2 index 91, màn 1 index 31) chạy
`IF {Link2}1@W40023 == 1 → OPENSCREEN 17 ELSE OPENSCREEN 18`.
Popup 17 = "đã sang TỰ ĐỘNG", 18 = "đã sang THỦ CÔNG". Cả hai chỉ `CLOSESUBSCREEN` + `$10 = 0`
rồi thôi — **không popup nào nhảy sang màn 3**.

**Vì sao vá không dễ:** Goto Screen CHỈ là type `1.10` và chỉ có 1 state; nút OK của popup là
`1.5` (2 state, ghi `{Link2}1@W40152` + có macro). Multiple Actions (gộp ghi + goto) thì
`buttons.md` ghi "chưa gặp trong dự án nào, chưa biết mã khoá". Nên **đừng biến nút OK thành
goto** — mất cả ack `W40152` lẫn macro. Màn 1 (700×510) đã kín chỗ, thêm nút "Auto mode" là
phải đụng bố cục chủ máy đã chốt → HỎI trước.

**ĐÃ XỬ LÝ 01/10** trong `OTL-30A-AI-1001-FINAL.dpa`:
- Màn 3 sống lại: thêm nút goto **"Chế độ tự động / Auto mode"** thành **ô thứ 5 trên hàng nút cam
  màn 1** (thu 4 nút cũ 160 → 126 px, khe 11 px, màn 1 GIỮ NGUYÊN 700×510).
  ⛔ Lần đầu tôi làm thành thanh full-width dưới đáy + nới màn lên 575 px — chủ máy bác thẳng
  ("như cục cức"), đã gỡ. Hàng nút là lưới, nhét thanh dài vào là phá lưới.
- ⛔ Hàng nút màn 1 có **4 tấm nền trắng** nấp dưới (index 30·32·46·28). Dời nút mà quên dời tấm nền
  → tấm nền Preheat trôi lên che mất PC Control. Dời nút hàng này là phải dời CẢ tấm nền.
- Màn 30 KHÔNG phải bản chép thuần: nó giữ riêng 7 địa chỉ `$M38–$M44` (ngưỡng cân). Đã dọn còn
  mỗi khối Cân, đổi tên **SCALE/CÂN**, nối vào từ nút "Cân" trên header màn 9.
- ⛔ Dọn màn 30 làm **mất nút "Lock screen" → màn 15 (Login)**, mà đó là đường DUY NHẤT vào đăng
  nhập (màn 9 không có nút này). Đã nhập lại nút gốc từ v3 lên header màn 9. Mồ côi 8 → 6.
- 6 màn còn mồ côi là bản CŨ đã bị thay, cố ý không nối: 7 ← 12/13 (Profile 2/3), 21/22 ← 1,
  31 = sinh đôi của 2, 4 = màn nháp, 19 = Comparator.

Liên quan: [[reference-dpa-khoa-level-la-cap-bao-mat]] · [[project-hmi-dpa-ghi-duoc]] · [[feedback-hmi-bo-cuc-the-va-nhan-en]]

---
name: feedback-dpa-set-text-tham-so-im-lang
description: dpa_set_text dùng en/vi — đưa sai tên tham số thì tool báo thành công nhưng KHÔNG đổi gì
metadata:
  node_type: memory
  type: feedback
  modified: 2026-11-23T17:50:12.196Z
---

MCP `dpa`: `dpa_set_text` nhận **`en`** và **`vi`**, KHÔNG phải `text_en` / `text_vi`.
Đưa sai tên thì tool **vẫn trả về thành công** và vẫn ghi ra file `out` — chỉ là không đổi chữ nào.

**Why:** tool bỏ qua tham số lạ trong im lặng. `dpa_validate` sau đó vẫn `ok:true` +
`repack_identical:true` vì file hợp lệ — không có gì bắt được lỗi này. Đã mắc 01/10/2026 khi
sửa nhãn màn 30 ("Control vaccum" → "Vacuum control").

**How to apply:** dấu hiệu nhận ra ngay là `"new_en": null, "new_vi": null` trong kết quả trả về —
thấy `null` là CHƯA đổi, dù không có lỗi. Sau mỗi `dpa_set_text` phải đọc lại bằng
`dpa_element_detail` xem `states[*]['wTextLen0'] / ['wTextLen1']`, đừng tin mỗi dòng báo thành công.
Nghi ngờ tương tự với mọi tool ghi khác của bộ này khi kết quả trả về có trường `null`.

**24/11/2026 — bẫy anh em:** `dpa_set_state` với khoá `wTextLen2..6` (muốn ghi nhãn ngôn ngữ khác) ghi chữ vào
**ô độ dài**, chuỗi cũ thành khoá rác → nhãn hỏng, `dpa_validate` VẪN ok. Nhãn khe 2–6: dùng `dpa_writer.setstr(sts, "wTextLenN", chu)`
trong script Python (`sys.path` = `F:\Project\112_Quanly\mcp-dpa`), rồi `dpa_element_detail` đọc lại.

Liên quan: [[project-hmi-dpa-ghi-duoc]]

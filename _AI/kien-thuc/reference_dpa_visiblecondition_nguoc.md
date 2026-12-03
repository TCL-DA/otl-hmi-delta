---
name: reference-dpa-visiblecondition-nguoc
description: "⛔ Delta .dpa: VisibleCondition=0 nghĩa là HIỆN KHI BIT BẬT, =1 là hiện khi bit TẮT (ngược cảm giác) — đặt sai thì đối tượng ẩn đúng lúc cần hiện"
metadata:
  node_type: memory
  type: reference
  modified: 2026-11-29T04:29:18.929Z
---

Đo 29/11/2026 trên HMIApp (bản thử ô "còn lại" preheat, `$523.0`): đặt `VisibleCondition=1` thì dòng chữ ẨN khi
`$523=1` và HIỆN khi `$523=0`. Đổi `0` thì đúng. Đối chiếu file đang chạy đúng: nút Drum light `$463.3` cond `0`,
ngăn Auxiliary `$811.0` cond `0` (hiện khi bật).

**Why:** mất 4 vòng dựng + chạy mô phỏng mới ra; bộ vẽ thử `dpa_preview` và `dpa_exact_texts` KHÔNG bắt được (chỉ HMIApp).
**How to apply:** muốn "hiện khi bit = 1" → `VisibleCondition=0`; "ẩn khi bit = 1" → `1`. Sau khi thêm đối tượng có
điều kiện hiện, chạy HMIApp ở CẢ HAI trạng thái bit (0 và 1) rồi chụp màn — đừng tin preview.
Liên quan: [[project-hmi-dpa-ghi-duoc]] · [[feedback-dpa-set-text-tham-so-im-lang]]

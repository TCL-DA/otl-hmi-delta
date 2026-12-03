---
name: feedback-khong-khoa-may-rang-lau
description: "HMI máy rang: KHÔNG khoá màn lâu khi sai PIN (chốt 10/10/2026: khoá 30 s, đang có mẻ / làm nóng thì không khoá)"
metadata:
  node_type: memory
  type: feedback
  modified: 2026-10-10T03:35:12.450Z
---

Chủ máy 10/10/2026 (khi thấy bài thử khoá 5 phút sau 5 lần sai PIN): *"máy rang mà khóa 5 phút là ngu lắm đó, ko nên khóa máy rang quá 5 phút"*.

**Why:** đang rang mà màn bị khoá thì không ai xả mẻ / tắt lửa được — nguy hiểm, cháy mẻ.

**How to apply:**
- Khoá sau 5 lần sai chỉ 30 s (`lua_tai_khoan.lua` TK_KHOA_S); đang có mẻ (W40001) hoặc đang làm nóng (W40040) thì macro KHÔNG khoá —
  PIN đúng vào ngay (Z34, `ui_tai_khoan.macro`).
- Mọi cơ chế an ninh khác trên HMI (khoá, đăng xuất, xác nhận) không được chặn thao tác máy khi máy đang chạy. Cùng tinh thần:
  không làm "tự đăng xuất khi để máy" (chủ máy 09/10: "cái đó nguy hiểm") — xem [[project-ban-thu-board-panel-that]].

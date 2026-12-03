---
name: feedback-go-phim-ao-nhanh
description: "Thử HMI trên HMIApp gõ mật khẩu/số ở 0,25 s/phím (chủ máy 08/10/2026 bảo nhanh gấp đôi 0,5 s) — đã ghi vào skill dopsoft-dpa"
metadata:
  node_type: memory
  type: feedback
  modified: 2026-10-08T01:23:51.124Z
---

Khi bài thử HMIApp gõ mật khẩu / số trên bàn phím ảo Delta: **0,25 s mỗi phím** (cũ 0,5 s).

**Why:** chủ máy 08/10/2026: "tăng tốc độ nhập mật khẩu khi test lên gấp đôi, note vào để lưu vào skill". Đo lại 0,25 s vẫn đủ ký tự.

**How to apply:** dùng `cho=0.25` cho từng phím; mở bàn phím / OK vẫn chờ 1–2 s. Chi tiết + toạ độ phím ở
`~/.claude/skills/dopsoft-dpa/references/mo-phong-hmiapp.md` mục "Gõ bàn phím ảo / đăng nhập trên HMIApp".
Liên quan: [[reference-delta-history-kich-bit-va-macro-chia]]

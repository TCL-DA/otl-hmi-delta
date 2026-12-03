---
name: feedback-test-bam-nhieu-nhanh
description: "Thử nút HMI (gas/air ±…) phải bấm NHIỀU và NHANH liên tục như thợ thật, không chạm thưa từng cái"
metadata:
  node_type: memory
  type: feedback
  modified: 2026-10-07T01:32:17.435Z
---

Khi thử nút trên HMI (gas/air/drum ±, nút tăng giảm), phải mô phỏng thợ thật: **bấm liên tục nhiều lần, nhanh (≈12 lần/giây, vài chục lần, xen + và −)**, không chỉ chạm 1–3 cái cách nhau vài giây.

**Why:** 07/10/2026 lỗi bíp + `ERROR READ UNDER` (đọc áp hút qua biến tần gió hỏng, loop đứng ~2 s) chỉ hiện khi Thành bấm nhanh liên tục; Claude chạm thưa qua VNC thì không ra lỗi và suýt kết luận "board sạch". Thành nhắc: "phải bấm nhiều và nhanh cỡ đó, nhớ mà test nhé".

**How to apply:** mọi bài thử chạm (VNC / HMIApp / panel thật) cho nút tăng giảm: thêm một pha bấm dồn dập (≥20 chạm, ~0,08 s/lần (≈12 chạm/giây), xen + và − cho cả gas, air, drum) kèm theo dõi log COM9 + khoảng lặng loop. Liên quan [[feedback-quay-clip-tu-kiem-hmi]].

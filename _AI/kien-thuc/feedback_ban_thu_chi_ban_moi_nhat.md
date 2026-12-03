---
name: feedback-ban-thu-chi-ban-moi-nhat
description: ⛔ Bàn thử (panel + board thật) CHỈ để thử bản MỚI NHẤT đang làm; không tự nạp HMI / firmware đời cũ của máy khách lên bàn thử
metadata:
  node_type: memory
  type: feedback
  modified: 2026-10-21T09:16:37.195Z
---

Khi chủ máy nói "nạp thẳng lên HMI và firmware test thực tế" = thử **bản mới nhất đang làm** (hiện là HMI v28 LO1xx + firmware nhánh
feat/roast-lab-datasource) trên bàn thử. KHÔNG tự đem HMI đời cũ của khách (CMS 110CS M06 / Ba Lan / 010626) hay firmware nhánh
khách nạp lên bàn thử để thử.

**Why:** 21/10/2026 tôi nạp HMI M06 (đổi model sang 110WS) + firmware v3.14.0 khách lên bàn thử -> chủ máy: "ủa m test file HMI cũ à",
"ai kêu m test file đó", "test file mới nhất làm bữa giờ thôi". Mất ~20 phút nạp/khôi phục.

**How to apply:** bản cho máy khách chỉ DỰNG + ghi rõ "chưa thử" rồi hỏi chủ máy có muốn thử trên bàn không; sau mọi lần lỡ nạp bản
khác thì trả bàn thử về bản mới nhất ngay. Liên quan [[project-soat-tinh-nang-hmi-that-2110]] [[project-ban-thu-board-panel-that]].

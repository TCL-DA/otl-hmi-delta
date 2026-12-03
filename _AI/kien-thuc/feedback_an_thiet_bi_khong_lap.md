---
name: feedback-an-thiet-bi-khong-lap
description: Thiết bị máy KHÔNG lắp thì ẨN hẳn nút / công tắc của nó (HMI, app, web) — không dùng biển cấm / icon chặn
metadata:
  type: feedback
---

Chủ máy 13/10/2026 (soi panel thật bản LO85, nút Tay đảo mang biển cấm): "nếu máy đó bị cài là ko có tay đảo, thì nên ẩn nút
đó luôn chứ đừng có dùng icon chặn như v".

**Why:** biển cấm nói "có mà đang bị khoá" — sai nghĩa với thiết bị không hề có; thợ còn tưởng máy lỗi hoặc thiếu quyền.

**How to apply:** thiết bị không lắp (theo cấu hình máy $M62) -> ẩn (VisibleVar) cả nút + nhãn; trên trang Cài đặt thì ẩn công tắc
và đặt chữ "Máy không lắp" vào chỗ đó. Chỉ KHOÁ (biển cấm) khi thiết bị CÓ thật nhưng tạm không được chỉnh (vd nút ± gas khi đang
theo núm vặn, công nhân không có quyền). Áp cho HMI, app Roast Lab và web. Liên quan [[project-mot-ban-nhieu-may]].

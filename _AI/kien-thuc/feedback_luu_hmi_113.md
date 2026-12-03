---
name: feedback-luu-hmi-113
description: "File HMI .dpa làm mới/sửa phải lưu vào F:\\Project\\113_HMI (repo git), mỗi dòng máy một thư mục <N>_HMI_..., không chỉ để trong 43_Update_CMS_26"
metadata:
  node_type: memory
  type: feedback
  modified: 2026-10-09T02:37:02.781Z
---

HMI (.dpa) lưu ở **`F:\Project\113_HMI\`**, mỗi dòng máy/panel một thư mục `<N>_HMI_<mô tả>`:
- `1_HMI_noVR_AI` — OTL-30A, DOP-110WS (bản v28, chưa cho thương mại)
- `2_HMI-110CS_30kg_M06-anh-Hieu` — CMS 30 kg, DOP-110CS, máy M06 anh Hiếu (tạo 09/10/2026)
- Tên file phải nhìn là biết: `NAP-CAI-NAY_<mã máy>-<khách>_...dpa` cho bản nạp, `goc-KHONG-SUA_...dpa` cho bản gốc (chủ máy 09/10: "bản nào là bản cho anh Hiếu?? đổi tên thông minh hơn")

Mở file HMI 110CS (CMS, `Version 4.00.10.17`) bằng **DOPSoft 4.00.10** (`...\DOPSoft 4.00.10\DopSoft.exe "<file>"` nhận đường dẫn, ~10 s) — KHÔNG dùng DIAScreen (1.8 chỉ cho 110WS/OTL-30A).

Thư mục ngày `112_Quanly\43_Update_CMS_26\<DDMMYY>` chỉ giữ **bản chụp kèm gói giao**.

**Why:** 09/10/2026 AI ghi HMI M06 thẳng vào `43_Update_CMS_26\091026`; chủ máy: "lưu hmi thì lưu vào đây chứ" (chỉ 113_HMI).
**How to apply:** sửa HMI ở 113_HMI rồi chép sang gói ngày; giữ bản gốc đã giao dạng `*_goc.dpa`. Repo 113_HMI là git — commit chỉ khi chủ máy bảo. Liên quan [[project-danh-so-phien-ban-firmware]].

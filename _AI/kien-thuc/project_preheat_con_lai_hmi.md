---
name: project-preheat-con-lai-hmi
description: "HMI v28 preheat hiện 'Còn lại mm:ss' (chủ máy 29/11) — Lua tính $M51×60 − W40068/69, $522..$525; đã vá M11 v28.114.7 / M10 v28.114.8 / cacao v28.113.2 / VX4 v28.99.2, CHƯA NẠP máy nào"
metadata:
  node_type: memory
  type: project
  modified: 2026-11-29T09:19:29.427Z
---

Chủ máy 29/11/2026: "ở chế độ preheat, có đếm ngược thời gian không" → "thêm đi, 'còn lại phút… giây …'".
Trước: lúc preheat đồng hồ lớn màn chính chỉ ĐẾM LÊN (firmware ghi thời gian đã nung vào W40068/69); đếm ngược duy nhất là
chờ lửa 60/65 s trong nút Gas valve.

Firmware (Preheat_PID.h ~658, PREHEAT_USE_PID=1): preheat dừng khi đã nung (đếm từ lúc CÓ LỬA, mã 26) ≥ `$M51` phút.
Vá (`43_Update_CMS_26\00_NAP-MAY_BAN-MOI-NHAT\_cong-cu\va_preheat_con_lai.py`, chỉ HMI, không đụng firmware):
macro đồng hồ `$522 = W40040`; Lua `preheatConLai()` → `$523` bit0 hiện · `$524` phút · `$525` giây; trước khi có lửa hiện đủ tổng.
Màn 2: dòng nhỏ dưới đồng hồ lớn (x16 y58). Màn 14: "Thời gian còn lại" chữ lớn thay ghi chú "Gas/Heat, air: automatic…".
Mã trạng thái lúc nung đứng ở **26** (không sang 27) — điều kiện "đã nung" phải gồm 26.

QC HMIApp + board ảo (M11): ẩn khi nghỉ · 15:00 trước lửa · 14:20 khi đã nung 0:43 (trễ ~1 nhịp) · ẩn khi tắt. DIAScreen
biên dịch đạt 4 bản. Bẫy mất 4 vòng: [[reference-dpa-visiblecondition-nguoc]].
**QC lần 2 (29/11):** (1) lúc mã vừa sang 26, W40068/69 có thể còn GIỜ RANG MẺ TRƯỚC → chỉ nhận "đã nung" khi số ≤ 10 s
hoặc mã có lửa giữ 12 nhịp (thử: cài sẵn 12:30 → không nhảy 2:30, ra thẳng 14:59 ✓). (2) macro đồng hồ chép `$828/$829`
TRỄ tới ~8 s trên HMIApp (VX4) → Lua lấy max(đọc thẳng `$67/$68` = W40068/69 trên panel thật, bản chép). Dựng lại từ GOC_*
bằng `_cong-cu\va_conlai_dung_lai.py`; soát tự động 0 lỗi mới cả 4 file; chữ vừa khung 7 ngôn ngữ.
Kho: `291126_HMI-preheat-conlai\` (GOC_* = bản trước). 113_HMI `e02bc75`. **Chưa nạp máy nào.**
**29/11 chiều — panel M11 thật "bấm preheat không thấy đếm ngược":** panel mới nạp `$M51` = 0 (Lua không có mặc định cho ô
này) → ô Còn lại ẩn + firmware nung KHÔNG giới hạn (`wuTime_R > 0` mới dừng). Vá trong `va_truc_do_thi._sua_ve`: đầu
`preheatConLai()` đặt `$M51` = 15 khi ngoài 2..60. Bài giả lập: scratchpad `qc_preheat_m51.py`.
Liên quan: [[project-m11-15kg-philippines-da47]] · [[project-do-thi-hmi-gian-phut-20]]

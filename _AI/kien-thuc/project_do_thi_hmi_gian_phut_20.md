---
name: project-do-thi-hmi-gian-phut-20
description: "Đồ thị HMI v28: rang 20:00 mới giãn, khung 24 → 25 phút (29/11, trước 35); 3 trục số kiểu Artisan (°C / RoR / giờ rang 00:00·02:00…); lúc nạp vẽ lại cho mốc nạp đứng yên; Delta xếp điểm cách đều 4 px. Đã vá 4 máy, CHƯA NẠP"
metadata:
  node_type: memory
  type: project
  modified: 2026-11-29T09:19:26.319Z
---

28/11/2026: ảnh panel **110CS** — sau khi giãn khung cả mẻ dồn ~13 % mép trái (vẽ lại xung 120 ms, 110CS bắt ~1/5 điểm).
Vá `_cong-cu\va_do_thi_20p.py`: giãn khi giờ rang ≥ 20:00 (hoặc đầy 95 % khung đầu), xung vẽ lại 250 ms, 1 điểm/nhịp.

29/11 chủ máy: "giãn từ 20 lên 25" → KHUNG {24, 25}; "làm thêm 3 trục" → "chỉnh cho số chẵn, và step mịn".
Vá `_cong-cu\va_truc_do_thi.py` (áp 4 máy bằng `va_truc_cac_may.py`, thư mục `291126_HMI-truc-do-thi`, QC.md):
- °C trái 50…350, RoR phải 5…35 = chữ rời trong vùng vẽ (màn 2 GlobeMinMax = 0 cố ý cho đường giờ rang → Delta không in số).
  Màn 21 GlobeMinMax = 1 → Delta tự in trục °C, vùng vẽ lùi 45 px.
- **Delta xếp điểm cách đều 4 px** (HMIApp, cả màn 700 lẫn 952 px) → khung thực tế ~175 điểm màn 2, không phải 168.
- Trục dưới số chẵn: lúc giờ rang ≥ 10 s Lua vẽ lại 1 lần với gốc dtGoc = lúc nạp − 60 s → 00:00 luôn ở x0 + 28 px;
  hai bộ chữ tĩnh (khung 24 / 25), bit $530..$536. Chốt chống số cũ: sau Start phải thấy giờ rang = 0.
- M11 (v3.15.4): chữ dưới nút Dừng "Gas stays ON". Máy firmware cũ giữ "Gas shuts off".
QC2 (lupa chạy Lua thật, giả lập panel — `_script_qc_lua_gia_lap.py`) bắt lỗi CÓ TỪ 08/10: giãn khung ngừng lưu số liệu
gốc ngay → điểm sinh ra trong 1–2 phút vẽ lại lấy số cũ (đoạn phẳng giả sau 20:00) — đã sửa (lưu tới khi vẽ lại xong).
Thêm: Start ẩn nhãn ngay; panel khởi động lại giữa mẻ để trống; rang quá khung (đồ thị cuộn) ẩn nhãn.
Sửa Lua đồ thị sau này: chạy lại script giả lập đó cho 4 máy trước khi giao.
**29/11 chiều, chủ máy xem panel M11 thật: "thanh thời gian lúc nào cũng phải hiện"** → chưa vẽ lại theo lúc nạp (nghỉ / vừa
Start / chờ nạp) hiện bộ khung 1; chỉ còn ẩn khi màn thợ / ngăn kéo / rang quá khung (cuộn). Cùng đợt: `$M51` = 0 → 15 phút
(xem [[project-preheat-con-lai-hmi]]). Dựng lại CÙNG TÊN bản (M11 876AA077…).
Bản trong kho: M11 v28.114.8 · M10 v28.114.9 · cacao v28.113.3 · VX4 v28.99.3. **Chưa nạp máy nào.**

**How to apply:** panel thật CHƯA đo px/điểm với vùng vẽ này (07/10 đo ~3,9) — mẻ đầu chạm đồ thị trên nhãn 02:00/04:00,
ô "At" phải gần đúng; lệch thì đổi PX_DIEM. Sửa đồ thị sau này phải giữ dtGoc trong dtGhiDiem / điểm sống / vẽ lại.

Liên quan: [[project-m11-15kg-philippines-da47]] · [[project-may-6kg-110cs-nap-mai]] · [[feedback-dung-me-giu-gas]]

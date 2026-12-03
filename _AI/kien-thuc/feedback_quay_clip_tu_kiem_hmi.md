---
name: feedback-quay-clip-tu-kiem-hmi
description: "Sau khi nạp / sửa HMI trên panel thật: TỰ quay clip ~5 s màn chính qua VNC rồi tự soi (nhấp nháy, nhảy số, vẽ dở, chữ đè, đơ) — không đợi nhắc"
metadata:
  node_type: memory
  type: feedback
  modified: 2026-10-06T09:07:39.785Z
---

Chủ máy dặn 06/10/2026: **"quay clip thử 5 giây màn chính và tự xem lại để check lỗi nữa, nhớ việc này để lần sau tự kiểm"**.

**Why:** ảnh chụp đơn lẻ bỏ sót lỗi chỉ lộ theo thời gian — panel thật vẽ chậm hơn HMIApp (L44: chụp 2,5 s sau khi chạm thấy nút màn nền đè lên màn phụ,
chụp lại thì hết), trạng thái coil từ board đổi qua lại (thẻ Gió lúc có lúc trống), HMI có thể đơ / sập (Sig 11). Clip + bản đồ điểm đổi giữa các
khung thấy được những thứ đó.

**How to apply:**
- Mỗi lần nạp bản HMI mới lên panel (hoặc thử trên HMIApp sau sửa lớn): chạy `thu-nghiem/AP4/quay_clip.py <ten> 5 2` (repo F:\Project\113_HMI,
  hồ sơ v28) — chụp liên tục qua VNC (~4 khung/s), ghép MP4 vào **F:\Kho-anh\10_Video\HMI-v28-panel\<YYMMDD>\** (media không để trong repo),
  tóm tắt + tờ ghép 12 khung + bản đồ điểm đổi ở `thu-nghiem/AP4/panel/clip/`.
- TỰ XEM tờ ghép và bản đồ đổi rồi mới báo: vùng đổi bất thường (nhấp nháy, số giật), khung vẽ dở, chữ đè, 0 % đổi khi đáng lẽ phải đổi (đơ).
  0 % đổi chưa chắc là đơ — đối chiếu một thứ chắc chắn phải chạy (giờ trục đồ thị, đồng hồ) giữa hai lần chụp cách nhau vài phút.
- Nên quay thêm clip lúc chuyển màn (chạm rồi quay 3–5 s) — lỗi vẽ dở / đè chỉ hiện trong lúc chuyển.
- Panel thật: VNC `169.254.116.153::5900`, mật khẩu `12345678` (xem [[project-hmi-otl30-ket-noi-mang]]); xem trực tiếp bằng RealVNC Viewer với tệp
  `thu-nghiem/AP4/nap/panel_OTL30A.vnc` (đã chứa mật khẩu). Liên quan: [[project-hmi-otl30-v28-ke-hoach]].

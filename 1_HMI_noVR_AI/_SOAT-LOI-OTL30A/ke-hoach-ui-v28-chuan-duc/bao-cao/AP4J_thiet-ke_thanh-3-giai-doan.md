# Thiết kế: thanh 3 giai đoạn dưới đồ thị màn 2 (08/10/2026 đêm — việc 5, CHỜ DUYỆT)

Mockup: `thiet-ke/ap4/mockup/I-thanh-3gd_ghep.png` (vẽ PIL đè lên ảnh VNC mẻ thật T-B14 ngày 07/10), script `thiet-ke/ap4/ve_thanh_3_giai_doan.py`.
Thiết kế qua skill UI/UX Pro Max (chart: tỉ lệ theo thời gian → thanh chồng; ux: không chỉ dùng màu → có nhãn %).

## Trông thế nào

- **Thanh mỏng 16 px ngay dưới trục thời gian** (y 484…500 — dải trắng sẵn có, đo trên ảnh thật), chạy cùng trục với đồ thị:
  xám nhạt = đoạn trước nạp, **xanh lá = Sấy** (Charge → DE), **vàng đất = Maillard** (DE → FCs), **nâu = Phát triển** (FCs → Drop).
  Đoạn đang chạy dài ra theo thời gian; mép các đoạn trùng các vạch mốc cam.
- **Nhãn % cố định** ở cuối hàng chú giải (x 676…875, cùng hàng BT / ET / RoR / Gas): `■ Sấy 57%  ■ Mai 28%  ■ PT 16%`
  (EN: Dry / Mai / Dev). Giữa mẻ là % của thời gian đã rang; giai đoạn chưa tới hiện "–".
- Màu đạt ≥ 3 : 1 với nền trắng (Sấy 3,5 · Maillard 3,9 · Phát triển 7,3); Maillard cố ý vàng đất để không lẫn với vạch mốc cam.

Bản nháp đầu đặt thanh ở trên (y 107…123) thì **đè dải 375…400 °C của vùng vẽ** → đã chuyển xuống dưới.

## Dựng trên Delta (đã soát theo luật AP0: không dời được phần tử theo địa chỉ)

1. **4 Bar Graph ngang chồng cùng một khung** (56, 484)–(875, 500), vẽ theo thứ tự: nâu (0 → Drop/hiện tại) · vàng (0 → FCs/hiện tại) ·
   xanh (0 → DE/hiện tại) · xám nền (0 → Charge). Thanh sau che thanh trước → ra 3 đoạn liền nhau. Khuôn: thanh 3.1 sẵn có ở màn 2.
2. **Macro đồng hồ** tính 4 ô `$950…$953` = vị trí (‰ bề ngang vùng vẽ) của Charge / DE / FCs / Drop:
   vị_trí = (giây trước nạp + giây mốc firmware) ÷ bề ngang khung hiện tại (702 / 1050 / 2100 s theo `$946`).
   Giây mốc lấy từ firmware (`$616` khi mã `$614` đổi, giữ 15 s); giây trước nạp đếm bằng nhịp macro từ lúc `$942` bật.
3. **3 ô số %** + 3 ô màu ở hàng chú giải; macro tính % từ cùng các giây đó.
4. Mẻ mới (`$945` xoá đồ thị) đặt cả 4 ô về 0.

## Rủi ro phải đo trước (trên HMIApp rồi panel thật)

- **Tỉ lệ px/giây của đồ thị 9.1**: ảnh mẻ thật cho ~0,64 px/s, chưa khớp lý thuyết (819 px ÷ 1050 s = 0,78 ở cấp 17,5 phút).
  Phải đo lại theo từng cấp giãn bằng vạch mốc trước khi chốt công thức — đây là phép đo đầu tiên của bản thử.
- Nhịp macro panel thật ~1,95 lần/giây (HMIApp ~1) → đếm đoạn trước nạp theo nhịp sẽ lệch giữa hai máy; ưu tiên giờ HMI `$620…$625`.
- 7 phần tử mới + ~25 dòng macro: chạy qua bộ gác (gói mới), đơn vị, HMIApp như các đợt trước.

## Cần chủ máy quyết

1. Duyệt vị trí (dưới trục) và màu? Hay muốn thanh ở trên đồ thị (chấp nhận che 375…400 °C)?
2. Nhãn: "Sấy / Mai / PT" (VI) và "Dry / Mai / Dev" (EN) — đổi chữ nào?
3. Cho dựng bản thử T-B15 + đo px/giây trên HMIApp không?

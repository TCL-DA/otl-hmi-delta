# Đồ thị lịch sử 9.1 + bộ ghi History — luật đo trên panel DOP-110WS thật

Đo ngày 07/10/2026 tại xưởng: panel DOP-110WS chạy bản thử OTL-30A T-B11…T-B14, board STM32 trên bàn, mẻ rang giả lập
theo log Artisan thật. Mọi dòng dưới đây là **số đo**, không phải suy từ tên khoá. Bản thử và script dựng nằm ở
`F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/ke-hoach-ui-v28-chuan-duc/thu-nghiem/AP4/thi_nghiem_b1x.py`.

## Công cụ

| Việc | Công cụ |
|---|---|
| Đọc kênh, màu vẽ thật, lưới, ô thu phóng, bộ ghi History gắn kèm | `dpa_trend_get(path, screen_id?)` |
| Đổi màu/độ dày/MemPos/bật kênh, lưới, ô thu phóng | `dpa_trend_set(path, out, screen_id, parts_id, kenh=[...], luoi, zoom_in/out/reset)` |
| Biên dịch + bắt lỗi biên dịch | `dpa_build` — hỏng thì trả `loi_bien_dich` (nguyên văn ô Output) + ảnh, ~30 s |

`dpa_trend_set` dựng lại phần màu/lưới của T-B14 từ T-B13 **trùng từng byte** với bản đã chạy panel (`test_trend.py`).

## Khoá của phần tử đồ thị (Type 9.1)

| Khoá | Nghĩa đo được |
|---|---|
| `CurveEnable<n>` | bật kênh n (1…9) |
| `MemPos<n>` | **số word trong bản ghi** của bộ ghi History (`ReadVar` + `ReadMemLen`), đếm từ 0. Kênh không chọn theo địa chỉ mà theo vị trí word |
| `CurveGradColor<n>` | ⛔ **MÀU VẼ THẬT**. Đổi riêng `CurveColor<n>` không đổi gì trên màn. `dpa_trend_set` ghi cả `CurveColor`, `CurveGradColor`, `CurveGradStopColor0<n>/1<n>` |
| `CurveWidth<n>` | độ dày nét (1…3 đã dùng) |
| `CurveMin/CurveMax`, `MainScale/SubScale` | trục Y chung (0–400, 9 vạch chính = 50 °C/vạch) |
| `GlobeMinMax` | 1 = mọi kênh chung thang. **0 = thang riêng từng kênh nhưng MẤT chữ số trên trục** → không dùng để làm trục phải |
| `GridNumber` | số vạch lưới ngang (1 gần như không thấy; 8 = mỗi 50 °C), màu `GridColor` |
| `XZoomInVar/XZoomOutVar/XZoomResetVar` | ô **BIT** phóng / thu / về khung gốc trục thời gian |
| `DefScaleFactor` | HMIApp **bỏ qua** (thử 2…9 cùng một bề rộng); chưa đo được tác dụng trên panel |

## Bộ ghi History (`[History]`)

- ⛔ **Panel thật KHÔNG đọc word/coil `{Link2}` cho điều khiển History** (điều kiện ghi `InterlockVarNN`, lệnh xoá
  `HistoryClearVar`). HMIApp thì đọc, nên máy ảo đạt mà panel sai. Cách chạy được: macro đồng hồ chép
  `{Link2}1@W400xx` → ô nội bộ `$9xx`, rồi trỏ History vào `$9xx.0`.
- ⛔ **`DataClearVarNN` phải là địa chỉ BIT** (`$945.0`). Word (`$945`) → DIAScreen ghi
  `Data clearing address error (ID:NN)` vào ô Output, bật hộp "Find 1 error(s)!", **không ra HMI.cin**.
  `HistoryClearVar` chung thì nhận word. Luật đã vào `dpa_writer.history_errors` → `dpa_build` chặn trong mili giây.
- Xoá RIÊNG bộ ghi đồ thị bằng `DataClearVar01` thay vì `HistoryClearVar` chung: lệnh chung xoá cả bộ ghi 2 ra USB.
- Lệnh xoá ăn theo **cạnh lên 0 → 1**; `HistoryFlagAutoClear=1` tự hạ ô về 0 ngay sau khi xoá (đọc lại thấy 0 là bình thường).
- `SampleCycleNN` (ms) quyết định khung thời gian: **9000 ms → khung gốc 25,2 phút** trên đồ thị rộng ~660 px
  (≈ 168 mẫu ngang). 12500 ms → 35 phút. Khung = chu kỳ × số mẫu ngang, tỉ lệ thuận.
- Đổi chu kỳ giữa mẻ làm méo trục thời gian (mẫu cũ không giãn lại) → không dùng để "giãn khung".

## Thu phóng trục thời gian

- Chỉ theo **bội số nguyên** của khung gốc: ×1 (gốc), ×2, ×3… (đo: 25,2 → 12,6 → 8,4 phút). Không ra được dãy tuỳ ý
  (15/20/25/30 phút). Muốn khung tối đa X phút thì đặt chu kỳ cho khung gốc = X, rồi phóng ×2/×3 đầu mẻ.
- Panel thật cần **giữ bit ≥ 3 s** (1,5 s không ăn); giữ ~4 s chắc chắn.
- Đã làm được "tự giãn khung" bằng macro đồng hồ (T-B13): đầu mẻ ×3 (11,7 phút), qua 90 % khung thì thu ×2 (17,5),
  qua 90 % nữa thì về gốc (35 phút). Đã chạy panel thật đạt.

## ⛔ Macro đồng hồ trên panel thật chạy ~1,95 lần/giây

Đo: bộ đếm `+1` mỗi lần chạy tăng 39/20 s trên DOP-110WS (Lua cùng lúc ~0,95/s). HMIApp chạy chậm hơn. Hệ quả:
- đếm "giây" bằng số lần macro chạy → nhanh gấp đôi (lần đầu đồ thị giãn hết ở phút 8 thay vì 16);
- giữ bit "4 nhịp" chỉ được ~2 s → nút thu phóng có lúc không ăn.
Tính ngưỡng theo nhịp đo được (giây × 1,95) và giữ bit ≥ 8 nhịp. Ô giờ chép từ board (`W40033..38`) không nhảy theo giây —
không dùng làm đồng hồ.

## Đánh dấu mốc (Charge/TP/DE/FCs/Drop) trên đồ thị

- 9.1 **không vẽ chấm tròn hay chữ** tại một điểm. Cách làm được: một kênh riêng đọc word "BT tại mốc" (firmware ghi
  BT×10 lúc có mốc, 0 lúc không) → mỗi mốc thành **một vạch dựng từ 0 lên đúng nhiệt độ mốc**.
- Firmware phải giữ giá trị mốc **lâu hơn chu kỳ mẫu** (10 s với chu kỳ 12,5 s làm lọt FCs; 15 s đủ) và **tắt ghi đồ thị
  trễ** sau mốc cuối (Drop), không thì mốc cuối không vào mẫu nào.
- Đường kênh mốc nằm sát trục 0 lúc không có mốc: **không giấu được** (thang riêng làm mất chữ trục, xem `GlobeMinMax`).
- Đọc lại ảnh: bộ đếm "vạch cam" dễ gộp các vạch vì đường 0 nối liền — tách theo đỉnh, đừng theo cụm cột.

## Bẫy khi đo bằng ảnh

- Ô chú giải (ô màu cạnh chữ "BT") cùng màu với đường → bộ dò bề rộng đường phải bỏ vùng chú giải (y < ~160).
- HMIApp lấy mẫu nhanh hơn panel: chỉ so **tỉ lệ** giữa các cấu hình trên máy ảo; khung phút thật đo trên panel.

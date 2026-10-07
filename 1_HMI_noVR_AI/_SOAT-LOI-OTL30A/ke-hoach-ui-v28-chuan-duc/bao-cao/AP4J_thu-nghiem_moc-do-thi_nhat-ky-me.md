# Thử nghiệm 08/10/2026 — chấm mốc trên đồ thị (việc 6) và nhật ký 1 dòng / mẻ (việc 7)

Tất cả chạy trên **HMIApp** (bản sao từ AP4I `6bb70cd0c6faccb8`), **không nạp panel, không đụng board thật**. Script + ảnh ở `thu-nghiem\AP4\`.

## 1. Việc 6 — mốc trên đồ thị: Delta KHÔNG vẽ được "chấm"

| Thí nghiệm | Bản | Kết quả đo |
|---|---|---|
| T-B16 kiểu vẽ kênh mốc `CurveStyle7` = 0…5 | `nap\T-B16s0…s5.dpa` | 0 = đường (gai từ 0, như bây giờ) · 1 = bậc thang · **2, 3, 4, 5 = không vẽ gì** (đếm 0 điểm ảnh cam) |
| T-B16b đáy thang kênh mốc 0,1 °C (`LineCurveMin7 = 1`) để số 0 ra ngoài dải | `nap\T-B16m1/m2.dpa` | Delta **kéo điểm ngoài dải về mép**, gai vẫn y nguyên |
| T-B16c giữ BT của mốc gần nhất thay vì về 0 (chỉ đổi số bơm vào) | dùng lại s0 / s1 | hết gai; nhưng kênh mốc thành **đường thứ hai bám dưới BT** |

Ảnh so 4 cách: `kiem-H\b16c\_so-sanh-4-cach.png`
- **A** (đang chạy): gai nhọn từ 0 lên BT tại mỗi mốc.
- **B** `CurveStyle7 = 1`: mỗi mốc là một cột vuông (cạnh đứng lúc mốc tới / hết 15 s giữ, đỉnh chạm BT) — giống vạch sự kiện của Artisan.
- **C / D** giữ mốc: không gai nhưng dễ đọc nhầm là một đường nhiệt.

**Đề xuất (chờ chủ máy chọn):** **B** — chỉ đổi 2 khoá (`CurveStyle7` của 2:77 và 21:11), không đổi macro / firmware / Lua; cạnh đứng đánh dấu đúng giây mốc. C/D phải đổi ý nghĩa ô `$612` (Lua và web đang đọc) → không đề xuất.

## 2. Việc 7 — nhật ký 1 dòng / mẻ: ĐẠT trên HMIApp (bản thử T-B18)

**Dò khoá (T-B17):** bộ ghi History kích theo bit = `Trigger03 = 1` + **`DataSamplingVar03 = $720.0`** → ghi **1 dòng mỗi sườn lên** (giữ bit 6 s vẫn 1 dòng). `TimerVar03` thì không ghi gì. Ảnh `kiem-H\b17\_ab.png`.

**Bản thử `nap\T-B18.dpa` (`99585640dff7568a`) = AP4I +**
- Bộ ghi 3 **H0003** đọc `$721…$732` (12 word), kích `$720.0`, xuất CSV, cột CSV có tên (`Charge_BT, TP_BT, TP_ms, DE_ms, FCs_BT, FCs_ms, Drop_BT, Drop_ms, Dev_pct, RoR_max, Me, DE_BT`).
- Macro đồng hồ nối cuối 57 dòng: chốt BT / giờ ở từng mốc (`$614` mã, `$612` BT, `$616` giây — chép sẵn từ W40046…49), tới Drop thì tính phát triển %, lấy RoR max (`$610`) rồi bật `$720` trong 30 lượt macro.
- Bảng màn 10 "Roast log / Nhật ký rang" đọc H0003: **Mẻ · Charge °C · TP · FCs °C · giờ FCs · Drop °C · Tổng · Phát triển % · RoR max**; giờ ghi dạng m.ss (11.43 = 11 phút 43 giây).

**Đo:** bơm 2 mẻ giả qua W40044…49 → bảng có **đúng 2 dòng**, **20/20 số khớp tính tay** (`kiem-H\b18\ket-qua.json`), EN và VI đều vừa cột, không thanh cuộn ngang (`kiem-H\b18\_ev.png`).

**Bẫy học được (ghi vào sổ):** macro Delta **chia số thực** trong biểu thức, chỉ cắt khi gán (lượt 1: 77 s ra "1.28" thay vì "1.17") → gán số phút vào ô trung gian `$738` trước. Modbus TCP của HMI chỉ mở `$0…$1023` → vùng mới đặt ở `$720…$738`.

**Chưa làm / cần quyết trước khi đưa vào bản phát hành:**
1. Bảng màn 10 hiện đổi từ "mẫu 12,5 s" sang "1 dòng / mẻ" — mẫu 12,5 s vẫn xem được ở nút Đồ thị (màn 21) và CSV H0001. Đồng ý đổi?
2. Số mẻ `$731` đếm lại từ 1 khi tắt panel (ô `$` không giữ khi mất điện). Muốn giữ thì chuyển sang ô `$M` (giữ khi mất điện).
3. Cột Ngày đang hiện **"10/08"** (tháng/ngày, `DateFmt = 6` có sẵn từ AP4I) — đề xuất đổi sang ngày/tháng cho cả bảng.
4. Chưa thử với board ảo chạy mẻ thật (mốc do firmware phát) — làm cùng lượt mô phỏng 10 mẻ kế tiếp.

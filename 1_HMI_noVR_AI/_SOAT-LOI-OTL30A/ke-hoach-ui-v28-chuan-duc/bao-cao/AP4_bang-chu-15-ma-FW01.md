# Bảng chữ cảnh báo cho 15 mã mới của FW-01 — chờ chủ máy duyệt (L44, 06/10/2026)

Nguồn nghĩa: `include/MachineStatus.h` (firmware v3.13.0-rc1, gói FW-01 — **chưa nạp board**). v26 / AP4E chưa có dòng cảnh báo cho các mã này
→ thợ không thấy chữ dù firmware gửi mã. Mã 422…430 chưa dùng trong firmware → không thêm dòng.

Cột **Chốt**: có = thêm dòng "CHỜ XÁC NHẬN" (đứng trên màn tới khi bấm Xác nhận đã xem, ô ⚠ đỏ) như 401…412.

| Mã | Loại (firmware) | Tiếng Việt | English | Chốt (đề nghị) |
|---|---|---|---|---|
| 413 | ERR | 413 - BÁO CHÁY: BT tăng trên 500 °C/phút - đã tắt lửa | 413 - FIRE ALARM: BT rising over 500 °C/min - burner shut off | **có** |
| 414 | ERR | 414 - Chờ lửa quá lâu - đã cắt gas, huỷ mẻ | 414 - Flame wait too long - gas cut, batch cancelled | **có** |
| 415 | WARN | 415 - Lỡ cửa sổ bắt TP - TP lấy theo đáy đã ghi (ước lượng) | 415 - TP window missed - TP taken from recorded low (estimate) | không |
| 416 | WARN | 416 - Pha phát triển quá dài - kiểm nhiệt xả | 416 - Development too long - check drop temperature | không |
| 417 | ERR | 417 - Cửa xả không đóng lại - đã dừng, không nạp mẻ mới | 417 - Drop door did not close - stopped, no new charge | **có** |
| 418 | WARN | 418 - Đang sấy lồng - đã huỷ tự dò gió | 418 - Preheat running - air auto-tuning cancelled | không |
| 419 | WARN | 419 - Bảng học gió đã đầy - dữ liệu quét bị thiếu | 419 - Air feed-forward table full - sweep data incomplete | không |
| 420 | thông tin | 420 - BT đứng sát nhiệt xả - đang bù thêm gas | 420 - BT stalled near drop temp - adding gas | không |
| 421 | WARN | 421 - Bù hết mức mà BT không lên - kiểm gas / béc, cân nhắc xả tay | 421 - Gas at max, BT not rising - check gas / burner, consider manual drop | không |
| 45 | thường | 045 - Đang chờ ET và BT hội tụ sau khi làm nguội | 045 - Waiting for ET and BT to converge after cooling | — |
| 46 | thường | 046 - Thổi sạch buồng đốt trước khi mồi lửa | 046 - Purging the combustion chamber before ignition | — |
| 47 | thường | 047 - Chế độ chính xác: giữ nhiệt đích ±1 °C | 047 - Precision mode: holding target ±1 °C | — |
| 48 | cảnh báo | 048 - CẢNH BÁO: trạng thái làm nóng sai - đã đưa về giá trị an toàn | 048 - WARNING: preheat state check failed - forced to safe values | — |
| 49 | thường | 049 - Mất tín hiệu lửa giữa lúc đốt - đang mồi lại | 049 - Flame lost while heating - retrying ignition | — |
| 50 | cảnh báo | 050 - CẢNH BÁO: cảm biến BT / ET nhảy bất thường > 50 °C / 5 s | 050 - WARNING: BT / ET jumped over 50 °C in 5 s | — |

**Hệ quả với macro chốt hiện tại (ALM-05m):** đang chốt MỌI mã 401…430. Khi đã có dòng cho 415…421, mã 420 "đang bù gas" (chỉ là thông tin)
sẽ bắt thợ bấm Xác nhận như báo cháy. Đề nghị đổi điều kiện chốt thành **401…414 và 417** (đúng các mã ERR đã tắt lửa / cắt gas / dừng máy).

**Việc kỹ thuật khi duyệt:** bộ gác hiện chỉ cho nối dòng "chờ xác nhận" (luật `canh_bao_chot`) — phải mở thêm luật cho **dòng cảnh báo mới
lấy chữ từ firmware** (ca phá + ca đúng), rồi dựng, chạm HMIApp, nạp panel. Mã chỉ hiện trên panel thật sau khi **nạp FW-01** vào board.

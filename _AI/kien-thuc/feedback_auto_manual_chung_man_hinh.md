---
name: feedback-auto-manual-chung-man-hinh
description: "RULE HMI — rang thường (MANUAL) và rang tự động (AUTO) dùng CHUNG MỘT màn vận hành; đổi chế độ chỉ ghi trạng thái cho firmware (W40023), không chuyển màn"
metadata:
  node_type: memory
  type: feedback
  modified: 2026-10-03T16:01:14.194Z
---

Chủ máy 03/10/2026: *"đặt rule, auto mode và manual xài chung màn hình, chỉ đổi trạng thái cho firmware biết, đọc kỹ code firmware để hiểu nguyên lý"*.

**Why:** firmware chỉ có MỘT trình tự mẻ (`progStep`) cho cả hai chế độ; chế độ chỉ quyết định ai cầm gas/gió/trống sau khi nạp (thợ ↔ phát lại hồ sơ) + tự xả/vòng mẻ (AUTO) + ghi log SD (thường). Hai màn 2 (MANUAL) / 3 (AUTO) ở HMI OTL-30A làm thợ lẫn: chế độ và màn đang xem là hai thứ tách rời (có thể AUTO mà vẫn đứng màn MANUAL). Cùng tinh thần [[feedback_hai_che_do_rang]].

**How to apply (đã đọc firmware 03/10, kiểm lại trước khi sửa):**
- Nút chế độ chỉ ghi `W40023` (`MANUAL_AUTO_W`: 0 = thường/`STT_PROGRAM_SAVE`, 1 = tự động/`STT_PROGRAM_AUTO`); `Modbus_Master.h` đổi `progStatus` NGAY khi thanh ghi đổi. Không `GOTO`/đổi màn theo chế độ.
- Khác biệt hiển thị/khoá lấy từ TRẠNG THÁI firmware báo về, không từ số màn: bit chế độ `B5`/`B8` (macro nền HMI đã phản chiếu W40023), nguồn gas `W40015` (`CONTROL_NAVI_W`: 0 thợ/1 PC/2 tự động), `W40001` START.
- Firmware CÓ phụ thuộc số màn ở 1 chỗ: đọc danh sách hồ sơ SD chỉ khi `SCRNUM` (W40022) = 6/12/13 → không đổi số các màn hồ sơ. Macro nền HMI đang dựa `W40022 == 2` để khoá START → khi gộp phải viết lại theo chế độ, không theo màn.
- Nút MANUAL/AUTO màn 2 (v27 phần tử 95) KHÔNG có khoá liên động → đổi chế độ giữa mẻ được; khi gộp phải khoá khi đang có mẻ (màn 1 dùng B2).
- Áp vào kế hoạch v28: `_SOAT-LOI-OTL30A\ke-hoach-ui-v28-chuan-duc\`. Kèm [[feedback-ke-hoach-chi-tiet-chuan-duc]].

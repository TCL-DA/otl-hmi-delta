# Phụ lục C — Nguyên lý chế độ rang trong firmware và thiết kế màn vận hành chung

Quy tắc chủ máy 03/10/2026: *"auto mode và manual xài chung màn hình, chỉ đổi trạng thái cho firmware biết, đọc kỹ code firmware để hiểu nguyên lý"*.

Nguồn đã đọc: nhánh `feat/roast-lab-datasource`, các file `include/Modbus_Master.h`, `include/Program.h`, `include/AnalogConfig.h`, `include/PC_Link.h`, `include/Define.h`, và macro trong `OTL-30A-AI-1002-v27.dpa`. Số dòng ghi theo bản đọc ngày 03/10/2026.

## C.1 Thanh ghi và trạng thái liên quan

| Thanh ghi HMI | Tên firmware (`Define.h`) | Ý nghĩa | Ai ghi |
|---|---|---|---|
| W40023 | `MANUAL_AUTO_W` = `SW_M_AUTO_W` = 23 | **0 = rang thường** (`STT_PROGRAM_SAVE` — rang và ghi log/hồ sơ), **1 = rang tự động** (`STT_PROGRAM_AUTO` — phát lại hồ sơ) | HMI (nút chế độ); PC_Link ghi lại để HMI khớp |
| W40015 | `CONTROL_NAVI_W` = 15 (chú thích trong code ghi nhầm "40013") | Nguồn điều khiển gas: 0 = thợ (`SOURCE_AI_VR`; bản noVR lấy từ ô cài trên HMI) · 1 = PC · 2 = tự động | Firmware |
| W40022 | `SCRNUM_W` = 22 | Số màn HMI đang mở | HMI |
| W40001 | `START_BTN_W` = 1 | Mẻ đang chạy | HMI / firmware |
| W40008 | `DROP_BTN_W` = 8 | Cửa xả | HMI / firmware |
| W40016 | `SELECT_FILE_W` = 16 | Ô hồ sơ đã chọn | HMI |
| W40119 | `FA_SUC_W` = 119 | **1 = nạp hồ sơ từ thẻ SD thành công**, 0 = chưa nạp / lỗi (`Program.h:691, 802, 818`) | Firmware |
| W40151 | `warnDeleteProfile` = 151 | Cờ cảnh báo trước khi ghi đè hồ sơ | HMI / firmware |
| W40050 | `SCRNUM_CONTROL_W` = 50 | Thanh ghi đổi màn của HMI | **Firmware KHÔNG ghi** |
| Coil B3 | `LOCK_START_W` = 3 | Khoá nút START | Macro nền HMI |
| Coil B5 | `LOCK_CHARGE_W` = 5 | = 1 khi AUTO (macro nền) | Macro nền HMI |
| Coil B8 | — | = 1 khi AUTO: khoá ô nhiệt nạp (macro đồng hồ) | Macro đồng hồ HMI |
| Coil B2 | `LOCK_BUTTON_W` = 2 | Khoá lưu/chọn — đang khoá nút "Switch to AUTO" ở màn 1 | Firmware |

## C.2 Một trình tự mẻ — hai chế độ chỉ khác 4 điểm

Trình tự `progStep` (dữ liệu → làm nguội chờ nạp → mồi lửa → kiểm tra → nạp → TP → DE → FCs → xả → làm nguội) **giống hệt nhau** ở cả hai chế độ. `progStatus` chỉ rẽ nhánh ở những chỗ sau:

| Thời điểm | Rang thường (`SAVE`) | Rang tự động (`AUTO`) | Mã nguồn |
|---|---|---|---|
| Nhận chế độ | Đổi `progStatus` **ngay** khi W40023 đổi — kể cả giữa mẻ | ← | `Modbus_Master.h:671-679` |
| Bấm START | Bắt đầu ghi log SD + đồng hồ tuyệt đối | Áp trần gas của hồ sơ (`sdMaxGasLoaded`) và ghi lên HMI | `Program.h:1776-1789` |
| Mỗi giây | Ghi dữ liệu SD | Bật `calibGasProgramEn` — phát lại gas/gió/trống theo hồ sơ | `Program.h:144-156` |
| Tới bước NẠP | Nguồn gas/trống/gió = thợ | Nguồn gas/trống/gió = tự động | `Program.h:1933-1947` |
| Trong mẻ | — | Chỉ cho **hạ** trần gas, cấm nâng quá trần của hồ sơ | `Modbus_Master.h:286-291` |
| Tới FCs | — | Tự hút liệu mẻ sau nếu bật auto-loader và số vòng > 1 | `Program.h:2197-2226` |
| Gần xả | — | Tự xả khi BT ≥ nhiệt xả; làm nguội sớm | `Program.h:2247-2260` |
| Xả | Tắt START, kết thúc log, mở khoá chọn, về bước 0 | Sang `STP_LOOP_1` (vòng mẻ) | `Program.h:2263-2313` |
| Sau xả | Nguồn trả về thợ | ← | `Program.h:2283-2286` |

Hai điểm chung cần lưu ý cho giao diện:

- Bước làm nguội chờ nạp và mồi lửa đặt nguồn gas = tự động **ở cả hai chế độ** (`Program.h:1845-1893`). Nói cách khác, "ai cầm gas" thay đổi theo bước chứ không chỉ theo chế độ.
- Ô ± trên HMI chỉ có tác dụng khi nguồn = thợ (`AnalogConfig.h:313-374`, `SOURCE_AI_VR_FROM_HMI`).

⇒ **Giao diện đúng nguyên lý:** khoá/mở ô ± theo **nguồn điều khiển firmware báo về** (W40015), không theo chế độ và càng không theo màn.

Hạn chế hiện tại: firmware chỉ báo nguồn **gas**. Nguồn trống/gió đổi cùng lúc với gas khi rang, nhưng khi làm nóng thì gas + gió là tự động còn trống vẫn là thợ. Muốn chính xác từng trục cần firmware báo thêm — đề xuất ở C.7.

## C.3 HMI v27 hiện tại

- **Màn 2 (PROGRAM MANUAL)** là màn mặc định, có đường vào từ các màn 6/12/13/15/23. Nút lớn "MANUAL/AUTO" (phần tử 95) ghi W40023, rồi mở popup 17 ("đã chuyển sang tự động") hoặc 18. **Không có khoá liên động.**
- **Màn 3 (PROGRAM AUTO)** chỉ có một đường vào: nút "Auto mode" trong menu màn 1. Không có cơ chế nào tự chuyển màn theo chế độ ⇒ **có thể đang AUTO mà vẫn đứng ở màn MANUAL**, và ngược lại.
- Nút "Switch to AUTO" ở màn 1 (phần tử 35) cũng ghi W40023, nhưng **có** khoá B2 (mức 0, hiện biển cấm).
- **Macro nền** (dòng 7–30) khoá START dựa vào **số màn**:

```
IF W40022 != 2                    # không ở màn MANUAL
   IF W40119 == 1                 # hồ sơ nạp thành công
      B3 = (W40008 != 0)          # khoá START khi cửa xả đang mở
   ELSE IF W40023 == 1            # AUTO nhưng chưa nạp được hồ sơ
      W40001 = 0 ; W40151 = 0 ; B3 = 1   # tắt START + khoá
IF W40022 == 2                    # ở màn MANUAL
   B3 = (W40008 != 0)
B5 = (W40023 == 1)                # bit chế độ
```

  **Lỗ hổng:** đứng ở màn 2 khi đang AUTO mà chưa nạp hồ sơ thì START **không bị chặn**. Thêm vào đó, nút START màn 3 (phần tử 99) chép macro của màn 2 nên còn dòng thừa `IF W40022 == 2`, không bao giờ đúng ở màn 3.
- **Macro đồng hồ:** `B8 = (W40023 == 1)` để khoá ô nhiệt nạp khi AUTO (vì nhiệt nạp lấy từ hồ sơ).
- **Firmware phụ thuộc số màn ở đúng 1 chỗ:** chỉ đọc danh sách hồ sơ SD khi `SCRNUM` = 6/12/13 (`Program.h:487`) ⇒ **không được đổi số các màn hồ sơ.**

## C.4 Ánh xạ phần tử khi gộp

So theo địa chỉ, bỏ qua khung và chữ trang trí.

| Có ở | Phần tử (địa chỉ) | Trên màn chung | Điều kiện |
|---|---|---|---|
| Chỉ màn 3 | Mốc Charge (5.1 W40082 + chữ "Charge") | Dải mốc rang | Luôn hiện |
| Chỉ màn 3 | "Profile" → màn 6 (2 nút 1.10) | Điều hướng "Hồ sơ" | Luôn hiện |
| Chỉ màn 3 | % thực trống/gas/gió (5.1 W40065/66/67) | Cạnh từng giá trị cài, dạng "thực / cài" | Luôn hiện |
| Màn 3 (5.1) + màn 2 (6.1) | Nhiệt nạp `$M23` | Một ô 6.1 | Khoá bằng B8 khi AUTO (giữ logic cũ) |
| Chỉ màn 3 | Chữ "AUTO" | Thay bằng **chip chế độ** trên header, đọc W40023 | — |
| Chỉ màn 3 | Tên hồ sơ (5.2 `$M1000`) | Header | Luôn hiện |
| Chỉ màn 2 | Nút "MANUAL/AUTO" (1.5 W40023) | Chip chế độ có thể chạm | **Khoá khi START = 1** (R-MOD-04) |
| Chỉ màn 2 | "Loop." → màn 6 | Gộp vào "Hồ sơ" (nghĩa nhãn chờ tra — D10) | — |
| Chỉ màn 2 | Số vòng mẻ (6.1 `$M11`) | Header "Mẻ x/y" + chỉnh ở Cài đặt | — |
| Chỉ màn 2 | Cài gas/trống/gió/chân không (6.1 + 1.8/1.9 `$M36/$M34/$M35/$M48`) | Khối ± | Khoá có biển cấm khi W40015 = 2 (R-MOD-06) |
| Chỉ màn 2 | Đảo (1.5 W40004), Làm nguội (1.5 W40005) | Dock lệnh máy | Ở AUTO: **thử trước** (D4) |
| Cả hai | START/STOP (1.5 W40151, khoá B3) | Giữ | Macro START viết lại (C.5) |

## C.5 Logic macro sau khi gộp

Đây là đặc tả, **chưa làm**.

```
# Macro nền — dựa CHẾ ĐỘ, không dựa số màn
IF W40023 == 1 AND W40119 != 1        # AUTO mà hồ sơ chưa nạp thành công
   W40001 = 0 ; W40151 = 0 ; B3 = 1   # tắt START + khoá START (áp ở MỌI màn)
ELSE
   B3 = (W40008 != 0)                 # như cũ: khoá START khi cửa xả mở
B5 = (W40023 == 1)                    # giữ
# Macro đồng hồ: B8 = (W40023 == 1)   # giữ

# Nút START (một phần tử duy nhất)
IF W40151 == 1
   IF W40023 == 0 AND W40016 > 0 AND W40001 == 0   # rang thường + có ô hồ sơ → hỏi ghi đè
      OPENSCREEN(16) ; W40151 = 0
   ELSE
      W40001 = 1
IF W40151 == 0 → W40001 = 0
```

**Khác hành vi cũ ở 1 điểm — cần chủ máy duyệt (D4):** khoá "AUTO chưa nạp hồ sơ" nay áp cả khi đứng ở màn vận hành. Đây là chặt hơn, và vá đúng lỗ hổng nêu ở C.3.

## C.6 Kịch bản thử

Chạy trên HMIApp + board ảo firmware (`run_system.py`), bộ nhớ $M riêng.

| # | Kịch bản | Kỳ vọng |
|---|---|---|
| 1 | Rang thường: chọn ô hồ sơ → START → hỏi ghi đè → nạp → xả | Như v27; log SD bắt đầu/kết thúc; không đổi màn |
| 2 | Chuyển sang tự động khi máy rảnh | W40023 = 1; `progStatus` = 2; chip đổi; popup 17; **vẫn màn 2** |
| 3 | Tự động, chưa nạp hồ sơ (W40119 = 0) → bấm START | START bị tắt + khoá (B3 = 1) |
| 4 | Tự động, nạp hồ sơ OK → START → tới bước nạp | W40015 = 2 → ô ± khoá có biển cấm; % thực chạy theo hồ sơ |
| 5 | Đang có mẻ (START = 1) → chạm chip chế độ | Biển cấm; W40023 không đổi |
| 6 | Tự động → BT tới nhiệt xả | Tự xả; sang vòng mẻ; nguồn trả về thợ (W40015 = 0) → ô ± mở lại |
| 7 | Mở màn hồ sơ 6/12/13 | Firmware vẫn đọc danh sách SD (SCRNUM đúng) |
| 8 | PC_Link đổi chế độ từ app | HMI khớp W40023; chip đổi; không đổi màn |

## C.7 Đề xuất sửa firmware

Tuỳ chọn — **cần lệnh riêng, nạp board**.

1. **Từ chối đổi chế độ khi đang có mẻ:** trong `Modbus_Master.h:671`, nếu `progStep > 0` thì ghi trả W40023 về giá trị cũ và đặt mã trạng thái báo HMI. HMI đã khoá (R-MOD-04), firmware khoá thêm một lớp để chặn cả đường PC_Link.
2. **Báo nguồn trống và gió riêng:** thêm thanh ghi (hoặc dùng bit) báo `naviSourceDRUM` và `naviSourceAIR` để khoá ô ± chính xác từng trục.
3. **Sửa chú thích** `CONTROL_NAVI_W 15 //40013` → `//40015`.

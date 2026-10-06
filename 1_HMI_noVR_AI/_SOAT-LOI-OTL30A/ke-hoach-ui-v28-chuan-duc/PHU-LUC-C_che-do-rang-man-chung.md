# Phụ lục C — Nguyên lý chế độ rang trong firmware và thiết kế màn vận hành chung

Quy tắc chủ máy 03/10/2026: *"auto mode và manual xài chung màn hình, chỉ đổi trạng thái cho firmware biết, đọc kỹ code firmware để hiểu nguyên lý"*.

Nguồn đã đọc: nhánh `feat/roast-lab-datasource`, các file `include/Modbus_Master.h`, `include/Program.h`, `include/AnalogConfig.h`, `include/PC_Link.h`, `include/Define.h`, và macro trong `OTL-30A-AI-1002-v27.dpa`. Số dòng ghi theo bản đọc ngày 03/10/2026.

**Rev 3 (04/10/2026):** sửa C.1–C.7 theo [biên bản soát](SOAT-KE-HOACH-Rev2.md) — các điểm S-02, S-03, S-04, S-06, S-07.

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
| Coil B2 | `LOCK_BUTTON_W` = 2 | Khoá lưu/chọn — đang khoá nút "Switch to AUTO" ở màn 1. **Chiều khoá phụ thuộc bản firmware:** máy thật đang chạy bản 02/10 bị ngược (rảnh = 1, đang rang = 0); bản sửa 03/10 chưa nạp. v28 không dùng B2 cho khoá chế độ (Rev 3, S-04) | Firmware |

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

⇒ **Giao diện đúng nguyên lý:** khoá/mở ô ± **gas** theo nguồn firmware báo về (W40015), không theo chế độ và càng không theo màn. Ô ± trống/gió **không** được khoá theo W40015 (Rev 3, S-02).

Hạn chế hiện tại: firmware chỉ báo nguồn **gas** (`Modbus_Master.h:663-665`). Nguồn trống/gió chỉ trùng với gas từ lúc nạp tới lúc xả:

| Giai đoạn | Gas | Trống | Gió | `W40015` | Mã nguồn |
|---|---|---|---|---|---|
| Làm nóng (theo bản đọc 03/10) | Tự động | Thợ | Tự động | 2 | — |
| START → trước nạp, cả hai chế độ | Tự động | Không đổi (thợ) | Không đổi (thợ) | 2 | `Program.h:1845-1908` |
| Nạp → xả, rang thường | Thợ | Thợ | Thợ | 0 | `Program.h:1937-1941` |
| Nạp → xả, rang tự động | Tự động | Tự động | Tự động | 2 | `Program.h:1943-1947` |
| Sau xả hoặc huỷ mẻ | Thợ | Thợ | Thợ | 0 | `Program.h:2283-2286, 2349-2351` |

Hệ quả (Rev 3, S-02): nếu khoá ô ± trống/gió theo `W40015` thì ở hai dòng đầu thợ mất quyền chỉnh trống/gió dù firmware vẫn nghe thợ. Muốn khoá chính xác từng trục cần firmware báo thêm — FW-02 mục 3 (C.7).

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
- **(Rev 3, S-03) Macro nền tự tắt mẻ đang chạy.** Nhánh `W40001 = 0` chạy mỗi khi AUTO mà `W40119 ≠ 1`, không xét mẻ đang chạy. Firmware hạ `W40119` về 0 khi ô chọn không hợp lệ (`Program.h:474-482`) hoặc nạp lỗi/không có file (`:691, :802, :815-818`). START = 0 lúc đang rang là huỷ mẻ; gas còn cháy nếu `autoOff` = 0.
- **(Rev 3, S-07) Nút dừng mẻ bị khoá khi cửa xả mở.** START/STOP là một phần tử khoá bằng B3, mà `B3 = (W40008 ≠ 0)` — kể cả khi mẻ đang chạy (vòng mẻ tự động vẫn START = 1 lúc xả).
- **(Rev 3, S-04) B2 đang ngược chiều trên máy thật** (firmware 02/10): rảnh B2 = 1, đang rang B2 = 0. Mọi khoá dựa B2 chạy ngược cho tới khi nạp firmware đã sửa.

## C.4 Ánh xạ phần tử khi gộp

So theo địa chỉ, bỏ qua khung và chữ trang trí.

| Có ở | Phần tử (địa chỉ) | Trên màn chung | Điều kiện |
|---|---|---|---|
| Chỉ màn 3 | Mốc Charge (5.1 W40082 + chữ "Charge") | Dải mốc rang | Luôn hiện |
| Chỉ màn 3 | "Profile" → màn 6 (2 nút 1.10) | Điều hướng "Hồ sơ" | Luôn hiện |
| Chỉ màn 3 | % thực trống/gas/gió (5.1 W40065/66/67) | Cạnh từng giá trị cài, dạng "thực / cài" | Luôn hiện |
| Màn 3 (5.1) + màn 2 (6.1) | Nhiệt nạp `$M23` | Một ô 6.1. Trên màn vận hành hiện giá trị; vị trí ô nhập chốt ở G1 | Khoá bằng B8 khi AUTO (giữ logic cũ) |
| Chỉ màn 3 | Chữ "AUTO" | Thay bằng **chip chế độ** trên dải trạng thái (góc trên phải, chỉ hiển thị), đọc W40023 | — |
| Chỉ màn 3 | Tên hồ sơ (5.2 `$M1000`) | Hàng mốc trong khung đồ thị | Luôn hiện |
| Chỉ màn 2 | Nút "MANUAL/AUTO" (1.5 W40023) | **Nút chế độ 100 × 70 px cạnh START** (chip trên dải trạng thái chỉ hiển thị) | **Khoá khi `W40001` = 1 bằng coil riêng** (R-MOD-04, Rev 3). Rev 6 (ĐNTĐ-16): khi khoá hiện icon khoá 24 px + dòng lý do, không hiện biển cấm của Delta |
| Chỉ màn 2 | "Loop." → màn 6 | Gộp vào "Hồ sơ" (nghĩa nhãn chờ tra — D10) | — |
| Chỉ màn 2 | Số vòng mẻ (6.1 `$M11`) | Hàng mốc "Mẻ x/y" + chỉnh ở Cài đặt | — |
| Chỉ màn 2 | Cài gas/trống/gió/chân không (6.1 + 1.8/1.9 `$M36/$M34/$M35/$M48`) | Khối ± (nút 70 × 70 px) | **Gas:** khoá có biển cấm khi W40015 = 2 (Rev 6, ĐNTĐ-17: biển cấm ở hai nút ±, ô cài khoá không hiện biển cấm). **Trống/gió/chân không:** không khoá theo W40015; chờ FW-02 báo nguồn riêng (R-MOD-06, Rev 3) |
| Chỉ màn 2 | Đảo (1.5 W40004), Làm nguội (1.5 W40005) | Dock lệnh máy | Hiện ở cả hai chế độ; chỉ khoá kèm lý do nếu T-MODE cho thấy firmware tự động ghi đè (D4) |
| Cả hai | START/STOP (1.5 W40151, khoá B3) | Giữ, 170 × 70 px | Macro START viết lại (C.5); B3 chỉ chặn chiều bật (R-SAF-04) |

## C.5 Logic macro sau khi gộp

Đây là đặc tả, **chưa làm**. Rev 3 viết lại theo ba luật của D18.

```
# Macro nền — dựa CHẾ ĐỘ, không dựa số màn. CHỈ TÍNH KHOÁ, KHÔNG BAO GIỜ ghi W40001.
IF W40001 == 0                                   # chưa có mẻ
   IF W40023 == 1 AND W40119 != 1  →  B3 = 1     # AUTO mà hồ sơ chưa nạp: khoá chiều BẬT (mọi màn)
   ELSE                            →  B3 = (W40008 != 0)   # như cũ: không cho bật khi cửa xả mở
ELSE                                             # đang có mẻ
   B3 = 0                                        # nút dừng mẻ luôn bấm được (R-SAF-04)
B5 = (W40023 == 1)                               # giữ
Bm = (W40001 == 1)                               # coil MỚI: khoá đổi chế độ (R-MOD-04)
# Macro đồng hồ: B8 = (W40023 == 1)              # giữ

# Nút START (một phần tử duy nhất) — điều kiện kiểm NGAY LÚC BẤM
IF W40151 == 1
   IF W40023 == 1 AND W40119 != 1                # AUTO mà hồ sơ chưa nạp → từ chối bật
      W40151 = 0
   ELSE IF W40023 == 0 AND W40016 > 0 AND W40001 == 0   # rang thường + có ô hồ sơ → hỏi ghi đè
      OPENSCREEN(16) ; W40151 = 0
   ELSE
      W40001 = 1
IF W40151 == 0 → W40001 = 0                      # người bấm dừng
```

`Bm` là một coil trống, chọn ở AP0 (T-MODE) bằng `dpa_addr_free` + grep firmware để chắc firmware không ghi vào.

**Khác hành vi v27 ở 3 điểm — đã duyệt (D4, D18):**

1. Khoá "AUTO chưa nạp hồ sơ" áp ở mọi màn (trước chỉ áp khi không đứng ở màn 2) — vá lỗ hổng nêu ở C.3.
2. Macro nền không còn tự ghi `W40001 = 0` → mẻ đang chạy không bị huỷ khi `W40119` về 0. Chống đổi ô hồ sơ giữa mẻ là việc của khoá chọn (B2, cần firmware đã sửa chiều khoá) và của firmware (FW-02 mục 5).
3. Khi mẻ đang chạy, nút START/STOP không bị khoá bởi trạng thái cửa xả.

AP0b phải xác minh firmware không có lý do buộc giữ hành vi cũ ở điểm 2 và 3. Nếu có, lập ĐNTĐ trước khi làm AP3.


## C.6 Kịch bản thử

Chạy trên HMIApp + board ảo firmware (`run_system.py`), bộ nhớ $M riêng. Rev 3: 13 kịch bản.

| # | Kịch bản | Kỳ vọng |
|---|---|---|
| 1 | Rang thường: chọn ô hồ sơ → START → hỏi ghi đè → nạp → xả | Như v27; log SD bắt đầu/kết thúc; không đổi màn |
| 2 | Chuyển sang tự động khi máy rảnh | W40023 = 1; `progStatus` = 2; chip đổi; popup 17; **vẫn màn 2** |
| 3 | Tự động, chưa nạp hồ sơ (W40119 = 0) → bấm START, thử ở màn 2 và ở một màn khác | START bị từ chối (W40001 vẫn = 0) + khoá B3 = 1 |
| 4 | Tự động, nạp hồ sơ OK → START → tới bước nạp | W40015 = 2 → ô ± **gas** khoá (biển cấm ở hai nút ±, chữ nguồn "Tự động"); % thực chạy theo hồ sơ |
| 5 | Đang có mẻ (START = 1) → chạm nút chế độ ở màn 2 và nút "Switch to AUTO" ở màn 1 | Dấu khoá + lý do (màn 2: icon khoá và dòng "Đang có mẻ"; màn 1: biển cấm của Delta); W40023 không đổi. Lặp lại với B2 = 0 và B2 = 1 để chứng minh không phụ thuộc chiều khoá của firmware |
| 6 | Tự động → BT tới nhiệt xả | Tự xả; sang vòng mẻ; nguồn trả về thợ (W40015 = 0) → ô ± gas mở lại |
| 7 | Mở màn hồ sơ 6/12/13 | Firmware vẫn đọc danh sách SD (SCRNUM đúng) |
| 8 | PC_Link đổi chế độ từ app | HMI khớp W40023; chip đổi; không đổi màn. Khi đang có mẻ: ghi lại hành vi (firmware hiện vẫn nhận — chờ FW-02 mục 1) |
| 9 | (Rev 3) Tắt rồi bật lại HMIApp giữa mẻ, board ảo vẫn chạy | Ghi W40001, W40023, `progStep`, lệnh gas trước và sau. Đạt khi: HMI không tự phát lệnh nào; không cơ cấu nào tự chạy lại; màn hiện đúng trạng thái firmware. Hành vi firmware (huỷ mẻ, cắt gas) ghi thành bảng để quyết FW-02 mục 4 |
| 10 | (Rev 3) Tự động đang chạy → `W40119` về 0 (ghi qua `emu_write`, và bằng cách chọn ô hồ sơ trống) | W40001 giữ nguyên = 1; macro không huỷ mẻ; màn báo hồ sơ không hợp lệ |
| 11 | (Rev 3) Dừng board ảo khi đang rang và khi máy rảnh | Đang rang: lớp "MẤT KẾT NỐI BOARD" hiện ≤ 3 s (nhịp tạm bằng giây rang). Máy rảnh: ghi "chờ FW-02" |
| 12 | (Rev 3) Vòng mẻ tự động, cửa xả đang mở (W40008 ≠ 0, START = 1) → bấm STOP | Bấm được; W40001 = 0 |
| 13 | (Rev 3) Cả hai chế độ: từ START tới trước khi nạp (W40015 = 2) → chỉnh ô ± trống và gió | Chỉnh được; firmware nhận giá trị (trống/gió vẫn nguồn thợ) |


## C.7 Sửa firmware — chia hai gói (Rev 3)

Mỗi gói cần lệnh riêng; nạp board chỉ khi có lệnh. Bảng đầy đủ và ma trận tương thích: KE-HOACH mục 7.2.

**FW-01 — khẩn (D16):** bộ lọc mã 413–421 · công tắc `$M53` · bản sửa chiều khoá 03/10 · `enDebug = 0` · commit mốc gốc.

**FW-02 — đi cùng v28 (D11):**

1. **Từ chối đổi chế độ khi đang có mẻ:** trong `Modbus_Master.h:671`, nếu `progStep > 0` thì ghi trả W40023 về giá trị cũ và đặt mã trạng thái báo HMI. HMI đã khoá (R-MOD-04); firmware khoá thêm một lớp để chặn cả đường PC_Link.
2. **Nhịp tim board → HMI:** một thanh ghi tăng mỗi giây, ghi vô điều kiện (R-SEM-07).
3. **Báo nguồn trống và gió riêng:** thanh ghi (hoặc bit) báo `naviSourceDRUM` và `naviSourceAIR` để khoá ô ± chính xác từng trục (R-MOD-06).
4. **Panel khởi động lại:** không coi thanh ghi HMI về mặc định là lệnh dừng mẻ hay đổi chế độ. Phương án chốt sau AP0b (R-SAF-05).
5. **Bỏ qua đổi ô hồ sơ** (`SELECT_FILE`) khi mẻ đang chạy.
6. **Sửa chú thích** `CONTROL_NAVI_W 15 //40013` → `//40015`.

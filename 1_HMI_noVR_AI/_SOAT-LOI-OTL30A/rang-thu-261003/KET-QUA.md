# Rang thử trên mô phỏng: HMI v27 + firmware, theo hồ sơ `1.CSV` (03/10/2026, 16:56–17:26)

**Trạng thái:** tạm dừng ở phút 16:58 của mẻ, chưa tới bước xả. Tối làm tiếp theo mục "Việc tiếp theo".

## Đã chạy gì

- **HMI:** `OTL-30A-AI-1002-v27.dpa` trên HMIApp (bộ mô phỏng Delta), thao tác hoàn toàn bằng chạm như thợ.
- **Firmware:** mã nguồn hiện tại của repo, dựng cho PC (`tools\fw_sim\out\otl_fw_sim.exe`), có bản sửa chiều khoá B2/B6.
- **Hồ sơ:** quét `F:\Artisan\Profile\1904\` (bản chép thẻ SD của máy), chọn `1.CSV`: mẻ thật 18/04/2026, nạp 179,5 °C, TP 01:23, DE 07:34, FCs 11:51, xả 215,9 °C lúc 15:17. Chép vào thẻ SD ảo `tools\fw_sim\sdcard\1.csv`.
- **Máy ảo:** mô hình nhiệt cũ nóng gấp khoảng 10 lần máy thật (gas 50 % là ET vọt quá 1000 °C). Đã khớp lại hệ số theo chính mẻ thật này: từ TP tới xả mô hình lệch BT thật tối đa 2 °C. Vách trống được đặt sẵn 120–150 °C để khỏi chờ sấy từ nguội.

## Diễn biến

| Giờ | Phút mẻ | Sự kiện |
|---|---|---|
| 16:57:03 | — | Bấm Refresh màn hồ sơ: firmware quét SD, dòng 1 hiện 15:17 · 18/04/26 17:28 |
| 16:57:26 | — | Bật công tắc hồ sơ 1: nạp 100 %, đèn Valid, đủ 6 mốc trên cột thống kê |
| 16:58:04 | — | Bấm nút chế độ: popup "Switched to automatic roasting mode" |
| 16:59:57 | — | Bấm START. Firmware đứng im 2 phút, gas tắt (xem F1) |
| 17:01:49 | — | Sửa `$M9` 150 → 20: firmware bật gas, nhận lửa, gia nhiệt chờ nạp |
| 17:08:45 | 0:00 | Firmware tự mở cửa nạp, 30 kg vào lồng |
| — | 0:21 | Firmware chốt TP ở 111,0 °C (sai, xem F2). Đáy thật 74,5 °C lúc khoảng 1:15 |
| 17:17:16 | 8:30 | Chốt DE ở 160,0 °C (hồ sơ: 7:34 ở 155,1 °C) |
| 17:24:04 | 15:18 | Chốt FCs ở 196,0 °C (hồ sơ: 11:51 ở 194,0 °C) |
| 17:25:57 | 16:58 | Bấm STOP: firmware tắt gas, trả quyền gas/gió/trống. BT lúc đó 199,5 °C |

Bám hồ sơ (bảng đủ từng phút: chạy `cong-cu\so_sanh.py`; biểu đồ: `bieu-do_me-ao-vs-ho-so.png`):

| Phút | BT mẻ ảo | BT hồ sơ | Lệch | Firmware bù gas |
|---|---|---|---|---|
| 3:00 | 103,4 | 94,7 | +8,7 | −10 % |
| 7:00 | 149,0 | 149,0 | 0,0 | +10 % |
| 10:00 | 169,6 | 177,9 | −8,3 | +10 % (chạm trần) |
| 13:00 | 187,0 | 201,9 | −14,9 | +10 % (chạm trần) |
| 15:00 | 194,9 | 214,8 | −19,9 | +30 % |

Mẻ ảo chậm dần ở nửa sau chủ yếu vì máy ảo, không phải firmware: xem S1.

## Phát hiện — firmware

- **F1. Cài sai `$M9` thì máy đứng im, không báo gì.** `$M9` là khoảng lùi dưới nhiệt nạp (10–30 °C). Để 150 thì firmware chờ BT ≤ 179,5 − 150 = 29,5 °C mới bật gas: đứng mãi ở trạng thái 52, gas tắt, HMI không có cảnh báo. Đã tái hiện. Việc kẹp dải lúc nhận `$M` đã chốt từ 30/07 nhưng chưa code (`quyet-dinh-cho-code.md` mục 0 và 2).
- **F2. Bắt TP không có ngưỡng trễ.** `Program.h` bước `STP_TP`: chỉ cần một mẫu BT cao hơn đáy đang ghi là chốt TP. Với nhiễu đầu dò ±0,3 °C của mô phỏng, firmware chốt ngay giây 21 (cửa sổ mở ở giây 20) tại 111,0 °C, trong khi BT còn rơi tiếp tới 74,5 °C. Hệ quả: mốc TP sai và bộ bù gas chạy sớm. Trên máy thật nhiễu có thể nhỏ hơn nên chưa chắc xảy ra; cần thử lại với nhiễu ±0,1 °C (S2) rồi mới kết luận mức độ.
- **F3. AUTO dùng ngưỡng DE/FCs trên HMI, không dùng mốc của hồ sơ.** DE chốt ở 160 (`$M20`), FCs ở 196 (`$M21`), trong khi hồ sơ là 155,1 và 194,0. Chưa rõ đây là chủ ý hay sót.
- **F4. Trần bù gas +10 % trước FCs.** Khi máy chậm hơn hồ sơ, firmware cộng tối đa `$M4`/`$M5` = 10 % rồi vẫn giảm gas nền theo hồ sơ (30 → 5 %) dù BT đang thấp hơn đích 15–20 °C. Sau FCs trần là 30 %. Đây là theo cài đặt, ghi lại để anh xem trần 10 % có đủ không.
- **Chạy đúng:** quét SD, đọc hồ sơ và mốc, tự bật gas và nhận lửa, tự nạp trong cửa sổ ±3 °C, ép bật trống + quạt khi BT > 80 °C, dự báo thời gian DE, bù gas theo hồ sơ, huỷ mẻ bằng STOP (tắt gas theo autoOff, trả quyền điều khiển).

## Phát hiện — HMI v27

- **H1. Nhãn "Gas turn-on temp (°C)" (màn 24, `$M9`) gây hiểu nhầm.** Đọc như nhiệt độ tuyệt đối nhưng thực chất là khoảng lùi. Chính bộ cài đặt giả định của mô phỏng đã bị đặt 150 vì nhãn này. Đề xuất: "Gas-on offset below charge (°C)" / "Lùi nhiệt bật gas (°C)".
- **H2. Bấm nút chế độ ở màn 2 không chuyển sang màn AUTO.** HMI vẫn ở bố cục MANUAL, chỉ nhãn đổi thành AUTO; muốn vào màn 3 phải qua Setup → Auto mode. Hành vi có từ bản gốc.
- **H3. Dấu khoá đè lên số nhiệt nạp** ở màn 2 khi ô bị khoá (dấu khoá gốc vẽ giữa ô, số cũng căn giữa).
- **H4. Net weight hiện 300,0 kg** trong khi phễu ảo có 30 kg. Chưa xác minh là lệch thang ×10 giữa firmware và HMI hay do mô phỏng gửi sai.
- **H5.** Số "100 %" đen trên thanh tiến trình đỏ đầy: đọc được nhưng tương phản thấp.
- **Chạy đúng:** Refresh và chọn hồ sơ, cột thống kê, đèn Valid, popup đổi chế độ, START ↔ STOP, đèn lửa, biểu đồ và thang RoR, ô mốc rang, bộ "Set vacuum" tự thay "Set airflow" khi hồ sơ bật chế độ áp suất, thanh dưới.

## Giới hạn của máy ảo (phải sửa trước khi rang lại)

- **S1. Mô hình áp suất quá yếu:** 100 % gió chỉ cho −115 Pa, trong khi máy thật đạt 100–110 Pa ở khoảng 40 % gió. Hồ sơ đặt 100–120 Pa nên firmware đẩy gió lên 100 % suốt mẻ, máy ảo mất nhiệt nhiều hơn máy thật và chậm dần.
- **S2. Nhiễu đầu dò ±0,3 °C** có thể lớn hơn thật.
- **S3.** Thất thoát lồng rỗng được chọn theo hướng an toàn nên sấy lồng chậm hơn máy thật.
- **S4.** Chưa mô phỏng làm nguội, cửa xả, cân nạp tự động.

## Đã lưu ở đâu

- Thư mục này: `anh\` (21 ảnh HMI theo thứ tự), `log-me-ao.csv` (mỗi giây: BT, ET, vách, gas, gió, relay, thanh ghi), `log-firmware.txt`, `bieu-do_me-ao-vs-ho-so.png`, `cong-cu\` (script so sánh, hệ số khớp, bản `sim_core.cpp` trước khi sửa).
- Repo firmware (chưa commit): `tools\fw_sim\sim_core.cpp` (mô hình nhiệt mới), `tools\fw_sim\fit_plant.py`, `tools\fw_sim\sdcard\1.csv`.
- `112_Quanly\mcp-dpa\emu\`: `emu_server.py` + `ec.py` (giữ mô phỏng sống, gửi lệnh chạm/đọc/chụp), `otl_emu.py` (tự nối lại Modbus TCP), `m_profile_30kg.json` (`$M9` = 20).
- `$M` của phiên này nằm ở khoá máy `rang-thu`, tách khỏi máy mô phỏng chính.

## Việc tiếp theo (tối)

1. Sửa S1 và S2 trong `sim_core.cpp`, dựng lại board ảo.
2. Rang lại trọn mẻ tới xả và làm nguội; xem F2 còn xảy ra không, đo lại độ bám hồ sơ.
3. Xác minh H4 (cân ×10).
4. Anh quyết: sửa F1 (kẹp `$M9`), F2 (thêm ngưỡng trễ TP), F3, và nhãn H1.

Cách chạy lại (đặt biến môi trường `OTL_EMU_PHIEN` = thư mục phiên cho cả hai lệnh):

```
python F:\Project\112_Quanly\mcp-dpa\emu\emu_server.py <thư mục phiên>      (để chạy nền)
python F:\Project\112_Quanly\mcp-dpa\emu\ec.py emu_start "{\"path\": \"...v27.dpa\", \"firmware\": true, \"state\": \"rang-thu\"}"
python ...\ec.py tap 862 526        (ô Loop. -> màn hồ sơ)   tap 912 42 (Refresh)   tap 652 80 (chọn hồ sơ 1)
python ...\ec.py tap 968 42         (về màn 2)   tap 84 26 (chế độ AUTO)   tap 513 360 (OK)   tap 952 50 (START)
```

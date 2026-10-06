# Biên bản thử nghiệm T-KPD — vị trí và kích thước bàn phím số

| | |
|---|---|
| Gói · bước nhật ký | AP0 · AP0.17 |
| Ngày thử | 04/10/2026 |
| Câu hỏi | Bàn phím số có đặt được vị trí và kích thước để không che BT, ET, đồng hồ mẻ không? |
| Đạt khi (sổ tay `00_HO-SO-CHUAN-BI.md` §5) | Bàn phím/popup không che BT, ET, đồng hồ mẻ; nếu không đặt được thì ghi phương án lặp số trong hộp |
| **Kết luận** | **✅ Khung bàn phím số đặt được bằng `KeyPadLeft/Top/Right/Bottom`; phím co giãn theo khung.** |
| Mức bằng chứng | E3 (HMIApp trên PC) |
| Nguồn → bản thử | v26 `7351ef51786ad029` → `OTL30A-T-KPD.dpa` `ce4b024002afc0d3`; bản dịch v26 để so |
| Môi trường | DIAScreen 1.8 · HMIApp `b13ad61ead3f9fec` · bộ nhớ `$M` riêng `v28-thu` |
| Lệnh | `chay_T.py KPD1 KPD2 KPD3 KPD4` |
| Viết biên bản | 04/10/2026, từ số đo đã lưu (`AP0_SO-DO-VA-KET-LUAN.md` §2.15); đã đối chiếu 4 file JSON và soi lại ảnh ghi "đã soi" |

## 1. Mục tiêu

R-NAV-07 cấm bàn phím số và popup phủ lên BT, ET, đồng hồ mẻ, chế độ, huy hiệu cảnh báo (S-10). Cần biết bàn phím số có dời được không. Nhân có bàn phím, phép thử kiểm lại bằng mô phỏng bốn phát hiện của AP0b.

## 2. Cách làm

- Ô nhập 6.1 của nhiệt nạp `$M23` trên màn 2 (phần tử 14). v26 để `KeyPadLeft/Top/Right/Bottom` = 0 và `TitleHeight` = 0. Bản thử đặt khung (60, 120)–(420, 560).
- Pha 1: mở bàn phím ở bản dịch v26 và ở bản thử, so vị trí.
- Pha 2–4: dùng bàn phím để nhập giá trị và tái hiện PH-12, PH-13, PH-14, PH-16.

## 3. Số đo

### Pha 1 — vị trí bàn phím

| Bản | Khung bàn phím | Mép trái vùng điểm đổi | Mép dưới vùng điểm đổi |
|---|---|---|---|
| v26, mặc định | x 258…768, y 100…497 | 256 | 499 |
| T-KPD | (60, 120)–(420, 560) | 60 | 559 |

Vùng điểm đổi trong `ket-qua_pha1.json` gồm cả ô nhập ở góc trên phải màn, nên mép phải 897 và mép trên 28 không phải của bàn phím.

Ảnh `to_ban-phim.png` (đã soi): bàn phím nằm đúng khung mới, phím co giãn theo. Chữ tiêu đề "Numeric Keypad" bị cắt vì `TitleHeight` còn bằng 0 (PH-31). Bàn phím tự hiện khoảng cho phép theo đơn vị hiển thị ("0.0 ~ 250.0"). Nhập quá giới hạn thì ra hộp "Error: Exceed the limit" [OK] và giá trị không đổi.

### Pha 2–4 — tái hiện phát hiện của AP0b

| Phát hiện | Thao tác | Số đo | Kết quả |
|---|---|---|---|
| PH-16 — cân đích `$M32` chỉ nhận 0…7.0 | Nhập 30 | `$M32` giữ 300; bị từ chối | Tái hiện |
| PH-14 — sửa mốc DE làm `$M4` về 0 | Sửa mốc DE ở màn 6 | `$M4` 30 → 0; `$M5` giữ 30 | Tái hiện |
| PH-13 — xoá hồ sơ luôn xoá tên ô 1 | Xoá hồ sơ ô 5 ở màn 8 (W40016 = 5) | `$M100` (tên ô 1) 16705, 16705 → 0, 0; `$M220` (tên ô 5) giữ 17733, 17733 | Tái hiện |
| PH-12 — cân coi thang ×10 trong khi firmware gửi ×100 | W40084 = 50, nhập cân đích 6.5 | `$M32` bị kẹp về 50; với W40084 = 500 thì nhận 65. Đèn cân thấp W40124 bật khi W40084 = 40; tắt khi 50, 300, 500 | Tái hiện |

Ô nhiệt nạp `$M23`: nhập 200 → 2000; nhập 300 → giữ 2000 (bị từ chối, giới hạn 250.0). Nhập 25.5 ngay sau đó, `$M23` vẫn 2000 — chưa rõ nguyên nhân (ghi PH-35).

## 4. Bằng chứng

- `T-KPD\ket-qua_pha1.json`, `ket-qua_pha2.json`, `ket-qua_pha3.json`, `ket-qua_pha4.json`
- `T-KPD\to_ban-phim.png` (đã soi), `to_pha2.png`, `to_pha3.png`, `1_T-KPD_ban-phim.png`, `1_v26_ban-phim.png`, `2_M32_nhap-30.png`, `2_man8_hop-xoa.png`, `4_can-tho-50.png`, `4_can-tho-500.png`

## 5. Kết luận

✅ R-NAV-07 làm được cho bàn phím số: đặt khung ở vùng không che BT, ET. Không cần phương án lặp số trong hộp. Popup xác nhận là màn phụ, vị trí do thiết kế đặt (xem `BB_T-SCRIM.md`).

## 6. Ảnh hưởng tới kế hoạch

- AP2: mọi ô nhập trên màn vận hành đặt `KeyPadLeft/Top/Right/Bottom` kèm `TitleHeight` (PH-31). Ca kiểm P23 chụp lại từng ô.
- PH-12, PH-13, PH-14, PH-16 nay có bằng chứng E3. Ba lỗi PH-12, 13, 14 có trong HMI đang chạy trên máy khách; chờ chủ máy quyết sửa ngay hay để v28.
- Không cần ĐNTĐ.

## 7. Giới hạn

- Chỉ thử một ô nhập (`$M23`) và một khung. Bàn phím chữ (ô tên hồ sơ) chưa thử.
- Lần nhập 25.5 không đổi giá trị: phép thử không tách được nguyên nhân (hộp báo lỗi của lần nhập trước còn mở, hay phím chấm). Không dùng lần nhập này để kết luận gì.

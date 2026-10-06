# AP4 bước 0 — Thiết kế bổ sung, đợt A (màn 5, 24, 25, 9, 30)

| | |
|---|---|
| Lệnh | L31 (05/10/2026): "Thiết kế bổ sung trước" — dựng mockup cho kiểu màn chưa có bố cục duyệt ở G1, bảng ánh xạ v26 → v28, danh sách ĐNTĐ; dừng cho chủ máy duyệt, chưa dựng `.dpa` |
| Công cụ | `thiet-ke\ap4\ve_ap4.py` — dùng lại bộ vẽ, token, thành phần của `v28_layout.py` (G1, chỉ import, không sửa). UI/UX Pro Max: lưới dày, nhãn luôn hiện, ô nhập trông là ô nhập, nhóm theo chủ đề — khớp hướng G1, không đổi token |
| Kiểm | `kiem_mockup.kiem` K1–K12 trên cả 9 mockup: **đạt**, chỉ một ngoại lệ đề nghị ABW-04 (§2) |
| Mockup | `thiet-ke\ap4\mockup\` — `A1_cai-dat-24`, `A2_cai-dat-25` (+ bản đang có mẻ), `A3_he-thong-9`, `A4_can-30`, EN + VI; tờ ghép `to_A_VI.png`, `to_A_EN.png` |
| Kiểm kê v26 | `thu-nghiem\AP4\kiem-ke_v26_20-man.txt` (20 màn, từng phần tử) |

## 1. Hiện trạng v26 của đợt A

| Màn | Kiểu v26 | Nội dung | Mockup G1 |
|---|---|---|---|
| 5 | màn phụ 960×600 | 6 ô (3 thời gian mở cửa, 3 trần bù gas) + Tài khoản, Đăng xuất, Back / Next / Exit | **Có** (03, lưới 3×2) |
| 24 | màn phụ 960×600 | 9 ô: nạp và gas, đốt khói và làm nguội, tách đá và trần gas | Không |
| 25 | màn phụ 960×600 | 5 ô (Modbus, đồng hồ nhiệt BT; 4 ô khoá B2) + 3 công tắc (`$M37`, `$M29` khoá B2; `$M47`) | Không |
| 9 | màn phụ 960×600 | 4 nút hệ thống Delta (loại 12: tài khoản, độ sáng, báo cáo, ngày giờ), nhật ký (→ 10), công tắc xả khay `$M53`, 2 ô cảm biến áp, nút dò PID gió (W40032), nút Cân (→ 30), Khoá (→ 15) | Không |
| 30 | màn phụ 960×600 | 7 ô cân `$M38…$M44` | Không |

Điều hướng v26: nút "Cài đặt" mở màn phụ 1 (macro `OPENSCREEN(1)`); màn 1 → 5 ("Settings", cấp 2); 5 ↔ 24 ↔ 25 lật trang (goto + `CloseScreen=1`); Exit → 9; 9 → 30, 15, 10; 30, 10 → 5.

## 2. Đề nghị bố cục (ĐNTĐ, chờ duyệt)

| ĐNTĐ | Nội dung | Phương án (A = Claude đề nghị) |
|---|---|---|
| 39 | Màn cài đặt dày (24, 25, 9, 30) | **A:** lưới thẻ 3×3 cùng cột với màn 5 (thẻ 326 × 132, khe 15 / 10). Mỗi thẻ: tiêu đề 16 đậm có đơn vị · giếng 116 × 56 số 32 đậm · "Dải cho phép" + dải · dòng khoá. Ô nhập 56 px theo ngoại lệ STYLEGUIDE §2 ("màn cài đặt dày ô nhập ≥ 56 / 10 px, mỗi chỗ một ABW") → **ABW-04**. B: giữ thẻ 3×2 của màn 5, tách mỗi màn 9 ô thành hai trang (thêm màn) |
| 40 | Lý do khoá trên màn cài đặt | **A:** như ĐNTĐ-16/29 — ẩn biển cấm Delta; ô khoá B2 thành ô hiển thị nền trắng, dòng dưới đổi "Cần quyền dịch vụ" → "Khoá khi đang có mẻ" (đèn đọc B2). Mockup `A2_…_dang-co-me` |
| 41 | Công tắc bật/tắt (25: `$M37`, `$M29`, `$M47`; 9: `$M53`) | **A:** nút 116 × 56: chấm đặc + "Bật" / vòng rỗng + "Tắt" (hình + chữ, không chỉ màu), bên phải 2 dòng nói hậu quả |
| 42 | Màn 9 — hệ thống | **A:** 5 thẻ nút mở chức năng (nút loại 12 của Delta giữ nguyên chức năng, chỉ đổi mặt), thẻ "Chế độ xả khay", 2 ô cảm biến áp (khoá B2), thẻ "Tự dò PID gió". Hàng tiêu đề: "Thông số" (→ 5), "Cân" (→ 30), "Khoá" (→ 15). Icon "độ sáng" chưa có trong bộ G1 — tạm dùng "thông tin"; đề nghị vẽ thêm icon `do-sang` (bộ icon đã đóng băng — cần duyệt) |
| 43 | **PH-84** — 6 ô cân `$M38…$M43` | Firmware 3.13 **không đọc** 6 ô này (chỉ `$M44` — ngưỡng còn lại tối thiểu để hút, 0,1 kg — `Program.h:2483`); việc cắt hút đã chuyển sang dif tự học. **A:** bỏ 6 ô khỏi v28 (mục xoá có lý do), màn 30 chỉ còn `$M44`, chừa chỗ cho các thông số hút liệu của màn 1 khi làm đợt E. B: giữ 6 ô, ghi "Firmware không dùng". C: giữ như v26 |
| 44 | Chữ mới (bảng §3) | Duyệt bảng chữ; các dòng MỚI chưa có trong NGU-NGHIA mục 5 |
| 45 | Điều hướng màn cài đặt | Xem §4 — chờ thí nghiệm E-NAV trên HMIApp |

## 3. Bảng chữ (VI · EN) — MỚI = chưa có trong NGU-NGHIA mục 5

| Ô | VI | EN | Nguồn |
|---|---|---|---|
| `$M10` | Dung sai nhiệt độ nạp (°C) | Charge temperature tolerance (°C) | NGU-NGHIA |
| `$M8` | Gas khi gia nhiệt chờ nạp (%) | Gas while heating to charge (%) | NGU-NGHIA |
| `$M9` | Độ giảm nhiệt để bật lại gas (°C) | Gas restart temperature drop (°C) | NGU-NGHIA |
| `$M7` | Nhiệt độ bật đốt khói (°C) | Afterburner on temperature (°C) | MỚI (nghĩa: NGU-NGHIA dòng 45, 379) |
| `$M27` | Đốt khói chạy thêm sau khi xả (s) | Afterburner run-on after drop (s) | NGU-NGHIA |
| `$M30` | Độ lệch bật làm nguội sớm (°C), 1 số lẻ | Early cooling offset (°C) | NGU-NGHIA (đổi ô sang 1 số lẻ) |
| `$M19` | Thời gian chạy tách đá (s) | Destoner run time (s) | MỚI |
| `$M26` | Bật tách đá trước khi hết giờ (s) | Destoner lead time (s) | MỚI (nghĩa: NGU-NGHIA dòng 46) |
| `$M28` | Trần gas (%) | Maximum gas limit (%) | MỚI |
| `$M6` | Thanh ghi đọc BT / ET | BT / ET read register | MỚI |
| `$M24` | Giá trị đặt đồng hồ BT (°C) | BT controller setpoint (°C) | MỚI — NGU-NGHIA: "chưa rõ đồng hồ dùng để làm gì" |
| `$M25` | Thanh ghi giá trị đặt BT | BT setpoint register | MỚI |
| `$M12`, `$M13` | Địa chỉ Modbus của PC · Tốc độ Modbus của PC (baud) | PC Modbus slave ID · PC Modbus baud rate | MỚI |
| `$M37` | Tự tắt gas khi xả / dừng — "Tắt gas lúc xả và lúc dừng chương trình" | Auto gas off at drop / stop | MỚI (nghĩa: NGU-NGHIA dòng 71) |
| `$M29` | Đầu đốt premix — "Không chờ tín hiệu lửa; trần gas tối đa 50 %" | Premix burner | MỚI (nghĩa: dòng 70, 349) |
| `$M47` | Điều áp hút (PID gió) — "Gió chạy theo áp hút đặt (Pa)" | Vacuum pressure control | MỚI (nghĩa: dòng 68) |
| `$M53` | Chế độ xả khay — "Tự động xả khay sau làm nguội" | Tray discharge mode | NGU-NGHIA (LBL-001…004) |
| `$M49`, `$M50` | Giới hạn dưới / trên cảm biến áp (Pa) | Pressure sensor lower / upper limit (Pa) | NGU-NGHIA |
| W40032 | Tự dò PID gió — "Bắt đầu dò" | Air PID auto-tuning — "Start tuning" | MỚI |
| loại 12 | Tài khoản · Độ sáng màn hình · Báo cáo panel · Ngày và giờ · Nhật ký rang | Accounts · Screen brightness · Panel report · Date and time · Roast log | MỚI |
| `$M44` | Còn lại tối thiểu để hút (kg), 1 số lẻ | Min. weight left to load (kg) | MỚI (nghĩa: `Program.h:2483`) |
| `$M38…$M43` | Ngưỡng cân cao / vừa / thấp · Dung sai cân cao / vừa / thấp | Scale threshold / tolerance high / medium / low | MỚI — firmware không đọc (ĐNTĐ-43) |
| khoá B2 | Khoá khi đang có mẻ | Locked while a batch runs | MỚI (nghĩa NGU-NGHIA dòng 159: "Đang có mẻ") |

## 4. Điều hướng (ĐNTĐ-45) — cần thí nghiệm trước khi đề nghị

Mockup G1 (màn 5) vẽ màn cài đặt có đủ thanh điều hướng + dock, còn v26 mở các màn này dạng màn phụ đè lên màn 2. Hai cách dựng:
1. Màn phụ cao 514 px ở (0, 0) — thanh dưới của màn 2 lộ ra và vẫn chạm được (nếu Delta cho phép) → không phải chép 10 nút dock / điều hướng sang 5 màn.
2. Màn chính đầy đủ — chép dock + điều hướng sang từng màn (mỗi bản sao là một mục "thêm phần tử" của danh sách cho phép).

Thí nghiệm E-NAV (HMIApp, `thu-nghiem\AP4\thi_nghiem_enav.py`, bản sao AP3b, E3): màn phụ 5 đặt 1024 × 514 ở (0, 0), mở từ màn 2.
- ✅ Thanh dưới của màn 2 lộ ra và **chạm được**: ô "Nạp liệu" ghi W40007 0 → 1 → 0 khi màn phụ đang mở.
- ❌ Chạm "Cảnh báo" của màn 2: màn nền đổi sang 23 (W40022 = 23) nhưng **màn phụ 5 vẫn đè lên** — nút điều hướng của màn nền không đóng màn phụ.
- Hệ quả: cách 1 dùng được cho dock; nút điều hướng cần thêm cách đóng màn phụ.

Thí nghiệm E-NAV2 (`thi_nghiem_enav2.py`, lệnh L32 "thử thêm rồi quyết"): nút "Cảnh báo" của màn nền mang macro Before Execute
`CLOSESUBSCREEN 5` (cách ghi trong skill dopsoft-dpa `buttons.md`; `CloseScreen=1` không đóng được màn phụ) →
✅ màn phụ 5 đóng, màn nền sang 23 (W40022 = 23), ảnh trùng khít ảnh màn 23 chuẩn; ✅ dock vẫn chạm được (W40007 0 → 1 → 0).

**Quyết (L32, Claude theo lệnh "thử thêm rồi quyết"):** cách 1 — màn 5, 24, 25, 9, 30 giữ là màn phụ, đặt 1024 × 514 ở (0, 0);
thanh dưới (điều hướng + dock) là của màn nền, không chép. Mọi nút chuyển màn của thanh điều hướng ở các màn nền mang macro Before Execute
`CLOSESUBSCREEN` cho các màn phụ cài đặt (mục cho phép mới khi dựng). Lệch so với mockup G1: ô "Cài đặt" ở thanh dưới **không tô sáng**
trên màn cài đặt (nút thuộc màn nền) — vị trí đã rõ ở tiêu đề "Cài đặt · …" → **ABW-05**.

## 5. Còn lại của AP4 (thiết kế đợt sau)

Đợt B (hồ sơ 6/12/13 có mockup 04; màn 19 so sánh mẻ chưa có) · đợt C (10 nhật ký đồ thị chưa có; 23 có mockup 06) · đợt D (popup: 8/11/16 theo mockup 05; 17/18/20/14 chưa có; 15 màn khoá chưa có) · đợt E (màn 1).

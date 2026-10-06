# Báo cáo vòng sửa cổng G3 — Màn vận hành chung (AP3)

| | |
|---|---|
| Lệnh | L29 "làm tiếp" (05/10/2026). Chủ máy chọn "Cho sửa rồi kiểm lại"; duyệt ĐNTĐ-29…35 (A), ĐNTĐ-36, ĐNTĐ-37 (phương án đề nghị) |
| Bản kiểm | `OTL-30A-AI-1005-v28-AP3b.dpa` `020bed7bda3fb06d`, dựng lại từ v26 `7351ef51786ad029` bằng `_script\ui_g3.py` (1174 thao tác). Bản lượt 1 `…-AP3.dpa` `71e424c0f22fa247` giữ nguyên |
| Hồ sơ | Rev 9 (`script\sua_rev9.py`, tự kiểm 7/7, 65 yêu cầu giữ nguyên). Bản Rev 8 ở `luu-tru\Rev8\` |
| Mốc thư viện | `trang-thai.json → moc_goc.thu_vien_G3b` (11 file, cả 11 đổi so với G3). Bản trước: `luu-tru\truoc-L29\`. B0: ĐẠT |
| Bằng chứng | `thu-nghiem\AP3\G3b\` (lượt kiểm lại) · `G3_lan1\` (lượt 1) · `G3s\` (thí nghiệm T-L29…T-L29c, log) |
| Mức bằng chứng | E3 — HMIApp + board ảo trên PC. Chưa nạp panel, chưa nạp board |

## 1. Kết luận

**Ba lỗi của cổng G3 đã sửa xong và kiểm lại đạt: P06, P10, P23 (bàn phím số).** Chỉ còn một mục không đạt, đã biết từ lượt 1: màn phụ "Cài đặt" (màn 1 cũ) che BT, chip, nút chế độ (PH-74). Mục này làm lại ở AP4 đợt E.

| Bộ kiểm | Lượt 1 (G3) | Vòng sửa (bản cuối) |
|---|---|---|
| `test_ap3 tinh` | 13 đạt / 1 lỗi | **14 / 0** (9 ghi nhận) |
| `test_ap3 hmi` | 39 / 8 | **46 / 1** (PH-74) |
| `test_ap3 board` | 19 / 1 | **21 / 0** (4 chờ FW-02) |
| `test_v28 het` (thư viện) | 230 · 18 · 11 · 100 | **255/255 · 18/18 · 11/11 · 100/100** |
| Bộ gác gói AP3 | 0 · 0 · 237 đổi · 2 nợ | 0 chức năng · 0 kiểu · 270 đổi được phép · 2 nợ (AP4) |

Đề nghị (Claude): **đóng cổng G3**. PH-74 là nợ của AP4 đợt E, như đã ghi ở báo cáo G3.

## 2. Đã sửa

| ĐNTĐ | Làm gì | Kiểm |
|---|---|---|
| 29 | START giữ khoá B3 của v26 nhưng ẩn biển cấm Delta (MOD-07c). Icon khoá 24 px giữa nút (đèn đọc B3). Dòng lý do ở chỗ dòng hậu quả: "Chưa nạp hồ sơ" (B15) / "Cửa xả đang mở" (B16); B3 = B15 hoặc B16 trên toàn miền đặc tả | P10 tĩnh đạt; ảnh 02, 04 EN/VI |
| 30 + 34 | Tay đảo, Quạt làm nguội giữ khoá B6, ẩn biển cấm (DOCK-03). Khi B6 = 1: một dải chung che phần nhãn hai ô, ghi "Bộ điều khiển đang khoá" / "Locked by controller"; icon và chấm trạng thái vẫn thấy | P10; ảnh 15 EN/VI |
| 31 + 36 | Đo trên HMIApp: Delta vẽ **vuông** khung 10.2 có viền phần tử, bất kể `antialiasing` / `EnableCustomRadius` (phương án A ban đầu không sửa được). `Kit.khoi` dựng khung có viền thành hai lớp: ngoài tô màu viền, trong lùi 1 px | P06: 180 hộp, góc ít màu nhất 8 (bo 8 ≥ 10, bo 6 ≥ 8) |
| 37 | Đồ thị 9.1 vẽ hộp vuông kín, trùng hộp thẻ thì phủ mất góc bo (PH-81): đồ thị lùi 3 px, viền lấy màu thẻ | P06; CUR-01 (con trỏ) vẫn đạt |
| 32 | Khung bàn phím số 6 ô nhập: (110, 100)–(620, 463), `TitleHeight` 34. Thanh tiêu đề cộng thêm dưới khung nên tổng tới y 497, trong vùng đồ thị | P23: 6/6 bàn phím không che BT, ET, đồng hồ mẻ, chế độ; nhập đúng giá trị |
| 33 | (a) "Hồ sơ lỗi" đỏ ở ô hồ sơ khi đang có mẻ tự động mà W40119 ≠ 1 (B17). (c) Chấm mốc TP (B18 = W40070 ≠ 0), Xả (B19 = W40083 ≠ 0). (b) "Mẻ x/y" chờ FW-02. (d) giữ một thang. (f) huy hiệu ở AP4 | KB10 đạt (B17 = 1); ảnh 13, 16 |
| 35 | Nhãn "Áp hút" dùng Arial Narrow đậm (chuỗi Latin-1, như "Vacuum") | Khe tới "Hồ sơ" 2 → 12 px (K5) |

Năm coil B15…B19 chỉ để hiển thị: firmware đọc B1–B20 nhưng chỉ dùng coil 1–6 (`Define.h:918-923`).

## 3. Thư viện đổi (có ca đúng + ca phá trong `test_v28`, nhóm `don_vi_l29`)

- `ui_kit_v28`: `khoi` hai lớp; `lop` kéo lớp ngoài theo; `nen_duoi_ds` đo lề tới mép lớp ngoài.
- `mau_macro_c5` + `ui_macro28`: khối B15…B19, đặc tả C5-nen thêm 5 coil và đầu vào W40070 (bảng chân trị ×2, trần 3 triệu).
- `ui_guard2`: luật che PH-61 miễn đúng một trường hợp (đèn đọc **chính** coil khoá của nút bị che, State 0 trong suốt, không chữ). 3 ca phá chứng minh vẫn chặn: đèn đọc coil khác, State 0 có ảnh, đổi coil khoá. Luật dải 40 px đồ thị xét lớp trong theo hộp lớp ngoài.
- `ui_parts_v28`: đồ thị lùi 3 px. `ui_g3`, `test_ap3`: bản AP3b. `che_do_ve`: xếp chế độ vẽ bằng vạch chia trục (viền đồ thị không còn). Hai danh sách JSON: 5 coil, MOD-07c, DOCK-03, KPD-01, nhãn START.

## 4. Phát hiện mới

| PH | Mức | Nội dung | Xử lý |
|---|---|---|---|
| PH-81 | trung bình | Đồ thị 9.1 `BorderColor` 0, trùng hộp thẻ: phủ vuông góc bo | Đã sửa — ĐNTĐ-37 |
| PH-82 | cao | Delta vẽ vuông khung có viền. Kết luận T1 ở AP0 ("bo 16 px chạy được") chỉ đúng cho khung không viền. Kèm: bàn phím số không tự đóng khi đổi màn; `TitleHeight` cộng thêm dưới khung | Đã sửa — ĐNTĐ-36 |
| PH-83 | thấp | Ca KB6 của bộ kiểm board chạm [+] gas ngay khi W40015 vừa về 0, lúc màn chưa vẽ lại khoá. Đạt 2/3 lần trên cùng bản (lần hỏng: `G3s\ket-qua_board_l29c_lan1.json`) | Mở — sửa bộ kiểm khi có lệnh |

## 5. Giới hạn

- E3 trên PC. Hai lớp khung, khung bàn phím, Arial Narrow cho "Áp hút" chưa soi trên panel thật (AP0-P).
- Bàn phím số chỉ đặt cho màn 2; các màn AP4 đặt ở AP4.
- Chưa làm: PH-74 (AP4 đợt E), PH-75/76 (lint, bộ gác phát hành), PH-78 (ô "Cài" 1 chữ số lẻ), PH-79 (chú thích `test_v28`), PH-83.
- Không nạp, không commit.

## 6. Cần anh quyết

1. Đóng cổng G3 (Claude đề nghị đóng; PH-74 chuyển AP4).
2. Lệnh kế tiếp: "làm AP4" hay việc khác.

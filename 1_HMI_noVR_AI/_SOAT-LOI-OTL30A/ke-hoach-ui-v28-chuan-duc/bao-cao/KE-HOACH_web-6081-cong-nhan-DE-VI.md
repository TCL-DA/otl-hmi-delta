# Kế hoạch nâng cấp giao diện web 6081 — đơn giản cho công nhân người Đức và người Việt

Rev 1 · 09/10/2026 · trạng thái: **CHỜ CHỦ MÁY DUYỆT** (chưa sửa file web nào)
Phạm vi: web `112_Quanly\noVNC` (`ui.html`, `panel_web.py`, báo cáo Excel) của máy OTL-30A. Không đổi firmware.
Màn panel nhúng (noVNC) **giữ nguyên quyền bấm** — khách rang qua web hằng ngày (chốt 08/10).
Gắn với kế hoạch tài khoản `DE-XUAT_quan-ly-tai-khoan_chuan-EU.md` (R0…R5, VH): kế hoạch này **không thay** gói nào ở đó, chỉ thêm các gói W.

---

## 1. Mục tiêu

1. Công nhân **lần đầu đứng máy**, tiếng Việt hoặc tiếng Đức, không ai kèm, làm được 4 việc trong ≤ 2 phút và không chạm nhầm:
   chạy mẻ AUTO đã chọn sẵn · biết máy đang ở bước nào, còn bao lâu · hiểu một cảnh báo và biết làm gì · lấy báo cáo ca.
2. Mọi chữ trên web có **3 ngôn ngữ: Tiếng Việt, Deutsch, English**, chọn theo người (sau R3) hoặc theo máy (trước R3).
3. Không chậm thao tác hơn bản hiện tại, không bớt quyền web (chốt 08/10: "đã có mật khẩu thì web toàn quyền").

## 2. Hiện trạng đo được (09/10/2026, ảnh chủ máy gửi + đọc `ui.html` 483 dòng)

| # | Hiện trạng | Hệ quả với công nhân |
|---|---|---|
| H1 | Chỉ tiếng Việt, chữ viết cứng trong mã (`<html lang="vi">`), không có từ điển | Thợ Đức không đọc được gì ngoài số |
| H2 | Màn panel nhúng toàn tiếng Anh (Manual roast, Charge, Drum drop, Tray door…) | Thợ Việt lẫn Đức đều phải học thuộc nhãn tiếng Anh |
| H3 | Chữ 11–15 px (chip 11 px, nút 13 px) | Dưới 16 px tối thiểu; đứng cách 60 cm đọc không nổi |
| H4 | Nút 40–44 px, thẻ đỉnh 7 chip số dày đặc | Dưới ô chạm 15 mm của VDI/VDE 3850 cho màn đặt cạnh máy |
| H5 | Nền tối | Xưởng sáng: nền tối chói, kém đọc (ISO 9241-303 khuyên phân cực dương nơi sáng) |
| H6 | Từ chuyên môn không giải thích: RoR, Artisan, .alog, "Xin quyền / Trả quyền" | Thợ không biết bấm gì, sợ bấm |
| H7 | Huy hiệu "Sự kiện 10" không nói là lỗi gì, phải làm gì | Cảnh báo bị bỏ qua |
| H8 | Không có màn riêng theo vai trò: thợ thấy y hệt Master | Trái yêu cầu gói VH (công nhân không đọc được thông số) |

## 3. Cơ sở chuẩn

| Chuẩn | Dùng cho |
|---|---|
| **Quy định Máy (EU) 2023/1230** Phụ lục III §1.7.1 (thay Chỉ thị 2006/42/EC Phụ lục I §1.7.1 từ 20/01/2027) | Chữ thông tin và cảnh báo trên máy phải bằng **ngôn ngữ chính thức của nước dùng máy**, ưu tiên ký hiệu dễ hiểu → máy bán Đức **bắt buộc có tiếng Đức** |
| EN ISO 9241-110 (nguyên tắc tương tác), -112 (trình bày), -125 (hiển thị), -161 (phần tử giao diện), -171 (khả năng tiếp cận) | Tự mô tả, đúng mong đợi, chịu lỗi, nhất quán |
| EN ISO 9241-303 | Phân cực dương (nền sáng) nơi sáng, cỡ chữ theo góc nhìn |
| VDI/VDE 3850 Blatt 3 | Ô chạm ≥ 15 mm, khe ≥ 3 mm cho màn cảm ứng của máy |
| EN 60073 + EN 60204-1 §10 | Mã màu kèm chữ / hình, không chỉ dùng màu |
| EN 62682 | Cảnh báo: nguyên nhân · hậu quả · việc phải làm; ưu tiên rõ |
| ISO 7010 / ISO 3864-2 | Biển hình an toàn thay chữ khi được |
| EN IEC 82079-1 | Chữ hướng dẫn ngắn, một ý một câu, thuật ngữ cố định |
| WCAG 2.2 mức AA (= EN 301 549 §9) | Tương phản 4,5:1, bàn phím, nhãn cho nút chỉ có hình |
| GDPR + luật Đức BetrVG §87(1) Nr. 6 | Ghi thao tác **theo từng người** là dữ liệu cá nhân; ở Đức công cụ theo dõi nhân viên cần **hội đồng công nhân (Betriebsrat) đồng ý** |

Gợi ý của skill UI/UX Pro Max (chạy 09/10): kiểu "Data-Dense Dashboard", màu xám-xanh công nghiệp (#334155, nhấn #059669, lỗi #DC2626), font **Be Vietnam Pro + Noto Sans**.
**Chỗ lệch có chủ ý:** màn công nhân KHÔNG dày số liệu (mật độ thấp, một việc một màn) vì người dùng là thợ đứng máy, không phải người phân tích; màn Master giữ kiểu dày số liệu. Font Noto Sans đã dùng trên HMI v28 → dùng chung để web và panel giống nhau.

## 4. Người dùng và tình huống

| Vai | Ngôn ngữ | Thiết bị | Cần |
|---|---|---|---|
| Công nhân Việt | VI | máy tính bảng cạnh máy, PC xưởng | chạy AUTO, theo dõi, xử lý cảnh báo, báo cáo ca |
| Công nhân Đức (Werker) | DE | như trên | như trên, **không được thấy chữ tiếng Việt / Anh lạ** |
| Master / chủ xưởng | VI hoặc DE | PC văn phòng, điện thoại | mọi thứ: rang tay, hồ sơ, so sánh mẻ, Excel, Artisan |
| Kỹ thuật OTL | VI / EN | từ xa | chẩn đoán, nhật ký lỗi |

## 5. Nguyên tắc thiết kế (rút từ chuẩn + skill)

1. **Một màn một việc.** Công nhân có màn chủ "Mẻ đang chạy"; thêm việc thì sang màn khác, không chồng bảng.
2. **Hình + chữ, không chữ tắt.** Mọi nút có biểu tượng và nhãn; bỏ "RoR", "DE", ".alog" khỏi màn công nhân, thay bằng lời thường.
3. **Chữ to, ô to.** Thân chữ ≥ 18 px, số chính 40–64 px (số dạng bảng). Ô chạm ≥ 15 mm tại máy (≈ 88 px CSS trên tablet 10" 1280×800), ≥ 48 px trên PC; khe ≥ 12 px.
4. **Nền sáng mặc định**, nền tối là tuỳ chọn cho văn phòng; tương phản ≥ 4,5:1, đo cả hai nền.
5. **Màu luôn kèm hình + chữ** (EN 60073): xanh + ✓ "Bình thường / Normal", vàng + ▲ "Chú ý / Achtung", đỏ + ⬣ "Dừng / Stopp".
6. **Cảnh báo theo EN 62682:** dòng 1 chuyện gì · dòng 2 hậu quả · dòng 3 việc phải làm + nút "Đã hiểu / Verstanden".
7. **Thuật ngữ khoá theo bảng thuật ngữ** (§7) — không dịch tuỳ hứng từng chỗ.
8. **Chữ tiếng Đức dài hơn ~35 %:** bố cục co giãn, xuống dòng chứ không cắt chữ; thử bằng giả bản dịch +40 %.
9. **Không ảnh động trang trí**; chuyển màn ≤ 200 ms; tôn trọng "giảm chuyển động".
10. **Thao tác nguy hiểm giữ 1 giây** (đã có trên panel) — web dùng cùng kiểu, không thêm hộp hỏi lại.

## 6. Bố cục đề xuất

### 6.1 Màn công nhân "Mẻ đang chạy" (tablet tại máy, nền sáng)

```
┌──────────────────────────────────────────────────────────────────────────┐
│ [logo] OTL-30A     ● Máy sẵn sàng           Anna K. · Werker   [DE ▾]    │  ← thanh trạng thái 1 dòng
├──────────────────────────────────────────────────────────────────────────┤
│  Hồ sơ 15 · "Vừa 14:06"                     ┌───────────────────────────┐│
│                                             │  RÖSTEN · 06:12           ││
│  ①──②──③──●④────⑤                          │  Schritt 4 von 5          ││
│  Làm nóng  Nạp  Sấy  Phát triển  Xả        │  noch ca. 05:40           ││
│                                             └───────────────────────────┘│
│  ▲ Achtung: Bohnentemperatur steigt zu langsam.                          │
│    Folge: Röstung dauert länger.  Tun: nichts – Maschine regelt nach.    │
│                                              [ Verstanden ]              │
├──────────────────────────────────────────────────────────────────────────┤
│ [ ▶ Charge starten ]  [ ⏏ Notentleeren (1 s halten) ]  [ ☰ Mehr ]       │  ← tối đa 3 nút to
└──────────────────────────────────────────────────────────────────────────┘
```
- Gói VH bật (`opMode = 1`): **không có số nhiệt, không đồ thị, không thông số hồ sơ** — chỉ tên hồ sơ, bước, thời gian còn lại.
- Gói VH chưa bật: hiện thêm BT/ET cỡ 48 px dưới vòng tiến độ.

### 6.2 Màn Master
Giữ bố cục hiện tại (panel nhúng + chip số + thanh dưới), sửa: nền sáng tuỳ chọn, chữ ≥ 16 px, chip có nhãn đầy đủ, thanh dưới ≤ 5 mục ("Mẻ", "Báo cáo", "Thẻ nhớ", "Sự kiện", "Thêm…" — Artisan + Cài đặt vào "Thêm").

### 6.3 Chọn ngôn ngữ
Nút chữ "Tiếng Việt · Deutsch · English" (không dùng cờ: cờ là quốc gia, không phải ngôn ngữ). Trước R3: nhớ theo máy/trình duyệt. Sau R3: theo tài khoản, đăng nhập là đổi.
Số và ngày theo ngôn ngữ: DE `185,0 °C · 09.10.2026 14:06` · VI `185,0 °C · 09/10/2026 14:06` · EN `185.0 °C · 2026-10-09 14:06`.

### 6.4 Màn panel nhúng (tiếng Anh)
Web không dịch được chữ vẽ trong ảnh VNC. Hai bước: (a) gói W1 thêm nút "? Erklärung / Giải thích" mở bảng nhãn panel ↔ nghĩa VI/DE bên cạnh; (b) bản HMI có tiếng Đức là việc của HMI (Delta có nhiều ngôn ngữ, v28 đang dùng en/vi) — ghi vào hồ sơ v28, ngoài phạm vi kế hoạch này.

## 7. Bảng thuật ngữ khoá (bản nháp — cần người Đức rang cà phê duyệt)

| EN trên panel | Tiếng Việt (web) | Deutsch (web) | Ghi chú |
|---|---|---|---|
| Charge (nạp hạt) | Nạp hạt | Bohnen einfüllen | ⚠ tiếng Đức "Charge" = **mẻ**. Không dùng chữ "Charge" để nói nạp hạt trên bản DE |
| Batch | Mẻ | Charge | |
| Turning point (TP) | Điểm lật | Wendepunkt | |
| Dry end (DE) | Hết sấy | Trocknungsende | |
| First crack start (FCs) | Nổ lần 1 | 1. Crack | |
| Development | Phát triển | Entwicklung | |
| Drop | Xả hạt | Entleeren | |
| Cooling | Làm nguội | Kühlen | |
| Bean temp. (BT) | Nhiệt hạt | Bohnentemperatur | |
| Env. temp. (ET) | Nhiệt khí | Abluft-/Umgebungstemperatur | chọn 1, khoá |
| Rate of rise (RoR) | Tốc độ tăng nhiệt | Temperaturanstieg | Master mới thấy |
| Profile | Hồ sơ rang | Röstprofil | |
| Preheat | Làm nóng | Vorheizen | |
| Gas / Air / Drum | Gas / Gió / Trống | Gas / Luft / Trommel | |
| Afterburner | Buồng đốt khói | Nachbrenner | |
| Emergency drop | Xả khẩn | Notentleerung | |
| Acknowledge | Đã hiểu | Verstanden / Quittieren | Quittieren = chuẩn công nghiệp Đức |

## 8. Bảng yêu cầu (mã · tiêu chí · cách kiểm)

| Mã | Yêu cầu | Tiêu chí đạt | Cách kiểm |
|---|---|---|---|
| WEB-01 | Mọi chữ lấy từ từ điển `i18n/{vi,de,en}.json` | quét mã: 0 chuỗi tiếng Việt / Anh viết cứng trong `ui.html` | script quét chuỗi |
| WEB-02 | Đủ 3 ngôn ngữ | 100 % khoá có đủ vi/de/en; thiếu → bản dựng báo lỗi | kiểm tự động khi dựng |
| WEB-03 | Chữ Đức dài không vỡ bố cục | giả bản dịch +40 %: 0 chữ bị cắt / chồng ở 1280×800 và 375 px | Chrome headless chụp + so sánh |
| WEB-04 | Số / ngày theo ngôn ngữ | DE dấu phẩy thập phân, ngày `dd.mm.yyyy` | kiểm đơn vị |
| WEB-05 | Cỡ chữ | thân ≥ 18 px màn công nhân, ≥ 16 px mọi nơi | đo CSS tính toán |
| WEB-06 | Ô chạm | ≥ 15 mm màn công nhân trên tablet, ≥ 48 px PC, khe ≥ 12 px | đo hộp phần tử |
| WEB-07 | Tương phản | ≥ 4,5:1 chữ, ≥ 3:1 hình; cả nền sáng và tối | axe-core |
| WEB-08 | Màu không đứng một mình | mọi trạng thái có hình + chữ | soát tay theo danh sách |
| WEB-09 | Cảnh báo 3 dòng | 100 % mã cảnh báo đang bắn (`stt_ma.json`) có chuyện gì / hậu quả / việc làm, đủ 3 ngôn ngữ | đối chiếu bảng mã |
| WEB-10 | Màn công nhân theo vai | vai Công nhân mở web → vào thẳng "Mẻ đang chạy"; khi `opMode = 1`, API không trả số nhiệt / thông số hồ sơ | gọi API bằng tài khoản công nhân |
| WEB-11 | Bàn phím + trình đọc màn | Tab đi đúng thứ tự, nút chỉ có hình có `aria-label` | thử tay |
| WEB-12 | Không chậm hơn | bấm → phản hồi ≤ 100 ms; tải màn ≤ 1 s trên mạng xưởng | đo |
| WEB-13 | Báo cáo theo ngôn ngữ | Excel ca / mẻ / lỗi: tiêu đề cột, tên bước theo ngôn ngữ người tải | mở file 3 ngôn ngữ |
| WEB-14 | Giữ quyền rang qua web | panel nhúng bấm được như cũ với tài khoản điều khiển | chạy lại bộ kiểm `kiem` 24/24 |

## 9. Gói phát hành — gói nào xong cũng bán được

Luật chung: lắp lên máy đã giao bằng cập nhật web (không đụng firmware/HMI), có cờ bật/tắt, giữ dữ liệu mẻ cũ, có ghi chú phát hành VI/DE.

| Gói | Tên thương mại | Gồm | Khách được gì | Dựa vào | Công | Tuần đề xuất |
|---|---|---|---|---|---|---|
| **W1** | Web Hai Ngôn Ngữ / Zweisprachige Bedienung | khung i18n + từ điển VI/DE/EN, thuật ngữ khoá, số/ngày theo ngôn ngữ, nền sáng, chữ ≥ 16 px, nhãn đầy đủ, bảng giải thích nhãn panel, cảnh báo 3 dòng (WEB-01…09, 11, 12, 14) | **bán được cho máy ở Đức** (đáp ứng §1.7.1 phần web); thợ Việt đọc dễ hơn | R0 | 6 | 46–48 |
| **W2** | Màn Công Nhân / Werker-Ansicht | màn "Mẻ đang chạy" §6.1, vào thẳng theo vai, 3 nút to, tablet chế độ toàn màn (PWA) (WEB-05, 06, 10) | thợ mới tự chạy AUTO sau 1 buổi | W1 + VH (ẩn số khi `opMode = 1`) | 4 | 51–52 (cùng VH) |
| **W3** | Báo Cáo Ca Song Ngữ / Schichtbericht | Excel ca + mẻ + lỗi theo ngôn ngữ người tải, tên người theo tài khoản (WEB-13) | chủ xưởng Đức đọc báo cáo không cần dịch | W1; tên người cần R3 | 3 | 2–3/2027 |
| **W4** | Hướng Dẫn Trên Màn / Hilfe am Bildschirm | trợ giúp theo màn, hướng dẫn lần đầu 4 bước, mã QR tới manual VI/DE, biển ISO 7010 | giảm gọi điện hỏi OTL | W1 | 3 | 4–5/2027 |
| | | | | | **16** | |

Công tính theo một người 50 % (≈ 2,5 người-ngày/tuần, như kế hoạch tài khoản). W1 chen sau R0 (R0 bán tuần 45) và trước VH; nếu làm W1 thì VH lùi ~2 tuần — **cần chủ máy chọn thứ tự** (Q-W1).

**Gói tối thiểu theo thị trường**

| Thị trường | Tối thiểu |
|---|---|
| VN / ngoài EU | không bắt buộc; W1 + W2 nếu khách dùng web cho thợ |
| Đức / nước nói tiếng Đức | **W1** (cùng bản HMI có tiếng Đức) |
| Khách muốn công nhân chỉ chạy AUTO, không thấy công thức | VH + W2 |

## 10. Kiểm và nghiệm thu

1. Tự động: quét chuỗi (WEB-01/02), giả bản dịch +40 % (WEB-03), axe-core (WEB-07), đo ô chạm / cỡ chữ (WEB-05/06), bộ `kiem` hiện có (WEB-14).
2. Thử với người dùng thật (ISO 9241-11): **5 thợ Việt + 5 người nói tiếng Đức**, mỗi người 4 nhiệm vụ ở §1, không hướng dẫn.
   Đạt khi: ≥ 90 % nhiệm vụ xong không trợ giúp · không có chạm nhầm nút nguy hiểm · điểm SUS ≥ 80.
3. Bản tiếng Đức do **người bản ngữ có nghề rang** duyệt hết từ điển trước khi phát hành (Q-W2).
4. Ghi chú phát hành + mục manual VI/DE cho mỗi gói.

## 11. Rủi ro (FMEA rút gọn)

| Rủi ro | Hậu quả | Chặn |
|---|---|---|
| Dịch sai chữ an toàn / cảnh báo | thợ làm sai lúc lỗi | thuật ngữ khoá + người bản ngữ duyệt + ký hiệu ISO 7010 kèm chữ |
| "Charge" bị hiểu là "mẻ" trên bản DE | bấm nhầm nạp hạt | §7: bản DE không dùng chữ Charge cho nạp |
| Chữ Đức dài làm tràn nút | che nút khác, chạm nhầm | WEB-03 trong bộ kiểm tự động |
| Ghi thao tác theo người ở Đức không có sự đồng ý của Betriebsrat | khách vi phạm luật lao động Đức | manual ghi rõ; tuỳ chọn tắt tên người, chỉ ghi vai (Q-W4) |
| Màn panel nhúng vẫn tiếng Anh | thợ Đức vẫn gặp chữ Anh khi bấm panel | bảng giải thích nhãn (W1) + HMI tiếng Đức (việc riêng v28) |
| Màn công nhân lộ số khi VH chưa bật | trái yêu cầu giữ bí mật công thức | W2 chỉ phát hành cùng VH; API chặn số phía máy chủ, không chỉ giấu bằng CSS |

## 12. Việc chờ chủ máy quyết

- **Q-W1** Thứ tự: W1 trước VH (VH lùi ~2 tuần) hay VH trước, W1 sau?
- **Q-W2** Ai duyệt tiếng Đức: khách Đức, người quen trong nghề, hay thuê dịch vụ dịch kỹ thuật?
- **Q-W3** Có giữ tiếng Anh làm ngôn ngữ thứ ba không (dịch vụ OTL, khách nước khác)? Đề xuất: có.
- **Q-W4** Ở máy bán Đức: ghi thao tác theo **tên người** hay chỉ theo **vai** (công nhân / master) cho tới khi khách có đồng ý của Betriebsrat?
- **Q-W5** Thiết bị tại máy: tablet loại nào, kích thước bao nhiêu (để chốt cỡ ô 15 mm ra px)?
- **Q-W6** Nền mặc định: sáng cho mọi máy (đề xuất) hay theo giờ / theo thiết bị?

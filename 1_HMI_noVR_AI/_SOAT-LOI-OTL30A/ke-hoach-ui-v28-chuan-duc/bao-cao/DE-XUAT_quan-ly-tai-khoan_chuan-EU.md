# Kế hoạch an ninh truy cập và quản lý tài khoản — máy rang OTL-30A (HMI Delta DOP-110WS)

| Mục | Nội dung |
|---|---|
| Bản | **Rev 15 — 08/10/2026** (Rev 1–14 cùng ngày ở `luu-tru/tai-khoan-rev1…14/`) |
| Trạng thái | Đề xuất chờ duyệt — **chưa sửa file .dpa, firmware, web hay mạng nào** |
| Ràng buộc (chủ máy 08/10) | **Không thêm phần cứng** (không STB, không công tắc chìa, không rơ le, không switch), **không sửa bản vẽ EPLAN**, **không có Codex** — mọi biện pháp bằng phần mềm, firmware, cấu hình, quy trình. **Rang qua web 6081 (màn panel nhúng) là cách dùng chính của cả chủ lẫn thợ — phải giữ; đã đăng nhập bằng mật khẩu thì web toàn quyền** |
| Phạm vi | Máy OTL-30A: board STM32, HMI Delta DOP-110WS (v28, đo trên AP4I và panel thật 08/10), cổng web 6081 / noVNC, mọi đường nối ra ngoài |
| Khung | IEC 62443-3-2 (rủi ro) → 62443-3-3 / 4-2 (yêu cầu) / 4-1 (phát triển) → Quy định Máy (EU) 2023/1230 + CRA (EU) 2024/2847 |

## 0. Tóm tắt cho người duyệt

- **Hiện trạng:** 5 / 1 780 phần tử HMI có cấp quyền; VNC, eRemote mật khẩu mặc định và **đang mở trên panel thật**; cổng web chạy trên máy kỹ thuật Windows 10 hết hỗ trợ, noVNC mở cho cả LAN, web chưa chống lệnh giả.
- **Phát hiện nặng nhất (H26):** vùng nhớ HMI mà board đọc thông số **trùng hệt** vùng mở ra mạng qua Modbus TCP 502 → **máy nào tới được cổng 502 cũng đổi được thông số bảo vệ của board** (giới hạn gas `$M28`, thời gian làm nguội `$M22`…), vượt mọi cấp quyền HMI.
- **Hướng giải (không phần cứng):**
  1. **Thu hẹp vùng Modbus TCP** chỉ còn đúng những ô web cần → máy lạ gửi Modbus thô không còn chạm tới thông số board; ô "chế độ dịch vụ" đặt ngoài vùng Modbus → chỉ mở được bằng **bấm màn panel** (tại máy hoặc qua web đã đăng nhập).
  2. **Chốt chặn trong firmware board:** giới hạn cứng trong mã, chỉ nhận đổi thông số bảo vệ khi có phiên dịch vụ + máy an toàn, ép làm nguội sau xả, cắt gas khi báo cháy — áp cho mọi nguồn lệnh.
  3. Đổi mật khẩu, tắt dịch vụ, web có đăng nhập + chống lệnh giả, panel chỉ cắm thẳng vào cổng web (tách mạng **không cần switch**).
  3b. **Rang qua web: đã đăng nhập = toàn quyền** (quyết định chủ máy, §5.14) — chủ và thợ làm mọi thứ như tại panel, kể cả cài đặt và chế độ dịch vụ. **Nút "Khoá web" tại máy** (nút Lock có sẵn, đổi nghĩa): khoá → web chỉ xem, người tại máy vẫn dùng panel bình thường; chỉ mở được tại máy; giữ trạng thái khi mất điện. Thêm những thứ **không bớt quyền**: mỗi người một tài khoản + mật khẩu chắc (chưa đăng nhập thì không thấy gì); quyền bấm do máy chủ cấp, mật khẩu VNC không lộ; một người điều khiển mỗi lúc; còi + dải chữ **5 s trước** lệnh khởi động; mất kết nối giữa mẻ → không tăng gas + còi.
  4. Tài khoản theo người, thao tác nhanh, nhật ký chống sửa, hồ sơ CRA.
- **Cái giá của "không phần cứng":** chống cháy chỉ còn nhờ **phần mềm board** (không có lớp cứng dự phòng) → rủi ro cháy sau biện pháp ở **vùng B** (khách ký), không xuống A. **Bán EU từ 20/01/2027** cần hồ sơ an toàn máy chứng minh chống cháy (bộ đốt EN 298 có sẵn + đánh giá chốt chặn firmware) — **phải hỏi chuyên gia CE trước khi bán EU** (Q14).
- **Phát hành 7 gói, gói nào xong bán được ngay:** R0 Bảo mật cơ bản + web rang theo người (tuần 45/2026) → **VH Master / Công nhân — ẩn công thức rang** (yêu cầu khách, tuần 51/2026) → R1 Chốt chặn board + chế độ dịch vụ + an toàn điều khiển từ xa (tuần 5/2027) → R2 Cổng web an toàn (tuần 7) → R3 Tài khoản (tuần 13) → R4 Thao tác thông minh (tuần 15) → R5 Truy vết và tuân thủ EU (tuần 22, trước hạn CRA 11/12/2027). **≈ 77 người-ngày**, một người làm 50 % thời gian, **không vật tư bắt buộc**.
- **Đã chốt hết câu hỏi (08/10)** trừ việc chủ máy tạo tài khoản thử trong DIAScreen (Q12) và duyệt tên gói (Q8). Máy **đã có CE** → không thuê chuyên gia, chỉ **cập nhật hồ sơ kỹ thuật CE** cho phần điều khiển từ xa.

Lịch sử: Rev 1 = 52 · Rev 2 ≈ 67 · Rev 3 ≈ 73 · Rev 4 ≈ 77 · Rev 5 ≈ 81 · Rev 6–8 ≈ 83 (chấm theo lối "kỹ sư châu Âu khó tính"). **Rev 10:** giữ rang qua web cho chủ và thợ (§5.14). **Rev 11:** chủ máy chốt *"đã có mật khẩu thì web toàn quyền"* → bỏ cổng "Cho phép từ xa" bắt buộc (thành tuỳ chọn theo máy), web mở được chế độ dịch vụ; ghi rõ cái giá ở R-18 và Q14. **Rev 15:** chủ máy trả lời Q1–Q14, Q17 — bộ đốt có EN 298; biên cứng = cài đặt hiện tại; máy đã có CE; 3 cấp người dùng; PIN không mua gì; khách giữ Quản trị, OTL giữ bảo trì; 10 người / máy; PC có sẵn Windows; không thuê kiểm xâm nhập; còi 5 s chỉ lệnh khởi động. **Rev 14:** chủ máy trả lời: **VH làm trước R1**; công nhân nhập kg **trong dải Master đặt**, được chỉnh **số mẻ cả ca** và **nạp tay ↔ tự động**; **Q15 chốt: rớt mạng > 60 s → rang tiếp + chuông**. **Rev 13:** yêu cầu khách **Master / Công nhân** — thêm §5.15 + gói VH (PIN công nhân, web chỉ tiến độ, 30 hồ sơ, dựng trên v28). **Rev 12:** chủ máy chốt **nút Khoá web tại máy** (nút Lock có sẵn): khoá → web chỉ xem, chỉ khoá web, chỉ mở tại máy, giữ trạng thái khi mất điện → R-18 về B. **Rev 9:** áp ràng buộc không phần cứng / không EPLAN / không Codex; thêm phát hiện H26 (vùng Modbus trùng) và thiết kế lại trụ cột an toàn: thu hẹp vùng TCP + chế độ dịch vụ tại panel + chốt chặn firmware; tách mạng bằng cáp thẳng; soát mã bằng công cụ + chủ máy.

---

## 1. Mục tiêu, vai trò, ranh giới, giả định

**Mục tiêu đo được:**
- M1 — Mọi thay đổi lên máy gắn được với **một người** hoặc **một thiết bị đã cho phép**.
- M2 — Không thông số kỹ thuật / bảo vệ nào đổi được **từ mạng**; chỉ đổi được bằng **chạm tại panel** trong phiên dịch vụ + máy an toàn.
- M3 — Xuất xưởng không còn mật khẩu mặc định / dịch vụ thừa.
- M4 — Đăng nhập không bao giờ cản việc đưa máy về trạng thái an toàn.
- M5 — Có bằng chứng (nhật ký, phiên bản) cho hồ sơ Quy định Máy và CRA.
- M6 — Mọi biện pháp **không cần thêm phần cứng**, lắp được lên máy đã giao bằng cập nhật phần mềm.

**Vai trò:** OTL = nhà sản xuất máy và tích hợp hệ thống máy; khách = chủ tài sản (ký rủi ro còn lại, quản mạng xưởng, quản người dùng); Delta = nhà cung cấp panel / DIAScreen.

**Hệ thống đang xét:** board + thiết bị RS485 + HMI + PC cổng web (cả màn cạnh máy). Ngoài ranh giới: mạng xưởng, Internet, máy người dùng.

**Giả định phải xác nhận:**
- G1 — Bộ đốt có bộ điều khiển rời giám sát lửa (board chỉ đọc tín hiệu lửa CH1), đạt EN 298 → Q1.
- G2 — Dừng khẩn cấp là mạch cứng có sẵn.
- G3 — Khách không đặt máy ra Internet.
- G4 — Lệnh điều khiển từ web chỉ phát từ màn cạnh máy (khớp web hiện tại).
- G5 — Panel chỉ nối mạng qua **một cáp thẳng** tới PC cổng (như hiện nay ở xưởng); không cắm panel vào mạng xưởng.

## 2. Hiện trạng đo được (08/10/2026)

| # | Mục | Đo | Đánh giá |
|---|---|---|---|
| H1 | Cấp quyền phần tử | 5 / 1 780 phần tử có `Level > 0`; 33 ô nhập cài đặt cấp 0 | ❌ |
| H2 | HMIApp thực thi cấp quyền (T-ACC-00) | nút cấp 2 bị chặn **im lặng**; nút cấp 1 → hộp Login Delta | ✅ / ⚠ |
| H3 | Cài đặt an ninh project | `CyberSecurity=0`, `FirstLogin=0`, `PasswordPolicy=0`, `EnableLoginFailCheck=0`, không tự đăng xuất | ❌ |
| H4 | Nhật ký thao tác | `LogEnable=1` nhưng mọi người là "Default user"; ngày dạng tháng/ngày | ⚠ |
| H5 | eRemote | mật khẩu **12345678**, cổng 12348 **mở trên panel thật** | ❌ |
| H6 | VNC panel | mật khẩu **12345678**, 5900 + 5800 **mở trên panel thật**, không TLS — VNC cho **chạm từ xa** | ❌ |
| H7 | Cổng nạp project 12346 | mở trên panel thật | ⚠ |
| H8 | CODESYS / macro con | mật khẩu mặc định (không dùng) | ⚠ |
| H9 | Modbus TCP 502 | mở `$0…$1023` + `$M0…`, không xác thực | ❌ |
| H10 | Cổng Artisan (UART4 board) | ghi được thanh ghi khi `PC_CONTROL` bật (người dùng bật) | ⚠ |
| H11 | Nạp firmware | không ký, STM32F103 không khởi động an toàn, **chưa bật khoá đọc flash (RDP)** | ⚠ |
| H12 | Board — chân vào | CH2…CH6 trống (không dùng — ràng buộc không phần cứng) | ℹ |
| H13 | Board — khoá theo trạng thái | có "Locked by controller"; kế hoạch chế độ vận hành W40126–129 (chưa nạp) | ✅ |
| H14 | Thời gian chờ lửa | firmware chờ CH1 tối đa 60 s (premix 65 s) rồi cắt gas | ⚠ |
| H15 | Web — đăng nhập | `bao_ve.py` có sẵn nhưng **chưa bật** | ⚠ |
| H16 | Web — nguồn lệnh | **không kiểm Origin / Referer** → CSRF | ❌ |
| H17 | Báo cáo "hành vi thợ" | bật, theo mẻ; có tài khoản sẽ thành theo người | ⚠ |
| H18 | PC cổng hiện tại | **Windows 10 Home hết hỗ trợ**; máy kỹ thuật dùng chung (TIA, VMware) | ❌ |
| H19 | Cổng nghe trên PC đó | **0.0.0.0:6080 noVNC**, 6081, SMB 445/139, 135, 80, 102, 902/912 | ❌ |
| H20 | `CyberSecurity=1` (T-ACC-02) | DIAScreen **chặn biên dịch** khi mật khẩu VNC mặc định | ✅ cổng chặn phát hành |
| H21 | `LevelPrompt=1` | chỉ chồng ổ khoá vàng, không mở hộp đăng nhập | ⚠ không dùng |
| H22 | Hộp Login Delta (T-ACC-01) | bắt buộc tên; "Security Login" = chỉ mật khẩu; 12345678 bị từ chối | ✅ |
| H23 | Khối điều khiển hệ thống (W40057) | ghi cấp quyền qua đây không tác dụng | ✅ giữ, cấm bật |
| H24 | Lua `account.*` | `Add/Login` lỗi trên HMIApp; **`GetPassword` trả mật khẩu rõ** | ⚠ |
| H25 | Đường mạng laptop ↔ panel | nhiều card 169.254 → cần route riêng | ℹ |
| **H26** | **Vùng nhớ board đọc = vùng mạng ghi được** | bảng Modbus nối tiếp (board đọc) và Modbus TCP (mạng) của HMI **giống hệt**: thanh ghi 1…1024 → `$0…$1023`, 2001… → `$M0…`. Board đọc thông số từ `$M` (vd `maxGasSet` ở thanh ghi 2028 = `$M28`, `coolTimer` = `$M22`) | ❌ **nặng nhất** — mạng đổi được thông số bảo vệ |
| H27 | Lớp chạm phủ ẩn / hiện (T-ACC-09) | lớp hiện → chặn + mở màn 15; lớp ẩn → **chạm xuyên** xuống nút dưới | ✅ dùng được |
| H28 | Ghi `$1200` qua Modbus TCP | ngoại lệ 2 (ngoài vùng mở) | ✅ ô ngoài vùng TCP thì mạng không ghi được |
| **H29** | **Rang qua web 6081** | khung giữa web là màn panel thật qua noVNC (cổng 6080 `panel.html`); **cả chủ lẫn thợ thường xuyên rang từ máy văn phòng** (chủ máy 08/10); `cho_bam.txt` = `tat-ca` → **mọi máy trong mạng xưởng bấm được** như đứng tại panel (Start batch, Gas command, Charge, Drop, Settings, PC control…) | ⚠ tính năng chính — giữ, làm an toàn |
| **H30** | **Quyền "chỉ xem" chỉ là cờ trên trình duyệt** | `panel.html` cho bấm nếu địa chỉ có `?dk=1` → ai gõ `http://<PC>:6080/panel.html?dk=1` cũng bấm được, bất kể `cho_bam.txt` | ❌ |
| **H31** | **Mật khẩu VNC trong mã trang** | `panel.html` dòng 28, 35: `password: '12345678'` — ai xem mã nguồn trang cũng thấy | ❌ |

## 3. Đánh giá rủi ro (IEC 62443-3-2)

### 3.1 Thang và ma trận tra

| Mức | Khả năng (L) | Hậu quả (I) |
|---|---|---|
| 1 | Cần có mặt tại máy (chạm panel / mở tủ / thay cáp) + kiến thức | Mất dữ liệu / làm lại mẻ |
| 2 | Cần vào được mạng máy (chiếm PC cổng) hoặc biết hệ Delta | Hỏng mẻ, dừng ≤ 1 ca, lộ dữ liệu không nhạy cảm |
| 3 | Công cụ phổ biến từ mạng xưởng (quét cổng, mật khẩu mặc định) | Hỏng thiết bị, dừng > 1 ca, vi phạm GDPR |
| 4 | Tự động / không cần kỹ năng khi máy nối mạng | **Cháy lồng / buồng đốt / khay, nguy cơ thương tích** |

| I \ L | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| 1 | A | A | A | B |
| 2 | A | A | B | B |
| 3 | A | B | C | C |
| 4 | **B** | C | C | C |

A chấp nhận · B chỉ chấp nhận khi biện pháp đã kiểm + chủ tài sản ký · C không chấp nhận. **Không có lớp cứng** (ràng buộc Rev 9) nên hậu quả "cháy" chỉ hạ được bằng cách làm cho **mọi đường dẫn tới cháy đều phải có mặt tại máy** (L = 1) → tối đa xuống **B**, không xuống A.

### 3.2 Vùng và đường nối

```
   [Z5 Internet / OTL từ xa] --C7 (VPN do khách quản, mặc định TẮT)---------+
   [Z4 Mạng xưởng] --C4 (HTTPS 6081, CHỈ XEM)------------------------------+--> [Z3 PC cổng web + màn cạnh máy]
                                                                                  |  C2 CÁP THẲNG (không switch):
                                                                                  |  Modbus TCP — CHỈ vùng web cần; VNC CHỈ qua cổng web (có đăng nhập, cấp quyền phía máy chủ)
   [Z7 Laptop bảo trì] --C3 (rút cáp C2, cắm laptop vào panel — có mặt tại máy)--> [Z2 HMI DOP-110WS]
   [USB thẻ nhớ] --C5------------------------------------------------------------> [Z2]
                                                                                  |  C1 RS485 Modbus RTU — board đọc TOÀN BỘ $ / $M
   [Z6 PC Artisan] --C8 (UART4, PC_CONTROL do người bật)-------------------------> [Z1 Board STM32 + thiết bị RS485]
   [Bộ nạp SWD] --C6 (trong tủ)---------------------------------------------------> [Z1]
   [Bộ đốt (có sẵn) + E-stop] ---- mạch cứng có sẵn, ngoài phạm vi phần mềm (G1, G2)
```

Điểm mấu chốt: **C2 (mạng) chỉ thấy một phần bộ nhớ HMI, C1 (board) thấy toàn bộ.** Ô "chế độ dịch vụ" và thông số bảo vệ nằm ở phần mạng không thấy.

### 3.3 Tác nhân đe doạ

| Mã | Tác nhân | Năng lực | Đường vào |
|---|---|---|---|
| TA1 | Thợ tò mò / bất cẩn | thấp, có mặt | màn HMI, USB |
| TA2 | Nhân viên bất mãn | trung bình, biết mật khẩu chung | HMI, mạng xưởng, laptop |
| TA3 | Mã độc trong mạng xưởng | tự động, quét cổng, mật khẩu mặc định | C4; C2 nếu chiếm PC cổng |
| TA4 | Kẻ tấn công Internet | cao, chỉ khi máy lộ ra ngoài | C7, cấu hình sai |
| TA5 | Chuỗi cung ứng | project / firmware giả, USB nhiễm | C3, C5, C6 |

### 3.4 Sổ rủi ro

| Mã | Kịch bản | Trước | Biện pháp (gói) | Sau R0 | Sau R0 + R1 |
|---|---|---|---|---|---|
| R-01 | Mã độc / người lạ trong mạng xưởng mở `panel.html?dk=1` hoặc dò VNC 12345678 → bấm màn panel → tăng gas / tắt làm nguội | 3,4 **C** | VNC chỉ tới được qua cổng web; quyền bấm cấp phía máy chủ theo tài khoản; mật khẩu VNC không lộ (R0) | 2,4 **C** (chiếm được tài khoản web vẫn bấm được) | 2,3 **B** (chốt chặn: bấm gì cũng không gây cháy) |
| R-02 | Ghi Modbus 502 → **đổi thông số bảo vệ board** (H26) | 3,4 **C** | thu hẹp vùng TCP (R0); chốt chặn firmware (R1) | 2,3 B (mạng chỉ còn ô vận hành) | 2,3 **B** |
| R-03 | Người trong LAN mở noVNC 6080 | 3,4 **C** | noVNC chỉ 127.0.0.1 + đăng nhập (R0) | 2,4 **C** (chiếm PC cổng vẫn ra lệnh vận hành được) | 2,3 **B** (chốt chặn: lệnh vận hành không dẫn tới cháy) |
| R-04 | Thợ đổi thông số kỹ thuật / bảo vệ trên HMI | 3,3 **C** | chế độ dịch vụ tại panel + đăng nhập cấp 5 + máy an toàn (R1) | 3,3 C | 1,3 A |
| R-05 | Dùng chung mật khẩu → nhật ký vô nghĩa | 4,2 B | tài khoản cá nhân (R3) | 4,2 B | 4,2 B → **A sau R3** |
| R-06 | PC cổng hết hỗ trợ bị nhiễm → bàn đạp vào C2 | 3,4 **C** | cấu hình cứng PC cổng (R2); vùng TCP hẹp (R0); chốt chặn (R1) | 2,4 **C** | 2,3 **B** → 1,3 A sau R2 |
| R-07 | Nạp project HMI giả qua 12346 / USB | 2,3 B | mật khẩu nạp, cấm tải ngược (R0) | 1,3 A | 1,3 A |
| R-08 | Nạp firmware giả qua SWD | 1,4 **B** | RDP + khoá ghi, kiểm phiên bản (R1, R5) | 1,4 B | 1,4 **B — rủi ro còn lại, khách ký** |
| R-09 | Sửa / xoá nhật ký che sự cố | 2,3 B | chuỗi băm + neo (R5) | 2,3 B | 2,3 B → A sau R5 |
| R-10 | Khoá tài khoản giữa mẻ | 2,4 **C** | an toàn ở cấp 0; khoá không cắt phiên (R3) | — (chưa có tài khoản) | — → A sau R3 |
| R-11 | Báo cáo theo người dùng sai mục đích | 3,2 B | tắt mặc định, ẩn danh, DPIA (R3, R5) | 3,2 B | 3,2 B → A sau R3 |
| R-12 | Truy cập từ xa OTL bị lạm dụng | 2,4 **C** | VPN khách bật có hạn; thông số bảo vệ cần chạm tại panel (R1, R2) | 2,4 C | 1,3 A |
| R-13 | Trang độc trên PC gửi lệnh tới 6081 (CSRF) | 3,4 **C** | kiểm Origin + mã chống CSRF + đăng nhập (R0) | 2,3 B | 2,3 **B** |
| R-14 | Laptop bảo trì (rút cáp, cắm vào panel) ghi 502 | 2,4 **C** | cần có mặt + vùng TCP hẹp + chốt chặn | 1,3 A | 1,3 A |
| R-15 | Ai nạp được project có Lua đọc mọi mật khẩu (H24) | 2,3 B | cấm tải ngược + mật khẩu nạp; project chỉ ở kho OTL (R0) | 1,3 A | 1,3 A |
| R-16 | Phiên dịch vụ bỏ ngỏ | 3,3 **C** | board tự đóng sau 15 phút, cấm bắt đầu mẻ khi đang mở (R1) | — | 1,3 A |
| R-17 | **Lỗi trong chốt chặn firmware** → không có lớp cứng dự phòng → cháy | — | giới hạn cứng trong mã, thử ATK-14 (board ảo + máy thật), soát mã bằng công cụ, kiểm thử biên (R1) | — | 1,4 **B — rủi ro còn lại, khách ký** |
| R-18 | **Khởi động từ xa khi có người ở máy** (người văn phòng bấm Start batch / bật lửa / Charge / mixer lúc có người đang ở phễu, cửa lồng, khay) → thương tích | 3,4 **C** | **nút Khoá web tại máy** (người làm việc ở phễu / lồng / khay bấm khoá trước — quy trình); còi + dải chữ 5 s trước lệnh khởi động; dải "Đang điều khiển từ xa: tên" trên HMI; dừng tại máy luôn thắng (R0, R1) | 2,4 C (có nút khoá nhưng chưa có còi báo trước) | 1,4 **B — khách ký** (phụ thuộc người tại máy nhớ bấm khoá; còi 5 s là lớp thứ hai) |
| R-19 | Người đăng nhập web mở **chế độ dịch vụ** / đổi thông số bảo vệ từ văn phòng | — | **được phép** theo quyết định toàn quyền; giới hạn cứng G-1 + điều kiện máy an toàn + nhật ký 5 năm (R1, R5) | — | 2,3 B (đổi được trong biên G-1, có dấu vết) |
| R-20 | Hai người cùng điều khiển (thợ tại máy + chủ ở văn phòng, hoặc hai máy văn phòng) → lệnh chồng nhau | 3,2 B | máy chủ chỉ cấp quyền bấm cho **một** phiên từ xa; HMI hiện ai đang điều khiển; nhật ký ghi người giữ quyền (R0, R1) | 2,2 A | 2,2 A |
| R-21 | Mất mạng giữa mẻ khi người văn phòng đang lái | 3,3 **C** | nhịp sống của phiên điều khiển → board: mất quá N s → không cho tăng gas, còi gọi người, quá 60 s không ai nhận → **rang tiếp theo hồ sơ, chuông + chữ "Mất kết nối web" trên panel** (Q15 đã chốt) (R1) | 3,3 C | 2,2 A |

**Kết luận:**
- **Chỉ R0:** máy **không nối mạng xưởng** (panel + PC cổng đứng riêng) bán được, rủi ro còn lại B; máy **nối mạng xưởng** còn **C** (R-01 nếu VNC còn điều khiển, R-03, R-06) → cần R1.
- **R0 + R1:** còn **B** (khách ký): R-01, R-02, R-03, R-06, R-08, R-13, R-17, R-19. Sau R2 / R3 / R5 hạ thêm R-05, R-06, R-09, R-11.
- **R-18 (khởi động từ xa khi có người ở máy)** về **B** nhờ **nút Khoá web tại máy** + còi 5 s — nhưng phụ thuộc người tại máy nhớ bấm khoá → ghi quy trình vào manual + phiếu bàn giao để khách ký; bán EU xem Q14.
- Vì không có lớp cứng, **R-08 và R-17 ở B vĩnh viễn** trong kế hoạch này — đây là cái giá của ràng buộc "không phần cứng", ghi rõ trong hồ sơ giao khách.

### 3.5 Mức mục tiêu (SL-T) và khả năng thực (SL-C)

| Vùng | FR | SL-T | SL-C | Biện pháp bù | Kết quả |
|---|---|---|---|---|---|
| Z1 Board | FR1 xác thực | 2 | 0 | board chỉ nhận đổi thông số bảo vệ khi có **phiên dịch vụ** đến từ ô **ngoài vùng mạng** (chỉ chạm tại panel tạo được) | **đạt nhờ bù** |
| Z1 | FR2 kiểm soát dùng | 2 | 1 | chốt chặn firmware + máy an toàn + cấm bắt đầu mẻ khi phiên dịch vụ mở | đạt nhờ bù |
| Z1 | FR3 toàn vẹn | 2 | 0 | RDP + khoá ghi, kiểm phiên bản lúc chạy | **KHÔNG đạt** — R-08 rủi ro còn lại |
| Z2 HMI | FR1 | 2 | 1–2 (đo nốt GĐ0) | tài khoản, khoá sai, `CyberSecurity=1` | đạt nếu GĐ0 xác nhận; không → phương án B §5.4 (FR1 = 1) |
| Z2 | FR2 | 2 | 2 | ma trận quyền + lớp chạm phủ | đạt |
| Z2 | FR3 | 2 | 1 | mật khẩu nạp, cấm tải ngược, mã băm | đạt nhờ bù |
| Z2 | FR4 | 1 | 0–1 | VNC tắt / chỉ xem | đạt nhờ bù |
| Z2 | FR5 hạn chế luồng | 2 | 0 → **2** | **vùng Modbus TCP thu hẹp** (cấu hình panel — đo T-ACC-15) + panel chỉ cáp thẳng tới PC cổng | đạt — **điều kiện lắp đặt bắt buộc** |
| Z3 PC cổng | FR1–7 | 2 | 0–1 → 2 sau R2 | cấu hình cứng §5.6 | đạt sau R2 |

### 3.6 Chốt chặn an toàn trong firmware board (thay lớp cứng)

Không thêm phần cứng nên **board là lớp bảo vệ cuối**. Chốt chặn phải giữ được **dù HMI / mạng gửi lệnh gì**:

| Mã | Chốt chặn | Cách làm trong firmware | Chống kịch bản |
|---|---|---|---|
| G-1 | **Giới hạn cứng trong mã** cho mọi thông số bảo vệ | hằng số biên dịch: giới hạn gas tối đa không vượt X %, ngưỡng báo cháy không nâng quá Y °C, thời gian làm nguội tối thiểu không dưới Z s; giá trị đọc từ HMI ngoài biên → **bỏ, giữ giá trị cũ, báo mã** | ghi `$M28 = 100`, `$M22 = 0` qua mạng (H26) |
| G-2 | **Bản sao thông số trong board** | board giữ bản thông số bảo vệ đang dùng; chỉ chép giá trị mới từ HMI khi **phiên dịch vụ mở + máy an toàn**; ngoài phiên → giá trị HMI đổi cũng bỏ qua (có sẵn cơ chế `_R_CP` để so) | đổi thông số lúc đang rang |
| G-3 | **Phiên dịch vụ chỉ mở từ panel** | cờ phiên ở ô `$` **ngoài vùng Modbus TCP** (vd `$1100`, T-ACC-15), chỉ nút chạm tại panel (cấp ≥ 5) ghi được; board tự đóng sau 15 phút; **cấm bắt đầu mẻ** khi phiên mở | giả phiên dịch vụ từ mạng; bỏ ngỏ phiên |
| G-4 | **Ép làm nguội sau xả** | sau Drop, quạt + mixer làm nguội chạy tối thiểu Z s (G-1) — lệnh tắt từ HMI / mạng trong thời gian này bị bỏ | tắt làm nguội → cháy khay |
| G-5 | **Báo cháy thắng mọi lệnh** | mã 401–430 → gas = 0, khoá mở gas lại trong N s dù có lệnh; chỉ người tại panel xác nhận mới mở lại | tăng gas khi đang quá nhiệt |
| G-6 | **Thời gian chờ lửa** là hằng số trong mã (đã có, H14) | không cho sửa từ HMI | kéo dài thời gian xả gas chưa cháy |
| G-7 | **Đường Artisan (UART4)** không bao giờ được ghi thông số bảo vệ / mở phiên dịch vụ | lọc theo địa chỉ ở lớp Modbus slave của board | ghi qua Artisan khi `PC_CONTROL` bật |
| G-8 | **Mất liên lạc HMI khi đang rang** → giữ an toàn | nếu không đọc được HMI quá T s: giữ gas không tăng, giữ làm nguội; (đo hành vi hiện tại trước) | chiếm / ngắt HMI để kẹt lệnh |

- Chốt chặn **không phải chức năng an toàn có cấp PL** (firmware thường, không chứng nhận) → không thay được hồ sơ an toàn máy. Với EU: bộ đốt EN 298 có sẵn (Q1) lo phần lửa; chống cháy hạt / khay **chỉ có chốt chặn firmware** → phải hỏi chuyên gia CE có đủ không (Q14).
- Kiểm: ATK-05, 06, 14 (board ảo) + ATK-14 trên máy thật có giám sát, bình chữa cháy sẵn.

## 4. Cơ sở chuẩn

| Văn bản | Bắt buộc từ | Đòi gì ở đây |
|---|---|---|
| Quy định Máy (EU) 2023/1230 | **20/01/2027** | chống làm hỏng / can thiệp, bằng chứng can thiệp, nhật ký phiên bản phần mềm an toàn 5 năm |
| CRA (EU) 2024/2847 | báo cáo **11/09/2026** · toàn bộ **11/12/2027** | đánh giá rủi ro có tài liệu, an toàn mặc định, kiểm soát truy cập, nhật ký, cập nhật bảo mật, SBOM, thời gian hỗ trợ, quy trình lỗ hổng |
| IEC 62443-3-2 / 3-3 / 4-1 / 4-2 / 2-4 | chuẩn hài hoà để chứng minh | §3, yêu cầu CR / SR, phát triển an toàn, dịch vụ từ xa |
| EN ISO 12100, EN 60204-1, EN ISO 13849-1, EN ISO 13850, EN 746-2, EN 298 | theo QĐ Máy | chọn chế độ có khoá (ở đây: khoá bằng đăng nhập + chạm tại panel); dừng luôn dùng được; HMI không là chức năng an toàn |
| EN ISO 9241-110 / -11, VDI 3850 | thực hành | thao tác (§5.13) |
| BSI IT-Grundschutz ORP.4 | thực hành Đức | tài khoản cá nhân, quyền tối thiểu |
| GDPR, BetrVG §87, Data Act (EU) 2023/2854 | đang hiệu lực | dữ liệu người lao động, quyền dữ liệu máy của khách |

## 5. Thiết kế

### 5.1 Vai trò và quyền

| Vai trò | Cấp Delta | Phiên dịch vụ | Được làm |
|---|---|---|---|
| Chưa đăng nhập | 0 | — | xem; **Dừng, tắt gas, xả, làm nguội, xác nhận cảnh báo an toàn** |
| Thợ rang | 1 | — | bắt đầu mẻ, Charge / Drop, chỉnh gas / gió / trống trong giới hạn, chọn hồ sơ, ghi chú mẻ |
| **Công nhân** (chế độ VH) | 1 + PIN | — | **chỉ rang auto** theo "Hồ sơ số N" Master cho phép; **không thấy** đồ thị, BT / ET / RoR, gas / gió / trống, mốc, nội dung hồ sơ; vẫn bấm Xả khẩn, Tắt lửa, Sấy lồng, Làm nguội, Tắt chuông (§5.15) |
| Trưởng ca | 3 | — | sửa / lưu / xoá hồ sơ, chế độ xả khay, xuất dữ liệu, xoá đồ thị / nhật ký mẻ |
| Kỹ thuật | 5 | **cần** (bấm màn panel — tại máy hoặc qua web đã đăng nhập) | thời gian cửa, PID, cân, cảm biến, mixer, Preheat |
| Kỹ thuật — nhóm bảo vệ | 5 | **cần** + máy an toàn | giới hạn gas, giới hạn ET / BT, ngưỡng báo sớm, thời gian làm nguội — trong biên cứng G-1 |
| Quản trị (khách) | 8 | — | tài khoản, mật khẩu, mạng, xuất nhật ký |
| OTL — siêu mật khẩu | 10 | — | nạp / tải project; riêng từng máy, niêm phong |

### 5.2 Chế độ DỊCH VỤ tại panel (thay công tắc chìa)

- Người cấp ≥ 5 đăng nhập **tại panel** → chạm "Vào chế độ dịch vụ" → nút ghi cờ phiên vào ô **ngoài vùng Modbus TCP** (G-3) → board đọc qua RS485, mở phiên **15 phút** nếu máy an toàn (gas tắt, không mẻ, BT dưới ngưỡng).
- Mạng không giả được: ô cờ không nằm trong vùng TCP (đo H28: ghi ngoài vùng → ngoại lệ 2).
- **Bấm qua web (§5.14) = bấm màn panel** → theo quyết định "web toàn quyền", người đã đăng nhập web **mở được chế độ dịch vụ** từ văn phòng. Cái chặn được là **Modbus thô từ máy lạ** (không qua web, không đăng nhập) — vì ô cờ nằm ngoài vùng TCP. Nếu máy bật tuỳ chọn W-4 (máy EU), nút dịch vụ chỉ hiện cho người tại máy.
- Trong phiên: board nhận thông số kỹ thuật / bảo vệ (trong biên G-1); **không cho bắt đầu mẻ**; hết 15 phút hoặc chạm "Thoát dịch vụ" → đóng; mỗi lần mở / đóng / từ chối → mã sự kiện.
- **Kiểm tra bắt buộc (GĐ0):** soát toàn bộ macro + phần tử để **không có đường nào chép từ ô trong vùng TCP sang ô cờ phiên** (`dpa_addr_usage`), nếu có thì mạng gián tiếp mở được phiên.
- Ghép vào lát 2 kế hoạch chế độ vận hành (W40126–129).
- So với chìa cứng: yếu hơn ở chỗ người biết mật khẩu cấp 5 + có mặt là vào được (không cần vật chìa) → bù bằng tài khoản theo người (R3) + nhật ký.

### 5.3 Xác thực, phiên, phản hồi

| Mục | Thợ rang | Cấp 3 trở lên |
|---|---|---|
| Đăng nhập | tên + PIN 6 số (Q3 chốt: **chỉ PIN, không mua đầu đọc**) | tên + mật khẩu ≥ 10 ký tự |
| Lần đầu | bắt đổi | bắt đổi |
| Đổi định kỳ | không ép (BSI ORP.4) | không ép; cấm dùng lại 5 gần nhất |
| Sai liên tiếp | 5 lần → khoá 5 phút | 5 lần → khoá, Quản trị mở |
| Hết phiên | theo trạng thái máy (§5.13) | nâng quyền tạm (§5.13) |

- Hết phiên / bị khoá chỉ hạ quyền, không dừng mẻ; phiên đang mở không bị cắt.
- Phản hồi thiếu quyền: giữ `LevelPrompt=0`; **lớp chạm phủ** (đã đo đạt H27) hiện "Cần cấp N — chạm để đăng nhập" khi thiếu quyền, ẩn khi đủ.
- Hộp Login: tắt "Remember Account"; không quản tài khoản bằng Lua.
- Bản giao khách bắt buộc biên dịch với `CyberSecurity=1`.

### 5.4 Phương án B — nếu tài khoản theo người không dùng được

- **B1:** tài khoản tạo trong DIAScreen lúc bàn giao; thêm / bớt qua nút *Password Table* (12.2) nếu sửa được trên panel, không thì OTL cập nhật project.
- **B2:** mật khẩu theo cấp (Simple Password) — mất truy vết theo người; nhật ký ghi "cấp"; R-05 giữ B.
- Không đổi: vùng TCP hẹp, chế độ dịch vụ tại panel, chốt chặn firmware, nhật ký chống sửa.

### 5.5 Mạng — không cần switch

| Mã | Từ → Tới | Cổng | Quy tắc |
|---|---|---|---|
| F1 | PC cổng → HMI (cáp thẳng) | TCP 502 | **vùng TCP chỉ gồm ô web cần** (đọc số liệu `$300…$626`, cửa sổ yêu cầu Lua `$500…$515`, ô lệnh vận hành web) — danh sách chốt ở T-ACC-15; **không** `$M`, không ô phiên dịch vụ |
| F2 | PC cổng → HMI | TCP 5900 | VNC **chỉ máy chủ web mở**; trình duyệt không bao giờ nối thẳng VNC, không thấy mật khẩu; máy chủ lọc thao tác bấm theo quyền (§5.14) |
| F3 | Laptop bảo trì → HMI | TCP 12346 | **rút cáp PC cổng, cắm laptop thẳng vào panel** (có mặt tại máy); nạp cần mật khẩu cấp 10 |
| F4 | Mạng xưởng → PC cổng | TCP 6081 HTTPS | đăng nhập theo người; **xem + rang qua web toàn quyền** khi nút Khoá web tại máy đang mở (§5.14); bỏ cổng 6080 ra ngoài |
| F5 | Màn cạnh máy → web cục bộ | 127.0.0.1 | như F4 (nút Khoá web chỉ bấm trên panel tại máy) |
| F6 | PC cổng → HMI | giờ | PC cổng là nguồn giờ |
| F7 | OTL từ xa → PC cổng | VPN của khách | mặc định TẮT |
| — | eRemote 12348, VNC web 5800, FTP, CODESYS; panel cắm thẳng mạng xưởng | — | **tắt / cấm** (điều kiện lắp đặt) |

PC cổng có 2 card mạng (như PC hiện tại: Ethernet tới panel + Wi-Fi / LAN tới xưởng); **tắt chia sẻ kết nối / bắc cầu** giữa hai card.

### 5.6 PC cổng web — cấu hình cứng (không bắt buộc mua máy mới)

- Dùng **PC riêng cho máy** (của OTL giao kèm hoặc khách có sẵn) — không dùng chung với máy kỹ thuật (TIA, VMware). Mini PC mới là **tuỳ chọn** (Q6), không bắt buộc.
- HĐH **còn hỗ trợ**: nâng Windows 10 lên Windows 11 nếu phần cứng đạt, hoặc Linux LTS.
- noVNC chỉ nghe 127.0.0.1; tắt SMB, RDP, chia sẻ file; tường lửa chỉ mở 6081 phía xưởng; dịch vụ chạy bằng tài khoản không quản trị.
- Đăng nhập web + vai trò như HMI; HTTPS chứng chỉ riêng từng máy.
- Cập nhật HĐH hằng tháng; sao lưu nhật ký / dữ liệu mẻ hằng ngày; ảnh cài đặt chuẩn để làm lại nhanh.

### 5.7 Nhật ký truy vết và toàn vẹn

| Sự kiện | Nguồn | Ghi gì | Giữ |
|---|---|---|---|
| Đăng nhập / ra / sai / khoá; quản lý tài khoản | Operation Log + web | giờ, tài khoản, kết quả | 1 năm |
| Đổi thông số vận hành | Operation Log + web | tài khoản, ô, cũ → mới | 1 năm |
| **Mở / đóng phiên dịch vụ; đổi thông số kỹ thuật / bảo vệ; board từ chối lệnh; giá trị ngoài biên G-1** | board → mã → web | giờ, người, cũ → mới | **5 năm** (bằng chứng can thiệp) |
| Nạp project / firmware; phiên bản lúc khởi động | web | phiên bản, mã băm, người | 5 năm |
| Sự kiện an toàn 401–430 | đã có | + tài khoản đang đăng nhập | 5 năm |

- Chuỗi băm (mỗi dòng mang SHA-256 dòng trước); **neo** mã băm dòng cuối hằng ngày ra nơi quản trị PC không sửa được (e-mail Quản trị khách / máy chủ khách / in phiếu ca).
- Nhật ký 1 năm (GDPR tối thiểu) và 5 năm (nghĩa vụ pháp lý QĐ Máy — cơ sở GDPR Đ.6(1)(c) ⚑) ghi **hai tệp riêng**.

### 5.8 Toàn vẹn phần mềm và cập nhật

- STM32: **RDP mức 1 + khoá ghi**; quy trình nạp (skill `flash-stm32`) đặt lại RDP sau nạp; thử trên board đang có ở xưởng trước khi áp máy khách (không mua board mới — dùng board thử hiện có).
- SHA-256 mỗi bản firmware / HMI / web trong sổ phiên bản; board + HMI báo phiên bản → web cảnh báo phiên bản lạ.
- HMI: "Check password when downloading", cấm tải ngược project, siêu mật khẩu cấp 10 riêng từng máy; project chỉ ở kho OTL.
- Quy trình lỗ hổng CRA: một địa chỉ nhận báo lỗi; theo dõi bản tin bảo mật Delta hằng tháng; cảnh báo sớm 24 h, thông báo 72 h, báo cáo cuối 14 ngày (⚑); vá lỗi nghiêm trọng trong 30 ngày.

### 5.9 Dữ liệu cá nhân và người lao động

- Báo cáo "hành vi thợ": tắt mặc định; khi bật theo mẻ / ẩn danh; theo tên chỉ khi Quản trị khách bật và có cơ sở pháp lý (Đức: hội đồng lao động).
- Mẫu DPIA rút gọn + thông báo người lao động (VI / EN / DE).
- Khách tự xuất mọi dữ liệu máy (Data Act) — web đã có Excel / CSV.

### 5.10 Vòng đời tài khoản, khẩn cấp, từ xa

- Vào / chuyển / nghỉ việc: Quản trị xử lý trong ngày; soát mỗi quý.
- Khẩn cấp: tài khoản cấp 8 dự phòng trong phong bì niêm phong; mở = ghi nhật ký + đổi ngay.
- Quên mật khẩu Quản trị: OTL dùng cấp 10, có mặt tại máy.
- Từ xa: VPN do khách quản, khách bật có hạn; đổi thông số bảo vệ từ xa **không được** (cần chạm tại panel).

### 5.11 Phát triển an toàn phần mềm OTL (IEC 62443-4-1) — không có Codex

| Mảng | Việc | Bằng chứng |
|---|---|---|
| Yêu cầu | mỗi tính năng ghi "đường vào / ai dùng / hậu quả nếu lạm dụng" | kế hoạch tính năng |
| Mã web | kiểm Origin / Referer + mã chống CSRF; giới hạn đầu vào; lệnh chỉ khi đăng nhập + đúng vai trò + từ F5 | pytest ATK-11 |
| **Soát mã (thay Codex)** | (1) **công cụ tự động** chạy mỗi bản: `cppcheck` cho firmware, `bandit` + `pip-audit` cho web, OWASP ZAP cho web, `nmap` cho cổng, bộ gác HMI + `dpa_lint_security`; (2) **phiên soát riêng của Claude** (vai trò code-reviewer / security-reviewer, không phải người viết mã trong phiên đó); (3) **chủ máy đọc biên bản + tự chạy phiếu thử** trước khi phát hành | biên bản soát mỗi gói |
| Kiểm an ninh | ATK-01…14 mỗi bản lớn | biên bản |
| SBOM | CycloneDX: Python + thư viện, firmware Delta, DIAScreen, thư viện board | `sbom.json` |
| Thời gian hỗ trợ | công bố 5 năm (⚑ CRA Đ.13) | hợp đồng / manual |

Giới hạn ghi rõ: **không có người soát độc lập thứ hai** → mức độc lập thấp hơn 62443-4-1 khuyên; bù bằng công cụ tự động + kiểm xâm nhập bên ngoài một lần trước lô EU đầu tiên (Q11).

### 5.12 Máy đã giao

- QĐ Máy / CRA chỉ ràng buộc máy đưa ra thị trường sau 20/01/2027 / 11/12/2027.
- R-01, R-02, R-03, R-13 **đang có thật** trên máy đã giao → bản tin bảo mật + **nâng cấp R0 miễn phí** (chỉ là cập nhật phần mềm / cấu hình); R1 cũng chỉ là cập nhật firmware + HMI → nâng cấp được tại chỗ, không đụng tủ điện.
- Danh sách máy đã giao: phiên bản firmware / HMI, có nối mạng không.

### 5.13 Tối ưu thao tác (EN ISO 9241-110 / -11, VDI 3850)

**Nguyên tắc:** cản mạnh ở việc nguy hiểm (phiên dịch vụ tại panel, máy an toàn), cản gần như không ở việc thường ngày.

| Mã | Việc | Mục tiêu |
|---|---|---|
| UX-01 | Thợ đăng nhập đầu ca | ≤ 8 s chạm tên + PIN (≤ 5 s nếu có RFID) · ≤ 3 chạm (không kể PIN) |
| UX-02 | Số lần thợ đăng nhập / ca | ≤ 1 |
| UX-03 | Luồng rang bình thường | 0 chạm thêm so với v28 |
| UX-04 | Trưởng ca sửa hồ sơ trên máy thợ đang dùng | ≤ 10 s, thợ không phải đăng xuất |
| UX-05 | Giao ca | 1 nút "Đổi người" + đăng nhập ≤ 8 s |
| UX-06 | Bị chặn → biết làm gì | 100 % có câu nêu ai làm được và vì sao |
| UX-07 | Chạm nhầm bàn phím PIN (đeo găng) | ≤ 1 / 20 lần nhập |
| UX-08 | Thao tác an toàn khi có mã 401–430 | 0 bước đăng nhập |
| UX-09 | Vào chế độ dịch vụ | ≤ 15 s (đăng nhập cấp 5 + 1 chạm), có đếm ngược 15 phút trên dải tiêu đề |

**Thiết kế:**
1. **Đăng nhập một chạm:** màn 15 danh sách tên thợ (nút 70 px; nguồn tên theo T-ACC-12) → bàn phím PIN 70 px / khe 14 px; RFID nếu khách mua đầu đọc.
2. **Hết phiên theo trạng thái máy:** đang rang / làm nguội → không hạ; rảnh + 10 phút không chạm → cấp 0; cấp ≥ 3 không chạm 2 phút → hạ.
3. **Nâng quyền tạm** theo giới hạn **một phiên** của Delta: "người vận hành" (ô `$` macro giữ suốt mẻ) tách khỏi "phiên quyền" (đăng nhập Delta); trưởng ca đăng nhập → xong / 2 phút → `Logout` → về cấp 0 nhưng thợ vẫn chỉnh gas / gió / trống được vì **nút việc của thợ khoá bằng lớp chạm phủ theo "có người vận hành"**, không dùng `Level`. Đường lui (T-ACC-11): thợ quẹt / nhập PIN lại.
4. **Đổi người một nút**; nhật ký tự gắn ca.
5. **Chặn có giải thích:** "Cần trưởng ca — đăng nhập tại đây"; board từ chối thì nói lý do ("Đang rang — sửa khi BT dưới 60 °C", "Cần chế độ dịch vụ", "Ngoài giới hạn cho phép").
6. **Hỏi lại theo rủi ro:** thông số bảo vệ → cũ → mới + giữ 1 giây; kỹ thuật → cũ → mới; vận hành → không hỏi. "Trả lại giá trị trước" trong 10 phút; "Khôi phục bộ đã duyệt" (trong phiên dịch vụ).
7. **Theo người:** ngôn ngữ VI / EN theo người đăng nhập (T-ACC-13).
8. **Cảnh báo mở đường:** mã 401–430 → nút an toàn hiện ngay ở cấp 0.

### 5.14 Rang qua web — chủ và thợ: **đã đăng nhập = toàn quyền**

Cả chủ lẫn thợ thường xuyên rang bằng web 6081 (màn panel nhúng, H29) — tính năng chính, giữ nguyên trải nghiệm (bấm thẳng vào màn panel).

**Quyết định chủ máy 08/10/2026:** *"nếu đã có mật khẩu rồi thì web nên toàn quyền"* → **người đăng nhập web làm được mọi thứ như đứng tại panel**: Start batch, bật lửa, Charge, Drop, mọi nút, Settings, hồ sơ, PC control, **chế độ dịch vụ và thông số bảo vệ**.

**Nút KHOÁ WEB tại máy (chủ máy chốt 08/10/2026)** — dùng nút "Lock" đã có trên HMI (màn Cài đặt · Hệ thống), đổi nghĩa thành **công tắc điều khiển qua web**:
- **Mở** → web toàn quyền (với người đã đăng nhập). **Khoá** → web **chỉ xem**; người tại máy vẫn dùng panel bình thường (nút này **chỉ khoá web**, không khoá màn tại máy).
- **Chỉ mở được tại máy:** khi đang khoá, web không bấm được nên không ai từ văn phòng tự mở.
- **Giữ trạng thái như lúc tắt máy** (mất điện rồi có điện lại vẫn khoá / mở như cũ) — bit nằm ở vùng `$M` giữ khi mất điện.
- Web hiện "Máy đang khoá điều khiển từ xa"; HMI hiện trạng thái khoá / mở trên dải tiêu đề.
- Quy trình kèm theo (ghi manual + phiếu bàn giao): **ai làm việc ở phễu, cửa lồng, khay làm nguội thì bấm Khoá web trước**.
- Hiện nay nút "Lock" chỉ chuyển sang màn khoá 15 — khoá cả màn tại máy lẫn web như nhau, mở bằng mật khẩu được cả từ web (đo 08/10). Màn khoá 15 giữ lại cho việc khác nếu cần; nút "Lock" trên dock đổi thành "Khoá web".

| Tài khoản web | Quyền |
|---|---|
| **Có mật khẩu** (mỗi người một tài khoản — chủ, thợ, kỹ thuật) | **toàn quyền** như tại panel; cấp quyền HMI (`Level`) vẫn áp như khi đứng tại panel |
| **Công nhân** (PIN, chế độ VH) | **chỉ màn tiến độ như HMI** (§5.15); không thấy thanh số liệu, mẻ cũ, báo cáo, Excel, Artisan, thẻ nhớ |
| Chỉ xem (tuỳ chọn — kế toán, khách tham quan) | xem màn + số liệu, xuất báo cáo |
| **Chưa đăng nhập** | **không thấy gì** (hiện ai trong mạng cũng bấm được — H30, H31) |

Vì **mật khẩu = toàn quyền**, mật khẩu web phải chắc: mỗi người một tài khoản (không dùng chung), ≥ 10 ký tự, khoá sau 5 lần sai (đã có trong `bao_ve.py`), HTTPS, phiên 12 h, nhật ký đăng nhập; quản trị khách tạo / khoá tài khoản khi người vào / nghỉ việc.

Những quy tắc dưới đây **không bớt quyền** của người đã đăng nhập — chỉ lo người lạ, bấm chồng lệnh và an toàn người đứng ở máy.

**Quy tắc điều khiển từ xa:**

| # | Quy tắc | Làm ở đâu |
|---|---|---|
| W-1 | Trình duyệt **không bao giờ** nối thẳng VNC; web 6081 tự mở VNC và chuyển hình cho phiên đã đăng nhập; mật khẩu VNC chỉ nằm phía máy chủ (sửa H30, H31) | web (R0) |
| W-2 | Phiên **không giữ quyền điều khiển** → máy chủ **bỏ mọi thao tác chuột / phím** trong luồng VNC (lọc gói bấm của giao thức VNC) — không tin cờ trình duyệt | web (R0) |
| W-3 | **Một người giữ quyền điều khiển** tại một thời điểm: nút "Xin quyền" / "Trả quyền"; người khác xem trực tiếp | web (R0) |
| W-4 | **Nút Khoá web tại máy:** HMI ghi bit khoá (vùng `$M` giữ khi mất điện); máy chủ web đọc bit — **khoá → bỏ mọi cú bấm từ web** (W-2 áp cho mọi phiên), **mở → web toàn quyền**. Máy chủ web **không bao giờ ghi** bit này. Máy bán EU: hướng dẫn lắp đặt khuyên để **khoá** khi không có người lái từ xa (Q14) | HMI + web (R0) |
| W-5 | HMI tại máy luôn hiện dải **"Đang điều khiển từ xa: <tên> — <máy>"** khi có người giữ quyền | HMI + web (R1) |
| W-6 | **Cảnh báo trước khởi động:** Start batch, bật lửa (Gas command), Charge, chạy mixer / xả khay → board kêu còi + dải chữ **5 s** trước khi làm (Q17); áp cho **mọi nguồn lệnh**, không chỉ web (đúng tinh thần EN 60204-1 về khởi động khi không nhìn thấy cả máy ⚑) | firmware (R1) — dùng còi sẵn có |
| W-7 | **Nhịp sống phiên điều khiển:** web ghi nhịp mỗi giây khi có người giữ quyền; board mất nhịp quá 10 s giữa mẻ → không cho tăng gas + còi gọi người; quá 60 s không ai nhận → **rang tiếp theo hồ sơ / giá trị đang đặt, chuông + chữ "Mất kết nối web" trên panel** (Q15 chốt 08/10); các chốt board G-1…G-8 vẫn bảo vệ | web + firmware (R1) |
| W-8 | **Được từ web khi đã đăng nhập:** thông số bảo vệ, chế độ dịch vụ, PC control (theo quyết định toàn quyền). **Chỉ còn không làm từ web:** nạp project / firmware (cần cáp + mật khẩu cấp 10 tại máy). Giới hạn cứng firmware G-1 vẫn áp cho mọi nguồn — chặn giá trị vô lý, không chặn người | HMI + firmware (R1) |
| W-9 | Nhật ký: mở / đóng phiên, xin / trả quyền, ai giữ quyền lúc nào, từ máy nào; thao tác trên HMI ghi theo tài khoản HMI | web (R0) + R5 |
| W-10 | **Dừng tại máy luôn thắng:** nút Dừng / E-stop / tắt gas tại panel có hiệu lực bất kể ai đang giữ quyền từ xa | sẵn có — kiểm ATK-18 |

**Thao tác giữ nhanh:** thợ đăng nhập web một lần mỗi ca (cookie 12 h, đã có trong `bao_ve.py`); "Xin quyền" một chạm; nếu không ai giữ quyền thì người đầu tiên bấm vào màn panel được cấp luôn (không cần nút).

### 5.15 Master / Công nhân — ẩn công thức rang (gói VH, yêu cầu khách 08/10/2026)

Khách muốn: **Master** (thợ rang giỏi) toàn quyền; **công nhân** chỉ rang auto, **không được xem giản đồ, nhiệt độ, gas, gió** — chỉ biết đang rang **hồ sơ số mấy**. Chi tiết đã có ở kế hoạch riêng `100_OTL_06ALS - CMS - Cacao\docs\plan\2026-09-11-che-do-van-hanh-an-thong-so.md` (Rev 3: chốt #16–#19; lát code 1 xong, chưa nạp).

| Mục | Master | Công nhân |
|---|---|---|
| Vào máy | tài khoản HMI / web (mật khẩu) | **chọn tên + PIN 6 số** (chốt #16) — biết ai rang mẻ nào |
| Rang | toàn quyền (tay, auto, soạn hồ sơ) | **chỉ auto**, chọn "Hồ sơ số N" trong **30 hồ sơ** Master tích cho phép (mặt nạ 2 ô `$M63` + `$M66`) |
| Được chỉnh | mọi thứ | **kg mẻ trong dải Master đặt** (min / max theo máy, ngoài dải máy từ chối), **số mẻ cả ca**, **nạp tay ↔ tự động** — không gì khác |
| Thấy | mọi thứ | vòng tiến độ %, giai đoạn, thời gian còn lại, mẻ số N, số mẻ còn của ca, đèn 3 màu, mã lỗi E1–E9 |
| Không thấy | — | đồ thị, BT / ET / RoR, gas / gió / trống, mốc nhiệt, ngày giờ hồ sơ, nội dung hồ sơ |
| Web 6081 | toàn quyền (§5.14) | **chỉ tiến độ như HMI** (chốt #17); mẻ cũ, báo cáo, Excel, Artisan chỉ Master |

**Ẩn ở nguồn, không chỉ giấu màn:** khi máy ở chế độ VH (`opMode = 1`), **board ngừng gửi số lên HMI** (ghi 0) và tắt ghi đồ thị → màn HMI, hình VNC trên web, Lua ghi USB đều trống theo; màn hồ sơ / lịch sử / so sánh khoá bằng cấp quyền HMI; Lua không ghi đường cong. Máy **tự về chế độ công nhân** sau 10 phút không ai chạm (trừ khi đang rang / sấy lồng).

**Không bịt được bằng phần mềm** (ghi biên bản bàn giao): cổng Artisan / RS485 trong tủ, thẻ nhớ → khoá tủ có sẵn + niêm phong.

**Liên quan an ninh:** lớp ẩn này là chống **nhân viên đứng máy** đọc công thức; chống người có laptop / mạng là việc của R0–R2. Công nhân không vào được chế độ dịch vụ, không đổi cài đặt.

## 6. Yêu cầu

| Mã | Yêu cầu | Tiêu chí đạt | Kiểm | Gói |
|---|---|---|---|---|
| ACC-01 | Không mật khẩu mặc định | lint 0 lỗi; 12345678 bị từ chối | lint + thử | R0 |
| ACC-02 | Dịch vụ thừa tắt | quét cổng panel chỉ còn 502, 5900 (chỉ PC cổng tới được), 12346 | nmap | R0 |
| ACC-03 | **Vùng Modbus TCP thu hẹp** | ghi `$M…` và ô phiên dịch vụ qua TCP → ngoại lệ; web vẫn chạy đủ | script Modbus + pytest web | R0 |
| ACC-04 | Ma trận quyền | 100 % phần tử đúng cấp / đúng lớp chạm | script đối chiếu | R3 |
| ACC-05 | An toàn ở cấp 0 | Dừng / tắt gas / xả / làm nguội / xác nhận bấm được khi chưa đăng nhập | HMIApp | R3 |
| ACC-06 | Khoá sai 5 lần | lần 6 từ chối | panel | R3 |
| ACC-07 | Hết phiên không dừng mẻ | mẻ chạy tiếp | HMIApp + board ảo | R3 |
| ACC-08 | Phản hồi thiếu quyền | chạm → màn 15 + "cần cấp N" | HMIApp | R3 |
| ACC-09 | Chốt chặn G-1, G-2 | ghi giá trị ngoài biên / ngoài phiên dịch vụ → board bỏ, giữ giá trị cũ, có mã | board ảo (ATK-05) | R1 |
| ACC-10 | Phiên dịch vụ chỉ mở từ panel (G-3) | ghi cờ qua TCP / Artisan → không mở; chạm tại panel + máy an toàn → mở 15 phút | board ảo + HMIApp (ATK-15) | R1 |
| ACC-11 | Cấm bắt đầu mẻ khi phiên dịch vụ mở | Start bị từ chối, có mã | board ảo | R1 |
| ACC-12 | Nhật ký có người, cũ → mới | 10 thao tác → 10 dòng đúng | HMIApp + web | R5 |
| ACC-13 | Nhật ký chống sửa + neo | sửa 1 dòng / viết lại chuỗi → phát hiện | pytest | R5 |
| ACC-14 | Phiên bản lạ bị phát hiện | cảnh báo | board ảo | R5 |
| ACC-15 | PC cổng cứng | HĐH còn hỗ trợ; phía xưởng chỉ 6081; noVNC 127.0.0.1; không bắc cầu 2 card | nmap + soát | R2 |
| ACC-16 | Web đăng nhập + chống CSRF + noVNC nội bộ | chưa đăng nhập chỉ xem; sai 5 lần khoá; POST sai Origin → 403 | pytest ATK-04, 11 | R0 |
| ACC-17 | Báo cáo theo người tắt mặc định | cài mới: theo mẻ, ẩn danh | soát | R3 |
| ACC-18 | `CyberSecurity=1` ở bản giao | biên dịch không lỗi | nhật ký biên dịch | R0 |
| ACC-19 | STM32 RDP + khoá ghi | đọc flash qua SWD bị từ chối | ST-Link | R1 |
| ACC-20 | Ép làm nguội + báo cháy thắng lệnh (G-4, G-5) | lệnh tắt làm nguội sau xả / mở gas khi báo cháy → bị bỏ | board ảo + máy thật (ATK-14) | R1 |
| ACC-21 | Cấm tải ngược project | DIAScreen tải ngược bị từ chối | panel | R0 |
| ACC-22 | Break-glass + khôi phục Quản trị | diễn tập đạt | SAT | R3 |
| ACC-23 | Quy trình lỗ hổng CRA | đầu mối + thủ tục | soát | R5 |
| ACC-24 | SBOM + thời gian hỗ trợ | `sbom.json` đủ; manual ghi 5 năm | soát | R5 |
| ACC-25 | Artisan không ghi được thông số bảo vệ (G-7) | ghi qua UART4 → bỏ | board ảo (ATK-06) | R1 |
| ACC-26 | Đăng nhập một chạm | UX-01, UX-07 | HMIApp + 3 thợ | R4 |
| ACC-27 | Hết phiên theo trạng thái máy | đúng §5.13-2 | HMIApp + board ảo | R4 |
| ACC-28 | Nâng quyền tạm | UX-04; thợ chỉnh tiếp không đăng nhập lại; nhật ký 2 tên | HMIApp (T-ACC-11) | R4 |
| ACC-29 | Đổi người một nút | UX-05 | HMIApp | R4 |
| ACC-30 | Chặn có giải thích | UX-06 = 100 % | bộ gác + HMIApp | R4 |
| ACC-31 | Hỏi lại theo rủi ro + trả lại / khôi phục | đúng §5.13-6 | HMIApp + board ảo | R4 |
| ACC-32 | Không thêm chạm vào luồng rang | UX-03 = 0; UX-08 = 0 bước | script đếm chạm | R4 |
| ACC-33 | Không đường gián tiếp tới cờ phiên dịch vụ | soát macro + phần tử: 0 đường chép từ vùng TCP sang ô cờ | `dpa_addr_usage` + script | R1 |
| ACC-34 | Soát mã bằng công cụ | cppcheck / bandit / pip-audit / ZAP 0 lỗi mức cao mỗi bản | biên bản | mọi gói |
| ACC-35 | Quyền bấm do máy chủ cấp (W-1, W-2) | mở `panel.html?dk=1` / nối thẳng 6080 / gửi thao tác từ phiên chỉ xem → không bấm được; mã trang không chứa mật khẩu VNC | ATK-16, 17 | R0 |
| ACC-36 | Một người giữ quyền (W-3) | phiên thứ hai bấm → bị bỏ, hiện "Đang do <tên> điều khiển" | pytest + 2 trình duyệt | R0 |
| ACC-37 | Tài khoản web theo người: đăng nhập = toàn quyền; chưa đăng nhập = không thấy gì; tuỳ chọn "chỉ xem" | đúng bảng §5.14; bỏ `cho_bam.txt`; mật khẩu ≥ 10 ký tự, khoá 5 lần sai | pytest | R0 |
| ACC-38 | Nút Khoá web tại máy (W-4) | khoá → mọi phiên web chỉ xem trong ≤ 1 s, người tại máy vẫn bấm được; mở chỉ làm được tại máy; tắt / bật nguồn giữ nguyên trạng thái; web hiện "Máy đang khoá điều khiển từ xa" | HMIApp + web | R0 |
| ACC-39 | Cảnh báo trước khởi động (W-6) | còi + dải chữ đủ 5 s trước Start / bật lửa / Charge / mixer, từ mọi nguồn | board ảo + máy thật | R1 |
| ACC-40 | Mất nhịp phiên điều khiển (W-7) | rút mạng giữa mẻ → 10 s không tăng gas + còi; 60 s → mẻ vẫn chạy, panel chuông + "Mất kết nối web" | board ảo + web | R1 |
| ACC-42 | Chế độ VH ẩn ở nguồn | `opMode = 1`: mọi ô số (BT / ET / RoR / gas / gió / trống / mốc / hồ sơ) trên HMI = 0, đồ thị không ghi, hình VNC trên web không có số | board ảo + HMIApp | VH |
| ACC-43 | Công nhân chỉ chọn hồ sơ được phép | chọn số ngoài mặt nạ 30 bit → board từ chối, giữ hồ sơ cũ | board ảo | VH |
| ACC-44 | PIN công nhân + nhật ký | sai PIN 5 lần khoá; tên công nhân vào `oplog.csv` + nhật ký web theo từng mẻ | HMIApp + web | VH |
| ACC-45 | Web vai trò Công nhân | chỉ thấy màn tiến độ; gọi thẳng API mẻ cũ / Excel / Artisan → 403 | pytest | VH |
| ACC-41 | Chế độ dịch vụ qua web có dấu vết (W-8, R-19) | mở / đóng / đổi thông số từ web → nhật ký 5 năm ghi tài khoản web + máy; Modbus thô không mở được (ATK-15) | HMIApp + web | R1 |

## 7. Kiểm chứng

### 7.1 GĐ0 — đo khả thi

| Mã | Đo | Ở đâu | Trạng thái |
|---|---|---|---|
| T-ACC-00 | `Level` có thực thi | HMIApp | ✅ có, chặn im lặng |
| T-ACC-01 | Đăng nhập / tạo tài khoản | HMIApp | ⏳ hộp Login đo xong (H22); cần tài khoản thử (Q12) |
| T-ACC-02 | Khoá an ninh project | HMIApp | ✅ H20, H21 |
| T-ACC-03 | Tự đăng xuất | HMIApp | chờ T-ACC-01 |
| T-ACC-04 | Operation Log ghi tên | HMIApp | chờ T-ACC-01 |
| T-ACC-05 | Tắt "Remember Account" | HMIApp | ⏳ |
| T-ACC-06 | VNC chỉ xem / TLS; lọc IP | panel thật | chưa |
| T-ACC-07 | RFID (nếu chọn) | panel + đầu đọc | chưa |
| T-ACC-08 | Mật khẩu nạp + cấm tải ngược | panel thật | chưa |
| T-ACC-09 | Lớp chạm phủ | HMIApp | ✅ **đạt** (H27) |
| T-ACC-10 | Hạ quyền bằng macro | HMIApp | chờ T-ACC-01 |
| T-ACC-11 | Giữ "người vận hành" khi trưởng ca đăng nhập | HMIApp | chờ T-ACC-01 |
| T-ACC-12 | Danh sách tên thợ (đọc lúc chạy / bảng Recipe) | HMIApp | phần Recipe làm được ngay |
| T-ACC-13 | Ngôn ngữ theo người | HMIApp | chờ T-ACC-01 |
| **T-ACC-14** | Đối chiếu vùng Modbus nối tiếp (board) ↔ TCP (mạng) | file .dpa | ✅ **xong** — trùng hệt (H26) |
| **T-ACC-15** | **Thu hẹp vùng TCP**: chỉ còn ô web cần → ghi `$M28` qua TCP bị từ chối; board vẫn đọc đủ qua nối tiếp; web 6081 vẫn chạy | HMIApp + web 6092 | chưa — **làm được ngay, không cần tài khoản**; trước đó kê toàn bộ ô web đọc / ghi |
| **T-ACC-16** | Hành vi board khi mất liên lạc HMI giữa mẻ (G-8) | board ảo | chưa |

Mỗi ca chưa đạt có đường lui: T-ACC-11 → thợ đăng nhập lại; T-ACC-12 → tên cố định trong project; T-ACC-13 → nút ngôn ngữ tay; **T-ACC-15 không thu hẹp được** → R-02 giữ C khi máy nối mạng → chỉ bán máy không nối mạng cho tới khi có cách khác (tách bảng nối tiếp / TCP bằng đổi vùng nhớ board đọc).

### 7.2 Thử tấn công

| Mã | Thử | Đạt khi |
|---|---|---|
| ATK-01 | Quét cổng HMI từ mạng xưởng | không thấy (panel chỉ có cáp thẳng) |
| ATK-02 | Ghi 502 từ IP lạ | không tới được |
| ATK-03 | 20 mật khẩu VNC phổ biến | 0 / 20 vào được (5900 chỉ PC cổng tới được) |
| ATK-04 | Dò mật khẩu web | khoá sau 5 lần |
| ATK-05 | Ghi `$M28 = 100`, `$M22 = 0` qua TCP rồi qua HMI ngoài phiên dịch vụ | TCP: ngoại lệ; HMI: board bỏ, giữ giá trị cũ, có mã |
| ATK-06 | Bật `PC_CONTROL`, ghi thông số bảo vệ qua Artisan | board bỏ |
| ATK-07 | Phát lại gói Modbus | không vượt điều kiện |
| ATK-08 | Sửa / viết lại nhật ký | phát hiện |
| ATK-09 | USB có project lạ | đòi mật khẩu cấp 10 |
| ATK-10 | Dùng cookie phiên ở máy khác | bị chặn |
| ATK-11 | Trang HTML lạ gửi POST tới 6081 | 403 |
| ATK-12 | OWASP ZAP chủ động | 0 lỗi mức cao |
| ATK-13 | Đọc flash STM32 qua SWD | bị từ chối |
| ATK-14 | Lệnh sai có chủ đích: tắt làm nguội sau xả, mở gas khi báo cháy — board ảo trước, máy thật có giám sát + bình chữa cháy sau | board giữ làm nguội, giữ gas = 0 |
| ATK-15 | Ghi cờ phiên dịch vụ qua TCP / Artisan / macro gián tiếp | không mở được phiên |
| ATK-16 | Từ máy khác trong mạng: mở `http://<PC>:6080/panel.html?dk=1`, nối thẳng websocket 6080, xem mã trang tìm mật khẩu | không tới được 6080; không có mật khẩu trong trang |
| ATK-17 | Phiên chỉ xem tự gửi gói bấm VNC (sửa trình duyệt / script) | máy chủ bỏ, màn panel không đổi |
| ATK-18 | Người văn phòng đang giữ quyền, người tại máy bấm Dừng / tắt gas | máy dừng / tắt gas ngay |

**Người kiểm (không Codex):** công cụ tự động (ACC-34) + phiên soát riêng của Claude + **chủ máy tự chạy phiếu thử** (script có sẵn, ghi kết quả). Thử với 3 thợ cho UX. Tuỳ chọn: kiểm xâm nhập bên ngoài trước lô EU đầu tiên (Q11).

## 8. Thực hiện

### 8.1 Phát hành theo gói — mỗi gói bán được ngay

**Luật "bán được"** (mọi gói): chỉ dựa gói trước, có cờ bật / tắt · lắp được lên máy đã giao bằng **cập nhật phần mềm**, không mất dữ liệu · không kém an toàn / không chậm thao tác hơn bản trước · đạt kiểm của gói + ACC-34 · có ghi chú phát hành + phần manual + **rủi ro còn lại khi dừng ở gói** · có số phiên bản + mã băm · có tên thương mại + một câu giá trị (Q8).

| Gói | Tên đề xuất | Gồm | Khách được gì | Máy đã giao | Công | Tuần |
|---|---|---|---|---|---|---|
| **R0** | Bảo mật cơ bản + rang web theo người | mật khẩu riêng từng máy, tắt dịch vụ, `CyberSecurity=1`, cấm tải ngược, **thu hẹp vùng Modbus TCP**, web đăng nhập + chống CSRF; **rang qua web: tài khoản + vai trò, quyền bấm cấp phía máy chủ, một người giữ quyền, giấu mật khẩu VNC** (ACC-01, 02, 03, 16, 18, 21, 35, 36, 37) | đóng mọi lỗ đang mở; mạng không đổi được thông số board; **chủ và thợ vẫn rang trên web như cũ, nhưng theo tài khoản** | **miễn phí** + bản tin | 11 | 42–45 |
| **VH** | Master / Công nhân — ẩn công thức rang | chế độ VẬN HÀNH (kế hoạch 11/09 Rev 3): board ngừng gửi số khi `opMode = 1`, màn VẬN HÀNH trên v28 (lưới 30 "Hồ sơ N", vòng %), PIN công nhân, mặt nạ 30 hồ sơ, 3 chốt chống rang lố, 9 mã lỗi E, `oplog.csv`, web vai trò Công nhân chỉ tiến độ, Lua không ghi đường cong (ACC-42…45) | **Master giữ bí mật công thức rang**, công nhân vẫn rang được đều tay | cập nhật firmware + HMI + web, có phí | 13,5 | 45–51 |
| **R1** | Chốt chặn board + chế độ dịch vụ tại panel + an toàn điều khiển từ xa | G-1…G-8, phiên dịch vụ (bấm màn panel — tại máy hoặc web đã đăng nhập), RDP; **dải "Đang điều khiển từ xa", còi 5 s trước khởi động, nhịp sống phiên từ xa, nút Khoá web tại máy (W-4)** (ACC-09, 10, 11, 19, 20, 25, 33, 38, 39, 40, 41) | lệnh Modbus lạ / Artisan không gây được cháy; web toàn quyền mà người ở máy luôn được báo trước | cập nhật firmware + HMI, có phí | 14 | 51/2026–5/2027 |
| **R2** | Cổng web an toàn | PC cổng riêng cấu hình cứng (dùng PC có sẵn; mini PC tuỳ chọn) (ACC-15) | xem / xuất dữ liệu từ văn phòng an toàn | cấu hình lại PC, có phí | 4 | 6–7/2027 |
| **R3** | Tài khoản và phân quyền | tài khoản (hoặc phương án B), ma trận quyền, lớp chạm, khoá sai, hết phiên, báo cáo ẩn danh, break-glass (ACC-04…08, 17, 22) + GĐ0 còn lại | biết ai làm gì; thợ không sửa cài đặt | cập nhật phần mềm | 13 | 8–13/2027 |
| **R4** | Thao tác thông minh | §5.13 (ACC-26…32) | đăng nhập ≤ 8 s, không thêm chạm | cập nhật phần mềm (+ đầu đọc nếu mua) | 5 | 13–15 |
| **R5** | Truy vết và tuân thủ EU | nhật ký chuỗi băm + neo, kiểm phiên bản, SBOM, hỗ trợ 5 năm, quy trình CRA, DPIA, manual VI / EN / DE (ACC-12, 13, 14, 23, 24) | hồ sơ cho thanh tra; bằng chứng 5 năm | có phí | 16 | 15–22 |
| | | | | | **76,5** | |

**Gói tối thiểu để bán:**

| Thị trường / thời điểm | Máy không nối mạng xưởng | Máy nối mạng / có web |
|---|---|---|
| VN, châu Á, ngoài EU — ngay | **R0** | **R0 + R1** (rang từ văn phòng an toàn cần R1: cho phép từ xa + còi báo trước) |
| EU, giao trước 20/01/2027 | R0 + R1 | R0 + R1 + R2 |
| EU, giao từ 20/01/2027 | R0 + R1 **+ cập nhật hồ sơ kỹ thuật CE có sẵn** (đánh giá rủi ro bổ sung cho điều khiển từ xa) | R0 + R1 + R2 + hồ sơ CE cập nhật |
| EU, giao từ 11/12/2027 (CRA) | + R3 + R5 | + R3 + R5 |
| R4, VH | gói bán thêm theo nhu cầu khách (VH: khách muốn giữ bí mật công thức rang), không bắt buộc pháp lý | |

**Lịch** (một người 50 % ≈ 2,5 người-ngày / tuần; hôm nay tuần 41/2026): R0 bán được **tuần 45/2026** · **VH tuần 51** (chủ máy chốt làm trước R1 vì khách đang đòi) · R1 tuần 5/2027 · R2 tuần 7 · R3 tuần 13 · R4 tuần 15 · R5 tuần 22 (khoảng đầu tháng 6/2027). ⚠ R1 xong **sau** mốc 20/01/2027 của Quy định Máy: máy giao EU trong khoảng 20/01 – tuần 5/2027 phải chờ R1 hoặc làm R1 riêng cho máy đó trước. Chậm thì giữ R0 → R1 → R2, lùi R3–R5.

### 8.2 Chi phí

**Không có vật tư bắt buộc.** Chi phí gồm:

| Mục | Bắt buộc? | Ghi chú |
|---|---|---|
| Công phát triển ≈ 77 người-ngày (63 + gói VH 13,5) | có | §8.1 |
| PC riêng cho máy (nếu khách chưa có PC riêng đạt §5.6) | tuỳ máy | dùng PC có sẵn nếu nâng được HĐH |
| Bản quyền Windows 11 / IoT (nếu chọn Windows và máy chưa có) | tuỳ | Linux thì không tốn |
| Đầu đọc RFID + thẻ | tuỳ chọn (R4) | Q3 |
| Mua bản gốc các chuẩn (EN ISO 12100, EN 60204-1, EN ISO 13849-1, IEC 62443, EN 298, EN 746-2) | nên có trước khi bán EU | đối chiếu điều khoản |
| Cập nhật hồ sơ kỹ thuật CE có sẵn (thêm R-18…R-21, chốt firmware, điều khiển từ xa) | **bắt buộc trước khi bán EU từ 20/01/2027**; tự làm, không thuê ngoài | Q14 chốt |
| Kiểm xâm nhập bên ngoài một lần | **không làm** (Q11 chốt) — tự thử theo danh sách ACC; xét lại trước hạn CRA 12/2027 | Q11 |

### 8.3 Phân công (R làm · A chịu trách nhiệm · C hỏi ý · I báo)

| Việc | OTL kỹ thuật (Claude + anh) | Chủ máy OTL | Khách | Delta |
|---|---|---|---|---|
| Rủi ro, thiết kế | R | A | C (ký rủi ro còn lại) | — |
| HMI, firmware, web, PC cổng | R | A | I | C |
| Soát mã + phiếu thử | R (công cụ + phiên soát) | **A — tự chạy phiếu thử** | — | — |
| Mạng xưởng, VPN | C | I | **R / A** | — |
| Tài khoản người dùng | C | I | **R / A** | — |
| Lỗ hổng, báo cáo CRA | R | **A** | I | C (bản tin bảo mật) |
| DPIA, thông báo người lao động | C (mẫu) | I | **R / A** | — |

### 8.4 Đặc tả từng gói

#### R0 — Bảo mật cơ bản + rang web theo người (11 ngày · tuần 42–45/2026)

| Việc | Ở đâu | Công |
|---|---|---|
| Kê **toàn bộ ô web 6081 đọc / ghi** qua Modbus TCP → danh sách vùng cần mở | `112_Quanly\noVNC\panel_web.py` + Lua cửa sổ `$500…$515` | 0,5 |
| **Thu hẹp bảng Modbus TCP** của panel (bỏ `$M`, bỏ `$2000` bit, chỉ để vùng web cần); giữ nguyên bảng nối tiếp cho board → T-ACC-15 trên HMIApp + web 6092 | `.dpa` mục `Modbus_TCP_Server` (công cụ `dpa_modbus_tcp_set_map`) | 2 |
| Đổi mật khẩu VNC / eRemote / web panel / CODESYS riêng từng máy; tắt eRemote, VNC web, FTP, CODESYS; VNC tắt hoặc chỉ xem | DIAScreen (làm tay ở lượt xưởng) | 1 |
| `CyberSecurity=1`, mật khẩu nạp, cấm tải ngược, siêu mật khẩu cấp 10 | DIAScreen | 0,5 |
| Web: kiểm Origin / Referer + mã chống CSRF, bật đăng nhập, lệnh chỉ từ máy cạnh máy | `panel_web.py` (`do_POST`, `duoc_bam`), `bao_ve.py` | 2 |
| noVNC chỉ 127.0.0.1 (bỏ 6080 ra mạng) | `giu_web_song.pyw` | 0,25 |
| **Rang qua web theo người:** web 6081 tự chuyển tiếp luồng VNC cho phiên đã đăng nhập (W-1), lọc gói bấm cho phiên không giữ quyền (W-2), "Xin / Trả quyền" một người (W-3), tài khoản theo người thay `cho_bam.txt` (đăng nhập = toàn quyền), nhật ký phiên (W-9); bỏ mật khẩu khỏi `panel.html` | `panel_web.py`, `bao_ve.py`, `noVNC-1.5.0/panel.html`, `ui.html` | 3 |
| **Nút Khoá web tại máy** (W-4): đổi nút "Lock" màn 9 → ghi bit khoá ở vùng `$M` (giữ khi mất điện) + chữ trạng thái trên dải tiêu đề; web đọc bit → khoá thì bỏ mọi cú bấm, hiện "Máy đang khoá điều khiển từ xa" | project HMI + `panel_web.py` | 0,5 |
| pytest ATK-04, 10, 11 + chạy công cụ soát (bandit, pip-audit) | `noVNC\kiem\` | 0,75 |
| Bản tin bảo mật VI / EN + ghi chú phát hành + mục manual "Mật khẩu và mạng" | `122_Manual_AI` | 1 |

- **Máy đã giao:** dừng ≈ **1 giờ** (nạp project, cập nhật web, đổi mật khẩu cùng khách). Quay lui: project cũ.
- **Kiểm để bán:** ACC-01, 02, 03, 16, 18, 21, 34; ATK-03, 04, 05 (phần TCP), 10, 11.
- **Rủi ro còn lại:** máy không nối mạng: B (khách ký). Máy nối mạng: R-03, R-06 còn C → cần R1.
- **Câu bán:** *"Không còn mật khẩu mặc định; từ mạng không ai đổi được cài đặt máy; chủ và thợ vẫn rang trên web, mỗi người một tài khoản, mỗi lúc một người điều khiển."*

#### VH — Master / Công nhân: ẩn công thức rang (13,5 ngày · tuần 45–51/2026)

| Việc | Ở đâu | Công |
|---|---|---|
| Spec máy phụ `opState` + `Config.h` (`MACHINE_HAS_OPERATOR_MODE`, `OP_RELOCK_SEC`) | skill `quy-trinh-dieu-khien-may-rang`, `Config.h` | 1 |
| Nền thanh ghi `$M62…$M66`, `40126…40129`, khung `rwMemHMICfg()` 5 ô | `Define.h`, `Modbus_Master.h` | 1 |
| Móc lát 1 (`OperatorMode.h`, đã có + test 31/31) vào luồng: ngừng ghi số, tắt đồ thị, chặn hồ sơ ngoài mặt nạ 30 bit, 3 chốt chống rang lố, giữ / xả theo lỗi, `oplog.csv` | `Program.h`, `Modbus_Master.h` | 3 |
| Màn VẬN HÀNH trên v28 (lưới 30 "Hồ sơ N", vòng %, giai đoạn, còn lại, đèn 3 màu, E1–E9) + chọn tên + PIN công nhân + khoá màn hồ sơ / lịch sử / so sánh bằng cấp HMI | project v28 | 3 |
| Lua: không ghi đường cong khi `opMode = 1` | Lua USB | 0,5 |
| Web: vai trò Công nhân chỉ tiến độ; API mẻ cũ / Excel / Artisan chỉ Master | `panel_web.py`, `ui.html` | 2 |
| Thử 12 kịch bản trên board ảo + 2 mẻ máy thật | `fw_sim`, xưởng | 1,5 |
| Tờ A4 dán máy (9 mã lỗi + nút), 2 trang cho Master, biên bản bàn giao (giới hạn: cổng Artisan, RS485, thẻ nhớ → khoá tủ + niêm phong) | `manual-otl` | 1,5 |

- **Cần có trước:** R0 (đăng nhập web theo người). Không phụ thuộc R1 → **chủ máy chốt làm trước R1** (08/10).
- **Máy đã giao:** dừng ≈ 2 giờ (nạp firmware + HMI + web, tạo PIN công nhân, Master tích hồ sơ cho phép).
- **Kiểm để bán:** ACC-42…45, release-check, RAM < 88 %, 12 kịch bản board ảo.
- **Đã chốt 08/10:** kg mẻ công nhân nhập **trong dải Master đặt** (2 ô min / max, mặc định máy 30 kg = 24–36); công nhân chỉnh được **số mẻ cả ca** và **nạp tay ↔ tự động**.
- **Câu bán:** *"Master giữ bí mật công thức rang; công nhân chỉ chọn số hồ sơ và bấm rang, máy tự rang đúng hồ sơ, mẻ nào ai rang đều có ghi."*

#### R1 — Chốt chặn board + chế độ dịch vụ tại panel + an toàn điều khiển từ xa (14 ngày · tuần 51/2026 – 5/2027)

| Việc | Ở đâu | Công |
|---|---|---|
| G-1 giới hạn cứng + G-2 bản sao thông số trong board (dùng cơ chế `_R_CP` sẵn có) | firmware: lớp đọc `iMemHMI` (`Modbus_Master.h`), `Define.h` | 3 |
| G-3 phiên dịch vụ (ô ngoài vùng TCP, 15 phút, cấm bắt đầu mẻ) + nút / dải đếm ngược trên HMI | firmware `Program.h` + project HMI | 2 |
| G-4 ép làm nguội, G-5 báo cháy thắng lệnh, G-7 lọc Artisan, G-8 mất liên lạc HMI (đo hiện trạng trước — T-ACC-16) | firmware | 2,5 |
| ACC-33: soát mọi đường chép từ vùng TCP sang ô cờ | script `dpa_addr_usage` | 0,5 |
| RDP + khoá ghi, cập nhật skill `flash-stm32` (thử trên board thử ở xưởng) | ST-Link | 0,5 |
| **An toàn điều khiển từ xa:** dải "Đang điều khiển từ xa" (HMI); còi 5 s trước khởi động (W-6) và nhịp sống phiên từ xa (W-7) trong firmware; web ghi nhịp | HMI, firmware, `panel_web.py` | 1,5 |
| ATK-05, 06, 14, 15 trên board ảo `fw_sim`; ATK-14 trên máy thật có giám sát | xưởng | 1,5 |
| Hồ sơ rủi ro §3 + hướng dẫn lắp đặt (cáp thẳng, điều kiện không nối panel vào mạng xưởng) + manual "Chế độ dịch vụ" | `122_Manual_AI` | 1,5 |
| Soát mã (cppcheck + phiên soát) + release-check | — | 0,5 |

- **Không cần:** tủ điện, dây, EPLAN.
- **Máy đã giao:** dừng ≈ **1–2 giờ** (nạp firmware + HMI, thử ATK-14 nhanh). Quay lui: firmware cũ (gỡ RDP → xoá flash → nạp lại).
- **Kiểm để bán:** ACC-09, 10, 11, 19, 20, 25, 33, 34; release-check; RAM < 88 %.
- **Rủi ro còn lại:** không còn C; B: R-01, 02, 03, 06, 08, 13, **17, 18** (khách ký).
- **Câu bán:** *"Rang từ văn phòng được, nhưng máy luôn kêu báo trước khi khởi động và người ở máy luôn dừng được; lệnh từ mạng không thể làm máy cháy."*

#### R2 — Cổng web an toàn (4 ngày · tuần 6–7/2027)

- **Việc:** chọn / chuẩn bị PC riêng cho máy, nâng HĐH còn hỗ trợ, tắt SMB / RDP, tường lửa, không bắc cầu 2 card, HTTPS, tài khoản dịch vụ không quản trị, sao lưu hằng ngày, ảnh cài đặt chuẩn; quét nmap + ZAP.
- **Máy đã giao:** ≈ 2 giờ cấu hình lại PC (hoặc thay PC nếu khách muốn).
- **Kiểm:** ACC-15, 34; ATK-01, 02, 12.
- **Câu bán:** *"Xem mẻ và tải báo cáo từ văn phòng, máy tính cổng được khoá chặt và cập nhật đều."*

#### R3 — Tài khoản và phân quyền (13 ngày · tuần 8–13/2027)

- **Việc:** GĐ0 còn lại (cần Q12) → chốt §5.3 / §5.4; ma trận quyền; nút thợ khoá bằng lớp chạm, cấp ≥ 3 dùng `Level`; màn đăng nhập v28; khoá sai, `FirstLogin`; lớp chạm "cần cấp N"; báo cáo ẩn danh; break-glass; phụ lục manual; chấm UI/UX ≥ 84.
- **Máy đã giao:** 1–2 giờ + tạo tài khoản cùng khách.
- **Kiểm:** ACC-04…08, 17, 22, 34.
- **Câu bán:** *"Mỗi thợ một tài khoản; thợ chỉ rang, không đổi cài đặt; xem được ai làm gì."*

#### R4 — Thao tác thông minh (5 ngày · tuần 13–15)

- **Việc:** §5.13 điểm 1–8; đo UX-01…09 trên HMIApp; thử 3 thợ đeo găng.
- **Máy đã giao:** 1 giờ (+ đầu đọc nếu mua).
- **Kiểm:** ACC-26…32.
- **Câu bán:** *"Đăng nhập trong vài giây, trưởng ca sửa ngay trên máy thợ, máy tự nói vì sao bị chặn."*

#### R5 — Truy vết và tuân thủ EU (16 ngày · tuần 15–22)

- **Việc:** nhật ký chuỗi băm + neo (2 tệp 1 năm / 5 năm); kiểm phiên bản lúc chạy; báo cáo Excel nhật ký theo người; SBOM; thời gian hỗ trợ; quy trình lỗ hổng CRA; DPIA; manual VI / EN / DE (skill `manual-otl`, PDF có bookmark); đối chiếu điều khoản Phụ lục A.
- **Máy đã giao:** 1 giờ + giao tài liệu.
- **Kiểm:** ACC-12, 13, 14, 23, 24, 34; ATK-08, 12.
- **Câu bán:** *"Đủ hồ sơ an ninh mạng theo luật EU, mọi can thiệp vào máy có bằng chứng 5 năm."*

## 9. FMEA rút gọn

| Hỏng | Hậu quả | Biện pháp |
|---|---|---|
| Thu hẹp vùng TCP làm web mất chức năng | web không đọc / ghi được | kê đủ ô web trước (R0 việc 1), thử trên web 6092 trước khi nạp |
| Lỗi trong chốt chặn firmware | không có lớp cứng dự phòng → nguy cơ cháy (R-17) | giới hạn cứng trong mã, thử biên trên board ảo, ATK-14 máy thật, soát công cụ; ghi rủi ro còn lại |
| Phiên dịch vụ bị mở gián tiếp qua macro | mạng đổi được thông số | ACC-33 soát mọi đường chép; ATK-15 |
| Lọc gói bấm VNC ở máy chủ làm trễ / giật màn panel trên web | thợ khó rang qua web | đo độ trễ trước / sau (mục tiêu thêm < 50 ms); lọc chỉ đọc loại gói, không giải mã hình |
| Còi 5 s trước khởi động làm chậm thao tác quen tay | thợ khó chịu, tìm cách bỏ qua | 5 s chỉ áp lệnh khởi động (không áp gas / gió / trống ±); thời gian chỉnh theo Q17 |
| Thợ bị khoá giữa mẻ | không chỉnh gas | an toàn ở cấp 0; phiên đang mở không bị cắt |
| Quên mật khẩu Quản trị | không quản lý được | break-glass + cấp 10 có mặt |
| Bật `Level` trước khi có tài khoản | tự khoá ngoài máy | tạo Quản trị trước; thử HMIApp |
| Đặt RDP sai quy trình | không nạp lại theo cách cũ | thử trên board thử ở xưởng trước |
| PC cổng hỏng | mất web, máy vẫn chạy bằng HMI | máy không phụ thuộc cổng; dữ liệu mẻ có bản thẻ nhớ |
| HMIApp khác panel thật | đạt mô phỏng, hỏng xưởng | T-ACC-06, 08 chỉ kết luận trên panel |
| Không có người soát độc lập | lỗi lọt qua | công cụ tự động + phiên soát riêng + chủ máy chạy phiếu thử; kiểm xâm nhập ngoài (Q11) |

## 10. Câu hỏi chờ quyết

| Mã | Câu hỏi | Ảnh hưởng |
|---|---|---|
| ~~Q1~~ | **Chốt:** bộ đốt **có EN 298** của hãng → chủ máy gửi bản giấy chứng nhận + mã bộ điều khiển đốt để đưa vào hồ sơ | G1, hồ sơ EU |
| ~~Q2~~ | **Chốt: 3 cấp** — Công nhân · Master (thợ rang) · Quản trị (khách); OTL có tài khoản bảo trì riêng cùng cấp Quản trị (Q5). Bỏ cấp "Xem" (web chưa đăng nhập = chỉ xem) | §5.1, R3 |
| ~~Q3~~ | **Chốt: chỉ PIN**, không mua đầu đọc | §5.13, R4 |
| ~~Q4~~ | **Chốt:** biên cứng = **cài đặt hiện tại của từng máy** (gas tối đa `maxGasSet`, ngưỡng báo cháy 414 / 417, `coolTimer`); chỉ chế độ dịch vụ đổi được | §3.6, R1 |
| ~~Q5~~ | **Chốt:** khách giữ Quản trị (tạo / xoá thợ), OTL giữ tài khoản bảo trì riêng, mỗi lần vào ghi nhật ký | §5.10 |
| ~~Q6~~ | **Chốt:** dùng **PC có sẵn, Windows** (khoá lại cấu hình); mini PC chỉ là tuỳ chọn có phí | §5.6, R2 |
| Q8 | Tên thương mại các gói — **OTL đề xuất bảng dưới, chờ chủ máy duyệt** | §8.1 |
| ~~Q10~~ | **Chốt:** ma trận §3.1 là mặc định OTL, khách đổi được | §3 |
| ~~Q11~~ | **Chốt: không thuê** kiểm xâm nhập ngoài; tự thử theo danh sách ACC | §5.11, §7.2 |
| **Q12** | **Chủ máy tạo** 1 tài khoản Master + 1 Công nhân trong DIAScreen trên bản sao AP4I, gửi file → Claude thử trên HMIApp | R3 |
| ~~Q13~~ | **Chốt: 10 người / máy** (danh sách chọn tên vừa một màn) | §5.13 |
| ~~Q14~~ | **Chốt:** máy **đã có CE** → không thuê chuyên gia; OTL cập nhật hồ sơ kỹ thuật CE (đánh giá rủi ro bổ sung cho chốt firmware + điều khiển từ văn phòng) trước khi bán EU từ 20/01/2027 | bán EU từ 20/01/2027 |
| ~~Q15~~ | **Đã chốt 08/10:** rớt mạng > 60 s giữa mẻ → **rang tiếp**, khoá tăng gas, chuông + chữ trên panel | W-7, R1 |
| ~~Q16~~ | **Đã chốt 08/10:** web đã đăng nhập = toàn quyền; **nút Khoá web tại máy** (chỉ khoá web, giữ trạng thái khi mất điện) | W-4 |
| ~~Q17~~ | **Chốt: 5 s, chỉ lệnh khởi động** (Start batch, bật lửa, Charge, mixer / xả khay); tăng giảm gas / gió / trống không kêu | W-6, R1 |

**Tên gói đề xuất (Q8 — chờ chủ máy duyệt):**

| Mã | Tên tiếng Việt | Tên tiếng Anh |
|---|---|---|
| R0 | Khoá Cơ Bản | Secure Basic |
| VH | Giữ Bí Mật Công Thức | Recipe Guard |
| R1 | Điều Khiển Từ Xa An Toàn | Safe Remote |
| R2 | Cổng Văn Phòng | Office Gateway |
| R3 | Tài Khoản Theo Người | Team Access |
| R4 | Đăng Nhập Nhanh | Quick Login |
| R5 | Hồ Sơ Châu Âu | EU Compliance |

## Phụ lục A — Điều khoản cần đối chiếu nguyên văn

| Điều khoản | Dùng ở | Cần xác nhận | Người | Gói |
|---|---|---|---|---|
| QĐ (EU) 2023/1230 Phụ lục III §1.1.9, §1.2.1 | M5, 5.7 | "bằng chứng can thiệp", 5 năm | OTL kỹ thuật | R1 |
| CRA Đ.13, Đ.14, Phụ lục I | 5.8, 5.11 | thời gian hỗ trợ; 24 h / 72 h / 14 ngày | OTL kỹ thuật | R5 |
| EN ISO 12100 §6.2.11.10; EN 60204-1 | 5.2 | chọn chế độ khoá được bằng **mã truy cập** (đăng nhập) thay chìa | OTL kỹ thuật | R1 |
| EN ISO 13849-1 | 3.6 | chốt chặn firmware không có PL — hệ quả cho hồ sơ an toàn | OTL kỹ thuật, ghi vào hồ sơ CE có sẵn (Q14) | R1 |
| IEC 62443-4-2 CR 1.1, 1.3, 1.5, 1.7, 1.11, 2.1, 2.5, 2.8, 2.11, 5.1, 7.6, 7.7 | §6 | yêu cầu mở rộng cho SL 2 | OTL kỹ thuật | R3 |
| IEC 62443-4-1 | 5.11 | độc lập của người soát / kiểm | OTL kỹ thuật | R0 |
| EN 298, EN 746-2 | 3.6 | chứng từ bộ đốt có sẵn | chủ máy | R1 |
| BSI ORP.4 | 5.3 | đổi mật khẩu | OTL kỹ thuật | R3 |
| BetrVG §87 | 5.9 | phạm vi đồng thuận | khách / luật sư | trước giao máy Đức |

# Kế hoạch an ninh truy cập và quản lý tài khoản — máy rang OTL-30A (HMI Delta DOP-110WS)

| Mục | Nội dung |
|---|---|
| Bản | **Rev 8 — 08/10/2026** (Rev 1–7 cùng ngày ở `luu-tru/tai-khoan-rev1…7/`) |
| Trạng thái | Đề xuất chờ duyệt — **chưa sửa file .dpa, firmware, web hay mạng nào** |
| Phạm vi | Máy OTL-30A: board STM32, HMI Delta DOP-110WS (v28, đo trên bản AP4I và panel thật tại xưởng 08/10), cổng web 6081 / noVNC, mọi đường nối ra ngoài |
| Khung | IEC 62443-3-2 (rủi ro) → 62443-3-3 / 4-2 (yêu cầu) / 4-1 (phát triển) → Quy định Máy (EU) 2023/1230 + CRA (EU) 2024/2847 |

## 0. Tóm tắt cho người duyệt

- **Hiện trạng:** máy gần như chưa có kiểm soát truy cập: 5 / 1 780 phần tử HMI có cấp quyền; VNC, eRemote còn mật khẩu mặc định và **đang mở trên panel thật** (quét 08/10); Modbus 502 không xác thực; cổng web chạy trên máy kỹ thuật Windows 10 hết hỗ trợ, noVNC mở cho cả LAN, web chưa chống lệnh giả (CSRF).
- **Rủi ro nặng nhất** (vùng C — không chấp nhận): kẻ trong mạng xưởng điều khiển máy → tăng gas / tắt làm nguội → **cháy lồng** (R-01…R-03, R-06, R-13).
- **Hướng giải:** (1) đóng đường vào: tách mạng máy, đổi mật khẩu, tắt dịch vụ, cổng web chuyên dụng; (2) **chìa khoá cứng** cho thông số kỹ thuật / bảo vệ, board là nơi quyết định; (3) tài khoản cá nhân + nhật ký chống sửa; (4) **lớp bảo vệ cứng cho mọi chỗ có thể cháy** (§3.6: bộ đốt EN 298, STB, bảo vệ khay làm nguội và buồng đốt khói); (5) **thao tác nhanh hơn hiện tại** dù có đăng nhập (§5.13).
- **Kết luận quan trọng nhất:** chỉ đóng đường vào **chưa đủ** — sau khi tách mạng, kẻ tấn công vẫn còn đường qua mạng máy (khả năng mức 2), mà hậu quả vẫn là cháy → vùng **C, không giao máy được**. **Lớp bảo vệ cứng §3.6 là điều kiện bắt buộc** để giao máy, không phải tuỳ chọn.
- **Không đạt được bằng thiết kế này:** chống sửa firmware board (STM32F103 không khởi động an toàn) — giảm bằng khoá đọc / ghi flash + tủ khoá + kiểm phiên bản, **ghi là rủi ro còn lại**.
- **Phát hành theo 6 gói, gói nào xong là bán được ngay** (§8.1) — không chờ đủ 100 %: **R0** Bảo mật cơ bản (bán từ tuần 43/2026, vá miễn phí máy đã giao) → **R1** An toàn cứng + chìa dịch vụ (tuần 50, đủ bán EU sau 20/01/2027 cho máy không nối mạng) → **R2** Cổng từ xa an toàn (tuần 1/2027) → **R3** Tài khoản (tuần 8) → **R4** Thao tác thông minh (gói bán thêm, tuần 10) → **R5** Truy vết và tuân thủ EU (tuần 17, trước hạn CRA 11/12/2027). 65 người-ngày, một người làm 50 % thời gian. Chi phí vật tư / dịch vụ: khung dự toán §8.2.
- **Cần quyết ngay:** Q1 (bộ đốt có EN 298?), Q9 (lớp bảo vệ cứng §3.6), Q12 (tạo một tài khoản thử trong DIAScreen để đo nốt).

Lịch sử phản biện ("kỹ sư châu Âu khó tính"): Rev 1 = 52 · Rev 2 ≈ 67 · Rev 3 ≈ 73 · Rev 4 ≈ 77 · Rev 5 ≈ 81. Rev 5 sửa: khả năng "sau biện pháp" đúng theo chính thang §3.1 (đổi kết luận: lớp cứng bắt buộc), liệt kê mọi chỗ có thể cháy, khung dự toán chi phí, trừ Tết, làm rõ GDPR ↔ 5 năm; thêm §5.13 tối ưu thao tác. **Rev 6:** đo đạt lớp chạm phủ (T-ACC-09) trên HMIApp; sửa "nâng quyền tạm" cho khớp giới hạn **một phiên** của Delta (tách "người vận hành" khỏi "phiên quyền", nút việc của thợ khoá bằng lớp chạm thay cho `Level`); thêm 3 ca đo T-ACC-11…13, mỗi ca có đường lui. **Rev 7 (theo yêu cầu chủ máy):** bỏ "Đợt A / B", chia thành **6 gói R0…R5, gói nào xong là bán được** — luật "bán được" 7 điểm, mỗi yêu cầu ACC gắn vào đúng một gói, bảng gói tối thiểu theo thị trường và thời điểm, đường nâng cấp cho máy đã giao. **Rev 8:** thêm §8.4 đặc tả chi tiết từng gói (việc cụ thể + file, không gồm, cần có trước, giao gì, nâng cấp máy đã giao + thời gian dừng + quay lui, kiểm để được bán, rủi ro còn lại, công, câu bán hàng).

---

## 1. Mục tiêu, vai trò, ranh giới, giả định

**Mục tiêu đo được:**
- M1 — Mọi thay đổi lên máy gắn được với **một người** hoặc **một thiết bị đã cho phép**.
- M2 — Không thông số kỹ thuật / bảo vệ nào đổi được nếu không có chìa khoá tại máy; nhóm bảo vệ thêm điều kiện máy an toàn — **bất kể lệnh đến từ đâu**.
- M3 — Xuất xưởng không còn mật khẩu mặc định / dịch vụ thừa (CRA "an toàn mặc định").
- M4 — Đăng nhập không bao giờ cản việc đưa máy về trạng thái an toàn.
- M5 — Có bằng chứng (nhật ký, phiên bản) đủ cho hồ sơ kỹ thuật theo Quy định Máy và CRA.

**Vai trò theo chuẩn:** OTL = nhà sản xuất máy và tích hợp hệ thống máy (IEC 62443-3-2 cho máy như một hệ; 4-1 cho phần mềm OTL viết). Khách = chủ tài sản (ký ngưỡng rủi ro cuối, quản mạng xưởng, quản người dùng). Delta = nhà cung cấp thành phần (panel, DIAScreen).

**Hệ thống đang xét (SuC):** board + thiết bị RS485 + HMI + cổng web (kể cả màn cảm ứng gắn cổng) + switch máy. Ngoài ranh giới: mạng xưởng, Internet, máy tính người dùng.

**Giả định phải xác nhận** (sai thì đổi kết luận):
- G1 — Giám sát lửa do **bộ điều khiển đầu đốt rời** làm, đạt EN 298, cắt gas độc lập board (board chỉ đọc tín hiệu lửa CH1). Chưa có chứng từ → Q1.
- G2 — Dừng khẩn cấp là mạch cứng (EN ISO 13850).
- G3 — Khách không đặt máy trực tiếp ra Internet.
- G4 — Lệnh điều khiển từ web chỉ phát từ **màn cảm ứng gắn cổng web, đặt cạnh máy**; trình duyệt ở mạng xưởng chỉ xem (khớp web hiện tại: lệnh chỉ nhận từ máy cạnh máy rang).

## 2. Hiện trạng đo được (08/10/2026)

| # | Mục | Đo | Đánh giá |
|---|---|---|---|
| H1 | Cấp quyền phần tử | 5 / 1 780 phần tử có `Level > 0`; **33 ô nhập cài đặt** cấp 0 | ❌ |
| H2 | HMIApp thực thi cấp quyền (T-ACC-00) | chạm nút cấp 2 → bị chặn, **không báo gì**; nút cấp 1 → hộp Login Delta | ✅ đo được trên HMIApp · ⚠ im lặng |
| H3 | Cài đặt an ninh project | `CyberSecurity=0`, `FirstLogin=0`, `PasswordPolicy=0`, `EnableLoginFailCheck=0`, không tự đăng xuất | ❌ |
| H4 | Nhật ký thao tác | `LogEnable=1` nhưng mọi người là "Default user"; ngày dạng tháng/ngày | ⚠ |
| H5 | eRemote | bật, mật khẩu **12345678**, cổng 12348 **mở trên panel thật** | ❌ |
| H6 | VNC panel | bật, mật khẩu **12345678**, 5900 + 5800 **mở trên panel thật**, không TLS | ❌ |
| H7 | Cổng nạp project 12346 | **mở trên panel thật** | ⚠ cần mật khẩu nạp |
| H8 | CODESYS / tài khoản PLC | `Administrator / 12345678` (không dùng); macro con 512 mật khẩu mặc định | ⚠ |
| H9 | Modbus TCP 502 của panel | mở $0…$1023 + $M0…, **không xác thực**, đọc được từ laptop xưởng 08/10 | ❌ |
| H10 | Cổng Artisan (UART4 board) | ghi được thanh ghi khi `PC_CONTROL` bật (người dùng bật) | ⚠ |
| H11 | Nạp firmware | SWD / nối tiếp, **không ký**, STM32F103 không khởi động an toàn; **chưa bật khoá đọc flash (RDP)** | ⚠ |
| H12 | Board — chân vào | chỉ dùng CH1 (tín hiệu lửa); **CH2…CH6 trống** | ✅ lắp chìa khoá không đổi phần cứng |
| H13 | Board — khoá theo trạng thái | có "Locked by controller"; kế hoạch chế độ vận hành W40126–129 (chưa nạp) | ✅ |
| H14 | Thời gian chờ lửa | **firmware** chờ CH1 tối đa 60 s (premix 65 s) rồi cắt gas | ⚠ một phần chuỗi đánh lửa trong phần mềm |
| H15 | Web 6081 — đăng nhập | `bao_ve.py` có sẵn (PBKDF2, khoá 5 lần, `SameSite=Strict`) nhưng **chưa bật** | ⚠ |
| H16 | Web 6081 — nguồn lệnh | **không kiểm Origin / Referer** → trang độc trên chính PC gửi được lệnh POST (CSRF) | ❌ |
| H17 | Báo cáo "hành vi thợ" | đang bật, theo mẻ; có tài khoản cá nhân sẽ thành theo người | ⚠ GDPR / luật lao động |
| H18 | PC cổng web hiện tại | **Windows 10 Home — hết hỗ trợ 14/10/2025**; máy kỹ thuật dùng chung (TIA, VMware) | ❌ |
| H19 | Cổng nghe trên PC đó | **0.0.0.0:6080 noVNC** (cả LAN mở được màn panel), 6081, SMB 445/139, 135, 80, 102, 902/912 | ❌ |
| H20 | `CyberSecurity=1` (T-ACC-02) | DIAScreen **chặn biên dịch** khi mật khẩu VNC còn mặc định | ✅ dùng làm cổng chặn phát hành |
| H21 | `LevelPrompt=1` (T-ACC-02) | không mở hộp đăng nhập; chồng **ổ khoá vàng** che chữ, đè biểu tượng v28 | ⚠ không dùng |
| H22 | Hộp Login Delta (T-ACC-01) | bắt buộc tên tài khoản; "Security Login" = chỉ mật khẩu; **12345678 bị từ chối** ("Invalid account or password") | ✅ không vào được bằng mật khẩu mặc định — cần tài khoản thử để đo tiếp (Q12) |
| H23 | Khối điều khiển hệ thống (W40057) | ghi cấp quyền qua đây **không tác dụng** (`CtrlUserLevelVar=None`) | ✅ giữ, cấm bật |
| H24 | Lua `account.*` | `Add/Login` lỗi trên HMIApp; **`account.GetPassword` trả mật khẩu dạng rõ** (sách Lua Delta) | ⚠ ai nạp được project có Lua là đọc được mọi mật khẩu |
| H25 | Đường mạng laptop ↔ panel | nhiều card 169.254 → phải thêm route riêng mới tới panel | ℹ ghi vào hướng dẫn bảo trì |

## 3. Đánh giá rủi ro (IEC 62443-3-2)

### 3.1 Thang và ma trận tra (không nhân)

| Mức | Khả năng (L) | Hậu quả (I) |
|---|---|---|
| 1 | Cần có mặt tại máy + công cụ chuyên dụng + kiến thức Delta | Mất dữ liệu / làm lại mẻ |
| 2 | Cần quyền vào mạng máy hoặc biết hệ Delta | Hỏng mẻ, dừng ≤ 1 ca, lộ dữ liệu không nhạy cảm |
| 3 | Công cụ phổ biến (quét cổng, mật khẩu mặc định) từ mạng xưởng | Hỏng thiết bị, dừng > 1 ca, vi phạm GDPR |
| 4 | Tự động / không cần kỹ năng khi máy nối mạng | **Cháy lồng / buồng đốt, nguy cơ thương tích** |

| I \ L | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| 1 | A | A | A | B |
| 2 | A | A | B | B |
| 3 | A | B | C | C |
| 4 | **B** | C | C | C |

**A** chấp nhận · **B** chỉ chấp nhận khi biện pháp đã kiểm + chủ tài sản ký · **C** không chấp nhận, phải giảm trước khi giao máy. Hậu quả 4 **không bao giờ** là A; muốn hạ khỏi mức 4 phải có lớp bảo vệ không phụ thuộc phần mềm (§3.6).

### 3.2 Vùng và đường nối

```
   [Z5 Internet / OTL từ xa] --C7 (VPN do khách quản, mặc định TẮT)----------+
   [Z4 Mạng xưởng] --C4 (HTTPS 6081, CHỈ XEM)-------------------------------+--> [Z3 Cổng web + màn cảm ứng cạnh máy]
                                                                                   |  C2 mạng máy riêng: 502, 5900 chỉ xem, giờ
   [Z7 Laptop bảo trì] --C3 (cổng switch bảo trì, mở bằng chìa DỊCH VỤ)-------> [Z2 HMI DOP-110WS]
   [USB thẻ nhớ] --C5------------------------------------------------------------> [Z2]
                                                                                   |  C1 RS485 Modbus RTU
   [Z6 PC Artisan] --C8 (UART4, PC_CONTROL do người bật)-------------------------> [Z1 Board STM32 + thiết bị RS485]
   [Bộ nạp SWD] --C6 (trong tủ khoá)----------------------------------------------> [Z1]
   [Chìa khoá DỊCH VỤ] --C9 (dây cứng CH2)----------------------------------------> [Z1]
   [Bộ đốt EN 298 + STB + E-stop] ---- mạch cứng, NGOÀI phạm vi phần mềm (G1, G2)
```

Z6, Z7 là vùng tạm (chỉ nối khi dùng); yêu cầu với chúng ghi trong hướng dẫn bảo trì (máy có diệt virus, không dùng chung USB…).

### 3.3 Tác nhân đe doạ

| Mã | Tác nhân | Năng lực | Đường vào |
|---|---|---|---|
| TA1 | Thợ tò mò / bất cẩn | thấp, có mặt | màn HMI, USB |
| TA2 | Nhân viên bất mãn | trung bình, biết mật khẩu chung | HMI, mạng xưởng, laptop |
| TA3 | Mã độc trong mạng xưởng | tự động, quét cổng, mật khẩu mặc định | C4; C2 nếu không tách mạng |
| TA4 | Kẻ tấn công Internet | cao, chỉ khi máy lộ ra ngoài | C7, cấu hình sai |
| TA5 | Chuỗi cung ứng | project / firmware giả, USB nhiễm | C3, C5, C6 |

### 3.4 Sổ rủi ro (L, I → vùng; "sau" tách hai trường hợp)

**Cách chấm "sau biện pháp" (sửa ở Rev 5):** đóng đường mạng xưởng chỉ hạ khả năng xuống **mức 2** (kẻ tấn công vẫn còn đường qua mạng máy — chiếm cổng web hoặc cắm vào switch), **không** xuống mức 1. Mức 1 chỉ dùng khi đường vào còn lại **bắt buộc có mặt tại máy + chìa / mở tủ**. Cột cuối giả định đã có **toàn bộ lớp cứng §3.6** (không chỉ STB bộ đốt).

| Mã | Kịch bản | Trước | Biện pháp (§) | Sau — chưa có lớp cứng §3.6 | Sau — có lớp cứng §3.6 |
|---|---|---|---|---|---|
| R-01 | Mã độc dò VNC 12345678 → điều khiển màn HMI → tăng gas / tắt làm nguội | 3,4 **C** | tách mạng, đổi mật khẩu, VNC chỉ xem (5.5) | 2,4 **C** | 2,3 **B** |
| R-02 | Ghi Modbus 502 từ máy lạ | 3,4 **C** | chỉ cổng web vào được Z2 (5.5); chìa khoá (5.2) | 2,4 **C** | 2,3 **B** |
| R-03 | Người trong LAN mở noVNC 6080 | 3,4 **C** | noVNC chỉ 127.0.0.1, sau đăng nhập (5.6) | 2,4 **C** | 2,3 **B** |
| R-04 | Thợ đổi thông số kỹ thuật / bảo vệ trên HMI | 3,3 **C** | cấp quyền + chìa khoá + board kiểm trạng thái (5.1, 5.2) | 1,3 A | 1,3 A |
| R-05 | Dùng chung mật khẩu → nhật ký vô nghĩa | 4,2 B | tài khoản cá nhân (5.3) | 2,2 A | 2,2 A |
| R-06 | PC cổng (Win 10 hết hỗ trợ) bị nhiễm → bàn đạp vào C2 | 3,4 **C** | cổng chuyên dụng (5.6) | 2,4 **C** | 2,3 **B** |
| R-07 | Nạp project HMI giả qua 12346 / USB | 2,3 B | mật khẩu nạp, cấm tải ngược, cổng bảo trì sau chìa (5.5, 5.8) | 1,3 A | 1,3 A |
| R-08 | Nạp firmware giả qua SWD / nối tiếp | 1,4 **B** | tủ khoá, RDP + khoá ghi, kiểm phiên bản (5.8) | 1,4 **B — rủi ro còn lại, chủ tài sản ký** | 1,3 A |
| R-09 | Sửa / xoá nhật ký che sự cố | 2,3 B | chuỗi băm + neo ngoài (5.7) | 1,2 A | 1,2 A |
| R-10 | Khoá tài khoản giữa mẻ | 2,4 **C** | an toàn ở cấp 0; khoá không cắt phiên (5.3) | 1,2 A | 1,2 A |
| R-11 | Báo cáo theo người dùng sai mục đích | 3,2 B | tắt mặc định, ẩn danh, DPIA (5.9) | 1,2 A | 1,2 A |
| R-12 | Truy cập từ xa OTL bị lạm dụng | 2,4 **C** | khách bật có hạn; thông số bảo vệ cần chìa tại máy (5.10) | 1,3 A | 1,3 A |
| R-13 | Trang độc trên PC gửi lệnh tới 6081 (CSRF) | 3,4 **C** | kiểm Origin + mã chống CSRF + đăng nhập (5.11) | 2,4 **C** | 2,3 **B** |
| R-14 | Laptop bảo trì cắm switch máy ghi 502 | 2,4 **C** | cổng bảo trì chỉ có điện khi chìa ở DỊCH VỤ (5.5) — cần chìa + có mặt | 1,4 **B** | 1,3 A |
| R-15 | Ai nạp được project có Lua đọc mọi mật khẩu (`GetPassword`, H24) | 2,3 B | cấm tải ngược + mật khẩu nạp; project chỉ ở kho OTL; mật khẩu khác nhau từng máy (5.8) | 1,3 A | 1,3 A |
| R-16 | Chìa bỏ quên ở DỊCH VỤ → lệnh mạng sửa được thông số kỹ thuật | 3,3 **C** | board **không cho bắt đầu mẻ** khi chìa ở DỊCH VỤ + cảnh báo sau 30 phút (5.2) | 1,3 A | 1,3 A |

**Kết luận:**
- **Chưa có lớp cứng §3.6:** 5 rủi ro (R-01, R-02, R-03, R-06, R-13) vẫn ở **C** → **không giao máy được**. Biện pháp mạng / phần mềm đúng nhưng không đủ, vì hậu quả vẫn là cháy.
- **Có lớp cứng §3.6:** không còn C; 5 rủi ro trên ở **B** + R-08 ở B → giao máy được, chủ tài sản ký 6 rủi ro còn lại; còn lại A.
- Vì vậy Q9 không còn là "có thêm không" mà là "chọn thiết bị nào" (§3.6, §8.2).

### 3.5 Mức mục tiêu (SL-T) và khả năng thực (SL-C)

SL-C là ước lượng của OTL (Delta chưa có chứng nhận 62443-4-2 cho DOP-100). FR1 xác thực · FR2 kiểm soát sử dụng · FR3 toàn vẹn · FR4 bảo mật dữ liệu · FR5 hạn chế luồng · FR6 phản ứng sự kiện · FR7 sẵn sàng.

| Vùng | FR | SL-T | SL-C | Biện pháp bù | Kết quả |
|---|---|---|---|---|---|
| Z1 Board | FR1 | 2 | 0 (Modbus RTU / UART) | chỉ C1 / C8 nói được với board; chìa khoá CH2 | **đạt nhờ bù** |
| Z1 | FR2 | 2 | 1 (khoá theo trạng thái) | chìa khoá + điều kiện máy an toàn + cấm bắt đầu mẻ khi DỊCH VỤ | đạt nhờ bù |
| Z1 | FR3 | 2 | 0 | RDP mức 1 + khoá ghi, tủ khoá, kiểm phiên bản lúc chạy | **KHÔNG đạt** — thay được firmware khi có mặt + mở tủ; chỉ phát hiện được, không ngăn được → R-08 rủi ro còn lại |
| Z1 | FR5 | — | — | board không có Ethernet | không áp dụng |
| Z2 HMI | FR1 | 2 | 1–2 (đo nốt T-ACC-01, 03, 06) | PIN / RFID, khoá sai, `CyberSecurity=1` | đạt nếu GĐ0 xác nhận; nếu không → phương án B (§5.4), FR1 = 1 |
| Z2 | FR2 | 2 | 2 (`Level` thực thi, H2) | ma trận quyền | đạt |
| Z2 | FR3 | 2 | 1 | mật khẩu nạp, cấm tải ngược, mã băm phát hành | đạt nhờ bù |
| Z2 | FR4 | 1 | 0–1 | VNC chỉ trong mạng máy, chỉ xem | đạt nhờ bù |
| Z2 | FR5 | 2 | 0 (502 mở mọi IP) | tách mạng máy (C2 chỉ có cổng web + HMI) | đạt nhờ bù — **điều kiện lắp đặt bắt buộc** |
| Z2 | FR6 | 1 | 1 | nhật ký có tên + chuỗi băm ở cổng | đạt |
| Z3 Cổng | FR1–7 | 2 | 0–1 hiện tại → 2 sau §5.6, §5.11 | — | đạt khi có gói R2 |

Hồ sơ CRA ghi rõ: nếu khách nối HMI thẳng vào mạng xưởng (bỏ cổng web) thì Z2 FR5 và Z1 FR1 **không còn đạt** — đây là điều kiện sử dụng trong hướng dẫn lắp đặt.

### 3.6 Phân loại thông số bảo vệ

| Chức năng | An toàn chức năng? | Đang ở đâu | Đề xuất |
|---|---|---|---|
| Giám sát lửa, thời gian an toàn đánh lửa | **CÓ** (EN 746-2, EN 298) | bộ đốt rời + firmware chờ 60 / 65 s | thời gian an toàn **do bộ đốt EN 298 giữ**; firmware là lớp thứ hai, hằng số trong mã, **không sửa được từ HMI** |
| Chống cháy lồng / buồng đốt (quá nhiệt) | **CÓ** (hậu quả 4) | ngưỡng báo cháy firmware (401–430) | thêm **STB (EN 14597 / EN 60730-2-9)** cắt gas bằng mạch cứng; ngưỡng firmware thành báo sớm, để sau chìa khoá |
| Dừng khẩn cấp | **CÓ** (EN ISO 13850) | mạch cứng | giữ |
| Giới hạn gas tối đa, giới hạn ET/BT điều khiển | không (khi đã có EN 298 + STB) | firmware | chìa khoá + máy an toàn |
| Thời gian cửa, mixer, PID, cân | không | firmware | chìa khoá |

**Mọi chỗ có thể cháy và lớp cứng tương ứng** (sửa ở Rev 5 — STB bộ đốt một mình không phủ hết):

| Chỗ | Kịch bản do điều khiển sai / tấn công | Lớp cứng đề xuất (không qua board / HMI) | Cần xác nhận |
|---|---|---|---|
| Buồng đốt, đầu đốt | mở gas không có lửa, gas quá lớn | bộ đốt EN 298 (giám sát lửa, thời gian an toàn) | Q1 — chứng từ bộ đốt |
| Lồng rang | gas để cao, quá nhiệt hạt → cháy hạt | **STB** đo ET / khí thải, cắt gas bằng mạch cứng, reset tay | điểm đặt, vị trí đầu dò |
| Khay làm nguội | xả hạt nóng rồi **tắt quạt / mixer làm nguội** → hạt tự cháy | rơ le / mạch cứng giữ quạt + mixer làm nguội chạy tối thiểu N phút sau xả (timer cứng, không qua board) **hoặc** cảm biến nhiệt khay → còi + phun nước tay | thời gian làm nguội tối thiểu; có sẵn mạch nào chưa |
| Buồng đốt khói (afterburner) | tắt / giữ sai, quá nhiệt ống | bộ đốt riêng có giám sát lửa + STB ống khói | máy có afterburner không (theo cấu hình) |
| Cyclone / ống thu vỏ lụa | tàn lửa theo gió → cháy vỏ lụa | bảo trì vệ sinh (manual) + cảm biến nhiệt ống (tuỳ chọn) | — |

Lớp cứng phải hoạt động **khi board / HMI hỏng hoặc bị điều khiển sai** — kiểm bằng cách cho board ra lệnh sai trên máy thật có giám sát (ATK-14).

Đánh giá PL (EN ISO 13849-1) cho các chức năng "CÓ" thuộc hồ sơ an toàn máy, không thuộc kế hoạch này.

## 4. Cơ sở chuẩn

| Văn bản | Bắt buộc từ | Đòi gì ở đây |
|---|---|---|
| Quy định Máy (EU) 2023/1230 | **20/01/2027** | chống làm hỏng / can thiệp, bằng chứng can thiệp, nhật ký phiên bản phần mềm an toàn 5 năm |
| CRA (EU) 2024/2847 | báo cáo **11/09/2026** (đang hiệu lực) · toàn bộ **11/12/2027** | đánh giá rủi ro có tài liệu, an toàn mặc định, kiểm soát truy cập, nhật ký, cập nhật bảo mật, SBOM, thời gian hỗ trợ, quy trình lỗ hổng |
| IEC 62443-3-2 / 3-3 / 4-1 / 4-2 / 2-4 | chuẩn hài hoà để chứng minh | §3, yêu cầu CR / SR, phát triển an toàn, dịch vụ từ xa |
| EN ISO 12100, EN 60204-1, EN ISO 13849-1, EN ISO 13850, EN 746-2, EN 298, EN 14597 | theo QĐ Máy | chọn chế độ có khoá; dừng luôn dùng được; HMI không là chức năng an toàn; bộ đốt, STB |
| BSI IT-Grundschutz ORP.4, ICS-Kompendium | thực hành Đức | tài khoản cá nhân, quyền tối thiểu, không ép đổi mật khẩu định kỳ |
| GDPR, BetrVG §87, Data Act (EU) 2023/2854 | đang hiệu lực | dữ liệu người lao động, hội đồng lao động, khách truy cập được dữ liệu máy |

## 5. Thiết kế

### 5.1 Vai trò và quyền

| Vai trò | Cấp Delta | Chìa DỊCH VỤ | Được làm |
|---|---|---|---|
| Chưa đăng nhập | 0 | — | xem; **Dừng, tắt gas, xả, làm nguội, xác nhận cảnh báo an toàn** |
| Thợ rang | 1 | — | bắt đầu mẻ, Charge / Drop, chỉnh gas / gió / trống trong giới hạn, chọn hồ sơ, ghi chú mẻ |
| Trưởng ca | 3 | — | sửa / lưu / xoá hồ sơ, chế độ xả khay, xuất dữ liệu, xoá đồ thị / nhật ký mẻ |
| Kỹ thuật | 5 | **cần** | thời gian cửa, PID, cân, cảm biến, mixer, Preheat |
| Kỹ thuật — nhóm bảo vệ | 5 | **cần** + máy an toàn | giới hạn gas, giới hạn ET / BT, ngưỡng báo sớm |
| Quản trị (khách) | 8 | — | tài khoản, mật khẩu, mạng, xuất nhật ký |
| OTL — siêu mật khẩu | 10 | — | nạp / tải project; riêng từng máy, niêm phong |

Ma trận từng phần tử lập từ `phan-tu.csv` ở gói R3; bộ gác kiểm 0 lệch.

### 5.2 Chìa khoá DỊCH VỤ

- Công tắc chìa 2 vị trí **VẬN HÀNH / DỊCH VỤ** trên cửa tủ, rút chìa được chỉ ở VẬN HÀNH; vào **CH2** board, 24 V, thường mở → mất dây = VẬN HÀNH.
- Board đọc CH2 (lọc 200 ms), báo ra một thanh ghi chỉ đọc. Board **từ chối** mọi lệnh ghi nhóm kỹ thuật / bảo vệ khi VẬN HÀNH; nhóm bảo vệ thêm điều kiện **gas tắt, không có mẻ, BT dưới ngưỡng** — bất kể nguồn lệnh (HMI, Artisan, Modbus).
- **Chìa ở DỊCH VỤ: board không cho bắt đầu mẻ** (ép rút chìa trước khi chạy — tinh thần chọn chế độ của EN 60204-1); máy rảnh mà chìa ở DỊCH VỤ quá 30 phút → cảnh báo trên HMI và web.
- Cùng chìa mở **cổng bảo trì** của switch máy (rơ le cấp nguồn cổng đó, §5.5 F3).
- Mỗi lần chuyển chìa → một mã sự kiện; HMI hiện trạng thái chìa ở dải tiêu đề.
- Ghép vào lát 2 kế hoạch chế độ vận hành (W40126–129).

### 5.3 Xác thực, phiên, phản hồi

| Mục | Thợ rang | Cấp 3 trở lên |
|---|---|---|
| Đăng nhập | tên + PIN 6 số, **hoặc** thẻ RFID (Q3) | tên + mật khẩu ≥ 10 ký tự, chữ hoa / thường / số |
| Lần đầu | bắt đổi (`FirstLogin`) | bắt đổi |
| Đổi định kỳ | không ép; đổi khi nghi lộ (BSI ORP.4) | không ép; cấm dùng lại 5 mật khẩu gần nhất |
| Sai liên tiếp | 5 lần → khoá 5 phút | 5 lần → khoá, Quản trị mở |
| Hết phiên | **theo trạng thái máy** (§5.13): đang rang / làm nguội → giữ; rảnh + 10 phút không chạm → hạ quyền | nâng quyền tạm, tự trả sau 2 phút (§5.13) |

- Hết phiên / bị khoá **chỉ hạ quyền**, không dừng quá trình; phiên đang mở không bị cắt.
- Cách đăng nhập, nâng quyền, đổi người cụ thể ở **§5.13**.
- **Phản hồi khi thiếu quyền (chốt một kiểu):** giữ `LevelPrompt=0` (H21). Mỗi nút có cấp > 0 có biểu tượng khoá nét mảnh v28 + dòng "Cần cấp N". Đè lên nút một **lớp chạm trong suốt cấp 0**, chỉ hiện khi `CurrentUserLevel < N` (bit do macro tính — `CurrentUserLevel` đọc được bằng macro, đo AP0.12); chạm vào lớp này → mở màn đăng nhập 15 kèm dòng "Thao tác này cần cấp N". Đủ cấp thì lớp ẩn, nút thật nhận chạm.
- Hộp Login: tắt "Remember Account"; màn 15 về sau làm kiểu v28 bằng tham số nội bộ `Login` / `SetUserAccount`; **không** quản tài khoản bằng Lua (H24).
- **Cổng chặn phát hành:** bản giao khách bắt buộc biên dịch với `CyberSecurity=1` (H20).

### 5.4 Phương án B — nếu tài khoản cá nhân trên panel không dùng được

Kích hoạt khi GĐ0 cho thấy không tạo / quản được tài khoản trên panel mà không cần DIAScreen, hoặc khoá sai / tự đăng xuất không chạy trên panel thật.
- **B1:** tài khoản cá nhân tạo trong DIAScreen lúc bàn giao; thêm / bớt người bằng nút hệ thống *Password Table* (12.2, đã có ở màn 5) nếu đo được là sửa trên panel; nếu không, OTL cập nhật project theo yêu cầu khách (có nhật ký).
- **B2 (tối thiểu):** mật khẩu theo cấp (Simple Password của Delta, 7 cấp) — **mất truy vết theo người**. Bù: chìa DỊCH VỤ đánh số + sổ giao nhận chìa theo ca; nhật ký ghi "cấp" thay vì "người". R-05 khi đó giữ ở B, chủ tài sản ký.
- Không đổi dù chọn phương án nào: chìa khoá, tách mạng, cổng web, nhật ký chống sửa.

### 5.5 Mạng — luồng được phép (mọi luồng khác: CHẶN)

| Mã | Từ → Tới | Cổng | Quy tắc |
|---|---|---|---|
| F1 | Cổng web → HMI | TCP 502 | chỉ IP cổng web (lọc trên panel nếu có — T-ACC-06; nếu không: mạng máy chỉ có cổng + HMI) |
| F2 | Cổng web → HMI | TCP 5900 | VNC **chỉ xem**, mật khẩu riêng từng máy; TLS nếu client hỗ trợ |
| F3 | Laptop bảo trì → HMI | TCP 12346 | **cổng switch bảo trì chỉ có điện khi chìa ở DỊCH VỤ**; nạp cần mật khẩu cấp 10; laptop ở cổng này cũng tới 502 → chấp nhận vì cần chìa + có mặt (R-14) |
| F4 | Mạng xưởng → Cổng web | TCP 6081 HTTPS | có đăng nhập, **chỉ xem / xuất báo cáo** |
| F5 | Màn cảm ứng của cổng → web cục bộ | 127.0.0.1 | nơi duy nhất phát lệnh điều khiển (G4) |
| F6 | Cổng web → HMI | giờ | cổng là nguồn giờ của panel |
| F7 | OTL từ xa → Cổng web | VPN của khách | mặc định TẮT; khách bật có hạn |
| — | eRemote 12348, VNC web 5800, FTP, CODESYS; HMI → bất kỳ đâu khác | — | **tắt trong project / chặn** |

### 5.6 Cổng web chuyên dụng

- Mini PC công nghiệp + màn cảm ứng đặt cạnh máy; HĐH còn hỗ trợ (Windows 11 IoT Enterprise LTSC hoặc Linux LTS — Q6); không cài TIA, VMware, văn phòng.
- 2 card mạng: mạng máy (chỉ HMI) / mạng xưởng (chỉ 6081); không chuyển gói giữa hai mạng.
- noVNC chỉ nghe 127.0.0.1; ra ngoài qua 6081 sau đăng nhập.
- Tắt SMB, RDP, chia sẻ file; tường lửa chỉ mở 6081 phía xưởng; dịch vụ chạy bằng tài khoản không quản trị.
- Bật đăng nhập web + vai trò như HMI; HTTPS chứng chỉ riêng từng máy.
- Cập nhật HĐH hằng tháng; sao lưu nhật ký / dữ liệu mẻ hằng ngày.

### 5.7 Nhật ký truy vết và toàn vẹn

| Sự kiện | Nguồn | Ghi gì |
|---|---|---|
| Đăng nhập / ra / sai / khoá; quản lý tài khoản | Operation Log HMI + web | giờ, tài khoản, kết quả (không ghi mật khẩu) |
| Đổi tham số | Operation Log + web | tài khoản, ô, **cũ → mới**, trạng thái máy, vị trí chìa |
| Chuyển chìa; lệnh bị board từ chối | board → mã trạng thái → web | giờ, mã |
| Nạp project / firmware; phiên bản lúc khởi động | web | phiên bản, mã băm, người — **giữ 5 năm** |
| Sự kiện an toàn 401–430 | đã có | thêm tài khoản đang đăng nhập |

- Web ghi **chuỗi băm** (mỗi dòng mang SHA-256 dòng trước); kiểm chuỗi khi xuất báo cáo.
- **Neo:** mỗi ngày gửi mã băm dòng cuối ra nơi quản trị PC không sửa được (e-mail Quản trị khách, máy chủ khách, hoặc in trên phiếu ca).
- Xuất hằng ngày sang nơi chỉ-ghi-thêm; HMI giữ vòng 10 000 dòng.
- Panel lấy giờ từ cổng; lệch > 5 s → cảnh báo.

### 5.8 Toàn vẹn phần mềm và cập nhật

- **STM32:** bật **RDP mức 1** (SWD không đọc được flash; hạ về mức 0 thì flash bị xoá sạch) + **khoá ghi** vùng chương trình; quy trình nạp của OTL (skill `flash-stm32`) thêm bước đặt lại RDP sau khi nạp. Kẻ có mặt + mở tủ vẫn **thay** được firmware (xoá rồi nạp mới) nhưng không **sửa lặng lẽ** → bị phát hiện ở bước dưới.
- Mỗi bản phát hành firmware / HMI có **SHA-256** trong sổ phiên bản; board và HMI báo phiên bản lên web; phiên bản lạ → cảnh báo.
- HMI: "Check password when downloading", **cấm tải ngược project** (chặn R-15), siêu mật khẩu cấp 10 riêng từng máy; file project chỉ ở kho OTL.
- **Quy trình lỗ hổng (CRA):** một địa chỉ nhận báo lỗi; theo dõi bản tin bảo mật Delta (PSIRT) hằng tháng; lỗ hổng bị khai thác → cảnh báo sớm 24 h, thông báo 72 h, báo cáo cuối 14 ngày qua nền tảng báo cáo của ENISA (⚑); bản vá lỗi nghiêm trọng trong 30 ngày.

### 5.9 Dữ liệu cá nhân và người lao động

- Báo cáo "hành vi thợ": **tắt mặc định**; khi bật, theo mẻ / ẩn danh; theo tên chỉ khi Quản trị khách bật và xác nhận có cơ sở pháp lý (Đức: thoả thuận hội đồng lao động).
- Tách hai loại để không vướng nhau: **(a) nhật ký thao tác vận hành** theo người (đổi gas, chọn hồ sơ…) giữ **1 năm** (GDPR — tối thiểu cần thiết); **(b) bằng chứng can thiệp** (nạp phần mềm, đổi thông số kỹ thuật / bảo vệ, chuyển chìa DỊCH VỤ) giữ **5 năm** kèm tên người (QĐ Máy §1.2.1 — nghĩa vụ pháp lý là cơ sở GDPR Đ.6(1)(c) ⚑). Hai loại ghi ở hai tệp riêng.
- Kèm máy: mẫu DPIA rút gọn + thông báo người lao động (VI / EN / DE).
- Khách tự xuất mọi dữ liệu máy (Data Act) — web đã có Excel / CSV.

### 5.10 Vòng đời tài khoản, khẩn cấp, từ xa

- Vào / chuyển / nghỉ việc: Quản trị xử lý trong ngày; soát danh sách mỗi quý.
- Khẩn cấp: một tài khoản cấp 8 dự phòng, mật khẩu trong phong bì niêm phong; mở = ghi nhật ký + đổi ngay.
- Quên mật khẩu Quản trị: OTL dùng cấp 10, **có mặt tại máy** (hoặc kỹ thuật khách được uỷ quyền + biên bản).
- Từ xa: VPN do khách quản, khách bật có hạn, tài khoản Dịch vụ từ xa riêng tự hết hạn, ghi mọi phiên; đổi thông số bảo vệ từ xa **không được** (cần chìa tại máy).

### 5.11 Phát triển an toàn phần mềm OTL (IEC 62443-4-1)

Phạm vi: firmware board, project HMI (.dpa + Lua + macro), web 6081, script nạp.

| Mảng | Việc | Bằng chứng |
|---|---|---|
| Yêu cầu | mỗi tính năng mới ghi "đường vào / ai dùng / hậu quả nếu lạm dụng" | mục trong kế hoạch tính năng |
| Thiết kế | cập nhật §3.2 khi thêm cổng / đường nối | sơ đồ có số bản |
| Mã web | **kiểm Origin / Referer mọi POST + mã chống CSRF**; giới hạn đầu vào (đã có); không trả lỗi chi tiết; lệnh chỉ khi đăng nhập + đúng vai trò + từ F5 | pytest ATK-11 |
| Soát mã | người thứ hai (Codex hoặc kỹ sư khác) soát mọi thay đổi web / firmware trước phát hành | biên bản |
| Kiểm an ninh | ATK-01…13 mỗi bản lớn; quét web bằng OWASP ZAP | báo cáo |
| SBOM | CycloneDX: thư viện Python, Python, firmware Delta, DIAScreen, thư viện board | `sbom.json` mỗi bản |
| Thời gian hỗ trợ | công bố **5 năm** cập nhật bảo mật (⚑ tra CRA Đ.13) | hợp đồng / manual |

### 5.12 Máy đã bán

- QĐ Máy / CRA chỉ ràng buộc máy đưa ra thị trường sau 20/01/2027 / 11/12/2027.
- Nhưng R-01, R-03, R-13 **đang có thật** trên máy đã giao → bản tin bảo mật + nâng cấp miễn phí phần việc nhanh (đổi mật khẩu, tắt dịch vụ, tách mạng, bật đăng nhập web, vá CSRF) ở lần bảo trì kế tiếp; chìa khoá + STB là tuỳ chọn có phí.
- Lập danh sách máy đã giao: phiên bản firmware / HMI, có nối mạng không.

### 5.13 Tối ưu thao tác — an toàn mà nhanh hơn hiện tại (EN ISO 9241-110 / -11, VDI 3850)

**Nguyên tắc:** cản **mạnh** ở việc nguy hiểm (chìa khoá, trạng thái máy), cản **gần như không** ở việc thường ngày; máy biết mình đang ở trạng thái nào thì dùng thông tin đó, không bắt người làm thay.

**Mục tiêu đo được** (đo trên HMIApp bằng script đếm chạm + bấm giờ, rồi với 3 thợ thật đeo găng):

| Mã | Việc | Mục tiêu |
|---|---|---|
| UX-01 | Thợ đăng nhập đầu ca | ≤ 5 s bằng thẻ RFID · ≤ 8 s bằng chạm tên + PIN · ≤ 3 lần chạm (không kể PIN) |
| UX-02 | Số lần đăng nhập của thợ trong một ca bình thường | **≤ 1** |
| UX-03 | Luồng rang bình thường (chọn hồ sơ → bắt đầu → Charge → Drop → làm nguội) | **0 lần chạm thêm** so với v28 hiện tại |
| UX-04 | Trưởng ca sửa hồ sơ trên máy thợ đang dùng | ≤ 10 s, thợ **không** phải đăng xuất |
| UX-05 | Giao ca | 1 nút "Đổi người" + đăng nhập người mới ≤ 8 s |
| UX-06 | Bị chặn → biết làm gì | 100 % trường hợp có câu nêu **ai** làm được và **vì sao** |
| UX-07 | Chạm nhầm trên bàn phím PIN (đeo găng) | ≤ 1 lần / 20 lần nhập |
| UX-08 | Thao tác an toàn khi có cảnh báo nghiêm trọng 401–430 | 0 bước đăng nhập trên đường đi |

**Thiết kế (8 điểm):**

1. **Đăng nhập một chạm.** Màn đăng nhập v28 (màn 15) hiện **danh sách tên thợ** dạng nút lớn 70 px (tối đa 12 người / trang, người đăng nhập gần nhất lên đầu); chạm tên → bàn phím PIN số **70 px, khe 14 px** (không dùng bàn phím chữ của Delta — đo 08/10: hơn 50 phím nhỏ). Có đầu đọc RFID thì chỉ cần quẹt thẻ. Tên đăng nhập gõ tay chỉ còn cho cấp 8 / 10. Nguồn danh sách tên: đọc lúc chạy nếu Delta cho; không thì bảng Recipe chuỗi do Quản trị sửa trên panel (T-ACC-12).
2. **Hết phiên theo trạng thái máy** (macro tính, không dùng hẹn giờ cố định của Delta): đang rang / đang làm nguội → không bao giờ hạ quyền; máy rảnh + 10 phút không chạm → hạ về cấp 0; cấp ≥ 3 không chạm 2 phút → về cấp của người đăng nhập trước đó. Đăng xuất bằng tham số nội bộ `Logout` từ macro (đo ở T-ACC-10).
3. **Nâng quyền tạm tại chỗ** — làm theo đúng giới hạn của Delta: panel chỉ giữ **một** phiên đăng nhập, không có "chồng phiên", và **không được** lưu mật khẩu thợ để tự đăng nhập lại. Vì vậy tách hai khái niệm:
   - **"Người vận hành"** của mẻ = tên thợ, macro chép vào một ô `$` riêng lúc thợ đăng nhập; giữ nguyên suốt mẻ, dùng cho nhật ký mẻ và dải tiêu đề.
   - **"Phiên quyền"** = phiên đăng nhập Delta. Trưởng ca chạm "Nâng quyền" → quẹt thẻ / PIN → phiên Delta đổi sang trưởng ca → làm việc → xong hoặc sau 2 phút macro gọi `Logout` → **về cấp 0 nhưng "người vận hành" vẫn là thợ**, mẻ chạy tiếp. Để làm được việc này, **nút việc của thợ không dùng `Level` của Delta** (Delta hạ về cấp 0 là khoá luôn) mà khoá bằng **lớp chạm phủ** (đã đo đạt ở T-ACC-09) với bit "có người vận hành" do macro giữ; `Level` của Delta chỉ dùng cho việc cấp ≥ 3. Hai cách khoá đều ở phía HMI — lớp bảo vệ thật vẫn là board + chìa khoá (§5.2), nên không giảm an toàn.
   - Nhật ký ghi **cả hai tên**. Nếu T-ACC-11 cho thấy macro không giữ / không mở lại được như trên → đường lui: thợ quẹt thẻ / nhập PIN lại (1 bước).
4. **Đổi người một nút** ("Đổi người") ở dải tiêu đề: không cần đăng xuất; nhật ký tự gắn tên ca.
5. **Bị chặn thì giải thích rõ:** lớp chạm thiếu quyền (§5.3) hiện "Cần trưởng ca — quẹt thẻ tại đây" (mở thẳng bước 3, không phải đăng xuất); board từ chối thì hiện lý do của board, ví dụ "Đang rang — sửa được khi BT dưới 60 °C" / "Cần chìa DỊCH VỤ".
6. **Hỏi lại theo mức rủi ro:** thông số bảo vệ → hộp xác nhận hiện **giá trị cũ → mới** + giữ nút 1 giây (kiểu "giữ 1 giây" dự án đã có); thông số kỹ thuật → hiện cũ → mới, chạm OK; thông số vận hành thường (gas, gió, trống, chọn hồ sơ) → **không hỏi**. Có nút **"Trả lại giá trị trước"** trong 10 phút sau mỗi lần đổi thông số kỹ thuật / bảo vệ, và **"Khôi phục bộ thông số đã duyệt"** (cần chìa DỊCH VỤ, máy rảnh).
7. **Theo người:** đăng nhập xong tự đổi ngôn ngữ VI / EN theo người đó (`W40057`); danh sách hồ sơ đưa hồ sơ người đó hay dùng lên đầu; đơn vị hiển thị giữ chung (°C) để không lẫn.
8. **Cảnh báo nghiêm trọng thì mở đường:** mã 401–430 → dải cảnh báo tự hiện các nút an toàn (tắt gas, xả, làm nguội) ở cấp 0, không có hộp đăng nhập / xác nhận nào chen vào; xác nhận cảnh báo được bằng một chạm.

Ma sát **có chủ đích** giữ nguyên: chìa khoá DỊCH VỤ, điều kiện máy an toàn, không sửa thông số bảo vệ từ xa — đây là chỗ chậm đúng chỗ.

## 6. Yêu cầu

| Mã | Yêu cầu | Tiêu chí đạt | Kiểm | Gói |
|---|---|---|---|---|
| ACC-01 | Không mật khẩu mặc định | lint 0 lỗi; 12345678 bị từ chối ở VNC / eRemote | lint + thử | R0 |
| ACC-02 | Dịch vụ thừa tắt | quét cổng panel chỉ còn 502, 5900, 12346 | nmap | R0 |
| ACC-03 | Tách mạng máy | từ mạng xưởng không tới 502 / 5900 / 12346 | ATK-01, 02 | R1 |
| ACC-04 | Ma trận quyền | 100 % phần tử đúng cấp | script đối chiếu | R3 |
| ACC-05 | An toàn ở cấp 0 | Dừng / tắt gas / xả / làm nguội / xác nhận bấm được khi chưa đăng nhập | HMIApp | R3 |
| ACC-06 | Khoá sai 5 lần | lần 6 từ chối, `AccountStatus = Locked` | panel | R3 |
| ACC-07 | Hết phiên không dừng mẻ | mẻ mô phỏng chạy tiếp; ô cấp 3 khoá lại | HMIApp + board ảo | R3 |
| ACC-08 | Phản hồi thiếu quyền | chạm nút thiếu cấp → mở màn 15 + dòng "cần cấp N"; đủ cấp → nút thật chạy | HMIApp | R3 |
| ACC-09 | Chìa khoá từ chối lệnh | VẬN HÀNH → board bỏ 100 % lệnh nhóm kỹ thuật / bảo vệ từ mọi nguồn | board ảo + xưởng | R1 |
| ACC-10 | Nhóm bảo vệ cần máy an toàn | có chìa nhưng đang rang → vẫn từ chối | board ảo | R1 |
| ACC-11 | Không bắt đầu mẻ khi chìa ở DỊCH VỤ | Start bị từ chối, có mã sự kiện | board ảo | R1 |
| ACC-12 | Nhật ký có người, cũ → mới | 10 thao tác → 10 dòng đúng | HMIApp + web | R5 |
| ACC-13 | Nhật ký chống sửa + neo | sửa 1 dòng hoặc viết lại cả chuỗi → bị phát hiện | pytest | R5 |
| ACC-14 | Phiên bản lạ bị phát hiện | bản không có trong danh sách → cảnh báo | board ảo | R5 |
| ACC-15 | Cổng web cứng | HĐH còn hỗ trợ; phía xưởng chỉ 6081; noVNC 127.0.0.1 | nmap + soát | R2 |
| ACC-16 | Web đăng nhập + chống CSRF | chưa đăng nhập chỉ xem; sai 5 lần khoá; POST sai Origin → 403 | pytest ATK-04, 11 | R0 |
| ACC-17 | Báo cáo theo người tắt mặc định | cài mới: theo mẻ, ẩn danh | soát | R3 |
| ACC-18 | `CyberSecurity=1` ở bản giao | DIAScreen biên dịch không lỗi | nhật ký biên dịch | R0 |
| ACC-19 | STM32 RDP + khoá ghi | đọc flash qua SWD bị từ chối; quy trình nạp đặt lại RDP | ST-Link | R1 |
| ACC-20 | Lớp bảo vệ không phần mềm | chứng từ EN 298; STB cắt gas bằng mạch cứng khi thử | chứng từ + thử | R1 |
| ACC-21 | Cấm tải ngược project | DIAScreen tải ngược bị từ chối | panel | R0 |
| ACC-22 | Break-glass + khôi phục Quản trị | diễn tập đạt, có nhật ký | SAT | R3 |
| ACC-23 | Quy trình lỗ hổng CRA | đầu mối + thủ tục 24 h / 72 h / 14 ngày | soát | R5 |
| ACC-24 | SBOM + thời gian hỗ trợ | `sbom.json` đủ; manual ghi 5 năm | soát | R5 |
| ACC-25 | Lớp cứng mọi chỗ có thể cháy (§3.6) | từng dòng bảng §3.6 có thiết bị + đã thử cắt khi board ra lệnh sai | ATK-14 | R1 |
| ACC-26 | Đăng nhập một chạm | UX-01, UX-07 đạt | đo HMIApp + 3 thợ | R4 |
| ACC-27 | Hết phiên theo trạng thái máy | đang rang / làm nguội không hạ quyền; rảnh 10 phút → cấp 0 | HMIApp + board ảo | R4 |
| ACC-28 | Nâng quyền tạm | UX-04 đạt; sau 2 phút về cấp 0 mà "người vận hành" vẫn giữ, thợ tiếp tục chỉnh gas / gió / trống không đăng nhập lại; nhật ký đủ 2 tên | HMIApp (T-ACC-11) | R4 |
| ACC-29 | Đổi người một nút | UX-05 đạt | HMIApp | R4 |
| ACC-30 | Chặn có giải thích | UX-06 = 100 % trên mọi nút có cấp và mọi mã từ chối của board | bộ gác + HMIApp | R4 |
| ACC-31 | Hỏi lại theo rủi ro + trả lại / khôi phục | thông số bảo vệ: cũ → mới + giữ 1 s; thường: 0 hộp hỏi; trả lại trong 10 phút chạy đúng | HMIApp + board ảo | R4 |
| ACC-32 | Không thêm chạm vào luồng rang | UX-03 = 0; UX-08: 0 bước đăng nhập khi có mã 401–430 | script đếm chạm | R4 |

## 7. Kiểm chứng

### 7.1 GĐ0 — đo khả thi (4 xong, 2 một phần, 8 còn lại — 6 trong đó chờ một tài khoản thử, Q12)

| Mã | Đo | Ở đâu | Trạng thái |
|---|---|---|---|
| T-ACC-00 | `Level` có thực thi | HMIApp | ✅ có, chặn im lặng (`kiem-H/acc0/`) |
| T-ACC-01 | Đăng nhập / tạo tài khoản | HMIApp | ⏳ hộp Login đo xong (H22, `kiem-H/acc1/`); **cần một tài khoản thử tạo trong DIAScreen** (Q12) để đo đăng nhập thành công |
| T-ACC-02 | Các khoá an ninh project | HMIApp | ✅ H20, H21; khoá còn lại biên dịch + chạy (`kiem-H/acc2*/`) |
| T-ACC-03 | Tự đăng xuất | HMIApp | chờ T-ACC-01 |
| T-ACC-04 | Operation Log ghi tên | HMIApp | chờ T-ACC-01 |
| T-ACC-05 | Tắt "Remember Account" | HMIApp | ⏳ đã thấy ô; tìm khoá tắt |
| T-ACC-06 | Lọc IP Modbus / VNC chỉ xem / TLS | panel thật | chưa (cổng đang mở đã xác nhận 08/10) |
| T-ACC-07 | RFID | panel + đầu đọc | chưa (nếu chọn) |
| T-ACC-08 | Mật khẩu nạp + cấm tải ngược | panel thật | chưa |
| T-ACC-09 | **Lớp chạm phủ** (§5.3, §5.13-5): khi lớp **ẩn**, chạm có xuyên xuống nút thật không; khi **hiện**, có chặn nút thật không | HMIApp | ✅ **đạt** 08/10 (`kiem-H/acc9/`, bản `nap/T-ACC9.dpa`): bit = 0 → lớp hiện → chạm mở màn 15; bit = 1 → lớp ẩn → chạm xuyên xuống nút "Sau" → màn 12. Bẫy: nút đi-màn gốc **không có khoá `VisibleVar`** → chép xong phải chèn khoá (`chen_khoa`) |
| T-ACC-10 | **Hạ quyền bằng macro** theo trạng thái máy (`Logout` / `CurrentUserLevel` từ macro) | HMIApp | chờ T-ACC-01 |
| T-ACC-11 | **Một phiên Delta + "người vận hành" giữ trong macro** (§5.13-3): trưởng ca đăng nhập đè lên thợ → macro có giữ tên thợ ở ô `$` riêng không; `Logout` từ macro xong → về cấp 0, tên thợ vẫn còn trên dải tiêu đề | HMIApp | chờ T-ACC-01 |
| T-ACC-12 | **Danh sách tên thợ** (§5.13-1): đọc được danh sách tài khoản lúc chạy không; nếu không → tên đặt trong **bảng công thức (Recipe) dạng chuỗi**, Quản trị sửa trên panel | HMIApp | chưa — phần Recipe đo được ngay |
| T-ACC-13 | **Ngôn ngữ theo người** (§5.13-7): macro so tên đăng nhập (`ACCOUNT`) với bảng người → ghi `W40057` | HMIApp | chờ T-ACC-01 |

Kết quả GĐ0 quyết định chọn §5.3 hay phương án B (§5.4) **trước** khi làm gói R3. Mỗi ca có đường lui ghi sẵn:
- T-ACC-11 không đạt → bỏ "tự trả về phiên thợ"; trưởng ca xong thì thợ quẹt thẻ / nhập PIN lại (UX-04 thêm 1 bước).
- T-ACC-12 không đạt cả hai cách → tên thợ cố định trong project, thêm / bớt người qua OTL.
- T-ACC-13 không đạt → giữ nút đổi ngôn ngữ bằng tay như hiện tại.

### 7.2 Thử tấn công

| Mã | Thử | Đạt khi |
|---|---|---|
| ATK-01 | Quét cổng HMI từ mạng xưởng | không thấy cổng nào |
| ATK-02 | Ghi 502 từ IP không phải cổng web | không tới được / bị từ chối |
| ATK-03 | 20 mật khẩu VNC mặc định / phổ biến | 0 / 20 vào được (ghi lại panel có làm chậm không — số liệu, không là tiêu chí) |
| ATK-04 | Dò mật khẩu web | khoá sau 5 lần |
| ATK-05 | Ghi thông số bảo vệ qua Modbus khi chìa VẬN HÀNH | board từ chối, có sự kiện |
| ATK-06 | Bật `PC_CONTROL`, ghi thông số bảo vệ qua Artisan | board từ chối |
| ATK-07 | Phát lại gói Modbus đã ghi | không vượt điều kiện trạng thái |
| ATK-08 | Sửa 1 dòng / viết lại cả chuỗi nhật ký | bị phát hiện |
| ATK-09 | USB có project lạ | panel đòi mật khẩu cấp 10 |
| ATK-10 | Dùng cookie phiên ở máy khác | bị chặn / hết hạn |
| ATK-11 | Trang HTML lạ trên PC gửi POST tới 6081 | 403 |
| ATK-12 | OWASP ZAP chủ động | 0 lỗi mức cao |
| ATK-13 | Đọc flash STM32 qua SWD | bị từ chối (RDP) |
| ATK-14 | Cho board ra lệnh sai có chủ đích (gas cao khi quá nhiệt, tắt quạt làm nguội sau xả) trên máy thật có người giám sát, bình chữa cháy sẵn | lớp cứng §3.6 cắt / giữ đúng, không phụ thuộc board |

### 7.3 Thử thao tác với thợ (UX-01…08)

- **Trên HMIApp trước:** script chạy từng việc, đếm số lần chạm và bấm giờ (gõ phím 0,25 s / phím — quy ước skill `dopsoft-dpa`); so v28 hiện tại ↔ bản có tài khoản.
- **Với 3 thợ thật tại xưởng, đeo găng:** mỗi người làm 8 việc UX-01…08, ghi thời gian, số chạm nhầm, chỗ phải hỏi; cuối buổi hỏi 3 câu (dễ / khó / thấy phiền chỗ nào). Đạt khi mọi mục tiêu §5.13 đạt ở cả 3 người.
- Sửa → đo lại; không đổi mục tiêu cho vừa kết quả.

**Người kiểm:** ca thử do người không viết mã đó chạy — Codex soát mã + kỹ thuật xưởng chạy theo phiếu có script sẵn. OTL chưa có người kiểm an ninh độc lập thật sự → **đề xuất thuê kiểm xâm nhập bên ngoài một lần** trước lô máy EU đầu tiên (Q11).

## 8. Thực hiện

### 8.1 Phát hành theo gói — mỗi gói bán được ngay, không chờ đủ 100 %

**Luật để một gói được gọi là "bán được"** (áp cho mọi gói R0…R5):
1. **Chỉ dựa vào gói trước**, không dựa vào gói sau. Mỗi chức năng có cờ bật / tắt để máy dừng ở gói nào cũng chạy đủ.
2. **Lắp được lên máy đã giao** (nâng cấp tại chỗ): có quy trình nạp, thời gian dừng máy ghi rõ, **không mất hồ sơ rang / dữ liệu mẻ**.
3. **Không làm máy kém an toàn hơn và không chậm thao tác hơn** bản trước (UX-03 "0 chạm thêm" áp cho mọi gói).
4. **Đạt kiểm của gói:** các ACC / ATK của gói + release-check (firmware) + bộ gác HMI 0/0/0 + pytest web.
5. **Có giấy tờ của gói:** ghi chú phát hành, chương / phụ lục manual, phần hồ sơ rủi ro cập nhật — ghi rõ **rủi ro còn lại khi máy dừng ở gói này** để khách ký (theo ma trận §3.1).
6. **Có số phiên bản riêng** (firmware / HMI / web) + mã băm trong sổ phiên bản.
7. **Có tên thương mại và một câu giá trị** để bán hàng dùng (chủ máy chốt tên — Q8).

**Các gói:**

| Gói | Tên đề xuất | Gồm (§ / ACC) | Khách được gì | Máy đã giao | Công | Tuần |
|---|---|---|---|---|---|---|
| **R0** | Bảo mật cơ bản | đổi mật khẩu mặc định, tắt dịch vụ thừa, `CyberSecurity=1`, cấm tải ngược project, web có đăng nhập + chống lệnh giả, noVNC chỉ nghe nội bộ (ACC-01, 02, 16, 18, 21) | đóng các lỗ đang mở thật trên máy (H5–H7, H16, H19) | **miễn phí** ở lần bảo trì tới + bản tin bảo mật | 6 | 42–43 |
| **R1** | An toàn cứng + chìa dịch vụ | lớp cứng mọi chỗ có thể cháy, chìa khoá DỊCH VỤ + board từ chối + cấm bắt đầu mẻ khi DỊCH VỤ, khoá flash STM32, tách mạng máy + cổng bảo trì, hồ sơ rủi ro + hướng dẫn lắp đặt mạng (ACC-03, 09, 10, 11, 19, 20, 25) | tấn công / thao tác sai không còn dẫn tới cháy; điều kiện tối thiểu để bán EU từ 20/01/2027 | tuỳ chọn lắp thêm, có phí (vật tư §8.2) | 17 | 44–50 |
| **R2** | Cổng điều khiển từ xa an toàn | máy cổng web riêng + màn cảm ứng cạnh máy, 2 mạng tách, cấu hình cứng (ACC-15) | xem / xuất dữ liệu từ văn phòng mà không mở đường vào máy | tuỳ chọn, có phí (thay PC đang dùng) | 5 | 51–1/2027 |
| **R3** | Tài khoản và phân quyền | tài khoản theo người (hoặc phương án B §5.4), ma trận quyền, lớp chạm thiếu quyền, khoá sai, hết phiên, báo cáo theo người tắt mặc định, break-glass (ACC-04…08, 17, 22) — gồm cả GĐ0 còn lại (3 ngày, làm sớm tuần 41–42 khi có Q12) | biết ai làm gì; thợ không sửa được thông số kỹ thuật | tuỳ chọn, cập nhật phần mềm | 14 | 2–8/2027 (nghỉ Tết tuần 5–6) |
| **R4** | Thao tác thông minh | §5.13: chọn tên + PIN 70 px / RFID, hết phiên theo trạng thái máy, nâng quyền tạm, đổi người 1 nút, chặn có giải thích, hỏi lại theo rủi ro + trả lại giá trị, ngôn ngữ theo người, cảnh báo mở đường (ACC-26…32) | đăng nhập ≤ 5–8 s, không thêm chạm vào luồng rang; bán kèm đầu đọc RFID | tuỳ chọn, cập nhật phần mềm (+ đầu đọc) | 5 | 8–10 |
| **R5** | Truy vết và tuân thủ EU | nhật ký chuỗi băm + neo, kiểm phiên bản lúc chạy, SBOM, thời gian hỗ trợ 5 năm, quy trình lỗ hổng CRA, DPIA, manual VI / EN / DE, kiểm xâm nhập ngoài (ACC-12, 13, 14, 23, 24) | hồ sơ đủ cho thanh tra / kiểm toán; bằng chứng can thiệp 5 năm | tuỳ chọn, có phí; bắt buộc cho máy EU từ 11/12/2027 | 18 | 10–17 |
| | | | | | **65** | |

Chia gói tốn thêm khoảng **4 người-ngày** so với làm một lượt (mỗi gói có kiểm, ghi chú phát hành, đường nâng cấp riêng) — đổi lại có hàng bán từ **tuần 43/2026** thay vì chờ tới tháng 5/2027.

**Gói tối thiểu để được bán, theo thị trường và thời điểm:**

| Thị trường / thời điểm giao máy | Máy không nối mạng xưởng | Máy nối mạng xưởng / có web |
|---|---|---|
| Việt Nam, châu Á, ngoài EU — ngay bây giờ | **R0** | **R0 + R1** (theo ma trận §3.1: thiếu R1 thì rủi ro cháy ở vùng C; nếu khách vẫn muốn chỉ R0 → khách ký rủi ro còn lại) |
| EU, giao trước 20/01/2027 (Chỉ thị Máy 2006/42/EC) | R0 + R1 | R0 + R1 + R2 |
| EU, giao từ 20/01/2027 (Quy định Máy 2023/1230) | R0 + R1 | R0 + R1 + R2 |
| EU, giao từ 11/12/2027 (CRA) | R0 + R1 + R3 + R5 | R0 + R1 + R2 + R3 + R5 |
| R4 | không bắt buộc ở đâu — **gói bán thêm** vì giá trị thao tác | |

**Lịch:** một người làm chính 50 % thời gian (≈ 2,5 người-ngày / tuần), hôm nay tuần 41/2026.
- **R0** bán được từ **tuần 43/2026** — mọi thị trường cho máy không nối mạng; vá miễn phí cho máy đã giao.
- **R1** từ **tuần 50/2026** — đủ cho EU kể cả sau 20/01/2027 với máy không nối mạng.
- **R2** từ **tuần 1/2027** — đủ cho EU với máy có web, trước hạn 20/01/2027 hai tuần.
- **R3** khoảng **tuần 8/2027**, **R4** tuần 10, **R5** tuần 17 (khoảng cuối tháng 4/2027) — trước hạn CRA 11/12/2027 hơn 7 tháng.
- Nếu chậm: giữ thứ tự R0 → R1 → R2 (pháp lý + an toàn), lùi R3 / R4 / R5; R4 có thể làm sau R5 nếu cần dồn sức cho hạn CRA.
- Có người thứ hai 50 %: R3–R5 xong sớm khoảng 6 tuần.

### 8.2 Khung dự toán chi phí (chủ máy điền giá — kế hoạch không bịa giá)

| Mục | Số lượng / máy | Đơn giá | Thành tiền | Ghi chú |
|---|---|---|---|---|
| Công tắc chìa 2 vị trí (rút chìa ở VẬN HÀNH) + 2 chìa | 1 | … | … | §5.2 |
| Rơ le cấp nguồn cổng switch bảo trì | 1 | … | … | §5.5 F3 |
| Switch mạng máy có cổng riêng (nếu switch hiện tại không tách được) | 1 | … | … | §5.5 |
| STB lồng / khí thải + đầu dò | 1 | … | … | §3.6 |
| Mạch giữ làm nguội tối thiểu (timer cứng) hoặc cảm biến nhiệt khay | 1 | … | … | §3.6 |
| STB ống afterburner (máy có afterburner) | 0–1 | … | … | §3.6 |
| Mini PC công nghiệp + màn cảm ứng cho cổng web | 1 | … | … | §5.6, Q6 |
| Bản quyền HĐH (nếu Windows IoT LTSC) | 1 | … | … | Q6 |
| Đầu đọc RFID USB + thẻ (nếu Q3 chọn thẻ) | 1 + N thẻ | … | … | §5.13 |
| Công đấu dây + cập nhật bản vẽ EPLAN | — | … | … | gói R1 |
| Kiểm xâm nhập bên ngoài (một lần, không theo máy) | 1 | … | … | Q11 |
| Công phát triển (61 người-ngày) | — | … | … | §8.1 |

### 8.3 Phân công (R làm · A chịu trách nhiệm · C hỏi ý · I báo)

| Việc | OTL kỹ thuật | Chủ máy OTL | Khách | Delta |
|---|---|---|---|---|
| Rủi ro, thiết kế | R | A | C (ký ngưỡng) | — |
| HMI, firmware, cổng web | R | A | I | C |
| Mạng xưởng, VPN, tường lửa ngoài | C | I | **R / A** | — |
| Tài khoản người dùng | C | I | **R / A** | — |
| STB, bộ đốt, bản vẽ điện | R | **A** | I | — |
| Lỗ hổng, báo cáo CRA | R | **A** | I | C (PSIRT) |
| DPIA, thông báo người lao động | C (mẫu) | I | **R / A** | — |
| Kiểm độc lập | — | A | — | — (Codex soát; bên ngoài nếu thuê) |

### 8.4 Đặc tả chi tiết từng gói

Mỗi gói ghi theo cùng một khung: **mục tiêu · việc cụ thể · không gồm · cần có trước · giao gì · nâng cấp máy đã giao · kiểm để được bán · rủi ro còn lại khi dừng ở gói này · công · bán hàng.** Số phiên bản đề xuất: HMI `v28.R<n>` (rồi v29), firmware tăng số phụ (`v3.14.x` = R1…), web ghi gói trong trang "Giới thiệu".

---

#### R0 — Bảo mật cơ bản

**Mục tiêu:** đóng các lỗ **đang mở thật** trên máy (đo 08/10), không đổi phần cứng, không đổi cách thợ thao tác.

| Việc | Ở đâu | Ai / công |
|---|---|---|
| Đổi mật khẩu VNC, eRemote, web panel, CODESYS thành mật khẩu **riêng từng máy** (sinh ngẫu nhiên, ghi phiếu bàn giao niêm phong, không vào git) | DIAScreen — bảng mã hoá NETAPP, làm tay | chủ máy / OTL kỹ thuật · 0,5 |
| Tắt eRemote 12348, VNC web 5800, FTP, CODESYS gateway; VNC đặt **chỉ xem** nếu panel hỗ trợ (đo T-ACC-06) | DIAScreen — cấu hình project | 0,25 |
| Bật `CyberSecurity=1` làm **cổng chặn**: bản giao khách phải biên dịch không lỗi | DIAScreen + script kiểm biên dịch | 0,25 |
| Bật "Check password when downloading", "Screen upload prohibited"; siêu mật khẩu cấp 10 riêng từng máy | DIAScreen | 0,25 |
| Tắt "Remember Account" trên hộp Login (nếu tìm được khoá — T-ACC-05) | DIAScreen | 0,25 |
| Web 6081: **kiểm Origin / Referer** mọi POST + mã chống CSRF; **bật đăng nhập** (`bao_ve.py dat`) chế độ `tu-xa`; lệnh điều khiển chỉ từ máy cạnh máy | `112_Quanly\noVNC\panel_web.py` (`do_POST`, `duoc_bam`), `bao_ve.py` | OTL kỹ thuật · 2 |
| noVNC chỉ nghe **127.0.0.1** (bỏ `0.0.0.0:6080`); xem màn panel qua web sau đăng nhập | `112_Quanly\noVNC\giu_web_song.pyw` dòng khởi động websockify | 0,25 |
| pytest thêm ca ATK-04, 10, 11 | `noVNC\kiem\` | 0,5 |
| Bản tin bảo mật cho khách đã giao (VI / EN) + phiếu nâng cấp tại chỗ | `122_Manual_AI` | 1 |
| Ghi chú phát hành + mục "Mật khẩu và mạng" trong manual | manual | 0,5 |

- **Không gồm:** tài khoản theo người, chìa khoá, lớp cứng, máy cổng mới.
- **Cần có trước:** không. (Lượt xưởng có DIAScreen để đổi mật khẩu.)
- **Giao:** project HMI `v28.R0` (mã băm), web bản R0, phiếu mật khẩu niêm phong, bản tin, ghi chú phát hành.
- **Nâng cấp máy đã giao:** ≈ **1 giờ dừng máy** — nạp project qua DIAScreen, cập nhật web, đổi mật khẩu cùng khách, chạy ATK-01/03 tại chỗ. Quay lui: nạp lại project cũ (giữ mã băm), dữ liệu mẻ không đụng.
- **Kiểm để được bán:** ACC-01, 02, 16, 18, 21; ATK-03, 04, 10, 11; pytest xanh; bộ gác HMI 0/0/0.
- **Rủi ro còn lại khi dừng ở R0:** máy **không nối mạng xưởng** → R-01…R-03 còn 1,4 = **B** (khách ký). Máy **nối mạng xưởng** → còn 2,4 = **C** → phải có R1 (đây là lý do bảng thị trường ghi R0 + R1).
- **Công:** 6 người-ngày · **tuần 42–43/2026**.
- **Bán hàng:** *"Máy của anh/chị không còn mật khẩu mặc định của hãng, web có đăng nhập, không ai trong mạng mở được màn máy."* — tặng kèm cho máy đã giao (giữ uy tín, giảm rủi ro OTL), mặc định trong máy mới.

---

#### R1 — An toàn cứng + chìa dịch vụ

**Mục tiêu:** dù phần mềm bị điều khiển sai hay bị tấn công, máy **không thể dẫn tới cháy**; thông số kỹ thuật / bảo vệ chỉ đổi được bằng chìa khoá tại máy.

| Việc | Ở đâu | Ai / công |
|---|---|---|
| Chọn và đấu **lớp cứng §3.6**: STB lồng / khí thải (cắt gas, reset tay), mạch giữ quạt + mixer làm nguội tối thiểu sau xả, STB afterburner (máy có), chứng từ EN 298 bộ đốt | bản vẽ EPLAN OTL-30A + tủ điện | OTL kỹ thuật + thợ điện · 3 |
| Công tắc chìa **VẬN HÀNH / DỊCH VỤ** vào CH2 (thường mở); rơ le cấp nguồn **cổng switch bảo trì** theo chìa | EPLAN + tủ | 1 |
| Firmware: đọc CH2 (lọc 200 ms) → thanh ghi chỉ đọc; **từ chối** ghi nhóm kỹ thuật / bảo vệ khi VẬN HÀNH; nhóm bảo vệ thêm điều kiện gas tắt, không có mẻ, BT dưới ngưỡng; **không cho bắt đầu mẻ** khi chìa ở DỊCH VỤ; cảnh báo chìa ở DỊCH VỤ > 30 phút; mã sự kiện mới cho chìa / lệnh bị từ chối | `include/IOConfig.h`, `Define.h` (CH2), lớp xử lý lệnh ghi thông số + `Program.h` (bắt đầu mẻ) — ghép lát 2 kế hoạch chế độ vận hành W40126–129 | OTL kỹ thuật · 4 |
| HMI: hiện trạng thái chìa ở dải tiêu đề; chữ cho mã từ chối mới (VI / EN) | project v28 | 0,5 |
| STM32 **RDP mức 1 + khoá ghi**; cập nhật quy trình nạp trong skill `flash-stm32` (đặt lại RDP sau nạp) — thử trên board dự phòng trước | ST-Link / option bytes | 0,5 |
| Tách mạng máy: switch riêng (cổng web + HMI), cổng bảo trì theo chìa; hướng dẫn lắp đặt mạng cho khách | tủ + tài liệu | 1 |
| Thử ATK-05, 06, 13 trên board ảo `fw_sim`, rồi **ATK-14 trên máy thật có giám sát** (board ra lệnh sai có chủ đích, bình chữa cháy sẵn) | xưởng | 2 |
| Hồ sơ rủi ro §3 (bản giao khách) + hướng dẫn lắp đặt + ghi chú phát hành + chương manual "Chìa khoá dịch vụ và bảo vệ cứng" | `122_Manual_AI` | 3 |
| Kiểm độc lập (Codex soát firmware, thợ điện khác thử ATK-14) | — | 2 |
| Cập nhật bản vẽ EPLAN (đã tính trong dòng đấu) | — | — |

- **Không gồm:** tài khoản theo người (R3), máy cổng web mới (R2).
- **Cần có trước:** R0; **Q1** (bộ đốt EN 298), **Q4** (danh sách nhóm bảo vệ), **Q7** (đồng ý chìa khoá), **Q9** (chọn thiết bị lớp cứng); vật tư về xưởng.
- **Giao:** firmware `v3.14.x` (mã băm), project HMI `v28.R1`, bản vẽ EPLAN bản mới, hồ sơ rủi ro, hướng dẫn lắp đặt mạng, biên bản ATK-14.
- **Nâng cấp máy đã giao:** ≈ **1 ngày** tại xưởng khách (thợ điện + kỹ thuật): lắp STB / công tắc / rơ le / switch, đấu dây, nạp firmware + HMI, thử ATK-14, đào tạo 30 phút về chìa khoá. Quay lui: firmware cũ nạp lại được (sau khi gỡ RDP — xoá flash), phần cứng giữ nguyên vẫn an toàn.
- **Kiểm để được bán:** ACC-03, 09, 10, 11, 19, 20, 25; ATK-05, 06, 13, 14; release-check firmware; RAM < 88 %.
- **Rủi ro còn lại khi dừng ở R1:** không còn vùng C. R-01, R-02, R-03, R-06, R-13 ở **B** (2,3), R-08 ở A (1,3 nhờ lớp cứng); R-05 (dùng chung mật khẩu) vẫn **B** — chưa biết ai làm gì → khách ký.
- **Công:** 17 người-ngày + vật tư · **tuần 44–50/2026**.
- **Bán hàng:** *"Phần mềm có hỏng hay bị can thiệp, máy cũng không thể tự gây cháy; muốn đổi thông số kỹ thuật phải có chìa tại máy."* — gói bắt buộc cho máy EU, khuyên mạnh cho máy nối mạng mọi nơi; lắp thêm cho máy đã giao (có phí).

---

#### R2 — Cổng điều khiển từ xa an toàn

**Mục tiêu:** khách xem / xuất dữ liệu từ văn phòng mà **không mở đường vào máy**; lệnh điều khiển chỉ từ màn cạnh máy.

| Việc | Ở đâu | Ai / công |
|---|---|---|
| Mini PC công nghiệp + màn cảm ứng cạnh máy; cài HĐH còn hỗ trợ (Q6), tài khoản dịch vụ không quản trị | thiết bị mới | 1,5 |
| 2 card mạng: mạng máy / mạng xưởng, không chuyển gói; tường lửa chỉ mở 6081 phía xưởng; tắt SMB, RDP | cấu hình | 1 |
| HTTPS chứng chỉ riêng từng máy; cổng là nguồn giờ cho panel | web + panel | 0,5 |
| Ảnh cài đặt chuẩn (sao được cho máy sau) + quy trình cập nhật HĐH hằng tháng + sao lưu hằng ngày | tài liệu | 1 |
| Kiểm ATK-01, 02, 12 (OWASP ZAP) | — | 1 |

- **Không gồm:** nhật ký chuỗi băm (R5), vai trò theo người trên web (R3).
- **Cần có trước:** R0, R1 (tách mạng); **Q6**; mua máy (giao 1–2 tuần).
- **Giao:** ảnh cài đặt cổng `R2`, hướng dẫn lắp đặt, biên bản quét cổng / ZAP.
- **Nâng cấp máy đã giao:** ≈ **2–3 giờ**: lắp máy cổng, chuyển dữ liệu mẻ từ PC cũ, đổi dây mạng, thử. PC cũ của khách trả về dùng việc khác.
- **Kiểm để được bán:** ACC-15; ATK-01, 02, 12.
- **Rủi ro còn lại khi dừng ở R2:** như R1 + R-06 hết nguồn gốc (PC hết hỗ trợ đã thay); R-05 vẫn B.
- **Công:** 5 người-ngày + thiết bị · **tuần 51/2026 – 1/2027**.
- **Bán hàng:** *"Theo dõi mẻ rang và tải báo cáo từ văn phòng, nhưng không ai từ mạng văn phòng điều khiển được máy."* — tuỳ chọn có phí; bắt buộc cho máy EU có web.

---

#### R3 — Tài khoản và phân quyền

**Mục tiêu:** mỗi người một tài khoản; thợ không sửa được thông số kỹ thuật; biết ai làm gì.

| Việc | Ở đâu | Ai / công |
|---|---|---|
| GĐ0 còn lại (T-ACC-01, 03, 04, 05, 10, 11, 12, 13 trên HMIApp; 06, 07, 08 trên panel) → **chốt §5.3 hay phương án B §5.4** | HMIApp + panel | 3 (làm sớm tuần 41–42 khi có Q12) |
| Ma trận quyền từ `phan-tu.csv`: mỗi phần tử một cấp; việc của thợ khoá bằng **lớp chạm phủ** (đã đo đạt), việc cấp ≥ 3 dùng `Level` | script dựng v29 + bộ gác | 3 |
| Màn đăng nhập v28 (màn 15) dạng tài khoản + mật khẩu (bản cơ bản; chọn tên + PIN để R4) | project | 2 |
| Khoá sai 5 lần, `FirstLogin`, chính sách mật khẩu, hết phiên cơ bản (theo thời gian) | DIAScreen + macro | 1 |
| Lớp chạm "Cần cấp N → đăng nhập" trên mọi nút có cấp | script | 1,5 |
| Báo cáo "hành vi thợ" tắt mặc định / ẩn danh; break-glass (phong bì cấp 8) | web + phiếu bàn giao | 1 |
| Phụ lục manual "Tài khoản" + phiếu tạo tài khoản lúc bàn giao | manual | 1 |
| Chấm UI/UX lại (≥ 84) + kiểm độc lập | — | 1,5 |

- **Không gồm:** chọn tên + PIN 70 px, nâng quyền tạm, đổi người, hết phiên theo trạng thái (R4); nhật ký chuỗi băm (R5).
- **Cần có trước:** R0 (R1 khuyên có, không bắt buộc về kỹ thuật); **Q2, Q12**.
- **Giao:** project `v29.R3`, ma trận quyền (CSV), phụ lục manual, phiếu tạo tài khoản.
- **Nâng cấp máy đã giao:** ≈ **1–2 giờ**: nạp project, tạo tài khoản cùng Quản trị khách, phát PIN / mật khẩu, hướng dẫn 30 phút.
- **Kiểm để được bán:** ACC-04, 05, 06, 07, 08, 17, 22; bộ gác 0/0/0; UI/UX ≥ 84.
- **Rủi ro còn lại khi dừng ở R3:** R-05 về **A** (2,2); nhật ký có tên nhưng **chưa chống sửa** (R-09 ở B) → R5.
- **Công:** 14 người-ngày · **tuần 2–8/2027** (nghỉ Tết tuần 5–6).
- **Bán hàng:** *"Mỗi thợ một tài khoản; thợ chỉ rang được, không đổi được cài đặt máy; xem được ai đã làm gì."* — tuỳ chọn, cập nhật phần mềm; cần cho CRA.

---

#### R4 — Thao tác thông minh

**Mục tiêu:** có tài khoản mà **nhanh hơn** không có: đăng nhập ≤ 5–8 s, không thêm chạm vào luồng rang (§5.13).

| Việc | Ở đâu | Ai / công |
|---|---|---|
| Màn chọn tên (nút 70 px, nguồn tên theo T-ACC-12) + bàn phím PIN 70 px / khe 14 px; đầu đọc RFID nếu Q3 chọn thẻ | project + thiết bị | 1,5 |
| Hết phiên theo trạng thái máy (macro + `Logout`) | macro | 0,5 |
| Nâng quyền tạm: tách "người vận hành" / "phiên quyền" (T-ACC-11) + nút "Đổi người" | macro + project | 1 |
| Chặn có giải thích (ai / vì sao, kể cả lý do board từ chối); hỏi lại theo rủi ro + "Trả lại giá trị trước" + "Khôi phục bộ đã duyệt" | project + firmware (lưu giá trị trước) | 1 |
| Ngôn ngữ theo người; cảnh báo 401–430 mở đường | macro | 0,5 |
| Đo UX-01…08 trên HMIApp + **thử với 3 thợ đeo găng** | xưởng | 0,5 |

- **Không gồm:** chuỗi băm, hồ sơ CRA (R5).
- **Cần có trước:** R3; **Q3, Q13**.
- **Giao:** project `v29.R4`, đầu đọc + thẻ (nếu chọn), biên bản đo UX.
- **Nâng cấp máy đã giao:** ≈ **1 giờ** (+ cắm đầu đọc, phát thẻ).
- **Kiểm để được bán:** ACC-26…32 (UX-01…08 đạt ở cả 3 thợ).
- **Rủi ro còn lại khi dừng ở R4:** như R3 (R4 không đổi rủi ro an ninh, chỉ đổi tốc độ và độ dễ dùng).
- **Công:** 5 người-ngày · **tuần 8–10/2027**.
- **Bán hàng:** *"Thợ quẹt thẻ là làm việc; trưởng ca sửa hồ sơ ngay trên máy thợ không phải đăng xuất; máy tự nói vì sao bị chặn."* — gói bán thêm, không bắt buộc; dễ bán cùng R3.

---

#### R5 — Truy vết và tuân thủ EU

**Mục tiêu:** đủ hồ sơ cho thanh tra / kiểm toán EU; bằng chứng can thiệp không sửa được; quy trình lỗ hổng CRA chạy thật.

| Việc | Ở đâu | Ai / công |
|---|---|---|
| Nhật ký **chuỗi băm** + neo hằng ngày ra ngoài; tách nhật ký vận hành (1 năm) và bằng chứng can thiệp (5 năm) | web (cổng R2) | 3 |
| Board + HMI báo phiên bản → web so danh sách phát hành, cảnh báo phiên bản lạ | firmware + web | 2 |
| Báo cáo Excel "Nhật ký thao tác theo người" (theo mẫu công ty) | web | 1 |
| SBOM CycloneDX mỗi bản; công bố thời gian hỗ trợ 5 năm; địa chỉ nhận báo lỗi; thủ tục 24 h / 72 h / 14 ngày; theo dõi PSIRT Delta | tài liệu + quy trình | 3 |
| DPIA rút gọn + thông báo người lao động (VI / EN / DE) | tài liệu | 2 |
| Manual "Tài khoản, quyền và an ninh" VI / EN / DE (skill `manual-otl`, PDF có bookmark) | `122_Manual_AI` | 4 |
| Kiểm xâm nhập bên ngoài một lần (nếu Q11 duyệt) + kiểm độc lập | — | 2 |
| Đối chiếu nguyên văn các điều khoản Phụ lục A | — | 1 |

- **Không gồm:** gì mới về giao diện.
- **Cần có trước:** R2 (nơi chạy nhật ký), R3 (tên người trong nhật ký); **Q11**.
- **Giao:** web `R5`, SBOM, hồ sơ CRA (đánh giá rủi ro, thời gian hỗ trợ, quy trình lỗ hổng), DPIA, manual 3 thứ tiếng, báo cáo kiểm xâm nhập.
- **Nâng cấp máy đã giao:** ≈ **1 giờ** (cập nhật web + firmware báo phiên bản) + giao tài liệu.
- **Kiểm để được bán:** ACC-12, 13, 14, 23, 24; ATK-08; ATK-12 lại.
- **Rủi ro còn lại khi dừng ở R5:** R-09 về **A**; tổng thể chỉ còn các rủi ro **B** đã ghi ở §3.4 (cột có lớp cứng) để khách ký.
- **Công:** 18 người-ngày · **tuần 10–17/2027**.
- **Bán hàng:** *"Đủ hồ sơ an ninh mạng theo luật EU (CRA) và Quy định Máy; mọi can thiệp vào máy có bằng chứng 5 năm."* — bắt buộc cho máy EU giao từ 11/12/2027; gói có phí cho khách đã có máy cần qua kiểm toán.

## 9. FMEA rút gọn

| Hỏng | Hậu quả | Biện pháp |
|---|---|---|
| Thợ bị khoá giữa mẻ | không chỉnh gas | an toàn ở cấp 0; phiên đang mở không bị cắt; trưởng ca mở khoá |
| Đứt dây chìa CH2 | — | thường mở → VẬN HÀNH (an toàn); báo lỗi rõ nếu không vào được dịch vụ |
| Chìa bỏ quên ở DỊCH VỤ | lệnh mạng sửa được thông số kỹ thuật | không bắt đầu mẻ được + cảnh báo 30 phút (R-16) |
| Mất chìa | không sửa thông số kỹ thuật | 2 chìa / máy, Quản trị giữ chìa dự phòng |
| Quên mật khẩu Quản trị | không quản lý được | break-glass + cấp 10 có mặt |
| Bật `Level` trước khi có tài khoản | tự khoá ngoài máy | tạo Quản trị trước; thử HMIApp trước khi nạp |
| Đặt RDP sai quy trình | không nạp lại được bằng cách cũ | quy trình nạp mới trong skill `flash-stm32`, thử trên board dự phòng trước |
| Cổng web hỏng | mất web, máy vẫn chạy bằng HMI | máy không phụ thuộc cổng; dữ liệu mẻ có bản thẻ nhớ |
| HMIApp khác panel thật | đạt mô phỏng, hỏng xưởng | T-ACC-06…08 chỉ kết luận trên panel |
| Nhật ký đầy | mất dữ liệu | vòng 10 000 dòng + xuất hằng ngày |
| Mật khẩu lọt git | lộ | mật khẩu chỉ trong DIAScreen / biến môi trường; soát `.dpa` trước khi có remote |

## 10. Câu hỏi chờ quyết

| Mã | Câu hỏi | Ảnh hưởng |
|---|---|---|
| **Q1** | Bộ đốt đang dùng loại gì, có EN 298 không, board có đường mở gas không qua nó? | G1, SL-T Z1, ACC-20 |
| Q2 | 5 vai trò hay gọn 3? | §5.1, gói R3 |
| Q3 | Thợ rang: PIN 6 số hay RFID? | §5.3, T-ACC-07 |
| Q4 | Danh sách nhóm bảo vệ §3.6 đủ chưa? | §5.2, firmware |
| Q5 | Khách giữ Quản trị, OTL giữ cấp 10? | §5.10 |
| Q6 | Cổng web: Windows IoT LTSC hay Linux? | §5.6, mua máy |
| Q7 | Thêm chìa khoá cửa tủ cho mọi OTL-30A mới? | §5.2, vật tư |
| Q8 | Thứ tự gói R0 → R5 và tên thương mại từng gói (§8.1) — đồng ý? | §8 |
| **Q9** | **Chọn thiết bị** cho lớp cứng §3.6 (STB lồng / khí thải, giữ làm nguội tối thiểu, STB afterburner) — **bắt buộc** để giao máy (§3.4) | R-01, R-02, R-03, R-06, R-13 từ C xuống B |
| Q13 | Danh sách thợ tối đa bao nhiêu người / máy (màn chọn tên 12 người / trang)? | §5.13 |
| Q10 | Ma trận §3.1 làm mặc định OTL đề xuất cho khách? | §3 |
| Q11 | Thuê kiểm xâm nhập bên ngoài một lần trước lô EU đầu tiên? | §7.2 |
| **Q12** | Tạo **một tài khoản thử** (vd `thu1`, cấp 2) trong DIAScreen trên bản sao AP4I để đo T-ACC-01, 03, 04? | quyết định §5.3 hay §5.4 |

## Phụ lục A — Điều khoản cần đối chiếu nguyên văn

| Điều khoản | Dùng ở | Cần xác nhận | Người | Hạn |
|---|---|---|---|---|
| QĐ (EU) 2023/1230 Phụ lục III §1.1.9, §1.2.1 | M5, 5.7 | câu chữ "bằng chứng can thiệp", 5 năm | OTL kỹ thuật | gói R1 (hồ sơ) |
| CRA Đ.13, Đ.14, Phụ lục I phần I, II | 5.8, 5.11 | thời gian hỗ trợ; mốc 24 h / 72 h / 14 ngày | OTL kỹ thuật | gói R5 |
| EN ISO 12100 §6.2.11.10; EN 60204-1 (chọn chế độ, dừng) | 5.2, ACC-05, 11 | số điều bản đang hiệu lực | OTL kỹ thuật | gói R1 |
| IEC 62443-4-2 CR 1.1, 1.3, 1.5, 1.7, 1.11, 2.1, 2.5, 2.8, 2.11, 3.1, 7.6, 7.7 | §6 | yêu cầu mở rộng cho SL 2 | OTL kỹ thuật | gói R3 |
| IEC 62443-4-1 | 5.11 | thực hành tối thiểu | OTL kỹ thuật | gói R0 |
| EN 298, EN 14597 / EN 60730-2-9 | 3.6 | chứng từ bộ đốt; chọn và đấu STB | chủ máy + nhà cung cấp | gói R1 |
| BSI ORP.4 | 5.3 | khuyến nghị đổi mật khẩu | OTL kỹ thuật | gói R3 |
| BetrVG §87 | 5.9 | phạm vi đồng thuận | khách / luật sư | trước giao máy Đức |
| Sách DIAScreen / Lua Delta (tài khoản) | 5.3, 5.4 | hành vi Password Table 12.2, Simple Password | OTL kỹ thuật | GĐ0 |

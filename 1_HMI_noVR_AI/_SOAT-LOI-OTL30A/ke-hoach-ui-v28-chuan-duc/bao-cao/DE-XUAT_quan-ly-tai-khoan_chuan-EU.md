# Kế hoạch an ninh truy cập và quản lý tài khoản — máy rang OTL-30A (HMI Delta DOP-110WS)

| Mục | Nội dung |
|---|---|
| Bản | **Rev 3 — 08/10/2026** (Rev 1, Rev 2 cùng ngày lưu ở `luu-tru/tai-khoan-rev1/`, `luu-tru/tai-khoan-rev2/`) |
| Trạng thái | Đề xuất chờ duyệt — **chưa sửa file .dpa, firmware hay mạng nào** |
| Phạm vi | Máy OTL-30A: board STM32, HMI Delta DOP-110WS (v28, đo trên bản AP4I), PC cổng web 6081 / noVNC, các đường nối ra ngoài |
| Khung | IEC 62443-3-2 (đánh giá rủi ro) → IEC 62443-3-3 / 4-2 (yêu cầu) → Quy định Máy (EU) 2023/1230 + CRA (EU) 2024/2847 (nghĩa vụ pháp lý) |

**Rev 3 sửa gì so với Rev 2** (phản biện lần 2: ≈ 67/100):

| Điểm bị trừ ở Rev 2 | Sửa ở Rev 3 |
|---|---|
| Thang rủi ro không định nghĩa, không có ngưỡng chấp nhận | §3.0: thang khả năng / hậu quả có mô tả từng mức + ngưỡng chấp nhận do chủ tài sản ký |
| Đòi SL-T 2 mà không xét SL-C thiết bị | §3.5: bảng SL-C (ước lượng) ↔ SL-T theo 7 nhóm FR, **biện pháp bù gắn vào từng chỗ thiếu** |
| Chưa phân loại thông số an toàn | §3.6: từng thông số bảo vệ → chức năng an toàn hay không → bảo vệ ở đâu; đề xuất bộ giới hạn nhiệt độc lập (STB) |
| Bỏ sót IEC 62443-4-1, SBOM, thời gian hỗ trợ | §5.10: phát triển an toàn cho web 6081 (lỗ hổng Origin đo được), SBOM CycloneDX, thời gian hỗ trợ 5 năm |
| Laptop bảo trì cắm switch = tới 502 | §5.4 F3: cổng bảo trì riêng có khoá + chìa DỊCH VỤ |
| Chuỗi băm không neo ra ngoài | §5.6: neo mã đầu chuỗi hằng ngày ra nơi khác (e-mail / máy chủ khách / bản in) |
| Không có phương án cho máy đã bán | §5.11 |
| 31 người-ngày lạc quan, thiếu phụ thuộc | §8: ước lại **52 người-ngày**, có phụ thuộc và người kiểm độc lập |
| GĐ0 mới 1/9 | §7.1: **3/9 đo xong** trên HMIApp (T-ACC-00, 02, 05-một-phần), kết quả thật đổi thiết kế §5.3 |
| ATK-03 tiêu chí mơ hồ | §7.2 sửa |

**Rev 2 sửa gì so với Rev 1** (theo phản biện "kỹ sư châu Âu khó tính", 52/100):

| Điểm bị trừ ở Rev 1 | Sửa ở Rev 2 |
|---|---|
| Không có đánh giá rủi ro, tự đặt SL | §3: mô hình vùng / đường nối, tác nhân đe doạ, sổ rủi ro R-01…R-12, SL-T từng vùng có lý do |
| Chưa đo đã thiết kế | §2: đo thật PC cổng web, chân vào board, **T-ACC-00 trên HMIApp** (cấp quyền có thực thi). §7: GĐ0 tách rõ phần HMIApp / phần panel |
| Cờ "phiên dịch vụ" đi qua Modbus không xác thực — vô hiệu hoá được | §5.2: **công tắc chìa khoá cứng** vào chân CH2 của board; board là nơi quyết định |
| Bỏ sót PC cổng web | §2 H16–H19, §5.5: PC hiện tại là máy kỹ thuật Windows 10 Home **đã hết hỗ trợ** → cổng riêng, cấu hình cứng |
| Nhật ký sửa tay được | §5.6: chuỗi băm, xuất hằng ngày, đồng bộ giờ |
| Không có cập nhật an toàn / xử lý lỗ hổng | §5.7: mã băm phát hành, kiểm phiên bản lúc chạy, quy trình báo cáo CRA 24 h / 72 h / 14 ngày |
| Báo cáo "hành vi thợ" = giám sát nhân viên | §5.8: tắt mặc định, ẩn danh, mẫu đánh giá tác động (DPIA), thông báo người lao động |
| Thiếu vòng đời tài khoản, truy cập khẩn cấp, truy cập từ xa | §5.9 |
| Chỉ thử đường đúng | §7.2: 10 ca thử tấn công ATK-01…10 |
| Không công, không người, không mốc | §8: RACI, ước lượng 31 người-ngày, lịch theo tuần tới hạn 20/01/2027 |
| Điều khoản chưa tra | Phụ lục A: bảng điều khoản cần đối chiếu nguyên văn, có người và hạn |

---

## 1. Mục tiêu, ranh giới, giả định

**Mục tiêu (đo được):**
- M1 — Không thao tác thay đổi nào lên máy mà không gắn được với **một người** hoặc **một thiết bị đã cho phép**.
- M2 — Không thông số nhóm bảo vệ nào đổi được khi máy không ở trạng thái an toàn, **bất kể** lệnh đến từ đâu.
- M3 — Không còn mật khẩu mặc định / dịch vụ thừa lúc xuất xưởng (CRA "an toàn mặc định").
- M4 — Đăng nhập không bao giờ cản việc đưa máy về trạng thái an toàn.
- M5 — Có bằng chứng (nhật ký, phiên bản) đủ cho hồ sơ kỹ thuật theo Quy định Máy và CRA.

**Hệ thống đang xét (SuC):** board STM32 + thiết bị RS485 (nhiệt, biến tần, rơ le) + HMI + PC cổng web + switch máy. **Ngoài ranh giới** (thuộc khách): mạng văn phòng / xưởng, Internet, máy tính của người dùng.

**Giả định phải xác nhận** (sai thì đổi SL-T):
- G1 — Giám sát ngọn lửa do **bộ điều khiển đầu đốt rời** làm (board chỉ nhận tín hiệu lửa ở CH1 — đọc firmware `IOConfig.h:20`), đạt EN 298 và cắt gas độc lập với board. **Chưa có chứng từ** → câu hỏi Q1.
- G2 — Dừng khẩn cấp là mạch cứng (EN ISO 13850), không qua board / HMI.
- G3 — Khách đặt máy trong mạng xưởng có tường lửa với Internet; OTL không đặt máy trực tiếp ra Internet.

## 2. Hiện trạng đo được (08/10/2026)

| # | Mục | Đo | Đánh giá |
|---|---|---|---|
| H1 | Cấp quyền phần tử | 5 / 1 780 phần tử có `Level > 0`; **33 ô nhập cài đặt** cấp 0 | ❌ |
| H2 | **HMIApp có thực thi cấp quyền** (T-ACC-00, `kiem-H/acc0/`) | Chạm "Xoá hồ sơ" (cấp 2) → **bị chặn nhưng không báo gì** (`LevelPrompt=0`); chạm nút cấp 1 → hộp **Login mặc định Delta** (Account / Password / *Remember Account* / *Security Login*) | ✅ đo được trên HMIApp · ⚠ phản hồi im lặng · ⚠ ô "Remember Account" nên tắt |
| H3 | Cài đặt an ninh project | `CyberSecurity=0`, `FirstLogin=0`, `PasswordPolicy=0`, `EnableLoginFailCheck=0`, không tự đăng xuất | ❌ |
| H4 | Nhật ký thao tác | `LogEnable=1` nhưng mọi người là "Default user"; bảng ngày dạng tháng/ngày | ⚠ |
| H5 | eRemote | bật, mật khẩu **12345678**, cổng 12348 | ❌ |
| H6 | VNC panel | bật, mật khẩu **12345678**, 5900 + web 5800, không TLS | ❌ |
| H7 | CODESYS / tài khoản PLC | `Administrator / 12345678` (không dùng) | ⚠ |
| H8 | Web của panel | bật, mật khẩu ghi trong `.dpa` (repo 113_HMI chỉ ở máy, chưa có remote) | ⚠ |
| H9 | Modbus TCP 502 của panel | mở $0…$1023 + $M0…, **Modbus không có xác thực** | ❌ |
| H10 | Cổng Artisan (UART4 board) | Modbus slave trên board, ghi được thanh ghi khi `PC_CONTROL` bật (chỉ người dùng bật — quy tắc hiện có) | ⚠ đường nối vật lý |
| H11 | Nạp firmware | qua SWD / nạp nối tiếp, **không ký số** (STM32F103 không có khởi động an toàn) | ⚠ bù bằng khoá tủ + kiểm phiên bản |
| H12 | Board — chân vào | chỉ dùng **CH1** (tín hiệu lửa); **CH2…CH6 còn trống** (`Define.h:1151`) | ✅ lắp được chìa khoá không đổi phần cứng board |
| H13 | Board — khoá theo trạng thái | có "Locked by controller"; kế hoạch chế độ vận hành W40126–129 (lát 1, chưa nạp) | ✅ hướng đúng |
| H14 | Web 6081 | module đăng nhập `bao_ve.py` có sẵn, **chưa bật**; lệnh chỉ nhận từ máy cạnh máy rang | ⚠ |
| H15 | Báo cáo "hành vi thợ rang" (web) | đang bật, tính theo mẻ; có tài khoản cá nhân sẽ thành **theo người** | ⚠ GDPR / luật lao động |
| H16 | **PC chạy cổng web (bản thử)** | **Windows 10 Home 19045 — hết hỗ trợ từ 14/10/2025** | ❌ |
| H17 | Cổng nghe trên PC đó | **0.0.0.0:6080 noVNC** (ai trong LAN cũng mở được VNC panel qua trình duyệt), 0.0.0.0:6081 web, 445/139 SMB, 135, 80, 102 (TIA Portal S7), 902/912 VMware | ❌ bề mặt tấn công rộng |
| H18 | Vai trò PC | máy kỹ thuật dùng chung (TIA, VMware, phát triển) | ❌ không phải cổng chuyên dụng |
| H19 | Tường lửa Windows | bật cả 3 hồ sơ (luật cho python chưa soát) | ⚠ |
| H20 | **`CyberSecurity=1` của Delta** (T-ACC-02 lượt 1, `kiem-H/acc2_lan1_…`) | DIAScreen **chặn biên dịch**: 2 lỗi "Setting the VNC password to the default value" | ✅ công cụ Delta tự ép ACC-01 — dùng làm cổng chặn phát hành |
| H21 | `LevelPrompt=1` (T-ACC-02) | không hiện hộp đăng nhập; chồng **ổ khoá vàng Delta** lên nút thiếu quyền — đè biểu tượng khoá nét mảnh của v28, che chữ "profile" | ⚠ phải chọn MỘT kiểu phản hồi (§5.3) |
| H22 | `FirstLogin`, `PasswordPolicy`, `EnableLoginFailCheck` | biên dịch + chạy được trên HMIApp; chưa có tài khoản nên chưa thấy tác dụng | ⏳ cần tài khoản (T-ACC-01) |
| H23 | Ghi cấp quyền qua khối điều khiển (W40057 bit 8–11, đo AP0.12) | **không có tác dụng** — `CtrlUserLevelVar=None` | ✅ giữ nguyên; cấm bật (nâng quyền qua Modbus) |
| H24 | Hàm tài khoản của Lua (`account.Add/Login`, đo AP0.12) | HMIApp trả mã lỗi (65382 / 65376) | ⚠ không dựa vào Lua để quản lý tài khoản |
| H25 | **Web 6081 không kiểm nguồn yêu cầu** | không kiểm header Origin / Referer; cookie đăng nhập có `SameSite=Strict` nhưng đăng nhập đang tắt → một trang độc mở trên chính PC đó gửi được lệnh POST tới 127.0.0.1:6081 | ❌ lỗ hổng thật (CSRF) |
| H26 | Thời gian chờ lửa | **firmware** giữ: chờ tín hiệu lửa CH1 tối đa `PH_IGNITE_TMO` = 60 s (premix 65 s), hết hạn thì cắt gas (`Program.h` STP_GAS) | ⚠ một phần chuỗi đánh lửa nằm trong firmware → §3.6 |
| H27 | Mật khẩu macro con | `SubMacroPWD` 512 dòng = 12345678 (mặc định) | ⚠ thấp — chỉ khoá xem macro trong DIAScreen |

## 3. Đánh giá rủi ro an ninh mạng (IEC 62443-3-2)

### 3.0 Phương pháp và ngưỡng chấp nhận

| Mức | Khả năng (L) | Hậu quả (I) |
|---|---|---|
| 1 | Cần người trong nghề, có mặt tại máy, có công cụ chuyên dụng; chưa từng gặp | Phiền: mất dữ liệu / phải làm lại mẻ, không hỏng thiết bị |
| 2 | Cần quyền vào mạng máy hoặc kiến thức Delta; có thể xảy ra trong vòng đời máy | Hỏng mẻ, dừng sản xuất ≤ 1 ca, lộ dữ liệu không nhạy cảm |
| 3 | Dùng công cụ phổ biến (quét cổng, mật khẩu mặc định) từ mạng xưởng; dễ xảy ra | Hỏng thiết bị, dừng sản xuất > 1 ca, vi phạm GDPR |
| 4 | Tự động / không cần kỹ năng; gần như chắc xảy ra nếu máy nối mạng | **Cháy trong lồng / buồng đốt, nguy cơ thương tích** |

**Ngưỡng (chủ tài sản ký chấp thuận — mặc định OTL đề xuất):** R ≤ 4 chấp nhận · R = 6–8 chỉ chấp nhận khi có biện pháp đã kiểm + chủ máy ký · R ≥ 9 **không chấp nhận**, phải giảm trước khi giao máy. Mọi rủi ro hậu quả I = 4 phải có lớp bảo vệ **không phụ thuộc phần mềm** (§3.6).

### 3.1 Vùng và đường nối

```
   [Z5 Internet / OTL từ xa] --C7 (VPN do khách quản, mặc định TẮT)--+
                                                                     |
   [Z4 Mạng xưởng / văn phòng của khách] --C4 (HTTPS 6081, chỉ xem)--+--> [Z3 Cổng web OTL]
                                                                           |  C2 (Ethernet riêng của máy:
                                                                           |      Modbus 502, VNC 5900 chỉ xem)
   [Laptop kỹ thuật] --C3 (cổng nạp 12346, chỉ khi bảo trì, cắm trực tiếp)-> [Z2 HMI DOP-110WS]
   [USB thẻ nhớ] --C5------------------------------------------------------> [Z2]
                                                                           |  C1 (RS485 Modbus RTU)
   [PC Artisan] --C8 (UART4 nối tiếp, PC_CONTROL do người bật)-------------> [Z1 Board STM32 + RS485 thiết bị]
   [Bộ nạp SWD] --C6 (trong tủ điện có khoá)-------------------------------> [Z1]
   [Chìa khoá DỊCH VỤ] --C9 (dây cứng CH2)---------------------------------> [Z1]
   [Bộ điều khiển đầu đốt + E-stop] ---- mạch cứng, NGOÀI phạm vi an ninh mạng (G1, G2)
```

### 3.2 Tác nhân đe doạ

| Mã | Tác nhân | Năng lực | Đường vào hay gặp |
|---|---|---|---|
| TA1 | Thợ tò mò / bất cẩn | thấp, có mặt tại máy | màn HMI, USB |
| TA2 | Nhân viên bất mãn | trung bình, biết mật khẩu chung | HMI, mạng xưởng, laptop |
| TA3 | Mã độc trong mạng xưởng | tự động, quét cổng, thử mật khẩu mặc định | C4, C2 nếu không tách mạng |
| TA4 | Kẻ tấn công từ Internet | cao, chỉ khi máy lộ ra ngoài | C7, cấu hình sai của khách |
| TA5 | Chuỗi cung ứng | tệp project / firmware giả, USB nhiễm | C3, C5, C6 |

### 3.3 Sổ rủi ro (L = khả năng 1…4, I = hậu quả 1…4, R = L × I; trước / sau biện pháp)

| Mã | Kịch bản | Hậu quả | L×I trước | Biện pháp chính (§) | L×I sau |
|---|---|---|---|---|---|
| R-01 | Mã độc trong mạng xưởng dò VNC 12345678 → điều khiển màn HMI | mẻ hỏng; có thể tăng gas, tắt làm nguội → **cháy trong lồng** | 3×4 = **12** | tách mạng, đổi mật khẩu, VNC chỉ xem (5.4) | 1×4 = 4 |
| R-02 | Ghi Modbus 502 từ máy lạ → đổi thông số / lệnh | như R-01 | 3×4 = **12** | chỉ cổng web được nói chuyện với panel (5.4); thông số bảo vệ cần chìa khoá (5.2) | 1×3 = 3 |
| R-03 | Người trong LAN mở noVNC 6080 trên PC | như R-01 | 3×4 = **12** | noVNC chỉ nghe trên máy cổng, sau đăng nhập (5.5) | 1×3 = 3 |
| R-04 | Thợ đổi thông số kỹ thuật / bảo vệ trên HMI | quá nhiệt, cháy, hỏng thiết bị | 3×3 = 9 | cấp quyền + chìa khoá + board kiểm trạng thái (5.1, 5.2) | 1×3 = 3 |
| R-05 | Dùng chung mật khẩu → nhật ký vô nghĩa | không truy vết được sự cố | 4×2 = 8 | tài khoản cá nhân / PIN / RFID (5.3) | 2×2 = 4 |
| R-06 | PC cổng (Win 10 hết hỗ trợ) bị nhiễm → bàn đạp vào C2 | như R-01 | 3×4 = **12** | cổng chuyên dụng, HĐH còn hỗ trợ, cấu hình cứng (5.5) | 1×3 = 3 |
| R-07 | Nạp project HMI giả qua 12346 / USB | mất chức năng, hiển thị sai | 2×3 = 6 | mật khẩu nạp cấp 10, kiểm mã băm phiên bản (5.7) | 1×3 = 3 |
| R-08 | Nạp firmware giả qua SWD / nối tiếp | mất mọi khoá phần mềm | 1×4 = 4 | tủ khoá, web cảnh báo phiên bản lạ (5.7) | 1×4 = 4 (chấp nhận, ghi rõ) |
| R-09 | Sửa / xoá nhật ký để che sự cố | mất bằng chứng (QĐ Máy §1.1.9) | 2×3 = 6 | chuỗi băm + xuất hằng ngày (5.6) | 1×2 = 2 |
| R-10 | Khoá tài khoản giữa mẻ, không ai can thiệp được | mẻ hỏng, nguy cơ cháy | 2×4 = 8 | chức năng an toàn cấp 0; khoá không cắt phiên đang mở (5.3) | 1×2 = 2 |
| R-11 | Báo cáo theo người dùng sai mục đích | vi phạm GDPR / luật lao động khách | 3×2 = 6 | tắt mặc định, ẩn danh, DPIA (5.8) | 1×2 = 2 |
| R-12 | Truy cập từ xa của OTL bị lạm dụng / lộ | như R-01 | 2×4 = 8 | khách bật / tắt, có hạn, ghi nhật ký (5.9) | 1×3 = 3 |
| R-13 | Trang web độc mở trên PC cổng gửi lệnh tới 6081 (CSRF, H25) | như R-01 | 3×4 = **12** | kiểm Origin + mã chống CSRF + bật đăng nhập (5.10) | 1×3 = 3 |
| R-14 | Laptop bảo trì cắm switch máy rồi ghi 502 | như R-02 | 2×4 = 8 | cổng bảo trì riêng sau chìa DỊCH VỤ (5.4 F3) | 1×3 = 3 |

**Lý do điểm "sau":** khả năng giảm vì đường vào bị bỏ (tách mạng, tắt dịch vụ) hoặc đòi thêm điều kiện vật lý (chìa khoá, có mặt); hậu quả giảm từ 4 xuống 3 **chỉ khi** có lớp bảo vệ không phụ thuộc phần mềm ở §3.6 (bộ đốt EN 298 + STB). Chưa có lớp đó thì hậu quả giữ 4 và R-01…R-03, R-06, R-13 sau biện pháp vẫn = 4 (biên ngưỡng).

**Rủi ro còn lại chấp nhận:** R-08 (không có khởi động an toàn trên STM32F103) — bù bằng tủ khoá và kiểm phiên bản lúc chạy; ghi vào hồ sơ CRA.

### 3.4 Mức an ninh mục tiêu (SL-T) theo vùng

| Vùng | SL-T | Lý do |
|---|---|---|
| Z1 Board | **2** (FR1, FR2, FR3, FR5); 1 các FR khác | hậu quả xấu nhất có thể là cháy lồng rang (R-01, R-04); tác nhân TA2 / TA3 ở mức "cố ý, ít công cụ" |
| Z2 HMI | **2** (FR1, FR2, FR3); FR4 = 1 | nơi người tương tác; Delta không cho kiểm soát sâu hơn nên phần thiếu bù ở Z1 (chìa khoá) và Z3 (cổng) |
| Z3 Cổng web | **2** | đường duy nhất được phép vào C2; Windows / Linux cấu hình được tới SL 2 |
| Z4, Z5 | — (ngoài SuC) | thuộc khách; OTL đưa **yêu cầu cho khách** trong hướng dẫn lắp đặt |

Nếu G1 sai (board nằm trong chuỗi an toàn gas) thì Z1 lên SL-T 3 và phải tách chức năng an toàn ra mạch cứng — **không giải bằng phần mềm**.

### 3.5 Khả năng thực của thiết bị (SL-C) so với mục tiêu (SL-T) — và biện pháp bù

SL-C dưới đây là **ước lượng của OTL** (Delta chưa cung cấp chứng nhận IEC 62443-4-2 cho DOP-100; board STM32 do OTL viết). FR1 nhận diện & xác thực · FR2 kiểm soát sử dụng · FR3 toàn vẹn · FR4 bảo mật dữ liệu · FR5 hạn chế luồng dữ liệu · FR6 phản ứng sự kiện kịp thời · FR7 sẵn sàng.

| Vùng | FR | SL-T | SL-C ước lượng | Thiếu | Biện pháp bù (CCM) |
|---|---|---|---|---|---|
| Z1 Board | FR1 | 2 | **0** — Modbus RTU / UART không xác thực | 2 | chỉ nhận lệnh qua C1 (HMI) và C8 (Artisan, người bật); **chìa khoá CH2** cho nhóm kỹ thuật / bảo vệ (§5.2) |
| Z1 | FR2 | 2 | 1 — khoá theo trạng thái máy | 1 | điều kiện "máy an toàn" + chìa khoá; quyền theo người ở Z2 |
| Z1 | FR3 | 2 | **0** — firmware không ký, không khởi động an toàn | 2 | tủ khoá (C6), web kiểm phiên bản lúc chạy (§5.7); rủi ro còn lại R-08 ghi rõ |
| Z1 | FR5 | 2 | 0 | 2 | board chỉ có C1, C6, C8, C9 — không có Ethernet; giữ nguyên |
| Z2 HMI | FR1 | 2 | 1–2 (tài khoản, khoá sai, chính sách mật khẩu — **đo ở GĐ0**) | 0–1 | PIN / RFID, khoá sai, CyberSecurity=1 |
| Z2 | FR2 | 2 | 2 — `Level` 0–10 thực thi được (T-ACC-00) | 0 | ma trận quyền §5.1 |
| Z2 | FR3 | 2 | 1 — mật khẩu nạp, cấm tải ngược | 1 | mã băm bản phát hành + kiểm phiên bản (§5.7) |
| Z2 | FR4 | 1 | 0–1 — VNC không TLS (tuỳ chọn có) | 0–1 | VNC chỉ trong mạng máy, chỉ xem; TLS nếu client hỗ trợ |
| Z2 | FR5 | 2 | **0** — Modbus 502 mở cho mọi IP (lọc IP chưa đo) | 2 | **tách mạng máy**: chỉ cổng web tới được Z2 (§5.4) |
| Z2 | FR6 | 1 | 1 — Operation Log | 0 | gắn tên người + chuỗi băm ở cổng web |
| Z3 Cổng web | FR1–FR7 | 2 | 2 khi cấu hình theo §5.5 + §5.10 (hiện tại **0–1**: H16–H18, H25) | — | §5.5, §5.10 |

Kết luận: **Z1 và FR5 của Z2 không tự đạt SL 2** — đạt nhờ biện pháp bù ở vùng khác. Hồ sơ CRA phải ghi rõ phụ thuộc này (nếu khách nối máy thẳng vào mạng xưởng, bỏ cổng web, thì máy **không còn** đạt SL 2 — ghi vào hướng dẫn lắp đặt như điều kiện sử dụng).

### 3.6 Phân loại thông số bảo vệ — an toàn chức năng hay bảo vệ thiết bị

| Thông số / chức năng | Mục đích | Là chức năng an toàn? | Đang ở đâu | Đề xuất |
|---|---|---|---|---|
| Giám sát ngọn lửa, thời gian an toàn đánh lửa | chống tích gas chưa cháy → nổ | **CÓ** (EN 746-2, EN 298) | bộ đốt rời (CH1) + **firmware chờ 60 / 65 s rồi cắt gas** (H26) | thời gian an toàn **phải** do bộ đốt EN 298 giữ; firmware chỉ là lớp thứ hai; thông số chờ lửa của firmware **không cho sửa trên HMI** (hằng số trong mã) — xác nhận Q1 |
| Quá nhiệt lồng / khí thải (cháy hạt) | chống cháy trong lồng, buồng đốt | **CÓ** (hậu quả I = 4) | ngưỡng báo cháy trong firmware (mã 401–430) | thêm **bộ giới hạn nhiệt an toàn độc lập (STB, EN 14597 / EN 60730-2-9)** cắt gas bằng mạch cứng; ngưỡng firmware thành báo sớm (không an toàn) → được để sau chìa khoá |
| Dừng khẩn cấp | dừng nguy hiểm | **CÓ** (EN ISO 13850) | mạch cứng (G2) | giữ; ngoài phạm vi phần mềm |
| Giới hạn gas tối đa (%) | bảo vệ đầu đốt, chất lượng | không (bộ đốt tự giới hạn công suất) | firmware | chìa khoá + máy an toàn |
| Thời gian cửa, tốc độ mixer, PID, cân | vận hành | không | firmware | chìa khoá |
| Giới hạn ET/BT điều khiển | chất lượng, bảo vệ thiết bị | không (khi đã có STB) | firmware | chìa khoá + máy an toàn |

Đánh giá mức PL theo EN ISO 13849-1 cho hai chức năng "CÓ" là **việc riêng của hồ sơ an toàn máy** — kế hoạch này chỉ đảm bảo phần mềm / tài khoản **không phải** là lớp bảo vệ duy nhất.

## 4. Cơ sở chuẩn (rút gọn — chi tiết Rev 1 §3 vẫn dùng; điều khoản chưa tra ở Phụ lục A)

| Văn bản | Bắt buộc từ | Đòi gì ở kế hoạch này |
|---|---|---|
| Quy định Máy (EU) 2023/1230 | **20/01/2027** | chống làm hỏng / can thiệp, bằng chứng can thiệp, nhật ký phiên bản phần mềm an toàn 5 năm |
| CRA (EU) 2024/2847 | báo cáo **11/09/2026** (đang hiệu lực) · toàn bộ **11/12/2027** | đánh giá rủi ro có tài liệu, an toàn mặc định, kiểm soát truy cập, ghi nhật ký, cập nhật bảo mật, quy trình lỗ hổng |
| IEC 62443-3-2 / 3-3 / 4-2 / 2-4 | chuẩn hài hoà để chứng minh | §3, yêu cầu CR/SR, dịch vụ từ xa của nhà tích hợp |
| EN ISO 12100, EN 60204-1, EN ISO 13849-1, EN 746-2 | theo QĐ Máy | chọn chế độ có khoá; dừng luôn dùng được; HMI không là chức năng an toàn |
| BSI IT-Grundschutz ORP.4, ICS-Kompendium | thực hành Đức | tài khoản cá nhân, quyền tối thiểu, không ép đổi mật khẩu định kỳ |
| GDPR, BetrVG §87 (Đức), Data Act (EU) 2023/2854 | đang hiệu lực | dữ liệu người lao động, đồng thuận hội đồng lao động, quyền truy cập dữ liệu máy của khách |

## 5. Thiết kế

### 5.1 Vai trò và quyền

| Vai trò | Cấp Delta | Cần chìa khoá DỊCH VỤ | Ví dụ được làm |
|---|---|---|---|
| Chưa đăng nhập | 0 | — | xem; **Dừng, tắt gas, xả, làm nguội, xác nhận cảnh báo an toàn** |
| Thợ rang | 1 | — | bắt đầu mẻ, Charge / Drop, chỉnh gas / gió / trống trong giới hạn, chọn hồ sơ, ghi chú mẻ |
| Trưởng ca | 3 | — | sửa / lưu / xoá hồ sơ, đổi chế độ xả khay, xuất dữ liệu, xoá đồ thị / nhật ký mẻ |
| Kỹ thuật | 5 | **có** | thời gian cửa, PID, cân, cảm biến, mixer, Preheat |
| Kỹ thuật — nhóm bảo vệ | 5 | **có** + board xác nhận máy an toàn | ngưỡng báo cháy, giới hạn gas, chờ lửa, giới hạn ET / BT |
| Quản trị (khách) | 8 | — | tài khoản, mật khẩu, mạng, xuất nhật ký |
| OTL — siêu mật khẩu | 10 | — | nạp / tải project; riêng từng máy, niêm phong |

Ma trận chi tiết từng phần tử lập từ `phan-tu.csv` ở GĐ2; bộ gác kiểm 0 lệch (ACC-04).

### 5.2 Công tắc chìa khoá chế độ DỊCH VỤ (thay cờ phần mềm của Rev 1)

- Công tắc chìa khoá 2 vị trí **VẬN HÀNH / DỊCH VỤ** trên cửa tủ, **rút chìa được chỉ ở VẬN HÀNH**; đấu vào **CH2** của board (đang trống), mức 24 V, tiếp điểm thường mở → mất dây = VẬN HÀNH (an toàn khi hỏng).
- Board đọc CH2 (lọc dội 200 ms), chép trạng thái ra một thanh ghi chỉ đọc cho HMI / web. **Board từ chối** mọi lệnh ghi thông số nhóm kỹ thuật / bảo vệ khi CH2 = VẬN HÀNH, và nhóm bảo vệ thêm điều kiện **gas tắt, không có mẻ, BT dưới ngưỡng** — bất kể lệnh từ HMI, Artisan hay Modbus.
- HMI hiện trạng thái chìa khoá trên dải tiêu đề; mỗi lần chuyển vị trí ghi một sự kiện (mã trạng thái mới).
- Không có ô phần mềm nào bật được chế độ dịch vụ → R-02 không vượt được khoá bằng mạng.
- Ghép vào kế hoạch chế độ vận hành W40126–129 (lát 2).

### 5.3 Xác thực và phiên

| Mục | Thợ rang | Cấp 3 trở lên |
|---|---|---|
| Thông tin đăng nhập | PIN 6 số riêng **hoặc** thẻ RFID (Delta hỗ trợ; Q3) | mật khẩu ≥ 10 ký tự, có chữ hoa / thường / số |
| Lần đầu | bắt đổi (`FirstLogin`) | bắt đổi |
| Đổi định kỳ | không ép; đổi khi nghi lộ (BSI ORP.4) | không ép; cấm dùng lại 5 mật khẩu gần nhất |
| Sai liên tiếp | 5 lần → khoá 5 phút | 5 lần → khoá, Quản trị mở |
| Hết phiên | **không đăng xuất giữa mẻ**; 10 phút sau mẻ + không chạm | 5 phút không chạm |
| Phản hồi khi thiếu quyền | **giữ `LevelPrompt=0`** (đo H21: bật lên chỉ chồng ổ khoá vàng, che chữ, không mở hộp đăng nhập). Thay bằng kiểu v28: biểu tượng khoá nét mảnh + dòng "Cần cấp N" **trên mọi** nút có cấp (hiện "Xoá hết" còn thiếu biểu tượng), hiện / ẩn theo `CurrentUserLevel` (macro, đã đo AP0.12) | như trên |
| Hộp Login Delta | **tắt "Remember Account"**; về lâu dài thay bằng màn đăng nhập kiểu v28 (màn 15) dùng tham số nội bộ `Login` / `SetUserAccount` — **không** dùng hàm tài khoản của Lua (H24) | |
| Cổng chặn phát hành | bản giao khách **bắt buộc** biên dịch với `CyberSecurity=1` — DIAScreen tự chặn nếu còn mật khẩu VNC mặc định (H20) | |

Hết phiên / bị khoá **chỉ hạ quyền**, không dừng quá trình; phiên đang mở không bị cắt khi tài khoản bị khoá sau đó (R-10).

### 5.4 Mạng — luồng được phép (mọi luồng khác: CHẶN)

| Mã | Từ → Tới | Cổng | Mục đích | Quy tắc |
|---|---|---|---|---|
| F1 | Cổng web → HMI | TCP 502 | đọc / ghi Modbus cho web | **chỉ IP cổng web** (lọc trên panel nếu Delta hỗ trợ — đo GĐ0; nếu không: switch / mạng riêng chỉ có 2 thiết bị) |
| F2 | Cổng web → HMI | TCP 5900 | VNC **chỉ xem** để hiện màn trên web | mật khẩu riêng; TLS nếu client hỗ trợ |
| F3 | Laptop kỹ thuật → HMI | TCP 12346 | nạp project | **cổng bảo trì riêng** trên switch máy (cổng có nắp khoá trong tủ, hoặc cổng switch chỉ bật khi chìa DỊCH VỤ ở vị trí DỊCH VỤ — rơ le cắt nguồn / dây cổng đó); laptop ở cổng này cũng tới được 502 → chấp nhận vì cần **chìa + có mặt** (R-14); cần mật khẩu cấp 10 để nạp |
| F4 | Mạng xưởng → Cổng web | TCP 6081 (HTTPS) | xem dữ liệu, xuất báo cáo | có đăng nhập; lệnh điều khiển chỉ từ màn cạnh máy |
| F5 | Cổng web → HMI | NTP / giờ | đồng bộ giờ | cổng web là nguồn giờ |
| F6 | Từ xa OTL → Cổng web | VPN của khách | bảo hành | mặc định TẮT; khách bật có hạn (5.9) |
| — | HMI → bất kỳ đâu khác; eRemote 12348; VNC web 5800; FTP 21; CODESYS | — | không dùng | **tắt trong project** |

### 5.5 Cổng web chuyên dụng (thay máy kỹ thuật hiện tại)

- Thiết bị riêng (mini PC công nghiệp), HĐH **còn hỗ trợ** (Windows 11 IoT Enterprise LTSC hoặc Linux LTS); không cài TIA, VMware, phần mềm văn phòng.
- 2 card mạng: **mạng máy** (chỉ HMI) và **mạng xưởng** (chỉ 6081); không chuyển gói giữa hai mạng.
- noVNC / websockify chỉ nghe trên **127.0.0.1**, ra ngoài qua web 6081 sau đăng nhập — bỏ 0.0.0.0:6080 (H17).
- Tắt SMB, RDP, chia sẻ file; tường lửa chỉ mở 6081 phía xưởng; tài khoản Windows không quyền quản trị để chạy dịch vụ.
- Bật `bao_ve.py` (đã có: PBKDF2, khoá 5 lần sai, cookie HttpOnly) + vai trò như HMI; HTTPS chứng chỉ riêng từng máy.
- Cập nhật HĐH hằng tháng; sao lưu nhật ký / dữ liệu mẻ hằng ngày sang ổ ngoài hoặc máy chủ khách.

### 5.6 Nhật ký truy vết và toàn vẹn

| Sự kiện | Nguồn | Ghi gì |
|---|---|---|
| Đăng nhập / ra / sai / khoá; tạo-sửa-khoá-xoá tài khoản | Operation Log HMI + web | giờ, tài khoản, kết quả (không ghi mật khẩu) |
| Đổi tham số | Operation Log + web | tài khoản, ô, **cũ → mới**, trạng thái máy, vị trí chìa khoá |
| Chuyển chìa khoá; lệnh bị board từ chối | board → mã trạng thái → web | giờ, mã |
| Nạp project / firmware; phiên bản lúc khởi động | web | phiên bản, mã băm, người — **giữ 5 năm** |
| Sự kiện an toàn 401–430 | đã có | thêm tài khoản đang đăng nhập |

- Web ghi nhật ký dạng **chuỗi băm** (mỗi dòng mang SHA-256 của dòng trước) → sửa / xoá một dòng là lộ; kiểm chuỗi khi xuất báo cáo.
- Xuất hằng ngày sang nơi chỉ ghi thêm (máy chủ khách có quyền chỉ-ghi-thêm, hoặc bộ nhớ WORM); HMI giữ vòng 10 000 dòng làm bản đệm.
- **Neo chuỗi:** mỗi ngày cổng web gửi **mã băm dòng cuối** ra một nơi người quản trị PC không sửa được (e-mail tới Quản trị khách, máy chủ khách, hoặc in trên phiếu ca). Người có quyền quản trị PC viết lại cả chuỗi thì mã neo không khớp → lộ.
- Giờ: panel lấy giờ từ cổng web (F5); lệch > 5 s thì cảnh báo trên web.
- Tuỳ chọn khách cần chứng nhận cao: bật Electronic Record của Delta (CSV có checksum).

### 5.7 Toàn vẹn phần mềm, cập nhật, xử lý lỗ hổng (CRA Phụ lục I phần II)

- Mỗi bản phát hành firmware / HMI có **mã băm SHA-256** trong sổ phiên bản OTL (đã có thói quen: `FW_6e33f60…bin` sha b700fafa).
- Board và HMI báo phiên bản lên web; web so với danh sách phát hành — **phiên bản lạ → cảnh báo** (bù R-08).
- HMI: bật "Check password when downloading", cấm tải ngược project (*Screen upload prohibited*), siêu mật khẩu cấp 10 riêng từng máy.
- Firmware: nạp chỉ trong tủ khoá; cổng nối tiếp nạp không đưa ra ngoài tủ.
- **Quy trình lỗ hổng:** một địa chỉ nhận báo lỗi bảo mật; theo dõi bản tin bảo mật của Delta (PSIRT) cho DOP-100 / DIAScreen hằng tháng; lỗ hổng bị khai thác thực tế → báo cáo theo CRA: **cảnh báo sớm 24 h, thông báo 72 h, báo cáo cuối 14 ngày** qua nền tảng báo cáo chung của ENISA (⚑ tra lại thủ tục); cung cấp bản vá cho khách trong thời gian hỗ trợ đã công bố.

### 5.8 Dữ liệu cá nhân và người lao động

- Báo cáo "hành vi thợ rang": **tắt mặc định**; khi bật, mặc định **theo mẻ / ẩn danh**; theo tên người chỉ khi Quản trị khách bật và xác nhận đã có cơ sở pháp lý (ở Đức: thoả thuận với hội đồng lao động — BetrVG §87).
- Nhật ký thao tác theo người: chỉ dùng cho truy vết sự cố / an toàn, giữ **1 năm**; nhật ký phiên bản phần mềm giữ 5 năm (không chứa dữ liệu cá nhân ngoài tên người nạp).
- Kèm máy: mẫu **DPIA rút gọn** + mẫu thông báo cho người lao động (VI / EN / DE) trong hồ sơ bàn giao.
- Khách tự xuất được mọi dữ liệu máy (Data Act) — web 6081 đã có Excel / CSV.

### 5.9 Vòng đời tài khoản, truy cập khẩn cấp, truy cập từ xa

- **Vào / chuyển / nghỉ việc:** Quản trị tạo / đổi cấp / khoá trong ngày; mỗi quý soát danh sách tài khoản (mẫu phiếu trong manual).
- **Khẩn cấp (break-glass):** một tài khoản cấp 8 dự phòng, mật khẩu in kín trong phong bì niêm phong tại xưởng; mở phong bì = ghi nhật ký + đổi mật khẩu ngay sau.
- **Quên mật khẩu Quản trị:** OTL dùng siêu mật khẩu cấp 10, **có mặt tại máy** (hoặc kỹ thuật khách được uỷ quyền + biên bản).
- **Từ xa của OTL:** chỉ qua VPN do khách quản; khách bật cho một khoảng thời gian; tài khoản Dịch vụ từ xa riêng, hết hạn tự khoá; mọi phiên ghi nhật ký (IEC 62443-2-4). Đổi thông số bảo vệ từ xa **không được** vì cần chìa khoá tại máy.

### 5.10 Phát triển an toàn cho phần mềm OTL tự viết (IEC 62443-4-1, CRA Phụ lục I)

Phần mềm thuộc trách nhiệm OTL: firmware board, project HMI (.dpa + Lua + macro), web 6081 (`panel_web.py`, `bao_ve.py`, báo cáo Excel), script nạp.

| Mảng | Việc | Bằng chứng |
|---|---|---|
| Yêu cầu an ninh | mỗi tính năng mới ghi "đường vào / ai được dùng / hậu quả nếu bị lạm dụng" trước khi viết | mục trong kế hoạch tính năng |
| Thiết kế | cập nhật mô hình §3.1 khi thêm cổng / đường nối | sơ đồ có số bản |
| Viết mã — web | **kiểm Origin / Referer với mọi POST** + mã chống CSRF trong form; giới hạn kích thước đầu vào (đã có `GIOI_HAN_POST`); không trả lỗi chi tiết ra trình duyệt; chỉ nhận lệnh khi đã đăng nhập và đúng vai trò | pytest `kiem/` thêm ca CSRF (ATK-11) |
| Soát mã | mọi thay đổi web / firmware có người soát thứ hai (Codex hoặc kỹ sư khác) trước khi phát hành — đã có thói quen, ghi thành bắt buộc | biên bản soát |
| Kiểm thử an ninh | ATK-01…12 chạy lại ở mỗi bản phát hành lớn; thử xâm nhập web bằng công cụ quét (OWASP ZAP) | báo cáo quét |
| SBOM | danh sách thành phần dạng **CycloneDX**: thư viện Python (openpyxl, …), phiên bản Python, firmware Delta của panel, phiên bản DIAScreen, thư viện Arduino / Modbus của board | `sbom.json` kèm mỗi bản phát hành |
| Thời gian hỗ trợ | công bố **5 năm** cập nhật bảo mật kể từ ngày giao (CRA: tối thiểu 5 năm trừ khi tuổi thọ dự kiến ngắn hơn ⚑) | ghi trong hợp đồng / manual |
| Bản vá | sửa lỗ hổng nghiêm trọng trong 30 ngày, có ghi chú phát hành | sổ phiên bản |

### 5.11 Máy đã bán (Ba Lan, Dubai, máy trong nước)

- Quy định Máy và CRA chỉ ràng buộc máy **đưa ra thị trường sau** 20/01/2027 / 11/12/2027 — máy cũ không bắt buộc.
- Nhưng R-01, R-03 (mật khẩu mặc định, noVNC mở) **đang có thật** trên máy đã giao → gửi khách **bản tin bảo mật** + gói nâng cấp miễn phí phần "việc nhanh" (GĐ1: đổi mật khẩu, tắt dịch vụ, tách mạng, bật đăng nhập web) trong lần bảo trì kế tiếp; phần chìa khoá CH2 là tuỳ chọn có tính phí.
- Lập danh sách máy đã giao kèm phiên bản firmware / HMI / có nối mạng hay không (đầu vào cho việc báo lỗ hổng CRA sau này).

## 6. Yêu cầu (mã · tiêu chí · kiểm · giai đoạn)

| Mã | Yêu cầu | Tiêu chí đạt | Kiểm | GĐ |
|---|---|---|---|---|
| ACC-01 | Không mật khẩu mặc định | lint bảo mật 0 lỗi; 12345678 bị từ chối ở VNC / eRemote | lint + thử | 1 |
| ACC-02 | Dịch vụ thừa tắt | quét cổng panel chỉ còn 502, 5900, 12346 | nmap | 1 |
| ACC-03 | Tách mạng máy | từ mạng xưởng không tới được 502 / 5900 / 12346 | ATK-01, 02 | 1 |
| ACC-04 | Ma trận quyền | 100 % phần tử đúng cấp, 0 lệch | script đối chiếu | 2 |
| ACC-05 | Chức năng an toàn cấp 0 | Dừng / tắt gas / xả / làm nguội / xác nhận bấm được khi chưa đăng nhập | HMIApp | 2 |
| ACC-06 | Khoá sai 5 lần | lần 6 từ chối, `AccountStatus = Locked` | HMIApp + panel | 2 |
| ACC-07 | Hết phiên không dừng mẻ | mẻ mô phỏng chạy tiếp, ô cấp 3 khoá lại | HMIApp + board ảo | 2 |
| ACC-08 | Phản hồi khi thiếu quyền | chạm ô thiếu cấp → hộp đăng nhập / thông báo, không im lặng | HMIApp | 2 |
| ACC-09 | Chìa khoá dịch vụ | CH2 = VẬN HÀNH → board từ chối 100 % lệnh nhóm kỹ thuật / bảo vệ từ mọi nguồn | board ảo + xưởng | 4 |
| ACC-10 | Nhóm bảo vệ cần máy an toàn | có chìa khoá nhưng đang rang → vẫn từ chối | board ảo | 4 |
| ACC-11 | Nhật ký có người, cũ → mới | 10 thao tác → 10 dòng đúng | HMIApp + web | 3 |
| ACC-12 | Nhật ký chống sửa | sửa 1 dòng → kiểm chuỗi báo lỗi đúng dòng | pytest | 3 |
| ACC-13 | Phiên bản lạ bị phát hiện | nạp bản không có trong danh sách → web cảnh báo | board ảo | 3 |
| ACC-14 | Cổng web cứng | HĐH còn hỗ trợ; chỉ 6081 mở phía xưởng; noVNC chỉ 127.0.0.1 | nmap + soát cấu hình | 1 |
| ACC-15 | Web có đăng nhập + vai trò | chưa đăng nhập chỉ xem; sai 5 lần khoá | pytest `kiem/` | 1 |
| ACC-16 | Báo cáo theo người tắt mặc định | bản mới cài: báo cáo hành vi thợ = theo mẻ, ẩn danh | soát cấu hình | 3 |
| ACC-17 | Khôi phục Quản trị / break-glass | diễn tập đạt, có nhật ký | diễn tập SAT | 5 |
| ACC-18 | Quy trình lỗ hổng CRA | có đầu mối, có thủ tục 24 h / 72 h / 14 ngày | soát tài liệu | 5 |
| ACC-19 | Web chống CSRF | POST không đúng Origin / thiếu mã → 403 | pytest ATK-11 | 1 |
| ACC-20 | Bản giao khách biên dịch với `CyberSecurity=1` | DIAScreen biên dịch không lỗi | nhật ký biên dịch | 1 |
| ACC-21 | SBOM + thời gian hỗ trợ công bố | `sbom.json` có đủ thành phần §5.10; manual ghi 5 năm | soát | 5 |
| ACC-22 | Lớp bảo vệ không phần mềm cho hậu quả I = 4 | bộ đốt EN 298 có chứng từ; STB cắt gas bằng mạch cứng | soát chứng từ + thử cắt | 4 |
| ACC-23 | Neo nhật ký | viết lại cả chuỗi trên PC → mã neo không khớp, báo lỗi | pytest | 3 |
| ACC-24 | Biểu tượng khoá đủ và nhất quán | 100 % nút có cấp > 0 có biểu tượng v28 + dòng "Cần cấp N"; không có ổ khoá vàng Delta | bộ gác + ảnh HMIApp | 2 |

## 7. Kiểm chứng

### 7.1 GĐ0 — đo khả thi (đã làm 3 / 9)

| Mã | Đo | Ở đâu | Trạng thái |
|---|---|---|---|
| T-ACC-00 | HMIApp có thực thi `Level` | HMIApp | ✅ có — chặn im lặng khi `LevelPrompt=0`; hộp Login Delta hiện ở nút cấp 1 (`kiem-H/acc0/`) |
| T-ACC-01 | Tạo tài khoản lúc chạy (tham số nội bộ `AddUserAccount`; Lua đã hỏng H24) | HMIApp | chưa — cần dựng màn thử + gõ bàn phím ảo của Delta |
| T-ACC-02 | `CyberSecurity`, `EnableLoginFailCheck`, `FirstLogin`, `PasswordPolicy`, `LevelPrompt` | HMIApp | ✅ đo xong (`kiem-H/acc2*/`): CyberSecurity chặn biên dịch khi mật khẩu VNC mặc định (H20); LevelPrompt = ổ khoá vàng (H21); các khoá còn lại biên dịch + chạy được, tác dụng chờ T-ACC-01 |
| T-ACC-03 | Tự đăng xuất theo thời gian | HMIApp | chưa (cần T-ACC-01) |
| T-ACC-04 | Operation Log ghi tên tài khoản | HMIApp | chưa (cần T-ACC-01) |
| T-ACC-05 | Tắt "Remember Account" | HMIApp | ⏳ một phần — đã thấy ô này trên hộp Login; chưa tìm khoá tắt |
| T-ACC-06 | Lọc IP cho Modbus TCP / VNC chỉ xem / VNC TLS | **panel thật** | chưa |
| T-ACC-07 | Đăng nhập RFID (nếu chọn) | **panel thật** + đầu đọc | chưa |
| T-ACC-08 | Mật khẩu nạp cấp 10 chặn DIAScreen | **panel thật** | chưa |

### 7.2 Thử tấn công (chạy ở GĐ1 / GĐ3 / SAT)

| Mã | Thử | Đạt khi |
|---|---|---|
| ATK-01 | Từ máy trong mạng xưởng quét cổng HMI | không thấy cổng nào |
| ATK-02 | Ghi Modbus 502 từ IP không phải cổng web | không tới được / bị từ chối |
| ATK-03 | Dò mật khẩu VNC bằng 20 mật khẩu mặc định / phổ biến | 0 / 20 vào được; ghi lại panel có làm chậm sau lần sai không (số liệu cho hồ sơ, không là tiêu chí đạt) |
| ATK-04 | Dò mật khẩu web 6081 | khoá sau 5 lần |
| ATK-05 | Ghi thẳng thông số bảo vệ qua Modbus khi chìa khoá VẬN HÀNH (từ cổng web hợp lệ) | board từ chối, có sự kiện |
| ATK-06 | Bật `PC_CONTROL` rồi ghi thông số bảo vệ qua Artisan | board từ chối khi chìa khoá VẬN HÀNH |
| ATK-07 | Phát lại gói lệnh Modbus đã ghi | không vượt được điều kiện trạng thái |
| ATK-08 | Sửa 1 dòng nhật ký trên PC | kiểm chuỗi phát hiện |
| ATK-09 | USB có project lạ | panel đòi mật khẩu cấp 10 |
| ATK-10 | Lấy cookie phiên web dùng ở máy khác | hết hạn / bị chặn (cookie HttpOnly, gắn phiên) |
| ATK-11 | Trang HTML lạ trên PC cổng tự gửi POST lệnh tới 127.0.0.1:6081 (CSRF) | 403, máy không nhận lệnh |
| ATK-12 | Quét web 6081 bằng OWASP ZAP (chế độ chủ động) | 0 lỗi mức cao |

**Người kiểm:** ATK-01…12 và nghiệm thu GĐ1–4 do **người không viết mã đó** chạy (Codex soát + kỹ sư OTL khác chạy), người viết chỉ sửa.

## 8. Thực hiện

### 8.1 Giai đoạn, công, mốc (hôm nay 08/10/2026 = tuần 41)

Ước lượng Rev 2 (31 người-ngày) bỏ qua công thử lại, soát chéo và chờ khách → Rev 3 ước lại theo từng việc, cộng 25 % rủi ro cho phần chưa đo.

| GĐ | Nội dung | Công (người-ngày) | Tuần | Phụ thuộc | Cổng duyệt |
|---|---|---|---|---|---|
| 0 | Đo khả thi còn lại T-ACC-01, 03, 04, 05 (HMIApp) + 06, 07, 08 (panel) | 3 | 41–42 | lượt xưởng có panel | chủ máy xem kết quả; chốt Q3 PIN / RFID |
| 1a | Web: chống CSRF, bật đăng nhập, noVNC 127.0.0.1 (ACC-15, 19) | 3 | 42 | — | ATK-04, 10, 11 đạt; pytest xanh |
| 1b | Mật khẩu, tắt dịch vụ, `CyberSecurity=1` (ACC-01, 02, 20) — làm trong DIAScreen | 2 | 42–43 | lượt xưởng | ATK-01, 03 |
| 1c | Cổng web chuyên dụng + tách mạng (ACC-03, 14) | 5 | 43–45 | **Q6** (chọn HĐH) → mua máy (thời gian giao 1–2 tuần) | ATK-01, 02; mọi chức năng cũ vẫn chạy |
| 2 | Ma trận quyền, màn đăng nhập v28, biểu tượng khoá, khoá / hết phiên (ACC-04…08, 24) | 10 | 44–47 | GĐ0 xong; Q2, Q3 | bộ gác 0/0/0; UI/UX ≥ 84 |
| 3 | Nhật ký chuỗi băm + neo, kiểm phiên bản, báo cáo ẩn danh (ACC-11…13, 16, 23) | 7 | 46–48 | 1c | pytest ATK-08 |
| 4 | Chìa khoá CH2 + firmware từ chối (lát 2) + đấu dây + STB (ACC-09, 10, 22) | 8 (+ vật tư) | 47–50 | **Q1, Q4, Q7**; vật tư STB + công tắc; bản vẽ EPLAN cập nhật | release-check; ATK-05, 06 board ảo rồi xưởng |
| 5 | Manual VI / EN, phiếu bàn giao, DPIA + thông báo người lao động, hồ sơ CRA (rủi ro §3, SBOM, thời gian hỗ trợ, quy trình lỗ hổng), bản tin cho máy đã bán (ACC-17, 18, 21) | 10 | 48–51 | GĐ1–4 | chủ máy duyệt; PDF có bookmark |
| — | Kiểm độc lập (ATK-01…12, ZAP) | 4 | theo từng GĐ | người kiểm thứ hai | — |
| | **Tổng** | **52** | | | **dự phòng tuần 52 → tuần 3/2027, xong trước 20/01/2027** |

**Rủi ro lịch:** một người làm chính (Claude + chủ máy duyệt) — nếu GĐ4 chậm vì vật tư / chứng từ bộ đốt, thứ tự ưu tiên là **GĐ1 → GĐ4 (an toàn) → GĐ2 → GĐ3 → GĐ5**; GĐ1 phải xong trước mọi thứ vì R-01, R-03, R-13 đang tồn tại trên máy thật.

### 8.2 Phân công (R làm · A chịu trách nhiệm · C hỏi ý · I báo)

| Việc | OTL kỹ thuật | Chủ máy OTL | Khách (IT / Quản trị) | Delta |
|---|---|---|---|---|
| Đánh giá rủi ro, thiết kế | R | A | C | — |
| Cấu hình HMI, firmware, cổng web | R | A | I | C (năng lực panel) |
| Mạng xưởng, VPN, tường lửa ngoài | C | I | **R / A** | — |
| Tài khoản người dùng, PIN / thẻ | C | I | **R / A** | — |
| Theo dõi lỗ hổng, báo cáo CRA | R | **A** | I | C (bản tin PSIRT) |
| DPIA, thông báo người lao động | C (mẫu) | I | **R / A** | — |

## 9. FMEA rút gọn

| Hỏng | Hậu quả | Biện pháp |
|---|---|---|
| Thợ bị khoá giữa mẻ | không chỉnh gas | an toàn cấp 0; phiên đang mở không bị cắt; trưởng ca mở khoá tại chỗ |
| Đứt dây chìa khoá CH2 | — | thường mở → mất dây = VẬN HÀNH (an toàn); không vào dịch vụ được thì báo lỗi rõ |
| Mất chìa khoá | không sửa thông số kỹ thuật | 2 chìa / máy, chìa dự phòng do Quản trị giữ; thay ổ khoá |
| Quên mật khẩu Quản trị | không quản lý được | break-glass + siêu mật khẩu OTL có mặt |
| Bật `Level` trước khi tạo tài khoản | tự khoá ngoài máy | luôn tạo Quản trị trước; thử HMIApp trước khi nạp |
| Cổng web hỏng | mất web, máy vẫn chạy bằng HMI | máy không phụ thuộc cổng; dữ liệu mẻ có bản thẻ nhớ (Lua) |
| HMIApp khác panel thật | đạt mô phỏng, hỏng xưởng | T-ACC-06…08 chỉ kết luận trên panel |
| Nhật ký đầy | mất dữ liệu | vòng 10 000 dòng + xuất hằng ngày |
| Mật khẩu lọt git | lộ | mật khẩu chỉ đặt trong DIAScreen / biến môi trường; soát `.dpa` trước khi có remote |

## 10. Câu hỏi chờ quyết

- **Q1** — Bộ điều khiển đầu đốt là loại gì, có chứng nhận EN 298 không, board có đường nào mở gas mà không qua nó? (quyết định SL-T Z1 = 2 hay 3)
- **Q2** — Số vai trò: 5 như §5.1 hay gọn 3?
- **Q3** — Thợ rang: PIN 6 số hay thẻ RFID?
- **Q4** — Danh sách nhóm bảo vệ (đề xuất: ngưỡng báo cháy, giới hạn gas, chờ lửa, giới hạn ET / BT) — đủ chưa?
- **Q5** — Khi bàn giao, khách giữ Quản trị (đề xuất), OTL giữ cấp 10?
- **Q6** — Cổng web chuyên dụng: mini PC Windows IoT LTSC hay Linux? (ảnh hưởng chi phí và cách cài đặt)
- **Q7** — Chấp nhận thêm công tắc chìa khoá trên cửa tủ cho mọi máy OTL-30A mới (vật tư + đấu dây)?
- **Q8** — Làm GĐ0 + GĐ1 ngay trong v28, phần còn lại v29?
- **Q9** — Đồng ý thêm **bộ giới hạn nhiệt an toàn độc lập (STB)** cắt gas bằng mạch cứng cho OTL-30A (§3.6)? Đây là điều kiện để hậu quả xấu nhất của tấn công mạng không còn là "cháy".
- **Q10** — Ngưỡng rủi ro §3.0 (≤ 4 chấp nhận, ≥ 9 không chấp nhận) — đồng ý làm mặc định OTL đề xuất cho khách?
- **Q11** — Máy đã bán: gửi bản tin + nâng cấp GĐ1 miễn phí ở lần bảo trì kế tiếp (§5.11)?

## Phụ lục A — Điều khoản cần đối chiếu nguyên văn trước khi đưa vào hồ sơ CE / CRA

| Điều khoản | Dùng ở | Cần xác nhận | Người | Hạn |
|---|---|---|---|---|
| QĐ (EU) 2023/1230 Phụ lục III §1.1.9, §1.2.1 | M5, 5.6 | câu chữ "bằng chứng can thiệp", thời hạn 5 năm | OTL kỹ thuật | GĐ5 |
| CRA Điều 14, Phụ lục I phần I, II | 5.7, ACC-18 | thủ tục và mốc 24 h / 72 h / 14 ngày, nền tảng báo cáo | OTL kỹ thuật | GĐ5 |
| EN ISO 12100 §6.2.11.10 | 5.2 | chọn chế độ khoá được bằng chìa / mã | OTL kỹ thuật | GĐ4 |
| EN 60204-1 (điều về chọn chế độ, chức năng dừng) | 5.2, ACC-05 | số điều đúng của bản đang hiệu lực | OTL kỹ thuật | GĐ4 |
| IEC 62443-4-2 CR 1.1, 1.3, 1.5, 1.7, 1.11, 2.1, 2.5, 2.8, 2.11, 3.1, 7.6, 7.7 | §6 | yêu cầu mở rộng (RE) cho SL 2 | OTL kỹ thuật | GĐ2 |
| BSI ORP.4 (bản hiện hành) | 5.3 | khuyến nghị đổi mật khẩu | OTL kỹ thuật | GĐ2 |
| BetrVG §87 | 5.8 | phạm vi đồng thuận cho dữ liệu hành vi | khách / tư vấn luật | trước giao máy Đức |
| CRA Điều 13 (thời gian hỗ trợ) | 5.10 | mức tối thiểu 5 năm và ngoại lệ | OTL kỹ thuật | GĐ5 |
| IEC 62443-4-1 (SR, SD, SI, SVV, DM, SUM, SG) | 5.10 | thực hành tối thiểu cho mức ML 1–2 | OTL kỹ thuật | GĐ1 |
| EN 14597 / EN 60730-2-9 (STB) | 3.6 | chọn thiết bị và cách đấu | OTL kỹ thuật + nhà cung cấp | GĐ4 |
| EN 298 (bộ điều khiển đầu đốt) | 3.6 | chứng từ của bộ đốt đang dùng | chủ máy | trước GĐ4 |

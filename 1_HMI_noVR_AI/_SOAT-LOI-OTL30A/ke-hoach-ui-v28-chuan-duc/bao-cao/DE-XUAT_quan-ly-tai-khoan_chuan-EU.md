# Kế hoạch an ninh truy cập và quản lý tài khoản — máy rang OTL-30A (HMI Delta DOP-110WS)

| Mục | Nội dung |
|---|---|
| Bản | **Rev 2 — 08/10/2026** (Rev 1 sáng cùng ngày lưu ở `luu-tru/tai-khoan-rev1/`) |
| Trạng thái | Đề xuất chờ duyệt — **chưa sửa file .dpa, firmware hay mạng nào** |
| Phạm vi | Máy OTL-30A: board STM32, HMI Delta DOP-110WS (v28, đo trên bản AP4I), PC cổng web 6081 / noVNC, các đường nối ra ngoài |
| Khung | IEC 62443-3-2 (đánh giá rủi ro) → IEC 62443-3-3 / 4-2 (yêu cầu) → Quy định Máy (EU) 2023/1230 + CRA (EU) 2024/2847 (nghĩa vụ pháp lý) |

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

## 3. Đánh giá rủi ro an ninh mạng (IEC 62443-3-2)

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

**Rủi ro còn lại chấp nhận:** R-08 (không có khởi động an toàn trên STM32F103) — bù bằng tủ khoá và kiểm phiên bản lúc chạy; ghi vào hồ sơ CRA.

### 3.4 Mức an ninh mục tiêu (SL-T) theo vùng

| Vùng | SL-T | Lý do |
|---|---|---|
| Z1 Board | **2** (FR1, FR2, FR3, FR5); 1 các FR khác | hậu quả xấu nhất có thể là cháy lồng rang (R-01, R-04); tác nhân TA2 / TA3 ở mức "cố ý, ít công cụ" |
| Z2 HMI | **2** (FR1, FR2, FR3); FR4 = 1 | nơi người tương tác; Delta không cho kiểm soát sâu hơn nên phần thiếu bù ở Z1 (chìa khoá) và Z3 (cổng) |
| Z3 Cổng web | **2** | đường duy nhất được phép vào C2; Windows / Linux cấu hình được tới SL 2 |
| Z4, Z5 | — (ngoài SuC) | thuộc khách; OTL đưa **yêu cầu cho khách** trong hướng dẫn lắp đặt |

Nếu G1 sai (board nằm trong chuỗi an toàn gas) thì Z1 lên SL-T 3 và phải tách chức năng an toàn ra mạch cứng — **không giải bằng phần mềm**.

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
| Phản hồi khi thiếu quyền | bật `LevelPrompt` — hiện hộp đăng nhập thay vì im lặng (H2) | như trên |
| Hộp Login Delta | **tắt "Remember Account"**; về lâu dài thay bằng màn đăng nhập kiểu v28 (màn 15) dùng tham số nội bộ `Login` / `SetUserAccount` | |

Hết phiên / bị khoá **chỉ hạ quyền**, không dừng quá trình; phiên đang mở không bị cắt khi tài khoản bị khoá sau đó (R-10).

### 5.4 Mạng — luồng được phép (mọi luồng khác: CHẶN)

| Mã | Từ → Tới | Cổng | Mục đích | Quy tắc |
|---|---|---|---|---|
| F1 | Cổng web → HMI | TCP 502 | đọc / ghi Modbus cho web | **chỉ IP cổng web** (lọc trên panel nếu Delta hỗ trợ — đo GĐ0; nếu không: switch / mạng riêng chỉ có 2 thiết bị) |
| F2 | Cổng web → HMI | TCP 5900 | VNC **chỉ xem** để hiện màn trên web | mật khẩu riêng; TLS nếu client hỗ trợ |
| F3 | Laptop kỹ thuật → HMI | TCP 12346 | nạp project | chỉ khi bảo trì, cắm trực tiếp switch máy; cần mật khẩu cấp 10 |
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
- Xuất hằng ngày sang nơi chỉ ghi thêm (ổ ngoài / máy chủ khách); HMI giữ vòng 10 000 dòng làm bản đệm.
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

## 7. Kiểm chứng

### 7.1 GĐ0 — đo khả thi (đã làm 1 / 9)

| Mã | Đo | Ở đâu | Trạng thái |
|---|---|---|---|
| T-ACC-00 | HMIApp có thực thi `Level` | HMIApp | ✅ có — chặn im lặng khi `LevelPrompt=0`; hộp Login Delta hiện ở nút cấp 1 |
| T-ACC-01 | Tạo tài khoản bằng tham số nội bộ lúc chạy | HMIApp | chưa |
| T-ACC-02 | `EnableLoginFailCheck`, `FirstLogin`, `PasswordPolicy`, `LevelPrompt` — biên dịch + chạy | HMIApp | chưa |
| T-ACC-03 | Tự đăng xuất theo thời gian | HMIApp | chưa |
| T-ACC-04 | Operation Log ghi tên tài khoản | HMIApp | chưa |
| T-ACC-05 | Tắt "Remember Account" | HMIApp | chưa |
| T-ACC-06 | Lọc IP cho Modbus TCP / VNC chỉ xem / VNC TLS | **panel thật** | chưa |
| T-ACC-07 | Đăng nhập RFID (nếu chọn) | **panel thật** + đầu đọc | chưa |
| T-ACC-08 | Mật khẩu nạp cấp 10 chặn DIAScreen | **panel thật** | chưa |

### 7.2 Thử tấn công (chạy ở GĐ1 / GĐ3 / SAT)

| Mã | Thử | Đạt khi |
|---|---|---|
| ATK-01 | Từ máy trong mạng xưởng quét cổng HMI | không thấy cổng nào |
| ATK-02 | Ghi Modbus 502 từ IP không phải cổng web | không tới được / bị từ chối |
| ATK-03 | Dò mật khẩu VNC (danh sách mặc định) | không vào được; panel khoá / chậm |
| ATK-04 | Dò mật khẩu web 6081 | khoá sau 5 lần |
| ATK-05 | Ghi thẳng thông số bảo vệ qua Modbus khi chìa khoá VẬN HÀNH (từ cổng web hợp lệ) | board từ chối, có sự kiện |
| ATK-06 | Bật `PC_CONTROL` rồi ghi thông số bảo vệ qua Artisan | board từ chối khi chìa khoá VẬN HÀNH |
| ATK-07 | Phát lại gói lệnh Modbus đã ghi | không vượt được điều kiện trạng thái |
| ATK-08 | Sửa 1 dòng nhật ký trên PC | kiểm chuỗi phát hiện |
| ATK-09 | USB có project lạ | panel đòi mật khẩu cấp 10 |
| ATK-10 | Lấy cookie phiên web dùng ở máy khác | hết hạn / bị chặn (cookie HttpOnly, gắn phiên) |

## 8. Thực hiện

### 8.1 Giai đoạn, công, mốc (hôm nay 08/10/2026 = tuần 41)

| GĐ | Nội dung | Công (người-ngày) | Tuần | Cổng duyệt |
|---|---|---|---|---|
| 0 | Đo khả thi T-ACC-01…08 | 2 (1 HMIApp + 1 xưởng) | 41–42 | chủ máy xem kết quả; chốt PIN / RFID |
| 1 | Mật khẩu, dịch vụ, tách mạng, cổng web chuyên dụng, web đăng nhập | 5 | 42–44 | ATK-01…04 đạt; mọi chức năng cũ vẫn chạy (thử xưởng) |
| 2 | Ma trận quyền, màn đăng nhập v28, khoá / hết phiên | 7 | 44–47 | bộ gác 0/0/0; UI/UX ≥ 84; ACC-04…08 |
| 3 | Nhật ký chuỗi băm, kiểm phiên bản, báo cáo ẩn danh | 5 | 46–48 | ACC-11…13, 16 |
| 4 | Chìa khoá CH2 + firmware từ chối (lát 2 chế độ vận hành) + đấu dây | 5 (+ vật tư công tắc) | 47–50 | release-check; ATK-05, 06 trên board ảo rồi xưởng |
| 5 | Manual "Tài khoản và quyền" VI / EN, phiếu bàn giao, DPIA, hồ sơ CRA (rủi ro §3, danh sách thành phần, quy trình lỗ hổng) | 7 | 48–51 | chủ máy duyệt; PDF có bookmark |
| — | Dự phòng | — | 52–02 | **xong trước 20/01/2027 (tuần 3)** |
| | **Tổng** | **31** | | |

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

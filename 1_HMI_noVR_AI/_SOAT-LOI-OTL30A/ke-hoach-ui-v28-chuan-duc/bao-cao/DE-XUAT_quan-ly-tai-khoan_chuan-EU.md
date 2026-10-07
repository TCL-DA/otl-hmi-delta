# Đề xuất nâng cấp quản lý tài khoản HMI OTL-30A theo chuẩn châu Âu

**Ngày:** 08/10/2026 · **Bản:** nháp 1 (nghiên cứu — CHƯA sửa file .dpa nào) · **Áp cho:** HMI Delta DOP-110WS OTL-30A (v28, bản đo AP4I), board STM32, web 6081
**Khung trình bày:** mục tiêu → hiện trạng đo được → cơ sở chuẩn → yêu cầu có mã + cách kiểm → giai đoạn có cổng duyệt → nghiệm thu → rủi ro → việc chờ quyết.

> Số điều khoản dưới đây ghi theo hiểu biết hiện có; trước khi đưa vào hồ sơ CE/CRA phải đối chiếu bản chuẩn có bản quyền
> (đánh dấu ⚑ là chỗ cần tra lại nguyên văn).

---

## 1. Mục tiêu và phạm vi

1. Mỗi thao tác trên máy gắn được với **một người cụ thể** (không dùng chung một mật khẩu cho cả xưởng).
2. Quyền theo **vai trò**: thợ rang không sửa được thông số kỹ thuật / bảo vệ; kỹ thuật chỉ sửa khi máy ở trạng thái an toàn.
3. **An toàn mặc định** khi xuất xưởng: không còn mật khẩu mặc định của hãng, dịch vụ mạng không dùng thì tắt.
4. **Nhật ký truy vết** ai đổi gì, lúc nào, giá trị cũ → mới; giữ đủ lâu để chứng minh sự phù hợp.
5. Đăng nhập **không bao giờ cản** việc đưa máy về trạng thái an toàn (dừng, tắt gas, xả, làm nguội).

Phạm vi: HMI (tài khoản, cấp quyền, khoá màn, nhật ký), các cổng mạng của HMI (VNC, eRemote, Modbus TCP, web, FTP),
web 6081 trên PC, và phần board phải tự chặn (nhóm thông số bảo vệ). Không thuộc phạm vi: E-stop / van gas cứng (an toàn phần cứng, EN ISO 13849, EN 746-2).

## 2. Hiện trạng đo được (file `OTL-30A-AI-1007-v28-AP4I.dpa`, đọc 08/10/2026)

| # | Mục | Hiện trạng | Đánh giá |
|---|---|---|---|
| H1 | Cấp quyền trên phần tử | **5 / 1 780** phần tử có `Level > 0`: 1:10, 6:140, 6:141 (cấp 2), 15:4 (cấp 1), 5:25 Password Table (cấp 3). Còn lại cấp 0 — ai cũng bấm được, kể cả **33 ô nhập cài đặt** (màn 5, 24, 25, 14, 30, 9, 1) | ❌ gần như chưa phân quyền |
| H2 | Cấp khởi động | `StartLevel=0`, `StartLevelMax10=1` | ⚠ ổn nếu cấp 0 chỉ là "xem + vận hành tối thiểu" — hiện chưa phải |
| H3 | Chế độ an ninh mạng của Delta | `CyberSecurity=0`, `FirstLogin=0`, `PasswordPolicy=0`, `UserPasswordPolicy=0`, `PasswordChangeInterval=0`, `PasswordReuseInterval=0` | ❌ tắt hết |
| H4 | Khoá khi đăng nhập sai | `EnableLoginFailCheck=0` (`LoginFailTimes=5` có sẵn nhưng không bật) | ❌ dò mật khẩu không giới hạn |
| H5 | Tự đăng xuất | không có khoá đăng xuất theo thời gian | ❌ |
| H6 | Nhật ký thao tác | `LogEnable=1` (đã ghi), nhưng mọi người dùng chung "Default user" → nhật ký không biết ai | ⚠ có khung, thiếu danh tính |
| H7 | Bản ghi điện tử có checksum | `EnableFDA=0` | — (chưa bắt buộc với cà phê, xem §3.6) |
| H8 | eRemote | `RemoEnable=1`, mật khẩu **12345678** (mặc định Delta), cổng 12348 | ❌ CRITICAL |
| H9 | VNC | `VNCEnable=1`, mật khẩu **12345678**, cổng 5900 + web 5800, **không TLS** (`VNCEnableTLS=0`) | ❌ CRITICAL — VNC điều khiển được màn hình |
| H10 | Tài khoản PLC / CODESYS | `CommPLCAccount0=Administrator`, `CommPLCPassword0=12345678` | ⚠ mặc định (CODESYS không dùng → tắt) |
| H11 | Web output của panel | bật, mật khẩu cố định ghi **thẳng trong file .dpa** (repo 113_HMI có 123 file .dpa trong git — repo chỉ có ở máy, chưa có remote) | ⚠ bí mật nằm trong mã nguồn |
| H12 | Modbus TCP 502 | mở, **Modbus không có xác thực** — máy nào trong LAN cũng ghi được bộ nhớ HMI; web 6081 điều khiển máy qua đường này | ❌ CRITICAL khi panel nối mạng xưởng chung |
| H13 | Web 6081 (PC) | đã có module đăng nhập `bao_ve.py` (PBKDF2, khoá 5 lần sai) nhưng **chưa bật**; lệnh điều khiển chỉ nhận từ máy cạnh máy rang | ⚠ có sẵn, chưa bật |
| H14 | Board | đã khoá một số lệnh theo trạng thái ("Locked by controller"); kế hoạch chế độ vận hành `W40126–129` (lát 1, chưa nạp) | ✅ hướng đúng — board là nơi chặn cuối |
| H15 | Đã kiểm khả thi | T-USER (04/10): macro đọc được `ACCOUNT`, `CurrentUserLevel` → hiện tên người đăng nhập trên màn 2. Đăng nhập bằng tham số nội bộ (`Login`, `SetUserAccount`…) biên dịch được (Silo 01/10), **chưa chạy thử** | ✅ / chưa đo |

Phiếu AP4G/AP4I mục 0.2–0.3 đã ghi việc đổi mật khẩu PLC/VNC/eRemote/web nhưng chưa làm (phải thao tác trong DIAScreen để bảng mã hoá `NETAPP` khớp).

## 3. Cơ sở chuẩn châu Âu

### 3.1 Quy định Máy (EU) 2023/1230 — áp dụng từ **20/01/2027** (thay Chỉ thị 2006/42/EC)
- Phụ lục III **§1.1.9 Bảo vệ chống làm hỏng** ⚑: kết nối thiết bị khác / thiết bị từ xa không được dẫn tới tình huống nguy hiểm; phần mềm và dữ liệu quan trọng cho sự phù hợp phải được nhận diện và **bảo vệ chống sửa đổi vô tình hoặc cố ý**; máy phải **thu bằng chứng can thiệp hợp lệ hay bất hợp lệ** vào phần mềm / cấu hình.
- Phụ lục III **§1.2.1 Hệ thống điều khiển** ⚑: chịu được cả tác động ác ý của bên thứ ba dẫn tới nguy hiểm; **nhật ký truy vết** dữ liệu can thiệp và các phiên bản phần mềm an toàn nạp sau khi đưa ra thị trường, **giữ 5 năm**.
- Máy OTL-30A bán vào EU sau 20/01/2027 phải đáp ứng → đây là căn cứ chính, không phải "nên có".

### 3.2 Đạo luật Khả năng chống chịu an ninh mạng — CRA (EU) 2024/2847
- Sản phẩm có thành phần số nối mạng (HMI + web + phần mềm PC của OTL) thuộc phạm vi. **Nghĩa vụ báo cáo** lỗ hổng bị khai thác / sự cố nghiêm trọng áp dụng từ **11/09/2026** (đã có hiệu lực); toàn bộ yêu cầu áp dụng từ **11/12/2027**.
- Phụ lục I phần I ⚑: **cấu hình an toàn mặc định** (không mật khẩu mặc định chung), **chống truy cập trái phép** bằng xác thực / quản lý danh tính và quyền, báo hiệu truy cập trái phép có thể xảy ra, bảo mật & toàn vẹn dữ liệu, **giảm bề mặt tấn công** (tắt dịch vụ không dùng), **ghi và theo dõi hoạt động nội bộ** liên quan an ninh (truy cập, sửa dữ liệu / chức năng).
- Phụ lục I phần II: quy trình xử lý lỗ hổng, đầu mối liên hệ, cập nhật bảo mật trong thời gian hỗ trợ.

### 3.3 IEC 62443 (EN IEC 62443) — an ninh hệ thống tự động hoá công nghiệp
Chuẩn ngành để chứng minh đáp ứng §3.1–3.2. Mục tiêu đề xuất: **SL 1 bắt buộc, SL 2 cho các mục tài khoản** (chống người cố ý nhưng ít công cụ — mức phổ biến khách EU yêu cầu nhà cung cấp máy).

| Yêu cầu 62443-4-2 (thành phần) | Nội dung | Map sang HMI OTL |
|---|---|---|
| CR 1.1 | Định danh + xác thực **từng người** | tài khoản cá nhân, bỏ dùng chung |
| CR 1.3 / 1.4 | Quản lý tài khoản / định danh | thêm / khoá / xoá tài khoản do Quản trị |
| CR 1.5 | Quản lý thông tin xác thực — đổi mật khẩu mặc định | đổi ngay lần đầu (`FirstLogin`) |
| CR 1.7 | Độ mạnh mật khẩu cấu hình được | `PasswordPolicy` |
| CR 1.10 | Không lộ mật khẩu khi nhập | bàn phím mật khẩu hiện `***` |
| CR 1.11 | Giới hạn lần đăng nhập sai | `EnableLoginFailCheck` |
| CR 2.1 (+RE1 vai trò) | Thực thi quyền theo vai trò | `Level` trên phần tử + board chặn |
| CR 2.5 | Khoá phiên khi không dùng | tự đăng xuất cấp cao |
| CR 2.8 / 2.9 / 2.11 | Sự kiện kiểm toán, dung lượng lưu, dấu thời gian | Operation Log + web ghi, giờ đồng bộ |
| CR 4.1 / 4.3 | Bảo mật thông tin / mật mã | VNC TLS hoặc tắt; web chỉ LAN máy |
| CR 7.6 / 7.7 | Cấu hình an ninh, **chức năng tối thiểu** | tắt FTP, CODESYS, eRemote, VNC web nếu không dùng |

IEC 62443-2-4 (nhà tích hợp / dịch vụ): áp cho cách OTL truy cập từ xa khi bảo hành (tài khoản Dịch vụ riêng, có thời hạn).

### 3.4 Chuẩn máy (chế độ, khoá, an toàn chức năng)
- **EN ISO 12100 §6.2.11.10** ⚑ và **EN 60204-1 §9.2.3** ⚑: chọn chế độ vận hành phải khoá được (chìa / **mã truy cập**); chế độ chỉ có tác dụng khi đã chọn.
- **EN ISO 13849-1**, **EN 746-2** (đầu đốt): HMI và đăng nhập **không phải chức năng an toàn** — cấp quyền cao **không được** bỏ qua khoá liên động (trùng ROLE-01…05 của hồ sơ Codex cho khách Ba Lan).
- **EN 60204-1 §9.2.3 dừng** ⚑: chức năng dừng phải luôn dùng được → nút Dừng / tắt gas / làm nguội **không bao giờ** đặt cấp quyền.

### 3.5 "Chuẩn Đức" thực hành — BSI IT-Grundschutz
- **ORP.4 Quản lý danh tính và quyền** ⚑: tài khoản cá nhân, quyền tối thiểu, thu hồi khi nghỉ việc, không đổi mật khẩu định kỳ ép buộc nếu không có lý do (đổi khi nghi lộ) — bản Grundschutz từ 2020 bỏ yêu cầu đổi định kỳ.
- **BSI ICS-Security-Kompendium**: tách mạng máy khỏi mạng văn phòng, tắt dịch vụ không dùng, mật khẩu riêng từng máy.

### 3.6 Liên quan khác
- **GDPR (EU) 2016/679**: tên người trong nhật ký là dữ liệu cá nhân → chỉ ghi mã / tên đăng nhập cần thiết, nêu mục đích, thời hạn lưu, quyền của nhân viên. Khách EU (đặc biệt Đức — hội đồng lao động, BetrVG §87 ⚑) thường hỏi điều này khi máy ghi được "ai làm gì".
- **Đạo luật Dữ liệu (EU) 2023/2854**: sản phẩm kết nối đưa ra thị trường từ 12/09/2026 phải cho người dùng **truy cập dữ liệu máy sinh ra** ⚑ → xuất nhật ký / mẻ rang ra CSV/Excel (web 6081 đã có) phải để Quản trị khách dùng được, không khoá riêng cho OTL.
- **NIS2 (EU) 2022/2555**: khách EU cỡ vừa/lớn ngành thực phẩm thuộc diện "lĩnh vực quan trọng khác" ⚑ → họ sẽ đòi nhà cung cấp máy chứng minh an ninh chuỗi cung ứng (tài liệu §8 dùng cho việc này).
- **EU GMP Phụ lục 11 / 21 CFR Part 11** (tuỳ chọn `EnableFDA` của Delta): chỉ bắt buộc với dược; cà phê không bắt buộc → để tuỳ chọn cho khách cần chứng nhận cao.

## 4. Thiết kế đề xuất

### 4.1 Vai trò ↔ cấp Delta (0–9 + 10)

| Vai trò | Cấp | Ai | Được làm | Không được |
|---|---|---|---|---|
| Khách xem / chưa đăng nhập | **0** | bất kỳ ai đứng máy | xem số liệu, đồ thị, cảnh báo; **Dừng, tắt gas, xả, làm nguội, xác nhận cảnh báo an toàn** | bắt đầu mẻ, sửa bất kỳ số nào |
| Thợ rang (Operator) | **1** | từng thợ, tài khoản riêng | bắt đầu mẻ, Charge/Drop, chỉnh gas/gió/trống trong giới hạn, chọn hồ sơ, nhập ghi chú mẻ | sửa hồ sơ, xoá dữ liệu, tham số kỹ thuật |
| Trưởng ca (Lead) | **3** | 1–2 người / xưởng | + sửa / lưu / xoá hồ sơ rang, đổi chế độ xả khay, xuất dữ liệu, xoá đồ thị / nhật ký | tham số kỹ thuật, tài khoản |
| Kỹ thuật (Service) | **5** | kỹ thuật khách đã đào tạo + OTL (tài khoản có thời hạn) | + thời gian cửa, PID, cân, cảm biến, mixer, tham số Preheat — **chỉ khi máy rảnh** (board xác nhận) | tài khoản, mạng |
| Nhóm bảo vệ | **5 + board** | như trên, thêm xác nhận lần 2 | ngưỡng báo cháy, giới hạn gas, thời gian chờ lửa — board chỉ nhận khi máy nguội + phiên dịch vụ đang mở | — |
| Quản trị (Admin) | **8** | chủ xưởng | tạo / khoá / xoá tài khoản, đặt lại mật khẩu, mạng, xuất nhật ký | không tự có quyền vượt khoá liên động |
| Siêu mật khẩu Delta | **10** | **chỉ OTL**, riêng từng máy, cất két | nạp / tải project, định dạng | không dùng hằng ngày |

Chừa cấp 2, 4, 6, 7, 9 để thêm vai trò sau mà không đánh lại số. Ma trận chi tiết từng ô (33 ô nhập + nút) lập ở giai đoạn 2 trên bảng `phan-tu.csv` hiện có.

### 4.2 Chính sách mật khẩu / đăng nhập

| Mục | Thợ rang (cấp 1) | Cấp 3 trở lên |
|---|---|---|
| Thông tin đăng nhập | **PIN 6 số riêng từng người** (đeo găng, bàn phím số 70 px) — hoặc **thẻ RFID** nếu khách chọn (Delta hỗ trợ) | mật khẩu ≥ 10 ký tự, có chữ hoa / thường / số |
| Đổi lần đầu | bắt buộc (`FirstLogin`) | bắt buộc |
| Đổi định kỳ | không ép (BSI ORP.4); đổi khi nghi lộ | không ép; cấm dùng lại 5 mật khẩu gần nhất |
| Sai liên tiếp | 5 lần → khoá tài khoản 5 phút | 5 lần → khoá, Quản trị mở |
| Tự đăng xuất | **không đăng xuất giữa mẻ**; 10 phút sau khi mẻ xong + không chạm | 5 phút không chạm |
| Hiển thị | tên người đăng nhập luôn ở dải tiêu đề màn 2 (T-USER đã đạt) | như trên + nhãn vai trò |

Nguyên tắc: **đăng xuất / hết phiên chỉ hạ quyền, không dừng quá trình rang**; mẻ đang chạy tiếp tục, nút an toàn cấp 0 vẫn dùng được.

### 4.3 Nhật ký truy vết (audit trail)

| Sự kiện | Ghi ở đâu | Nội dung |
|---|---|---|
| Đăng nhập / đăng xuất / sai mật khẩu / khoá | Operation Log HMI + web 6081 | giờ, tài khoản, kết quả |
| Tạo / sửa / khoá / xoá tài khoản | như trên | ai làm, tài khoản bị tác động (không ghi mật khẩu) |
| Đổi tham số | Operation Log (có sẵn từng phần tử) + web | tài khoản, ô, **cũ → mới**, trạng thái máy |
| Nạp project HMI / firmware | web 6081 + sổ phiên bản OTL | phiên bản, mã băm, ai nạp — **giữ 5 năm** (QĐ Máy §1.2.1) |
| Sự kiện an toàn (mã 401–430) | đã có (thẻ nhớ + web) | gắn thêm tài khoản đang đăng nhập |

Lưu: HMI giữ vòng 10 000 dòng; web 6081 kéo về PC mỗi ngày, lưu ≥ 5 năm, chỉ Quản trị xoá được. Đồng bộ giờ panel ↔ PC (NTP hoặc giờ PC) để dấu thời gian khớp (CR 2.11).

### 4.4 Mạng (giảm bề mặt tấn công)

1. Đổi **mọi** mật khẩu mặc định (VNC, eRemote, PLC/CODESYS, web panel) thành mật khẩu riêng từng máy, lưu ngoài repo (sổ bàn giao, két).
2. Tắt: CODESYS gateway, FTP (nếu không dùng), eRemote (nếu chỉ dùng VNC), VNC web 5800.
3. VNC: **chỉ xem** cho người xem từ xa; điều khiển từ xa chỉ qua web 6081 có đăng nhập. Bật TLS nếu client hỗ trợ (cần đo).
4. **Modbus TCP 502 không có xác thực** → không vá được bằng mật khẩu. Cách đúng chuẩn: **mạng máy riêng** (panel + PC web trên một switch / VLAN riêng, không có đường ra Internet), và nếu Delta có lọc IP thì chỉ cho IP của PC web (cần đo ở GĐ0).
5. Web 6081: bật `bao_ve.py` (đã viết, khoá 5 lần sai, cookie HttpOnly) — chế độ `tu-xa`; sau đó gắn vai trò giống HMI.
6. Truy cập từ xa của OTL khi bảo hành: tài khoản Dịch vụ **có thời hạn**, khách bật / tắt, ghi nhật ký (62443-2-4).

### 4.5 Board — nơi chặn cuối
HMI chỉ là lớp giao diện; ai có Modbus đều ghi thẳng được. Vì vậy các tham số nhóm bảo vệ phải được **board từ chối** khi máy không ở trạng thái an toàn, bất kể ai gửi lệnh. Ghép vào kế hoạch chế độ vận hành `W40126–129` (patch lát 1 đã có, chưa nạp): thêm cờ "phiên dịch vụ đang mở" do HMI bật khi người cấp ≥ 5 đăng nhập, board tự hạ cờ sau 15 phút; không có cờ → ghi bị bỏ + mã trạng thái "Locked by controller".

## 5. Bảng yêu cầu (mã · tiêu chí đạt · cách kiểm)

| Mã | Yêu cầu | Căn cứ | Tiêu chí đạt | Cách kiểm |
|---|---|---|---|---|
| ACC-01 | Không còn mật khẩu mặc định của hãng | CRA PI; 62443 CR1.5 | `dpa_lint_security` = 0 lỗi mặc định; thử 12345678 trên VNC/eRemote bị từ chối | lint + thử đăng nhập |
| ACC-02 | Dịch vụ không dùng bị tắt | CRA PI; CR7.7 | quét cổng panel chỉ còn 502 (+5900 nếu dùng) + cổng tải 12346 | `nmap`/script quét cổng |
| ACC-03 | Tài khoản cá nhân, ≥ 4 vai trò | CR1.1, 2.1 | 5 vai trò theo §4.1 tạo được, tên hiện trên màn 2 | HMIApp + panel |
| ACC-04 | 100 % ô nhập / nút sửa có đúng cấp theo ma trận | CR2.1; QĐ Máy §1.1.9 | so `phan-tu.csv` ↔ ma trận: 0 lệch | script đối chiếu |
| ACC-05 | Nút an toàn ở cấp 0 | EN 60204-1; ISO 12100 | Dừng / tắt gas / xả / làm nguội / xác nhận cảnh báo an toàn bấm được khi chưa đăng nhập | HMIApp: đăng xuất rồi bấm |
| ACC-06 | Khoá sau 5 lần sai | CR1.11 | lần 6 bị từ chối, mở sau 5 phút / Quản trị | panel thật |
| ACC-07 | Tự hạ quyền khi không dùng, không dừng mẻ | CR2.5 | mẻ mô phỏng chạy tiếp sau khi hết phiên; ô cấp 3 bị khoá lại | HMIApp + board ảo |
| ACC-08 | Nhật ký có tên người, cũ → mới | CR2.8; QĐ Máy §1.1.9 | 10 thao tác thử → 10 dòng đúng người, đúng giá trị | Operation Log + web |
| ACC-09 | Lưu nhật ký nạp phần mềm 5 năm | QĐ Máy §1.2.1 | web ghi mỗi lần nạp (phiên bản, băm, người) | thử nạp HMIApp |
| ACC-10 | Board từ chối tham số bảo vệ khi không an toàn | ISO 13849 (HMI không là an toàn); §4.5 | ghi Modbus trực tiếp khi đang rang → bị bỏ, mã khoá hiện trên HMI | board ảo `fw_sim` |
| ACC-11 | Web 6081 có đăng nhập + vai trò | CR1.1, 2.1 | không đăng nhập → chỉ xem; sai 5 lần → khoá | pytest `kiem/` |
| ACC-12 | Quên mật khẩu Quản trị có quy trình khôi phục | CR1.5 | khôi phục cần siêu mật khẩu OTL + có mặt tại máy (USB), có nhật ký | diễn tập |
| ACC-13 | Thông báo GDPR + thời hạn lưu | GDPR Đ.13 | có trang trong manual + phiếu bàn giao | soát tài liệu |
| ACC-14 | Dữ liệu máy xuất được cho khách | Data Act | Quản trị khách tự xuất nhật ký / mẻ ra CSV, Excel | thử web |

## 6. Giai đoạn và cổng duyệt

| GĐ | Nội dung | Sản phẩm | Cổng duyệt |
|---|---|---|---|
| **0 — Đo khả thi** (1 ngày, chỉ trên bản sao + HMIApp) | tài khoản Delta trên HMIApp và panel DOP-110: tạo tài khoản, `Level`, khoá sai, tự đăng xuất, `FirstLogin`, Operation Log có tên; đăng nhập bằng tham số nội bộ **lúc chạy**; lọc IP Modbus TCP; VNC chỉ xem / TLS | biên bản T-ACC-01…08 | chủ máy xem kết quả, chọn PIN hay RFID |
| **1 — Việc nhanh, không đổi giao diện** | ACC-01, 02, 11; tách mạng máy (sơ đồ + cấu hình router) | AP4J (cấu hình) + web bật đăng nhập | thử xưởng: mọi chức năng cũ vẫn chạy |
| **2 — Tài khoản + vai trò trên HMI** | ma trận ô ↔ cấp (ACC-04), màn Đăng nhập kiểu v28 (dùng màn 15 sẵn có), tên + vai trò trên dải tiêu đề, khoá / tự đăng xuất | bản AP4K + ma trận | UI/UX chấm lại ≥ 83 (không tụt), bộ gác 0/0/0 |
| **3 — Nhật ký truy vết** | ACC-08, 09: Operation Log + web kéo về, sổ phiên bản 5 năm | web + báo cáo Excel "Nhật ký thao tác" theo người | thử 10 thao tác đúng 10 dòng |
| **4 — Board chặn nhóm bảo vệ** | ACC-10 ghép vào chế độ vận hành lát 2 | patch firmware + test PC | release-check, chưa nạp khi chưa duyệt |
| **5 — Tài liệu** | chương manual "Tài khoản và quyền" (VI/EN), phiếu bàn giao (tạo tài khoản, đổi mật khẩu cùng khách), hồ sơ CRA (đánh giá rủi ro, danh sách thành phần, đầu mối báo lỗ hổng) | PDF có bookmark | chủ máy duyệt trước khi gửi khách |

Thứ tự đề xuất: **GĐ0 → GĐ1 ngay** (rủi ro cao nhất là mật khẩu mặc định + Modbus mở, sửa không cần đổi giao diện) → GĐ2/3 trong v29 → GĐ4 cùng firmware chế độ vận hành → GĐ5 trước lô máy EU đầu tiên sau 20/01/2027.

## 7. Kiểm thử đề xuất cho GĐ0 (trên HMIApp, không nạp panel)

| Mã | Thử | Đạt khi |
|---|---|---|
| T-ACC-01 | Tạo 3 tài khoản cấp 1/3/8 bằng tham số nội bộ (`AddUserAccount`) | `AddUserAccountResult` = thành công, đăng nhập được |
| T-ACC-02 | Ô cấp 3 khi đang cấp 1 | hiện hộp đăng nhập / từ chối, giá trị không đổi |
| T-ACC-03 | 6 lần sai | `AccountStatus` = Locked |
| T-ACC-04 | Tự đăng xuất | `CurrentUserLevel` về 0 sau thời gian đặt; board ảo vẫn rang |
| T-ACC-05 | Operation Log | dòng ghi có tên tài khoản |
| T-ACC-06 | `FirstLogin` | bắt đổi mật khẩu lần đầu |
| T-ACC-07 | Modbus TCP từ IP lạ (nếu có lọc IP) | bị từ chối |
| T-ACC-08 | Siêu mật khẩu cấp 10 khác mặc định | DIAScreen tải lên panel phải hỏi mật khẩu mới |

## 8. Rủi ro (FMEA rút gọn)

| Rủi ro | Hậu quả | Biện pháp |
|---|---|---|
| Thợ bị khoá tài khoản giữa mẻ | không chỉnh được gas → mẻ hỏng / nguy hiểm | nút an toàn cấp 0; khoá chỉ áp lần đăng nhập mới, phiên đang mở không bị cắt; trưởng ca mở khoá tại chỗ |
| Quên mật khẩu Quản trị | máy không quản lý được | ACC-12: quy trình khôi phục bằng siêu mật khẩu OTL + có mặt |
| Dùng chung PIN | nhật ký vô nghĩa | quy định trong phiếu bàn giao; RFID nếu khách yêu cầu |
| Bật `Level` mà chưa đặt mật khẩu | **tự khoá mình ngoài máy** (đã ghi trong sổ bẫy dpa) | luôn đặt tài khoản Quản trị trước, thử trên HMIApp trước khi nạp |
| HMIApp khác panel thật về tài khoản | đạt trên mô phỏng, hỏng ở xưởng | GĐ0 đo cả hai; phiếu thử xưởng riêng |
| Nhật ký đầy thẻ nhớ | mất dữ liệu | vòng 10 000 dòng + web kéo về hằng ngày |
| Mật khẩu lọt vào git | lộ | mật khẩu chỉ đặt trong DIAScreen / biến môi trường; soát `.dpa` trước khi đẩy repo lên remote |

## 9. Việc chờ chủ máy quyết

1. Số vai trò: 5 vai trò như §4.1 hay gọn 3 (Thợ / Kỹ thuật / Quản trị)?
2. Thợ rang đăng nhập bằng **PIN 6 số** hay **thẻ RFID** (cần mua đầu đọc USB, phải đo trên panel)?
3. Danh sách "nhóm bảo vệ" do board chặn: đề xuất = ngưỡng báo cháy, giới hạn gas, thời gian chờ lửa, giới hạn nhiệt ET/BT — đúng chưa?
4. Ai giữ tài khoản Quản trị khi bàn giao: khách hay OTL? (CRA / Data Act nghiêng về **khách giữ**, OTL giữ cấp 10.)
5. Thời hạn lưu nhật ký: 5 năm (theo QĐ Máy) cho nhật ký nạp phần mềm; nhật ký thao tác theo người đề xuất 1 năm (GDPR — tối thiểu cần thiết).
6. Làm GĐ0 + GĐ1 ngay trong v28 hay để sang v29?

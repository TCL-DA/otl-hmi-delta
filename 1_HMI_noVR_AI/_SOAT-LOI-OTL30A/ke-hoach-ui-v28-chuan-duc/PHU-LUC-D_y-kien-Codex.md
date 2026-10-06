# Phụ lục D — Ý kiến của Codex và cách hồ sơ v28 tiếp nhận (Rev 2)

Lệnh chủ máy 03/10/2026, sau Rev 1: *"đọc lịch sử codex đi, tham khảo ý kiến của nó"*.

Nguồn: lịch sử phiên Codex `C:\Users\truon\.codex\sessions\` (script trích `script/codex_trich.py`). Chỉ đọc, không gửi gì cho Codex.

Thang bằng chứng dùng trong phụ lục này lấy từ hồ sơ Codex (03, mục "Thang bằng chứng"):

| Mức | Nghĩa |
|---|---|
| **E0** | Ý tưởng |
| **E1** | Có trong tài liệu/mã nhưng chưa đối chiếu |
| **E2** | Đã đọc trực tiếp cấu trúc `.dpa`/mã nguồn |
| **E3** | Đã chạy trên HMIApp với file + firmware có mã băm |
| **E4** | Panel thật |
| **E5** | Máy thật có đo |

## D.1 Các phiên Codex đã đọc

| Giờ (03/10 trừ khi ghi khác) | Phiên / vai | Nội dung chính |
|---|---|---|
| 02/10 19:14 | Codex soát hồ sơ lỗi v23 | Con số "1.941 lỗi" của Claude không dùng được làm số lỗi thật: 116 "ô nhập không giới hạn" sai (script đọc nhầm khoá); 454 "thiếu đơn vị" quét nhầm loại phần tử; nhiều nhận xét suy từ ảnh render (popup nhỏ vẽ trên nền 1024×600, số mẫu `123.4`) |
| 13:36–14:11 | Codex đánh giá v26 + lập kế hoạch `ke-hoach-ui-261003` | v26: 6/10 thẩm mỹ, 5/10 hoàn thiện. Target ≥ 8/10; nhãn 16 · nút 18 · tiêu đề 24 · số chính 28 · nút 56 / vùng chạm 44; người vận hành tìm chế độ/BT/ET/thời gian/gas trong 5 s |
| 13:45–13:58 | Reviewer "Russell" (kế hoạch 261003) | Ràng buộc: v26 là gốc bất biến; không sửa định dạng số để vừa chữ; không suy chiều khoá liên động từ tên (đã đo B2/B6 = 1 là khoá); `dpa_exact_lint` chỉ kiểm chữ **state 0**, font PIL sai ±2 px, X8 chỉ kiểm chiều rộng; HMIApp không chứng minh RTU/thời gian đáp ứng thật |
| **22:29–22:34** | **Codex phản biện chính cuộc hội thoại này** (bản phân tích đầu, trước khi có số đo) | Hướng đúng nhưng gộp thẩm mỹ với hành vi vận hành; ưu tiên làm rõ "đang xem gì, chỉnh được gì, máy đang làm gì"; 8 điểm chi tiết ở D.2 |
| **22:30–22:32** | **Tác tử con "Curie"** (đối chiếu firmware) | 7 điểm có dẫn dòng mã: nghĩa nút dừng, lệnh ≠ phản hồi, luồng mã trạng thái bị lọc, cờ pha cộng dồn, PV/SP sai nghĩa, màu tự mâu thuẫn |
| 22:39–23:05 | Codex + "Noether" + "Maxwell" — hồ sơ phản hồi khách Ba Lan | `F:\Project\112_Quanly\134_HoTro_KhachHang\260921_PhanHoi_KhachBaLan\261003_PhanTich_HMI_Auto_v1\` (01 cơ sở + quyết định · 02 thuật toán Auto · 03 đặc tả HMI 108 yêu cầu/72 ca thử · 04 FAT/SAT 170 ca thử). Lúc đọc (23:3x) phiên này có thể vẫn đang chạy. |

## D.2 Ý kiến Codex → kiểm lại → cách tiếp nhận

Cột "Kiểm lại" là việc Claude tự làm trong phiên này.

| # | Ý kiến Codex (tóm tắt) | Kiểm lại | Tiếp nhận vào v28 |
|---|---|---|---|
| C1 | **Thứ tự ưu tiên:** làm rõ nghĩa lệnh, trạng thái, ô nhập, quyền điều khiển → nhóm điều hướng/lệnh → cân số liệu + bảo vệ diện tích đồ thị → icon/màu → tiến trình/hướng dẫn lỗi (chỉ khi đã có tín hiệu firmware) | Hợp với chuẩn (Chỉ thị Máy §1.2.2 và §1.7.1.1; ISO 9241-110) | **Chấp nhận.** Thêm gói **AP0b "Đặc tả ngữ nghĩa và hợp đồng HMI–firmware"** trước AP1; nhóm yêu cầu R-SEM |
| C2 | **Nghĩa nút dừng:** huỷ chương trình chỉ cắt gas khi `autoOff_R == 1`, sau đó trả quyền về thủ công → nhãn/xác nhận phải đúng hành vi, không gọi "DỪNG MÁY" | **E2 ✓** `Program.h:2328-2332`; chú thích R5 cho thấy đây là thiết kế cố ý | **Chấp nhận** → R-SEM-01; điểm dừng: chưa chốt nghĩa thì chưa đổi nhãn |
| C3 | **Lệnh ≠ phản hồi:** relay gas theo bit lệnh; tín hiệu lửa đọc riêng; cửa nạp/xả không có cảm biến vị trí đã chứng minh → ghi "Lệnh bật/Lệnh mở", chỉ ghi "Có lửa/Đã mở" khi có phản hồi | **E2 ✓** `IOConfig.h`: `gasSignal = !READ_CH1`; `CH1_RL_ON` khi `START_GAS_BTN_R == 1` | **Chấp nhận** → R-SEM-02 |
| C4 | **Luồng mã trạng thái không phải trạng thái hiện hành:** lọc mã, hàng đợi 10, mỗi giây một mã; **chỉ nhận 401–412, mã 413–421 bị loại** dù có điểm gọi | **E2 ✓** `MachineStatus.h`: `if (code >= 401 && code <= 412) return true; return false;`. Mã bị lọc mà firmware **có phát**: **413 BÁO CHÁY** (`Preheat.h:172`), 414 chờ lửa quá lâu/đã cắt gas (`Program.h:1891`), 415, 416, **417 cửa xả kẹt mở** (`Program.h:2158`), 418–421 | **Chấp nhận — nghiêm trọng.** Phát hiện **F-01**: cảnh báo an toàn không lên HMI. Thiết kế đèn/huy hiệu/thông báo cảnh báo **phụ thuộc** việc sửa firmware (gói riêng, cần lệnh — D16). Mã preheat 45–50: Codex nêu, Claude **chưa tự kiểm** |
| C5 | Cờ pha rang cộng dồn (`updateRoastPhaseFlags`); `autoEscapeEnabled()` cho kết thúc làm mát không sang tách đá → thanh bước phải phân biệt "đang / đã qua / không áp dụng" | E1 (chưa đọc hàm) | **Chấp nhận** → R-SEM-05; kiểm hàm ở AP0b |
| C6 | **PV/SP đúng nghĩa:** "167,8 / 215,0" mơ hồ; nhiệt nạp mục tiêu ≠ BT thực tế ≠ ngưỡng DE/FCs ≠ nhiệt ghi nhận khi sự kiện xảy ra; gas %, gió %, Hz, Pa là đại lượng khác nhau | Đúng theo Phụ lục C (W40015, `$M` …) | **Chấp nhận** → **sửa R-TXT-03** (bỏ dạng "/"; dùng nhãn Thực tế · Cài đặt · Ngưỡng · Đã ghi nhận) + R-SEM-03 |
| C7 | Chuyển ô nhập DE/FCs ra chỗ khác là **đổi luồng thao tác**; ít xáo trộn hơn: giữ vị trí, ghi "Ngưỡng", giá trị sự kiện ghi "Đã ghi nhận", ô nhập khác hình ô đọc | Hợp lý; Claude chưa biết thợ có sửa ngưỡng giữa mẻ không | **Chấp nhận làm mặc định** → **sửa KE-HOACH §5.4**; câu hỏi cho thợ đưa vào AP0b |
| C8 | **Không cần bỏ màu khỏi số BT/ET** — màu nối số với đường đồ thị; chỉ giảm cạnh tranh và không dùng một màu cho nhiều nghĩa | Không trái EN 60073 nếu có nhãn (màu không phải kênh duy nhất); cần đạt 4,5:1 | **Chấp nhận** → **sửa R-COL-05**: số BT/ET được mang màu kênh, phải có nhãn và đạt ≥ 4,5:1 (ET đỏ `#FF0000` 3,44:1 → tông đậm, ví dụ `#C62828` 5,62:1) |
| C9 | Đừng ưu tiên header đầy đủ (logo, ngày giờ, người dùng) trên màn rang: 1024×600 ít hơn 1280×800 đúng 40 % điểm ảnh; đồ thị v27 đã nhỏ hơn 17,38 % so với v26; header 36 px lấy từ đồ thị thì mất thêm ~8,45 %. Trước hết chốt thông tin buộc luôn thấy: chế độ, quyền điều khiển, hồ sơ, trạng thái quan trọng | Phương án Rev 1: đồ thị 736×416 so với v27 768×426 → **−6,4 %** diện tích | **Điều chỉnh:** header Rev 2 chỉ giữ chế độ + nguồn điều khiển + hồ sơ/mẻ + huy hiệu cảnh báo; ngày giờ/người dùng chuyển vào menu. Nêu bảng diện tích đồ thị. Chốt bằng **D14** |
| C10 | 44 px là tiêu chí CSS-pixel của web; panel dùng điểm ảnh vật lý — phải đo kích thước thật, thử thao tác thật | 0,2162 mm/px: 44 px = 9,5 mm · 56 px = 12,1 mm · 64 px = 13,8 mm | **Chấp nhận** → **sửa R-NAV-04**: ghi cả px và mm; 44/56 là mục tiêu dự án, không phải tuyên bố đạt chuẩn; thử đeo găng ở G5 |
| C11 | Icon: tham chiếu không thuần nét mảnh, v27 không toàn đặc. Vấn đề thật là **độ nặng thị giác không đều** → thống nhất nét, diện tích, khoảng trống, mức chi tiết; mỗi vai trò một cỡ; **Nạp / Hút liệu / Xả / Thoát khay phải khác hình rõ** | Khớp số đo Phụ lục A (độ phủ mực 0,20–0,33 không đều) | **Chấp nhận** → **bổ sung R-ICO-01**: tiêu chí phân biệt hình (thử người mới) |
| C12 | Màu trong bản Sáng tự mâu thuẫn (đỏ = đang bật trong ngăn kéo; xanh = BẬT ở thẻ) → không chép bảng màu. Tách 3 vai: nhận diện đường dữ liệu · trạng thái thiết bị (chữ + dấu) · mức chú ý/hậu quả | Đã ghi ở A.6 | **Chấp nhận** — đưa thẳng vào bảng token §5.2 |
| C13 | Bản tham chiếu: popup làm nóng lỗi chỉ ghi "Dừng vì lỗi" rồi bắt mở danh sách alarm; vòng thời gian chiếm chỗ. Khi lỗi cần: lỗi gì, điều kiện nào đạt/chưa, máy đã làm gì, bước tiếp theo. Bước mờ có thể là chưa tới / không áp dụng / bị khoá / mất dữ liệu | — | **Chấp nhận** → R-SEM-04, R-SEM-05 |
| C14 | **"Chuẩn Đức" = quy trình có truy vết:** Lastenheft (nhu cầu) → Pflichtenheft (giải pháp) → Prüfplan (kiểm). Không có "chuẩn màu Đức" để tuyên bố đạt. Không biến yêu cầu web (hover, responsive, chuyển động) thành bắt buộc cho panel Delta | Trùng cách hồ sơ v28 đang làm | **Chấp nhận** — bổ sung phần **Lastenheft** = yêu cầu khách Ba Lan B4–B10 (D.3) |
| C15 | **Phiên bản chuẩn** (Codex dẫn DIN Media / EUR-Lex): DIN EN 60204-1:**2026-06** thay bản 2019-06 · **DIN EN ISO 13577-2:2024-09 thay DIN EN 746-2:2011-02** · DIN EN ISO 13849-1:2023-12 · DIN EN ISO 9241-110:2020-10 · DIN EN IEC 62682:2023-12 · DIN EN ISO 13850:2016-05 · **DIN EN ISO 14118:2018-07** (khởi động bất ngờ) · **DIN EN ISO 12100:2011-03** (đánh giá rủi ro) · Quy định (EU) 2023/1230 áp dụng 20/01/2027 | Claude **chưa tự mở các trang nguồn**; ngày áp dụng 20/01/2027 trùng hồ sơ v28 | **Chấp nhận có ghi nguồn** → **sửa KE-HOACH §3**: thay EN 746-2 bằng EN ISO 13577-2; thêm EN ISO 12100 và 14118; ghi "phiên bản theo Codex, kiểm lại khi lập hồ sơ CE" |
| C16 | Bằng chứng: lint sạch ≠ mọi trạng thái đã thử; HMIApp ≠ panel; ảnh render ≠ panel; không nói "đã kiểm tiếng Việt" khi chỉ có lint | Đúng — trùng bài học v23 | **Chấp nhận** → dùng thang **E0–E5** cho mọi kết quả trong hồ sơ v28; T1/T2/T3 = **E3** |
| C17 | `$M53` (AutoEscape) có trên HMI v27 nhưng `Config.h` đặt `MACHINE_HAS_AUTO_ESCAPE_SWITCH 0` → firmware bỏ qua công tắc, luôn tự xả (đúng điều khách B4 phàn nàn) | **E2 ✓** `Config.h:610` ("M03: HMI đời cũ chưa có ô gạt $M53 → luôn tự mở escape") | **Chấp nhận** → phát hiện **F-03**; HMI không được hiện công tắc vô tác dụng. Đồng bộ cờ firmware: gói firmware (D16) |
| C18 | Giới hạn thời gian `$M1=10…100 s`, `$M2=15…100 s`, `$M3=15…250 s` ở v27; phải phân biệt thời lượng mở cửa / thời gian chờ / timeout bảo vệ | E2 theo Codex; khớp ảnh màn 5 v27 | **Chấp nhận** → yêu cầu khách B10 (D.3) |
| C19 | Con trỏ đồ thị (B8): sách DIAScreen 1.6.1 có "Monitoring Line" + "Write Address" cho Historical Trend → **phải thử native** trên DIAScreen 1.8 trước khi nghĩ tới macro/firmware | Phụ lục B có RTTI `HMICurve*` nhưng chưa thử | **Chấp nhận** → thêm thử nghiệm **T-CURSOR** vào AP0 |
| C20 | Đổi màn không được tự ghi lại setpoint; mở popup không được đổi quyền điều khiển; đổi ngôn ngữ không được đổi địa chỉ/State; phần tử trang trí không mang macro/địa chỉ | Trùng bộ gác `ui_guard` | **Chấp nhận** → ghi thành tiêu chí guard v2 |

## D.3 Lastenheft — yêu cầu khách Ba Lan đưa vào truy vết v28

Nguồn: PDF `260921_TongHop_PhanHoi_KhachBaLan.pdf` (SHA-256 `7782fc4a…`, theo Codex). Phân tích chi tiết ở hồ sơ Codex `03_DacTa_HMI_Va_TuongTac.md`.

| Mã khách | Nhu cầu | Yêu cầu v28 | Phụ thuộc |
|---|---|---|---|
| B4 | Không tắt được tự mở Escape, quên thùng là đổ cả mẻ | Chế độ xả khay luôn hiện trên màn vận hành; nhãn "Tự động xả khay / Chỉ làm nguội"; khoá đổi khi đang làm nguội/xả; có nút xả tay khi liên động cho phép | **Firmware F-03** (cờ `MACHINE_HAS_AUTO_ESCAPE_SWITCH`) — gói firmware D16 |
| B5 | Người mới không hiểu icon; cần chữ, màu, cỡ, tương phản | R-ICO-02 (icon luôn kèm chữ), R-COL-04, R-SEM-02 | — |
| B6 | Tên cài đặt khó hiểu cả với thợ lâu năm | R-TXT-04 + dòng trợ giúp "tác động khi tăng/giảm"; nhãn chưa rõ nghĩa giữ nguyên + "chờ xác minh", không dịch đoán | Tra firmware (AP0b) |
| B7 | Drop và Escape đặt ngược thứ tự | **R-NAV-06 (mới):** lệnh xếp theo dòng vật liệu: Nạp → Xả (Drop) → Thoát khay (Escape); giữ địa chỉ/macro | — |
| B8 | Giá trị con trỏ đồ thị đè lên dữ liệu hiện hành | Thử native Monitoring Line (T-CURSOR); vùng tra cứu riêng, không đè số đang chạy | AP0 |
| B9 | Muốn profile tham chiếu trên nền khi rang tay | Đường REF nét đứt/nhạt, có nhãn, bật/tắt; căn theo thời điểm Charge; **không** tự nắm quyền điều khiển | Dữ liệu từ firmware/SD — AP5 (D6) |
| B10 | Giới hạn thời gian khó hiểu | Đổi tên thành "thời lượng …", hiện min/max, giải thích hậu quả, phân quyền sửa; không bỏ timeout bảo vệ | Tra firmware (AP0b) |
| Q01 | Auto dùng tham số nào, ai được chỉnh | Màn/ô "Quyền điều khiển" hiện nguồn gas/gió/trống (W40015 + đề xuất firmware báo riêng trống/gió) | Phụ lục C.7 |

A01–A08 (cơ khí, khí nén, cyclone, tay gạt, hai cửa xả) và B01–B03 là phần cứng/cơ khí — **ngoài phạm vi v28 giao diện**. Theo dõi trong hồ sơ Codex.

## D.4 Điểm Codex và Claude còn khác nhau — chủ máy quyết

| Mã | Chủ đề | Claude (Rev 1) | Codex | Đề xuất Rev 2 |
|---|---|---|---|---|
| D12 | Thứ tự làm | Thiết kế/token trước (AP1) | Ngữ nghĩa trước, hình thức sau | **Theo Codex**: AP0b trước AP1 |
| D13 | Cỡ số BT/ET | 48 (EN ISO 9241-303: đọc 16′ tới 1,6 m) | 28 (kế hoạch 261003); ưu tiên diện tích đồ thị | Thử đọc thật ở AP1: mockup cả 32/40/48, thợ đứng 1,5 m; chọn cỡ nhỏ nhất đạt |
| D14 | Header màn rang | 40 px, đủ thông tin | Chỉ thông tin buộc phải thấy | Header gọn (chế độ · nguồn điều khiển · hồ sơ/mẻ · cảnh báo); ngày giờ + người dùng vào menu |
| D15 | Phạm vi khách Ba Lan trong v28 | Chưa có | Hồ sơ riêng | Đưa B5, B6, B7, B10 vào v28 (chỉ HMI); B4, B9, Q01 chờ firmware (D16, D6) |
| D16 | Sửa firmware: bộ lọc mã 413–421 (F-01) + cờ AutoEscape (F-03) | Chưa biết | Đã nêu | **Gói firmware khẩn, tách riêng, cần lệnh** — liên quan an toàn (mã 413 báo cháy không lên HMI) |
| D17 | Phân quyền theo vai trò (Vận hành / Trưởng ca / Dịch vụ / Quản trị / PC) cho ô cài đặt và lệnh | Chưa có trong v28 | Ma trận ROLE-01…05 + ACT-01…10 (hồ sơ 03); nhóm tham số vận hành / giám sát / kỹ thuật / bảo vệ (hồ sơ 02 §6) | Đây là **thay đổi chức năng** (khoá `Level` của Delta, tài khoản). Đề xuất v28 chỉ **ghi chú "Cần quyền dịch vụ"** trên ô thuộc nhóm kỹ thuật; còn áp quyền thật thì để gói riêng, có lệnh |

## D.6 Đọc tiếp hồ sơ Codex 02–03 — điểm áp vào v28

Đọc thêm sau lệnh *"đọc tiếp cái này đi"*: hồ sơ 03 phần B7–B10, A4–A5, từ điển nhãn, đặc tả màn, ma trận trạng thái, phân quyền, cảnh báo, proof con trỏ, kế hoạch đo, trình tự, điểm mở; hồ sơ 02 §4, §6–§10.

| # | Nội dung Codex | Vị trí | Áp vào v28 |
|---|---|---|---|
| D6-1 | Màn MANUAL và AUTO phải **cùng bố cục, cùng thuật ngữ**; thứ tự Drop/Escape giống nhau ở hai chế độ (REQ-04-08, SCR-03-S01) | 03 | Khẳng định quy tắc một màn (R-MOD-01) |
| D6-2 | **Thứ tự lệnh theo dòng vật liệu:** Drop bên trái Escape; nhãn VI "Mở cửa trống" / "Mở cửa xả khay"; **không hoán đổi** W40008/W40009; giữ vùng chạm ≥ baseline 92×44 | 03 REQ-04-01…12 | R-NAV-06 (mới) |
| D6-3 | **Từ điển nhãn song ngữ LBL-001…055:** chế độ xả khay, xả khay ngay, nhãn thời lượng `$M1`/`$M2`/`$M3`, bước gas tối đa `$M4`/`$M5`/`$M31`, cảnh báo đang hoạt động / lịch sử sự kiện… Nhãn chưa xác minh nghĩa giữ trạng thái "provisional" | 03 | Nguồn nhãn cho AP0b; mọi nhãn mới vẫn phải tra firmware (TK8) |
| D6-4 | **Màn SYSTEM:** AutoEscape → "Chế độ xả khay", hai lựa chọn có chữ + mô tả hậu quả; nếu firmware bỏ qua `$M53` thì **ẩn hoặc vô hiệu kèm lý do "Firmware không hỗ trợ"**; chỉ đổi mặt sau khi đọc lại khớp | 03 SCR-09 | Áp cho v28 ngay (không cần firmware): R-SEM-04 + F-03 |
| D6-5 | **Màn CONFIG thời gian:** tiêu đề "Thời gian mở cửa"; mỗi ô nhãn theo cơ cấu, hiện dải 10–100 / 15–100 / 15–250 s, dòng trợ giúp; không gọi max là "timeout phản hồi" khi không có cảm biến | 03 SCR-05 | Áp cho v28 (B10) |
| D6-6 | **Con trỏ đồ thị:** quy trình chứng minh native 20 bước (CURSOR-PROOF-01…20); thẻ đọc riêng (thời gian, BT, ET, RoR), có nút Đóng, không đè header/nút Drop/Escape | 03 | Thử nghiệm **T-CURSOR** ở AP0 theo đúng quy trình này |
| D6-7 | **Hồ sơ tham chiếu (B9):** chọn trước mẻ; căn mốc 0 tại Charge; nét đứt/mảnh + nhãn REF; bật/tắt; hết dữ liệu thì dừng nét, không kéo ngang; **không gọi là Setpoint** | 03 REQ-06; 02 §8 | AP5 (cần dữ liệu) — đặc tả lấy nguyên từ Codex |
| D6-8 | **Cảnh báo đang hoạt động ≠ lịch sử sự kiện;** mức P1/P2/P3; "xác nhận đã xem" không xoá điều kiện; sự kiện vận hành bình thường không gọi là alarm | 03 ALM/EVT | AP4b (D5); trước đó phụ thuộc F-01 |
| D6-9 | **Ma trận trạng thái ST-001…028** (idle/rang/làm nguội/xả, con trỏ, tham chiếu, vai trò, cảnh báo) | 03 | Mẫu cho bảng kiểm P10 (ma trận trạng thái) |
| D6-10 | **Kế hoạch đo MEAS-001…024:** thêm **lề chữ tới biên ≥ 8 px ngang, ≥ 4 px dọc**; đổi vị trí Drop/Escape phải chạm + đọc lại địa chỉ ở cả hai chế độ | 03 | Thêm vào tiêu chí kiểm (R-QA-04) |
| D6-11 | **Auto thực chất là:** phát lại gas/gió/trống theo hồ sơ + bù gas theo sai lệch BT sau TP; ET không phải vòng bám riêng; `RoR_Control.h` chỉ là khung chưa được gọi | 02 §4 | **Không hiện chữ "Điều khiển RoR"**; nhãn nguồn gas ghi "Hồ sơ + bù BT" (R-SEM-06) |
| D6-12 | **Quyền điều khiển theo từng cơ cấu:** gas (hồ sơ/thợ/PC/làm nóng), gió (% trực tiếp/áp hút/làm nóng/factory tune), trống, Escape, mixer. HMI nên hiện "Gió: áp hút" chứ không chỉ "Auto" | 02 §9 | R-SEM-06; firmware hiện chỉ báo nguồn gas (W40015) → đề xuất báo thêm (Phụ lục C.7) |
| D6-13 | **Trạng thái quy trình không tuyến tính:** `coolStep`, `abStep`, loader chạy song song với `progStep`; tách "Trong trống / Khay nguội / Tách đá"; TP ước lượng phải khác TP phát hiện (mã 415 — đang bị lọc, F-01) | 02 §10 | R-SEM-05 |
| D6-14 | **Hiệu lực tham số:** ô sửa giữa mẻ phải ghi rõ "Áp dụng mẻ tiếp theo" hay "Có hiệu lực ngay"; tự kẹp giá trị phải hiện lại giá trị được chấp nhận | 02 §6–§7 | Thêm vào AP0b (cần tra firmware từng ô) |
| D6-15 | **Điểm mở OPEN-01…18;** trùng với v28: OPEN-11 (nghĩa Gas turn-on temp, Loop, W ThresHigh, DifHigh, MinPT) = D10(4); OPEN-08 = T-CURSOR | 03 | Gộp vào sổ quyết định |

## D.5 Bài học Codex rút từ việc Claude từng làm — áp vào v28

- Con số tổng hợp (ví dụ "1.941 lỗi") phải loại trùng và xác minh trước khi báo. Báo cáo v28 chỉ đếm lỗi đã xác minh, ghi rõ mức E.
- Script đếm phải đọc đúng khoá (`MinValue`/`MaxValue`) và đúng loại phần tử. Thử script trên dữ liệu đã biết đáp án trước khi tin.
- Ảnh render không phải panel. Mọi kết luận hình thức của v28 lấy từ ảnh HMIApp (E3) trở lên. Còn hiệu năng, màu 65k và thao tác găng phải đến E4.

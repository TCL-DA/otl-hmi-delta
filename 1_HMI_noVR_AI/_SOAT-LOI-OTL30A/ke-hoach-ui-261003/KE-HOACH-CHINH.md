# Kế hoạch chỉnh giao diện OTL-30A v26 — đặc tả hình học và nghiệm thu

Ngày lập: 03/10/2026. Trạng thái: **KẾ HOẠCH ĐỀ XUẤT; CHƯA TRIỂN KHAI HMI**.

Mục tiêu: giao diện máy công nghiệp rõ ràng, nhất quán, dễ thao tác; loại bỏ cảm giác ghép nhiều bộ icon, chữ nhỏ và trạng thái khó hiểu. Giữ cấu trúc chức năng v26. Không suy diễn gu thẩm mỹ theo quốc tịch; tiêu chí hướng tới khách hàng coi trọng độ chính xác và độ hoàn thiện.

Đây là tài liệu phát triển của dự án HMI, đặt cùng hồ sơ soát lỗi HMI; không phải manual khách hàng hay tài sản phát hành trong kho quản lý. Không tạo ảnh/video bàn giao trong tác vụ này.

## 0. Target cuối cùng — phải đạt điều gì

### 0.1. Target sản phẩm

**Một giao diện điều khiển máy rang công nghiệp có diện mạo đồng bộ, rõ ràng và hoàn thiện: người vận hành đọc nhanh thông số, nhận biết trạng thái và thao tác chính xác; khách hàng nhìn thấy một sản phẩm được thiết kế có chủ đích.**

Diện mạo mục tiêu: nền xám sáng, thẻ trắng, chữ tối, một họ icon phẳng, nút cùng tỷ lệ, màu có ý nghĩa ổn định. Màn vận hành ưu tiên dữ liệu và thao tác; màn cấu hình ưu tiên nhóm thông số và ô nhập; popup ưu tiên nội dung và hậu quả của hành động. Cả22 màn phải cùng phong cách. Màn so sánh không còn một bảng màu trang trí riêng tách khỏi các màn khác.

Hướng khách hàng: phù hợp một người mua máy công nghiệp khắt khe về sự rõ ràng và độ hoàn thiện, kể cả khách hàng Đức. Đây là định hướng thiết kế, không phải lời bảo đảm mọi khách hàng Đức sẽ thích.

### 0.2. Target đo được

| Hạng mục | Target bắt buộc | Bằng chứng để nhận |
|---|---|---|
| Phạm vi | Cả22 SID hiện có;100% phần tử chức năng được ánh xạ nguồn→đích | Manifest đầy đủ, không còn unresolved ở bản bàn giao |
| Hình học | X/Y/W/H đúng manifest; sai lệch0px | Đọc lại DPA và đối chiếu runtime đúng hệ tọa độ |
| Căn chỉnh | Lề, cột, khoảng cách theo cùng component; không có lệch tùy tiện1–2px | Kiểm số học và đo ảnh runtime |
| Chữ và số | 0 trường hợp cắt chữ, mất dấu, đè số/đơn vị hoặc đè icon trong miền dữ liệu hợp lệ | EN/VI, mọi State có thể đạt và các giá trị biên |
| Cỡ chữ | Nhãn thông thường16; nút18; tiêu đề24; số chính28, trừ ngoại lệ sidebar/bảng đã quy định rõ | Thuộc tính font và glyph thật sau compile |
| Vùng chạm | Nút thông thường cao56; vùng thao tác dày đặc có cạnh nhỏ nhất≥44px; không chồng nút khác | Hình học và test tâm/mép/ngoài mép, nhấn/nhả |
| Tương phản | Chữ thông thường≥4,5:1; chữ lớn≥3:1; vùng thao tác phân biệt nền≥3:1 | Đo màu runtime sau lượng tử hóa; ngoại lệ trang trí tách riêng |
| Icon | Một họ icon; cùng trọng lượng nét; cùng vị trí giữa các State; không dùng bitmap mờ kéo giãn | So component ở kích thước panel1:1 |
| Trạng thái | Đọc được ON/OFF, khóa/mở và cảnh báo bằng chữ/icon; màu bổ trợ nhất quán | Ma trận State và interlock thực tế |
| Nhãn | 0 nhãn được đổi bằng cách đoán thuật toán, đơn vị hoặc tác dụng nút | labels_review có nguồn chứng minh và EN/VI được chốt |
| Chức năng | 0 thay đổi ngoài phạm vi đối với địa chỉ, macro, quyền, interlock, Gain, format và nguồn dữ liệu | So baseline bảo vệ và test hành vi |
| Build | Validate đạt, compile thành công; warning mới được giải thích trước bàn giao | Log gắn đúng hash nguồn/build/tool |
| Hồi quy | 0 lỗi chặn phát hành; không có thay đổi ngoài ý muốn ở vùng giữ nguyên | Báo cáo ma trận kiểm và A/B cùng điều kiện |

Các số font là FontSize DPA, không phải chiều cao glyph. Target0px áp dụng hình học đã chốt; không yêu cầu ảnh PIL và Delta giống từng byte. Không có target bịa về thời gian đáp ứng, độ chính xác điều khiển hoặc hiệu năng phần cứng khi chưa đo baseline.

### 0.3. Target trải nghiệm cần kiểm với người vận hành

Chọn ít nhất một người sử dụng máy chưa được hướng dẫn về vị trí mới. Kiểm trên giả lập, không phát lệnh vào máy thật. Nếu chưa có người thử, ghi mục này chưa xác nhận, không giả nhận đạt.

1. Trong tối đa5 giây, chỉ đúng chế độ MANUAL/AUTO, BT, ET, thời gian rang và gas đang hiển thị trên màn vận hành có dữ liệu ổn định.
2. Trong tối đa10 giây, tìm đúng đường vào hồ sơ, cấu hình và làm nóng; không bấm nhầm hành động máy để mở trang.
3. Nhận biết nút đang khóa và thiết bị bật/tắt bằng cả icon/chữ; không phải đoán chỉ từ màu.
4. Khi xem popup xóa/ghi đè, nói đúng hành động và hậu quả trước khi bấm; tìm Cancel/No ngay, không nhầm với xác nhận.
5. Phân biệt được giá trị thực và giá trị đặt; chỉ đúng ô có thể sửa. Không phải thử bấm để biết một số là ô nhập hay chỉ hiển thị.

Mốc5/10 giây là tiêu chí mục tiêu đề xuất cho bài thử này, chưa phải kết quả đã đo. Một người thử chỉ cung cấp kiểm tra ban đầu, không chứng minh khả năng dùng cho mọi người.

### 0.4. Target cảm nhận và cách chốt

Mục tiêu cảm nhận: nâng từ nhận xét ban đầu khoảng6/10 thẩm mỹ,5/10 hoàn thiện lên **ít nhất8/10 cho cả hai** theo cùng reviewer và cùng điều kiện xem1024×600. Đây là điểm đánh giá chủ quan; chỉ dùng bổ trợ cho các tiêu chí đo được.

Reviewer phải trả lời rõ: các màn có cùng một hệ thiết kế không; chữ có đủ đọc không; icon có cùng phong cách không; trạng thái có gây hiểu nhầm không; còn chi tiết nào khiến sản phẩm giống bản thử chưa hoàn thiện không. Mỗi điểm trừ phải chỉ ra SID/component và lý do.

**Chỉ nhận hoàn tất khi tiêu chí đo được đạt và các hạn chế còn lại được ghi rõ. Điểm8/10 không bù cho một nút sai lệnh, chữ bị cắt hay khóa liên động sai.**

### 0.5. Target bàn giao

- Một DPA phiên bản mới giữ nguyên v26 nguồn và có hash xác định.
- Manifest ánh xạ từng phần tử, bảng nhãn EN/VI, danh sách thay đổi và ngoại lệ cuối.
- Báo cáo chữ về validate/compile/lint/runtime/hành vi thực sự đã kiểm; gọi đúng môi trường giả lập hoặc panel.
- Cả22 màn theo cùng hệ thiết kế; không chỉ làm đẹp màn chính rồi giữ các màn phụ ở phong cách cũ.

## 1. Mốc nguồn và mức độ chính xác

### 1.1. Nguồn đã đọc trực tiếp

- DPA: `F:\Project\113_HMI\1_HMI_noVR_AI\OTL-30A-AI-1002-v26.dpa`.
- SHA-256: `7351ef51786ad0292dbd87e8cfabab3ff9b80ad801e1df4b9d681d608a703201`.
- Kích thước: 484.108 byte; panel trong file: `DOP-110WS 65536 Colors`.
- Màn chính: 1024 × 600; màn mặc định: ID 2.
- Đã kiểm kê bằng parser cục bộ: 22 màn, 1.222 phần tử, 1.329 dòng trạng thái, tính một dòng kiểm kê cho phần tử không có State.
- Đã xem bộ ảnh runtime `anh-ket-qua-261003\07_v26_tat-ca-man` trong lượt đánh giá trước.
- Báo cáo v26 ghi bản này chưa nạp panel. Compile và các kiểm thử nêu trong báo cáo là kết quả lịch sử, không coi là đã chạy lại ở lần lập kế hoạch này.

Các tệp kèm theo:

1. `v26_kiem-ke-phan-tu.json`: cấu trúc, hình học, thuộc tính phần tử và từng State lấy từ nguồn; dùng đối chiếu các khóa chức năng.
2. `v26_toa-do-va-trang-thai.csv`: bảng đọc nhanh SID/index/state, hình học, EN/VI, font, địa chỉ, điều kiện hiện và interlock.
3. `ui_hinh-hoc-de-xuat.json`: 267 hộp nhóm/component mục tiêu cho22 SID. Đã kiểm số học: không vượt bounds, vùng thao tác được liệt kê có cạnh nhỏ nhất≥44px, không chồng trong nhóm thao tác cùng màn. Đây không phải manifest mục tiêu cho toàn bộ1222 phần tử.
4. `README.md`: mục lục và giới hạn bằng chứng của hồ sơ.

### 1.2. Không được lẫn ba loại số liệu

| Loại | Ý nghĩa | Cách dùng |
|---|---|---|
| Đã đo từ DPA | Kích thước, tọa độ, địa chỉ trong tệp kiểm kê | Mốc nguồn thực tế |
| Mục tiêu đề xuất | Tọa độ, font, màu trong các mục 3–10 dưới đây | Đặc tả phải triển khai và kiểm lại |
| Cần đo runtime | Khung ngoài popup, mép glyph, vùng chạm, hàng của bảng Delta | Phải điền chứng cứ trước khi nghiệm thu |

Không gọi tọa độ đề xuất là tọa độ đã được Delta xác nhận. Đặc biệt, chiều cao thanh tiêu đề native và đường viền popup do runtime quản lý không được đoán từ DocSize.

### 1.3. Quy ước tọa độ

- Gốc (0,0) ở góc trên trái **vùng nội dung của màn sở hữu phần tử**.
- `R(x,y,w,h)` là hình chữ nhật nửa mở: x ≤ px < x+w; y ≤ py < y+h. Pixel cuối là (x+w−1,y+h−1).
- Màn chính dùng tọa độ panel. Popup dùng tọa độ cục bộ; không cộng offset vào X/Y lưu trong phần tử.
- Tọa độ panel của phần tử popup: `x_panel = x_content_origin + x_local`; tương tự cho y. Origin lấy từ runtime, có tính khung native nếu có.
- `CenterSubScreen=1` bỏ qua SubScreenX/Y. Không gán SubScreenX/Y rồi cho rằng popup đã chuyển vị trí.
- Mọi x/y/w/h mục tiêu là số nguyên. Hình học lưu trong DPA phải khớp **0 px sai lệch** với manifest.
- Lưới thiết kế 4 px; không ép dữ liệu nguồn lên lưới trước khi lập bản đồ. Viền 2 px là ngoại lệ có chủ đích.
- Mép glyph được đo trên ảnh Delta thực. Sai số PIL ±2 px chỉ phục vụ phát hiện nguy cơ, không phải dung sai nghiệm thu.

### 1.4. Danh mục màn gốc

| SID | Nội dung | Kích thước nội dung gốc | Phần tử | Đặt popup gốc |
|---|---|---:|---:|---|
| 1 | Menu Setup | 700×510 | 61 | x162,y0; không căn giữa; không title native |
| 2 | MANUAL | 1024×600 | 137 | Màn chính |
| 3 | AUTO | 1024×600 | 119 | Màn chính |
| 5 | Cấu hình 1 | 960×600 | 28 | Căn giữa; không title native |
| 6 | Hồ sơ 1–10 | 1024×600 | 217 | Màn chính |
| 8 | Xóa hồ sơ | 325×165 | 3 | Căn giữa; có title native |
| 9 | Hệ thống | 960×600 | 32 | Căn giữa; không title native |
| 10 | Lịch sử dữ liệu | 1024×600 | 4 | x0,y0; không title native |
| 11 | Xóa tất cả | 325×165 | 3 | Căn giữa; có title native |
| 12 | Hồ sơ 11–20 | 1024×600 | 219 | Màn chính |
| 13 | Hồ sơ 21–30 | 1024×600 | 217 | Màn chính |
| 14 | Làm nóng | 440×330 | 30 | Căn giữa; có title native |
| 15 | Đăng nhập | 1024×600 | 7 | Căn giữa; không title native |
| 16 | Xác nhận ghi đè | 400×220 | 5 | Căn giữa; không title native |
| 17 | Thông báo AUTO | 400×220 | 3 | Căn giữa; không title native |
| 18 | Thông báo MANUAL | 400×220 | 3 | Căn giữa; không title native |
| 19 | So sánh | 974×510 | 42 | x25,y0; có title native |
| 20 | Tuning | 325×200 | 5 | Căn giữa; có title native |
| 23 | Nhật ký thao tác | 1024×600 | 2 | Màn chính |
| 24 | Cấu hình 2 | 960×600 | 33 | Căn giữa; không title native |
| 25 | Cấu hình 3 | 960×600 | 31 | Căn giữa; không title native |
| 30 | Ngưỡng cân | 960×600 | 21 | Căn giữa; không title native |

## 2. Phạm vi được thay đổi và khóa bảo toàn

### 2.1. Cho phép trong đợt giao diện

- X/Y/Width/Height; kích thước nội dung popup theo bảng đích.
- FontName/FontSize của từng ngôn ngữ, căn chữ, màu nền/chữ/viền.
- Icon cùng chức năng, ảnh các trạng thái, căn ảnh; điều chỉnh PictureStretch chỉ sau kiểm thử donor.
- Chữ EN/VI đã đối chiếu ý nghĩa thực tế. Không tự viết lại nhãn thông số chưa hiểu thuật toán.
- Phần tử trang trí không chạm, đơn vị hoặc nhãn mới khi cần: phải ghi vào manifest là `added`, không có địa chỉ ghi, macro hay interlock mới.
- Giữ nguyên các phần tử thao tác đang có; khi label và icon cùng là nút, chia vùng chạm thành hai phần không chồng, giữ macro và địa chỉ của từng phần.

### 2.2. Khóa bảo toàn bắt buộc

Không đổi ID màn, loại/subtype của phần tử chức năng, ReadVar/WriteVar, VisibleVar, InterLockVar và chiều khóa, GoToScreenID, mọi macro, Lua, điều kiện trạng thái, bit điều khiển, xung hay kiểu ghi, quyền tài khoản, giới hạn nhập, GainValue/DotNum/IntNum, MemFmt/MemLen, signedness, nguồn biểu đồ, trục và mẫu dữ liệu, buffer history/log, COM, baud, cấu hình khởi động.

Không gộp hai nút trùng chức năng bằng cách viết macro mới. Không đổi số liệu để chữ vừa ô. Không đảo ON/OFF của công tắc chỉ vì muốn đổi màu. Không phục hồi các màn chết 4/7/21/22/31. Không xóa phần tử chức năng để giảm cảnh báo lint.

Trường hợp thuật ngữ đúng cần đổi đơn vị, hoặc hiển thị placeholder cần logic mới: tách thành hạng mục ngoài đợt chỉnh hình thức, chặn triển khai mục đó đến khi có đặc tả chức năng. Không dùng phép nhân hiển thị để che sự khác nhau giữa dữ liệu x10 và đơn vị.

### 2.3. Bản đồ phần tử trước khi sửa

Phải tạo `ui_target_manifest.csv` trong giai đoạn G0, một dòng cho **mỗi phần tử nguồn**, cộng các dòng cho phần tử trang trí mới:

`sid,source_index,source_fingerprint,role,group,state,old_x,old_y,old_w,old_h,new_x,new_y,new_w,new_h,font_en,font_vi,size_en,size_vi,align,color_token,action,reason,acceptance_id`.

- Index tính từ 0 theo `dpa_core.model`. Không dùng index v25 cho v26.
- Fingerprint gồm SID, type/subtype, descriptor, địa chỉ và hash macro liên quan; index một mình không đủ sau khi thêm phần tử.
- Dòng giữ nguyên vẫn phải ghi `action=keep`; không để trắng vì “không cần sửa”.
- Mỗi State có thông số font/màu/chữ riêng hoặc tham chiếu token rõ ràng.
- Mọi dòng có vai trò chưa rõ là `unresolved`; **không qua G0 nếu còn unresolved**.
- Mục 4–10 quy định hình học các nhóm. Nếu phần tử con chưa có tọa độ trực tiếp, áp dụng đúng công thức component; không căn bằng mắt.
- Tài liệu hiện tại chưa phải manifest 1.222 dòng mục tiêu đã ánh xạ và chạy được. Bảng kiểm kê là nguồn đã đo; manifest là đầu ra bắt buộc trước bước sửa, không được giả nhận đã có.

## 3. Bộ quy tắc hình thức dùng chung

### 3.1. Màu mục tiêu

| Token | Hex | Vai trò |
|---|---|---|
| PAGE | #F3F5F8 | Nền trang |
| SURFACE | #FFFFFF | Thẻ, popup |
| TILE | #EEF1F4 | Ô nhập, nền phụ |
| INK | #1E2630 | Chữ chính |
| MUTED | #5B6571 | Nhãn phụ và đơn vị |
| BORDER | #C9D0D8 | Viền 2 px |
| DIVIDER | #E1E6EC | Đường chia trang trí 2 px |
| PRIMARY | #245A81 | Hành động chính, điều hướng được chọn |
| ACTIVE | #176B45 | Trạng thái hoạt động bình thường |
| ACTIVE_BG | #E4F2E9 | Nền hoạt động |
| WARNING | #805500 | Chữ cảnh báo |
| WARNING_BG | #FFF2D6 | Nền cảnh báo |
| DANGER | #B42318 | Xóa, lỗi, cảnh báo nguy hiểm |
| DANGER_BG | #FDE8E7 | Nền lỗi |
| DISABLED_BG | #E8EBEF | Nền khóa |
| DISABLED_INK | #65707C | Chữ khóa vẫn đọc được |
| BT | #224FC4 | Nhiệt độ hạt và đường BT |
| ET | #B42318 | Nhiệt độ khí và đường ET |
| ABT | #245A81 | Đường ABT |
| BURNER | #8B287A | Đường đầu đốt |

BT/ET/ABT/BURNER là mã phân biệt chuỗi dữ liệu, không phải mã cảnh báo. Luôn kèm nhãn chữ. Giữ màu giữa legend, số và đường của cùng chuỗi. Nếu đường trend không đổi được bằng thuộc tính đã xác minh, giữ màu đường và sửa các nhãn tương ứng theo nó; ghi ngoại lệ, không để legend sai.

- Không thêm gradient, bevel, bóng đổ vào thành phần tự thiết kế.
- Viền hình học: 2 px nằm trong R. Bo góc mục tiêu 4 px nếu donor/runtime hỗ trợ; không hỗ trợ thì dùng góc vuông đồng bộ cho cả họ thành phần.
- Chữ thường/nhãn: mục tiêu tương phản ≥4,5:1; chữ lớn ≥3:1; viền ô thao tác cần phân biệt với nền ≥3:1. Đây là tiêu chí nội bộ của kế hoạch, không tuyên bố chứng nhận tiêu chuẩn.
- Nền BORDER mảnh có thể không đạt 3:1: viền **vùng chạm** phải dùng MUTED hoặc PRIMARY; DIVIDER chỉ trang trí.
- Panel 65.536 màu: nghiệm thu màu theo màu lượng tử hóa runtime đo được; không đòi byte RGB ảnh giống mã hex tuyệt đối nếu chuyển đổi RGB565. Hình học vẫn đòi 0 px.

### 3.2. Font và khung chữ

Ưu tiên Arial, font đã có trong nguồn. Không đổi sang font chưa được DIAScreen biên dịch đủ EN/VI.

| Vai trò | Cỡ FontSize mục tiêu | Khung tối thiểu | Kiểu |
|---|---:|---:|---|
| Tiêu đề trang | 24 | h32 | Đậm |
| Tiêu đề nhóm | 18 | h24 | Đậm |
| Nhãn thông số | 16 | h22; hai dòng h40 | Thường |
| Nhãn dày đặc bên phải | 16 | h18–20, phải đo glyph | Thường |
| Nút thông thường | 18 | h24 | Đậm vừa |
| Nút thanh dưới 10 ô | 14 | h20 | Đậm; ngoại lệ mật độ |
| Số chính | 28 | h36 | Đậm |
| Số phụ | 22 | h28 | Thường |
| Giá trị bảng | 18 | h24 | Thường |
| Đơn vị | 16 | h22 | Thường |
| Chú thích trang | 14 | h20 | Thường |

FontSize là trường DPA; không đồng nhất nó với chiều cao glyph theo pixel. Kiểm glyph sau compile. Không auto giảm font để “pass”. Nếu VI dài: dùng nhãn ngắn đúng nghĩa hoặc 2 dòng ở vị trí đã cho phép; nếu vẫn không đủ, sửa hình học và cập nhật manifest trước khi triển khai.

- Khoảng từ bounding box mực chữ đến **viền component bao ngoài**: ≥8 px ngang, ≥4 px dọc. Không áp dụng lề8 cho từng subframe phút/colon/giây không có viền. Cụm timer có lề ngoài8; giữa glyph số và colon tối thiểu2px; không clipping. Khung nhãn dày đặc không có viền dùng lề dọc2px và phải đo runtime.
- Khoảng giữa icon và chữ: ≥8 px; giữa số và đơn vị: ≥8 px.
- Không dùng chuỗi chứa nhiều dấu cách để căn cột; dùng khung riêng.
- Giữ định dạng số của nguồn. Không thay signedness, Gain hay DotNum để làm đẹp.
- `FontAlign`: dùng giá trị đã xác minh 33 trái/34 giữa/36 phải. Không dùng 35.
- Đơn vị rpm thống nhất chữ thường ở nhãn; °C dùng ký tự độ thật. RoR phải kèm đơn vị sau khi xác minh nguồn và thời gian cơ sở.

### 3.3. Component nút

Nút tiêu chuẩn h56; nút sidebar h44 là ngoại lệ mật độ, không được thấp hơn. Lề trong 12; icon 24×24; nét icon 2 px hoặc bản raster đúng kích thước; chữ 18. Vùng chạm trùng đúng phần nút hiển thị.

Nút R(x,y,w,56): icon R(x+12,y+16,24,24); chữ R(x+44,y+12,w−56,32). Nút không icon: chữ R(x+12,y+12,w−24,32). Không để icon 60 px đi với chữ 12 px.

Nếu phần tử hiện có chỉ hỗ trợ mặt ảnh chứa icon: ảnh chỉ chứa icon/nền; chữ EN/VI vẫn là phần tử Delta, không bake vào ảnh. Vùng chạm con phải tránh phủ lên một nút khác.

Trạng thái bình thường nền trắng/viền MUTED; nhấn dùng TILE; hành động chính PRIMARY/chữ trắng; nguy hiểm DANGER/chữ trắng; khóa DISABLED_BG/chữ DISABLED_INK, dùng dấu khóa native hoặc State khóa đang có. Nếu nguồn không có State khóa riêng, giữ dấu khóa native, không thêm điều kiện hay macro mới để đổi màu. Không dùng độ mờ khiến chữ biến mất.

### 3.4. Công tắc

Mục tiêu mặt công tắc 112×44; vùng chạm chính cùng R. Track 48×28 ở x+8,y+8; thumb20×20 ở x+12 hoặc x+32,y+12; nhãn ON/OFF ở x+64,y+10,w40,h24. Không gradient, không thumb bóng.

Chọn màu sau khi xác minh bảng State→giá trị: OFF nền TILE; ON ACTIVE_BG/icon ACTIVE; khóa có biểu tượng khóa. **Không thay giá trị ghi hay thứ tự State**. Trạng thái nguy hiểm thật vẫn DANGER theo điều kiện nguồn; không đồng nhất “bật thiết bị” với “lỗi”.

### 3.5. Icon

- Một họ icon đen/xanh đậm phẳng, nét và trọng lượng thống nhất; biểu tượng chuyên dụng máy rang giữ đúng ngữ nghĩa.
- Các mặt ON/OFF cùng kích thước canvas và cùng vị trí silhouette. Không rung 1 px khi chuyển trạng thái.
- Icon điều hướng 24 px; icon thiết bị Setup 40 px; thanh dưới 32 px; icon popup 32 px.
- Không kéo giãn bitmap nguồn mờ. Logo lấy nguồn sắc nét, giữ tỷ lệ; nếu chưa có nguồn phù hợp, ghi blocker của logo, không vẽ lại thương hiệu theo phỏng đoán.
- Kiểm TransColor theo Delta; không mặc định alpha của PIL giống panel.
- Asset nhỏ phục vụ app có thể ở Assets theo quy ước dự án; ảnh review/render dung lượng lớn dùng kho ảnh sau khi đọc AGENTS của kho. Không tạo trong tác vụ lập kế hoạch này.

## 4. Màn vận hành 2 và 3

### 4.1. Khung chung 1024×600

| Nhóm | R mục tiêu |
|---|---|
| Nền | (0,0,1024,600) |
| Header vùng trái | (16,8,744,32) |
| Các mốc rang | (16,44,744,64) |
| Phần tử trend hiện có | (16,112,744,380) |
| Sidebar | (776,16,232,476) |
| Thanh thao tác | (16,504,992,88) |

Mốc đo nguồn: trend 2/index21 và 3/index4 đều (1,33,825,480). Thu nhỏ hình học trend là đề xuất; giữ nguyên trục, dữ liệu, legend và cấu hình lịch sử. Trước nhân rộng phải đo khả năng đọc trục ở kích thước mới. Nếu trục không đạt cỡ đọc, dừng tại G1 và điều chỉnh khung; không xóa trục để vượt kiểm.

Header: nhãn MANUAL/AUTO (16,8,160,32), font24; legend (376,8,384,32), chia 4 ô96 px, chấm12×12 ở x+8,y18; nhãn ở x+28,y12,w60,h24, font14. Hai màn cùng tọa độ.

Mốc rang: 6 ô width124, x=16+124i với i=0..5; thứ tự Charge/TP/DE/FCs/DEV/DROP theo dữ liệu có thật của từng màn. Nhãn (x+8,44,108,20), font14; nhiệt độ/tỷ lệ (x+8,64,108,20), font14; thời gian y84,h20,font14: phút (x+20,84,28,20), colon(x+48,84,12,20), giây(x+60,84,28,20). Giá trị và đơn vị khi có chia thành khung riêng trong108px. Màn nào không có source cho một trường thì để ô trang trí trống, không tạo dữ liệu giả. Source nhập DE/FCs hiện có giữ loại và macro; vùng nhập nhiệt độ có thể mở rộng trong cả ô124×64 nhưng không phủ vùng chạm một phần tử khác. Phải đo nhãn/số sau compile; thất bại thì sửa đặc tả cả họ trước G1, không bỏ trường.

### 4.2. Sidebar MANUAL

| Khối | R |
|---|---|
| Nhiệt độ nạp + START | (776,16,232,64) |
| BT | (776,88,232,52) |
| ET | (776,140,232,52) |
| Tốc độ trống thực + áp suất | (776,192,232,44), chia 2 cột116 |
| Thời gian | (776,236,232,40) |
| Đặt tốc độ trống | (776,276,232,64) |
| Đặt gió / áp suất | (776,340,232,64) |
| Đặt gas + chọn Hand/Auto | (776,404,232,88) |

Nhiệt độ nạp: nhãn (784,16,216,20), font16; nhập số (784,36,104,44), font28; START (896,36,104,44), font18. Ký hiệu sửa dùng icon16 nhưng **vùng chạm giữ trong ô nhập**, không thêm nút nhỏ riêng.

BT/ET, y=88/140: nhãn (784,y,136,20); số (784,y+20,96,32), font24; °C (888,y+24,32,24); RoR nhãn (928,y,72,20), font14; RoR số (928,y+22,72,28), font18. Đơn vị RoR dùng nhãn nhóm ngắn đã chốt theo nguồn. Không lấy số hiển thị thiếu đơn vị làm kết quả chốt.

Tốc độ thực: nhãn (784,192,100,20), font14; số (784,212,64,24), font18; đơn vị rpm (852,212,32,24), font14. Áp suất: nhãn (900,192,100,20), font14; số (900,212,72,24), font18; Pa (976,212,24,24), font14. Kiểm −1000 và giới hạn nguồn ở khung72; nếu thiếu độ rộng, chia lại hai cột theo manifest mới; không giảm font áp suất dưới18.

Thời gian: nhãn (784,244,60,24), font14; phút (848,240,56,32), colon (904,240,16,32), giây (920,240,56,32), font24; cụm số căn giữa. Giữ các nguồn word phút/giây đang có.

Nhóm điều chỉnh trống/gió y=276/340: nhãn (784,y,216,20), font14 ngoại lệ sidebar; hàng y+20,h44. Minus (784,y+20,44,44); giá trị (836,y+20,84,44), font28; plus (928,y+20,44,44); đơn vị (976,y+30,24,24), font14. Khoảng8 giữa minus/value/plus. Mọi vùng chạm cao44, không phủ nhãn của nhóm kế tiếp.

Điều khiển gió và vacuum có phần tử chồng theo VisibleVar: cùng hộp mục tiêu nhưng mỗi nguồn giữ nguyên điều kiện. Phải thử cả hai điều kiện và kiểm logic loại trừ; không suy từ hai địa chỉ khác nhau. Gas: nhãn (784,412,104,32), font16; nút chế độ nguồn (896,404,104,44), font16; hàng điều chỉnh tại y448,h44 theo x giống hai nhóm trên. Mode và hàng điều chỉnh tiếp giáp nhưng không chồng vùng chạm. Các mặt Hand/Auto dùng đúng điều kiện nguồn; không chỉ phóng lớn hình mà quên vùng chạm.

### 4.3. Sidebar AUTO

Giữ vùng BT/ET/tốc độ/áp suất/thời gian tại cùng vị trí sau khi chốt sidebar ở G0. Nhiệt độ nạp và START tại cùng tọa độ với MANUAL. Các trường đầu ra không nhập được dùng TILE, không vẽ dấu cộng/trừ.

Ba nhóm cuối giữ y276/340/404,h64/64/88: nhãn x784,y,h20; giá trị x784,y+24,w104,h36; đơn vị x896,y+28,w32,h24. Gas nhãn và mode dùng tọa độ như MANUAL, giá trị dời y452,h36, đơn vị y456. Không giả định AUTO nghĩa là mọi phần tử ở cuối sidebar đều chỉ đọc.

### 4.4. Thanh dưới

10 ô, khoảng8; width92. `x_i=16+100i`, i=0..9; y504,h88. Tổng 10×92+9×8=992. Chiều cao88 dành đủ hai vùng chạm44 cho hai phần tử label/icon nguồn.

Thứ tự giữ theo nguồn: Setup, Ignition, Charge, Escape, Afterburner, Drop, Mixer, Cooling, Loop, Profile number/Profile tương ứng từng màn. Không tự đổi nghĩa Escape thành hành động khác.

- Icon 32×32 tại (x+30,510); nhãn (x+4,552,84,36), font14, tối đa2 dòng sau đo glyph.
- Vùng chạm nguồn chia theo y: icon (x,504,92,44), nhãn (x,548,92,44); giữ thao tác của từng phần. Cùng một lệnh có hai vùng không chồng. Khung ảnh icon trong phần tử chức năng phải căn giữa, không đổi vị trí vùng chạm theo mép mực ảnh.
- Ô hồ sơ giữ kiểu nhập/hiển thị đúng từng màn; số28 trong khung (x+12,508,68,36), nhãn14 ở (x+4,552,84,36) khi có. Không đảo vai trò touch/input của các phần tử nguồn.
- Khóa Loop vẫn hiện khi chưa chọn hồ sơ; icon khóa không che hết biểu tượng Loop hay nhãn.

## 5. Menu Setup SID 1 — giữ 700×510, offset (162,0)

Mục tiêu giữ vị trí popup hiện tại để không thay cấu trúc đường vào.

| Nhóm | R |
|---|---|
| Header | (0,0,700,56) |
| Alarm table | (12,64,676,56) |
| Hàng 5 hành động | y128,h56 |
| Loader/weight | (12,192,396,160) |
| Profile | (416,192,128,160) |
| Cooling | (552,192,136,160) |
| Hàng 6 thiết bị | y360,h138 |

Header: vạch PRIMARY (12,12,4,32); tiêu đề (24,8,520,28), font24; phụ đề (24,36,520,20), font14; nút trở về (628,6,60,44), icon24, title không bị đè.

Hàng5: width128, khoảng9; x=12,149,286,423,560; nút h56, font16, không icon lớn. Giữ từng lệnh/macro của Switch to AUTO, Settings, Preheat, PC Control, Auto mode. Nhãn VI tối đa2 dòng.

Thẻ weight: nhãn nhóm (24,200,372,24), font18; divider (208,232,2,112). Cột trái x24,w176; phải x224,w172. Nhãn y232,h22; số y256,h36; đơn vị khung riêng về bên phải. Cảnh báo cân (172,260,24,24), không phủ số; khung số cân (24,256,88,36), unitkg(120,264,32,24). Auto loader: nhãn (24,288,176,20), switch (24,308,112,44). Cột phải: số target(224,256,88,36), unitkg(320,264,32,24); nhãn timer (224,296,172,20), số(224,320,88,32), units(320,324,24,24). Nhãn loader h20 đủ tiếng Việt sau đo glyph. Lề đáy switch0 so với thẻ là không đạt lề4: **track công tắc không phủ toàn hộp vùng chạm**, phần mực/track giữ y316..344, còn lề8; touchbox có thể chạm đáy thẻ352 và không chạm nút khác.

Thẻ Profile/Cooling y192,h160. Profile: title (428,200,104,24); nút folder (436,244,88,72), icon40; tên từ $M1000 (428,320,104,24), font16. Kiểm chuỗi dài nhất thật. Cooling: title (564,200,112,24); nhãn (564,232,112,40), tối đa2 dòng; số (564,276,76,40), font28; đơn vị (648,284,28,24).

Thiết bị chốt y360,h138. width106,khoảng8; x=12+114i,i0..5. Nhãn (x+4,368,98,40), font16 tối đa2 dòng; icon40×40 tại (x+33,424). Vùng label chạm (x,360,106,52); vùng icon chạm (x,412,106,86). Địa chỉ/macro giữ nguyên cho Loader, Destoner, Afterburner, Drum+Air, Mixer, Cooling. Không gộp hay đảo State.

## 6. Họ cấu hình SID 5/24/25 và hệ thống SID 9/30

### 6.1. Khung chung popup 960×600

Giữ DocSize, CenterSubScreen và không title native. Origin nội dung danh nghĩa trên panel (32,0), phải xác nhận runtime.

- Tiêu đề (24,16,480,32), font24; phụ đề/page (24,52,480,20), font14.
- Điều hướng: Back (528,16,128,56), Next (668,16,128,56), Exit (808,16,128,56). Khoảng12. Font18, icon24 theo component. Màn nào không có Next thì không tạo lệnh Next mới.
- Vạch tiêu đề (12,20,4,44).
- Lề nội dung24; thẻwidth912. Ba cột nội dung rộng288,khoảng16: x24,328,632, tổng896; còn16px cuối thẻ làm lề bổ sung. Nội dung field x+16,w256. Không hiểu ba cột này là chia đều912px.
- Nhãn từ trường nguồn dài được xuống2 dòng h40, font16; không để mã kỹ thuật chưa giải thích.
- Ô nhập nền TILE, viền MUTED2 px, h56; giá trị28; đơn vị riêng cùng ô nếu nguồn đã xác định.

### 6.2. SID 24/25 — ba thẻ

Thẻ R(24,y,912,144), y96/252/408; title (40,y+12,880,24), font18. Mỗi nhãn (x+16,y+40,256,40); mỗi field (x+16,y+80,256,56). Cột thứ ba của nhóm Modbus SID25 đang không có giá trị: giữ trống, không thêm setting giả.

SID24 giữ các nhóm: Charge & Gas; Afterburner & Cooling; Destoner & Gas Limit. SID25 giữ Temperature Controller; Modbus Link; Burner & Vacuum.

Địa chỉ SID24: hàng1 $M10/$M8/$M9; hàng2 $M7/$M27/$M30; hàng3 $M19/$M26/$M28. SID25: hàng1 $M6/$M24/$M25; hàng2 $M12/$M13; hàng3 $M37/$M29/$M47. Đối chiếu lại manifest, không dùng bảng này làm lệnh ghi trực tiếp.

SID25 hàng công tắc: switch112×44 tại x+16,y+86, nhãn ON/OFF theo giá trị thực. Ô chứa nhãn dài vẫn dùng h40. Không đảo auto flame cut-off.

### 6.3. SID 5 — hai thẻ và tài khoản

- Thẻ1 (24,96,912,176); thẻ2 (24,284,912,176).
- Title ở x40,y+12,w880,h24; labels ba cột x+16,y+48,w256,h40; fields x+16,y+96,w256,h56.
- Hàng tài khoản (24,488,912,88). Nhãn người dùng (40,500,456,24), font16; giữ nguồn hiển thị đang có, không đưa tên tài khoản cố định vào ảnh.
- Accounts (528,504,192,56); Log out (732,504,192,56). Chỉ sửa hình học các phần tử sẵn có; nhãn tài khoản không có nguồn thực thì giữ label chung.
- Không để vừa nhãn “Log out” ở trên vừa nút cùng chữ phía dưới nếu không cần; chỉ bỏ/ẩn **nhãn trang trí** qua manifest, giữ nút và chức năng.
- $M1/$M2/$M3: thời gian mở cửa; $M4/$M5/$M31: trần bậc gas. Không đổi s thành ms hay đổi trần bậc thành trần công suất.

### 6.4. SID 9 — hệ thống

Header: tiêu đề như khung chung. Nút Lock (528,16,128,56), Scale (668,16,128,56), nút trở về nguồn (808,16,128,56), icon quay lại rõ hướng; không dùng icon hai chiều không nhãn.

Thẻ System (24,96,912,288). Lưới6 ô, cột x40/336/632; row y132/252. Mỗi ô288×108. Nhãn x,y,w272,h24; nút x,y+32,w272,h56, icon24 hoặc32, có chữ16. AutoEscape giữ switch và source ở cột3 hàng2; không coi là icon điều hướng.

Thẻ Vacuum (24,396,912,180). Title (40,408,880,24). Nhãn tại cột x40/336/632,y444,h40. Min/Max fields (x,492,272,56); tuning (632,492,272,56). Giá trị áp suất phải đủ dấu âm và đơn vị; không đổi giới hạn nguồn.

### 6.5. SID 30 — ngưỡng cân

Header có nút trở về (808,16,128,56), giữ đúng đích nguồn. Không tạo nút Next/Back cấu hình giả.

Thẻ (24,96,912,480), title (40,108,880,24). Ba cột x40/336/632,w272. Hàng ngưỡng: labels y148,h40; fields y196,h56. Hàng chênh lệch: labels y284,h40; fields y332,h56. Lực hút: label (40,420,864,40); field (40,468,272,56).

Tên đề xuất “High/Medium/Low weight threshold”, “High/Medium/Low difference” chỉ được chốt sau đọc thuật toán $M38..43. Đơn vị kg/g/% chưa được xác minh trong kế hoạch: **không tự thêm**. $M44 “Vacuum traction” cần đối chiếu firmware trước đổi nhãn; có thể là mức công suất, không mặc định Pa.

## 7. Họ hồ sơ SID 6/12/13

Giữ 10 dòng mỗi trang và toàn bộ phần tử dữ liệu. Không thêm bộ nhớ hay cơ chế chọn mới.

### 7.1. Khung và bảng

| Vùng | R |
|---|---|
| Bảng hồ sơ | (16,16,688,528) |
| Header bảng | (16,16,688,40) |
| Mỗi dòng | (16,56+48i,688,48), i0..9 |
| Sidebar thống kê | (720,16,288,528) |
| Thanh tiến trình | (16,560,992,28) |

Cột bảng theo tọa độ trái/phải: No16..56 (40); Name56..336 (280); Time336..416 (80); Date416..592 (176); Select592..704 (112). Header16 đậm; dữ liệu18. Lề8 px mỗi cột.

Tên: khung (64,row_y+8,264,32). Nếu tên dài, giữ nguyên dữ liệu; cắt có dấu ... chỉ khi phần tử Delta hỗ trợ mà không sửa logic, nếu không phải thêm cách xem tên đầy đủ bằng **hành vi đã có**, không tạo macro mới trong đợt hình thức.

Time: phút (344,row_y+12,24,24), colon (368,row_y+12,8,24), giây (376,row_y+12,32,24), font18. Date176px phải chứa cả ngày và giờ nguồn; đặt ngày (424,row_y+4,160,20), giờ (424,row_y+24,160,20), font16. Giữ từng word nguồn; không ghép thành chuỗi mới qua firmware.

Công tắc chọn: mục tiêu (600,row_y+2,96,44), mặt gọn với ON/OFF hoặc dấu chọn, cùng state và macro nguồn. Component112 dùng bản96 cho bảng: track40×28 ở x+8,y+8; nhãn32px ở x+56. Không cho nút công tắc lan sang tên/ngày.

### 7.2. Thống kê và thao tác

- Tiêu đề Statistics (736,16,144,28), font18. Refresh nguồn (888,16,48,44), icon24; trở về nguồn (944,16,48,44), icon24. Refresh: SID6/index215, SID12/index216, SID13/index214, WriteVar W40039 theo kiểm kê; kiểm fingerprint trước sửa.
- Các mốc Charge/TP/DE/FCs/DROP/DEV: 6 dòng ở y64+36j,j0..5,h36. Nhãn (736,y,72,28), giá trị (812,y,76,28), thời gian (900,y,92,28). Font16/18; units từ nguồn được đặt trong cùng cột, không xóa.
- Dải màu phase trang trí ở (724,y+4,4,28), không chiếm 15 px như nguồn.
- Trạng thái hợp lệ (736,288,256,24): icon24 và chữ16; source W40119 giữ nguyên. Nếu hai indicator nguồn một hình một chữ, cùng nhóm nhưng không che nhau.
- Tên hồ sơ hiện hành từ $M1000 (736,320,256,40), font16, tối đa2 dòng; giữ đủ MemLen.
- Back trang (736,372,64,56), page (812,372,96,56), Next (920,372,72,56). Màn6/13 giữ nút vốn có; không thêm hướng không tồn tại.
- Compare roast (736,440,256,48), font18. h48 đạt ngoại lệ touch44.
- Delete (736,496,124,48); Delete all (868,496,124,48), font16 tối đa2 dòng, icon24. Không cùng màu PRIMARY với Compare.
- Tiến trình: track (16,560,992,28); % ở (464,562,96,24), font18. 100% phải vừa và không đè unit. Fill và số giữ nguồn W40121.

## 8. Popup 8/11/16/17/18/20/14

### 8.1. Xóa một / tất cả SID8/11

Đề xuất tăng nội dung từ325×165 lên **480×224**; CenterSubScreen=1, giữ title native và cách đóng nguồn. Không thay close native bằng macro tự viết.

- Icon cảnh báo32: (24,24,32,32).
- Câu hỏi (72,20,384,64), font18, tối đa2 dòng.
- Delete (24,144,208,56), DANGER; Cancel (248,144,208,56), trắng/viềnMUTED.
- Native title nếu có nhãn: EN “Delete profile” / “Delete all profiles”; VI “Xóa hồ sơ” / “Xóa tất cả hồ sơ”. Cỡ18 chỉ sau xác minh key title font.
- Hành động destructive giữ macro nguồn. Cancel giữ macro hiện có; không thêm tác dụng dừng máy.
- SID11 nền runtime từng được mở trên MANUAL trong ảnh dù chức năng thuộc hồ sơ; kiểm đường vào nguồn thực, không kết luận lỗi điều hướng từ ảnh test mở cưỡng bức.

### 8.2. Ghi đè SID16

Nội dung **480×240**, không title native, căn giữa. Title (24,16,432,28), font22; icon warning (24,60,32,32); câu hỏi (72,56,384,44), font18, tối đa2 dòng; số hồ sơ nguồn (72,112,96,36), font28. Câu hỏi kết thúc100, số bắt đầu112, khoảng12px. Nội dung cần hai dòng mà glyph không vừa44px thì sửa text ngắn đúng nghĩa hoặc tăng popup và cập nhật manifest trước G1, không chồng số.

Hai nút giữ Yes/No, R(24,168,208,56) và (248,168,208,56). Nhãn có thể đổi “Overwrite/Cancel” chỉ khi macro Yes và No xác minh đúng ý nghĩa; không dùng lời đề nghị làm người dùng tưởng chưa ghi khi hệ thống đã ghi.

### 8.3. Thông báo đổi chế độ SID17/18

Nội dung **480×224**, không title native. Icon information32 ở (24,32); thông báo (72,24,384,80), font18; OK (136,144,208,56). Giữ thông báo “đã chuyển” nếu macro chuyển trước mở popup; không đổi thành “Bạn có muốn chuyển?” khi nó không phải xác nhận.

Loại icon warning đang có được đổi thành info **chỉ khi xác minh đây là thông báo trạng thái bình thường**. Không thêm xác nhận làm thay đổi chuỗi điều khiển.

### 8.4. Tuning SID20

Nội dung **480×248**, giữ title native và source.

- Thông báo (24,24,432,64), font18.
- Track (24,104,432,24); % (184,104,112,24), font18; giữ source.
- Close (136,168,208,56), neutral, icon24.
- **Chưa biết Close chỉ đóng hay hủy tuning**: G0 phải đọc macro/nút. Nếu chỉ đóng dùng “Close/Đóng”; nếu hủy dùng “Stop tuning/Dừng tự chỉnh” và DANGER, nhưng không thay macro. Không trình bày icon biển cấm cùng chữ Close khi nó chỉ đóng cửa sổ.
- Test đóng popup giữa tuning: thuật toán tiếp tục/dừng đúng hành vi baseline, không làm lệch kỳ vọng nhãn.

### 8.5. Warm-up SID14

Tăng nội dung lên **480×360**, giữ title native, căn giữa.

| Thành phần | R |
|---|---|
| Nhãn BT | (24,16,200,24) |
| BT số | (24,44,112,40) |
| °C BT | (144,52,32,24) |
| Nhãn Target | (280,16,176,24) |
| Target số | (312,44,104,40) |
| °C Target | (424,52,32,24) |
| Divider | (24,96,432,2) |
| Nhãn Set temp | (24,112,208,24) |
| Nhãn Set time | (248,112,208,24) |
| Bộ nhiệt độ | (24,144,208,56) |
| Bộ thời gian | (248,144,208,56) |
| Nhãn Progress | (24,216,320,24) |
| % | (360,216,96,24) |
| Track | (24,248,432,24) |
| START | (24,288,432,56) |

Bộ điều chỉnh208: minus44 tại x,y+6; nhập84 tại x+52,y,w84,h56; plus44 tại x+144,y+6; đơn vị nằm trong nhãn (°C/min) để không có khung số chồng. Nếu cần giữ phần tử unit nguồn, chuyển nó về cuối nhãn với khung riêng, không xóa source số.

Giữ $M52 nhiệt độ, $M51 thời gian, W40040 lệnh Warm-up, W40125 tiến trình theo bản kiểm kê; nhãn descriptor “Delete all profile” của nút nguồn không được dùng để suy chức năng — macro và địa chỉ mới là căn cứ.

## 9. So sánh SID19, lịch sử SID10, nhật ký SID23, Login SID15

### 9.1. So sánh SID19

Giữ nội dung974×510, x25,y0, title native. Dùng nền PAGE, bỏ bảng nâu/vàng dày đặc; phase màu ở vạch nhỏ4 px, không phủ cả cột.

- Tiêu đề (24,16,926,32), font24.
- Header bảng (24,72,926,44), nền TILE, chữ INK18.
- Cột: Phase x24,w230; Target x254,w232; Live x486,w232; Match x718,w232.
- Dòng y=124+64i,i0..3; h56. Nhãn phase x40,y+12,w198,h32,font18. Vạch phase (24,y,4,56).
- Giá trị thời gian: cột Target/Live, phút (x+48,y+10,56,36), colon(x+104,y+10,12,36), giây(x+116,y+10,56,36), font28. Giữ hai word nguồn.
- Match số (x+48,y+10,96,36), font28; unit% (x+152,y+14,32,28), font18, là text trang trí mới không có địa chỉ.
- Không tự gọi Match là “chất lượng rang”; đó là chỉ số so với mục tiêu, công thức giữ macro nguồn.
- Khoảng dưới bảng dùng giải thích ngắn (24,408,926,64), font16, **chỉ viết khi biết công thức phần trăm và trường hợp target0**. Nếu chưa biết, để nền sạch, không thêm giải thích sai.

### 9.2. History SID10

Header title (16,16,792,32), font24; Back nguồn (864,12,144,56), icon24/chữ18. Bảng (16,88,992,496).

Cột và width mục tiêu, tổng992:

| Time | Date | BT | ET | RoR BT | RoR ET | Gas | Air | Drum | Min | Sec |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 80 | 112 | 96 | 96 | 104 | 104 | 80 | 80 | 80 | 80 | 80 |

Header h40,font16; dòng h36,font18. Đây là mục tiêu phụ thuộc bảng9.2 Delta: xác minh thuộc tính column width/font/row height trên donor trước G1. Nếu runtime cố định chiều cao hàng hoặc font, ghi giới hạn chính xác và chỉnh khung; không tuyên bố đã đáp ứng pixel bằng preview PIL.

Giữ history source, timestamp, buffer, số cột và format của từng field. Không đổi Min/Sec sang chuỗi mm:ss qua code mới. RoR âm và đơn vị °C/min chỉ được ghi sau đối chiếu nguồn. Scrollbar native có thể lấy bớt bề rộng: các width trên là bố cục mục tiêu trước trừ scrollbar; G0 phải đo `usable_width`, phân bổ phần hụt vào Time/Date/Min/Sec theo manifest, tổng cuối khớp **usable_width**, không cho bảng tràn992.

### 9.3. Nhật ký SID23

Thêm **title trang trí** “Operation log/Nhật ký thao tác” tại (16,16,792,32), font24. Back nguồn (864,12,144,56). Bảng (16,88,992,496).

Widths danh nghĩa tổng992: Timestamp176; Screen112; Description304; Action160; Previous120; New120. Header40,font16; rows36,font18, kiểm khả năng table9.5 như History. Dữ liệu dài được xem qua cơ chế scroll nguồn; không âm thầm cắt mô tả thành thông tin mất nghĩa.

Ngày Login và log đang có kiểu nhìn khác nhau trong bộ ảnh: G0 phải kiểm thời điểm thử ngày03/10 và10/03, xác định format và miền ngày/tháng, không sửa timestamp thật để “trông đồng bộ”. Chốt format chung chỉ nếu thuộc tính bảng cho phép mà không đổi nguồn log.

### 9.4. Login SID15

- Card (272,88,480,424), nền SURFACE, viền2.
- Logo hộp chứa (392,120,240,72), giữ tỷ lệ thực; căn giữa bằng bounding box logo nguồn, không kéo thành240×72 nếu tỷ lệ khác.
- Icon người64×64 ở (480,232), PRIMARY hoặc MUTED, cùng bộ icon phẳng.
- Nút Login (336,368,352,64), PRIMARY/chữtrắng18; vùng chạm bằng vùng hiển thị.
- Ngày (16,552,184,24), font16; giờ (16,576,184,24), font16.
- Không tự tạo ô user/password mới; giữ đường vào account/keypad và chính sách nguồn.

## 10. Biên tập nhãn EN/VI

G0 lập `labels_review.csv`, gồm SID/index/state, EN cũ, VI cũ, EN đề xuất, VI đề xuất, nguồn chứng minh ý nghĩa, trạng thái chốt. Kiểm tối đa2 dòng ở vùng cho phép, không viết hoa toàn bộ các câu dài.

| Nhãn nguồn | Hướng xử lý | Điều kiện |
|---|---|---|
| Set burner - Hand | Manual gas / Gas thủ công hoặc nhãn đúng chế độ | Xác minh tác dụng toggle và VisibleVar |
| Rpm | rpm | Chỉ đổi chữ đơn vị |
| Loop. | Nhãn đầy đủ theo tính năng loop nguồn | Đọc macro/$M11, không đoán |
| Escape | Giữ tạm | Xác minh cửa khay/kênh xả trước dịch |
| W ThresHigh/Medium/Low | Nhãn ngưỡng cân dễ hiểu | Chốt kg/g và thuật toán |
| DifHigh/Medium/Low | Nhãn chênh lệch dễ hiểu | Chốt chênh gì, cùng đơn vị nào |
| Vacuum traction | Nhãn đúng điều khiển | Không mặc định là áp suất |
| MinPT/MaxPT | Nhãn giới hạn áp suất rõ nghĩa | Đọc $M49/50, xác minh dấu và đơn vị |
| Pre Value / Change Value | Previous value / New value | Xác minh cột giá trị mới hay độ chênh |
| Invalid | Profile invalid / Hồ sơ không hợp lệ | Giữ điều kiện source |
| Close ở tuning | Close hoặc Stop tuning | Xác minh macro; giữ hành vi |
| You have switched... | Câu thông báo chế độ đã đổi | Không chuyển thành câu hỏi nếu đổi đã diễn ra |

Không thêm tiếng Đức trong đợt này khi chưa có yêu cầu và xác minh khả năng ngôn ngữ. EN/VI phải giữ thành chuỗi Delta. Hai khe được review độc lập; không chạy set_text EN rồi làm mất VI.

## 11. Trình tự thực hiện và điểm chặn

### G0 — khóa nguồn, kiểm kê, chốt toàn bộ khoảng chưa rõ

1. Đọc lại AGENTS tại các cấp và quy ước HMI; kiểm hash nguồn khớp tài liệu. Nếu khác, dừng dùng bản kê này, tạo phiên bản kế hoạch mới.
2. Xác nhận không có người/editor đang sửa chính bản nguồn; không tự đóng editor làm mất sửa tay.
3. Sao lưu nguồn theo quy ước; lưu source_hash, tool_version, DIAScreen_version, firmware_hash; xác định firmware runtime dùng bản sửa khóa hay bản panel đang nạp.
4. Giữ bảng kiểm kê1222 phần tử/1329 dòng; ánh xạ mọi phần tử về group và role.
5. Đo title native, content origin, usable_width của bảng, toàn bộ font có VI, mọi State cần giữ.
6. Hoàn thành manifest mục tiêu và labels_review; giải quyết các điểm mở trong mục4–9 bằng bảng tọa độ sửa đổi có phiên bản. **Không đưa các tọa độ sơ bộ đã bị thay thế vào manifest**.
7. Lập baseline macro/Lua và cấu hình logic bằng payload/khóa đầy đủ, không chỉ bảng kiểm kê phần tử. Lập bảng dải dữ liệu thô từ firmware/map, gồm raw_min/raw_max/display_formula/signedness/units. Không đưa giá trị hiển thị trực tiếp vào word nếu source x10.
8. Lập danh mục overlap hợp lệ: background/text, overlay loại trừ đã chứng minh, label/icon hai nút cùng chức năng nhưng không chồng vùng chạm.

G0 có hai mức: **G0 nguồn** yêu cầu hash đúng và baseline logic/macro đầy đủ cho cả file; **G0 nhóm** yêu cầu mọi phần tử trong nhóm có role, không unresolved, nhãn có căn cứ, hình học/vùng chạm không xung đột. Có thể thử nhóm đã qua G0 nhóm trong G1; nhóm chưa chốt không được sửa. G3 yêu cầu tất cả nhóm đều qua G0. Không thay điểm chưa rõ bằng giả định âm thầm.

### G1 — chứng minh component bằng một nhóm đại diện

1. Tạo file thử mới, không ghi đèv26. Phạm vi: SID24, SID14, thanh dưới SID2, một dòng hồ sơ SID6, một popup xác nhận và bảng History.
2. Dùng batch setters theo đúng khóa từng subtype; không regex payload nhị phân.
3. Compile DIAScreen; xác minh file build gắn hash bản thử.
4. Kiểm runtime EN/VI, font, nativebar, các mặt ảnh và vùng chạm.
5. Chốt component và cập nhật manifest theo đo thực tế. Không nhân rộng nếu mẫu có glyph bị cắt, nút chồng hoặc titlebar lệch.

### G2 — triển khai theo đợt có điểm phục hồi

| Đợt | SID/phạm vi | Điều kiện trước đợt tiếp |
|---|---|---|
| A | 5/24/25/9/30 | Đồng bộ header/field/switch, EN/VI pass |
| B | 8/11/16/17/18/20/14 | Popup geometry, close/cancel, state pass |
| C | 6/12/13/19 | Toàn bộ30 hồ sơ, time/date, match pass |
| D | 2/3/1 | Chức năng quan trọng, mode/interlock/touch pass |
| E | 10/23/15 | Bảng, scroll, ngày giờ, login pass |

Sau mỗi đợt: file phiên bản riêng, validate, compare khóa bảo vệ, compile, lint EN/VI và runtime các màn sửa. Không chạy lại toàn bộ nếu chưa có thay đổi liên quan; cuối G3 mới chạy ma trận tổng hợp.

### G3 — nghiệm thu tổng thể

Thực hiện toàn bộ mục12, ghi PASS/FAIL cho từng acceptance_id; lỗi bằng chứng hoặc cấu hình không rõ là FAIL của nhóm liên quan. Không cộng điểm trung bình để bù một lỗi khóa liên động hoặc vùng chạm sai.

### G4 — bàn giao

- File DPA mới với tên phiên bản không trùng, hash và bảng thay đổi.
- Báo cáo chữ: đã đổi gì, còn ngoại lệ gì, build/lint/runtime nào thực sự chạy, firmware giả lập nào, ngôn ngữ nào đã xác nhận.
- Manifest cuối và nhãn cuối; không đưa thông tin tài khoản/secret vào báo cáo.
- Bản nguồn giữ nguyên hash. Không nạp panel hay flash firmware trong yêu cầu lập kế hoạch này.

## 12. Ma trận kiểm và nghiệm thu khắt khe

### 12.1. Kiểm file và bảo toàn

| Mã | Phép kiểm | Ngưỡng đạt |
|---|---|---|
| F01 | Hash v26 sau làm việc | Khớp hash gốc tuyệt đối |
| F02 | Đọc lại file mới + validate | ok:true, đủ22 SID |
| F03 | So thuộc tính bảo vệ tất cả phần tử | 0 thay đổi ngoài danh sách cho phép |
| F04 | So macro/Lua/cấu hình logic | Payload/giá trị giữ nguyên; biến động container không phải lý do bỏ qua |
| F05 | Compile bằng DIAScreen đã xác định | Thành công; không bỏ qua warning mới chưa giải thích |
| F06 | Thêm nhãn/đồ họa | Chỉ trang trí đã kê; không địa chỉ ghi/macro mới |
| F07 | ReadVar/WriteVar/Interlock/VisibleVar/Gain/format | Khớp baseline cho từng phần tử chức năng |

### 12.2. Kiểm hình học

| Mã | Đối tượng | Ngưỡng đạt |
|---|---|---|
| P01 | x/y/w/h DPA | Khớp manifest, sai số0px |
| P02 | Đường thẳng/cột/grid | Khớp tọa độ đích, sai số0px |
| P03 | Tràn màn | 0 phần tử ngoài content bounds, trừ native được kê riêng |
| P04 | Glyph chữ EN/VI | 0 clipping; không mất dấu; còn lề quy định |
| P05 | Số, dấu âm, đơn vị | 0 clipping hoặc đè unit mọi giá trị test |
| P06 | Icon và chữ | Không chồng; gap≥8px |
| P07 | Ảnh đổi State | Cùng canvas; vị trí silhouette không lệch1px |
| P08 | Vùng chạm | Không chồng nút khác; hit area và chức năng khớp manifest |
| P09 | Bảng Delta | Width/font/row thực đo đúng spec hoặc ngoại lệ đã chốt; không scrollbar che cột |
| P10 | Vùng không sửa | A/B cùng trạng thái không có thay đổi ngoài mask cho phép |

Không đòi toàn bộ ảnh runtime giống một bản mockup PIL. Đối chiếu khung, glyph và màu đã lượng tử hóa trên Delta. Với dữ liệu thời gian động, đóng băng nguồn hoặc mask đúng ROI; không mask cả sidebar để che lỗi.

### 12.3. Ma trận trạng thái tối thiểu

| Nhóm màn | Trường hợp bắt buộc |
|---|---|
| 2/3 | Nghỉ; đang rang; AUTO/MANUAL; PC control on/off; gas hand/auto; điều khiển gió/vacuum; mọi mặt nút; đủ legend/data |
| 1 | Tất cả6 thiết bị off/on; auto loader off/on; cân lỗi/bình thường; không/có alarm; profile tên dài; mode/PC bị khóa và mở |
| 5/24/25/9/30 | Giá trị min/max; nhập hợp lệ; nguồn từ chối; mọi switch state; khóa tài khoản; popup keypad không che trường đang sửa |
| 6/12/13 | 30 hồ sơ; chọn/bỏ từng hồ sơ; tên trống/tên dài; valid/invalid; tiến trình0/99/100; Refresh; Back/Next; Delete/Cancel; Delete all/Cancel |
| 14 | START/đang chạy/kết thúc; nhiệt độ mục tiêu đúng; thời gian min/max; progress0/99/100; đóng popup giữ hành vi baseline |
| 16 | Xác nhận/không xác nhận; số hồ sơ1/10/30; kiểm destination/source thật |
| 17/18 | Mở từ đường mode thật; OK; không lặp popup sai mode |
| 19 | Target0; thời gian hợp lệ; match0/99/100/giá trị trên100 nếu source cho phép; tất cả4 phase; close native |
| 20 | Tuning chưa chạy/đang chạy/kết thúc; progress; Close và native close có hành vi baseline |
| 10/23 | Trống; một dòng; đầy/scroll; dữ liệu dài; RoR âm; ngày03/10/2026 và10/03/2026; dấu thập phân; timestamp đúng source |
| 15 | Login; quyền/khóa theo baseline; popup hệ thống; logo sắc nét; date/time đầy đủ |

Áp dụng EN và VI cho mọi trạng thái **có thể đạt được**. Không ép giá trị thô để tạo tổ hợp trạng thái mà logic không thể có rồi kết luận runtime lỗi; các tổ hợp đo thủ công phải gắn nhãn test rendering, tách với test hành vi.

### 12.4. Kiểm biên số

- Với mỗi numeric/entry: raw0, raw_min, raw_max, raw−1 nếu signed, chuyển chữ số9→10/99→100/999→1000 trong miền hợp lệ.
- Nhiệt độ: 0.0, 99.9,100.0 và giới hạn nguồn; âm nếu firmware cho phép.
- Vacuum: −999/−1000 là mẫu kiểm glyph khi nằm trong miền nguồn; phải giữ dấu− và Pa không đè.
- Percent: 0/9/10/99/100; match>100 chỉ nếu nguồn hợp lệ.
- Timer: 00:00,09:59,10:00 và max thật; không ép59:59 nếu giới hạn nguồn nhỏ hơn.
- Word kiểu unsigned phải ghi raw đúng; không ghi−1000 qua API bỏ qua chuyển signed rồi hiểu kết quả sai.
- Mở màn xong mới nạp dữ liệu test nếu OpenMacro có thể reset; đọc lại thanh ghi xác nhận trước chụp/đo.
- State$M của giả lập dùng tên riêng/fresh_state; không làm thay đổi preset vận hành đang dùng.

### 12.5. Kiểm vùng chạm và khóa

Với mỗi vùng chạm sửa: bấm tâm; 4 điểm cách mép4px; 4 điểm ngay ngoài mép1px khi không thuộc nút khác. Kiểm trước/sau thanh ghi hoặc sự kiện tương ứng. Momentary kiểm cả nhấn và nhả. Nút macro kiểm đúng màn đích, dữ liệu đích và số lần thực thi; không chỉ nhìn animation.

Thử khóa mở/đóng bằng trạng thái thực của firmware đã xác định; B2/B6 không suy từ tên. Khi nghỉ và đang rang phải đối chiếu với bản firmware mục tiêu. Kết quả đúng với firmware sửa khóa không chứng minh bản firmware đang nạp cũ có hành vi đó.

Nút đã khóa: chạm không ghi lệnh; nút mở: ghi đúng lệnh; click label/icon không phát hai lệnh do overlap; mở popup không click xuyên ra nền. Kiểm native close có vùng chạm thật, không chỉ hìnhX.

### 12.6. Giới hạn công cụ cần ghi vào báo cáo

- `repack_identical` chỉ kiểm khứ hồi byte; validate/compile không chứng minh UX hoặc hành vi.
- `dpa_diff` không thay thế so mọi khóa bảo vệ và geometry manifest.
- Mã `dpa_exact.py` hiện kiểm text/numeric chủ yếu State0; kiểm rộng số chưa đủ chiều cao. PIL có sai số font±2px. Do đó lint0 lỗi không đủ để gọi pixel-perfect.
- Các VisibleVar khác nhau không chứng minh loại trừ. Mỗi overlay phải có bảng chân trị hoặc trace nguồn.
- Runtime VI từng tự trở lại EN theo README ảnh. Nếu không giữ được VI trong emulator, phải tìm nguyên nhân/chọn môi trường kiểm phù hợp; ghi **VI runtime chưa xác nhận** và không thông qua hoàn tất song ngữ chỉ nhờ lint ảnh chữ.
- HMIApp+boardảo không chứng minh RTU và độ trễ phần cứng thật. Báo cáo phải gọi đúng “giả lập”; panel thực là bước riêng khi có yêu cầu.

## 13. Hồ sơ kiểm và ước lượng khối lượng

Mỗi lỗi gồm: acceptance_id, SID/index/state, ngôn ngữ, source/build/firmware hashes, tọa độ mục tiêu, tọa độ thực, loại dữ liệu test, expected/actual, cách tái hiện, trạng thái sửa. Review bàn giao bằng chữ; ảnh runtime có thể dùng nội bộ khi triển khai theo quy ước kho media.

Ước lượng để lập lịch, không phải cam kết thời gian chạy tool:

| Bước | Khối lượng dự kiến | Đầu ra |
|---|---:|---|
| G0 | 1–2 ngày công | Manifest đầy đủ, nhãn, dải dữ liệu, giải quyết điểm mở |
| G1 | 1–2 ngày công | Component được Delta xác nhận |
| G2 A/B | 1–2 ngày công | Cấu hình/popup đồng bộ |
| G2 C | 1–2 ngày công | 3 trang hồ sơ/so sánh |
| G2 D | 1–2 ngày công | Vận hành/Setup và touch/lock |
| G2 E | 0,5–1 ngày công | Bảng/Login |
| G3/G4 | 1–2 ngày công | Ma trận kiểm và bàn giao |

Tổng sơ bộ7,5–13 ngày công; phụ thuộc khả năng font VI/runtime, bảng Delta và việc chốt các nhãn chưa rõ. Điều chỉnh bằng đo thực ở G1. Không rút ngắn bằng bỏ State hay bỏ kiểm khóa.

## 14. Điều kiện kết thúc

Được gọi hoàn tất khi tất cả nhóm triển khai có manifest chốt, compile pass, khóa chức năng giữ nguyên, EN/VI runtime được xác nhận, hình học đúng manifest0px, glyph không cắt/đè, vùng chạm và interlock pass, không còn blocker/P0/P1, ngoại lệ hình thức nhỏ có lý do cụ thể trong báo cáo.

**Ở thời điểm lập tài liệu này: chỉ nguồn/kiểm kê và đặc tả đề xuất được hoàn thành. HMI chưa sửa, các tọa độ đề xuất chưa được chạy Delta, manifest ánh xạ mục tiêu và các test nghiệm thu là công việc triển khai sắp tới.**

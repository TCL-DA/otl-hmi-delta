# Biên bản soát kế hoạch Rev 2 và sổ quyết định — HMI OTL-30A v28 (chuẩn Đức)

| | |
|---|---|
| Ngày | 04/10/2026 |
| Lệnh chủ máy | **L11:** "quyết giùm luôn đi, đọc lại kế hoạch 1 lần nữa đi xem có gì bất ổn ko, chuẩn đức" · **L12:** "tiếp đi" |
| Người soát | Claude. Chưa có soát độc lập của Codex cho biên bản này. |
| Đối tượng | 8 file hồ sơ Rev 2 (mã băm ở `NHAT-KY.md`, mục "Mốc gốc (Rev 2)") — đã kiểm khớp trước khi soát |
| Cách làm | Soát xong 100 % rồi mới sửa (quy trình Q5): đọc lại toàn bộ → đối chiếu mã firmware → tra nguồn chuẩn → tra UI/UX Pro Max → **ghi biên bản này** → quyết định → sửa hồ sơ một lượt thành Rev 3 → kiểm lại |
| File thật bị sửa | **Không có.** v26, v27 và firmware giữ nguyên mã băm |

---

## 1. Kết luận

Khung kế hoạch Rev 2 (gói việc, cổng duyệt, quy trình "xong 100 % mới sửa") dùng được. Nhưng nội dung **chưa đủ điều kiện thi công**: soát ra **26 điểm** — 5 nặng, 13 vừa, 8 nhẹ.

Năm điểm nặng — nếu thi công theo Rev 2 thì ra sản phẩm sai:

1. **Ô chạm nhỏ hơn chính chuẩn Đức mà kế hoạch đang dẫn.** Kế hoạch đặt tối thiểu 9,5 mm, khe 1,7 mm. VDI/VDE 3850 Blatt 3 và DIN EN ISO 9241-410 yêu cầu trên 15 × 15 mm, khe từ 3 mm (S-01).
2. **Khoá ô chỉnh trống/gió theo thanh ghi nguồn của gas.** Từ lúc bấm START tới lúc nạp, gas do máy cầm nhưng trống/gió vẫn do thợ. Làm theo Rev 2 thì thợ không chỉnh được trống/gió lúc gia nhiệt chờ nạp (S-02).
3. **Macro nền tự tắt mẻ đang chạy.** Đang rang tự động mà ô hồ sơ được chọn không hợp lệ thì macro ghi START = 0, mẻ bị huỷ. Rev 2 "giữ nguyên" hành vi này và mở rộng ra mọi màn (S-03).
4. **Khoá đổi chế độ gắn vào bit B2.** B2 do firmware ghi, và máy thật đang chạy bản firmware có chiều khoá ngược: khoá sẽ **mở** đúng lúc đang rang (S-04).
5. **HMI không biết khi board ngừng gửi.** Board treo hoặc đứt cáp thì BT/ET đứng hình, không có dấu hiệu nào. Kế hoạch chưa có yêu cầu cho việc này (S-05).

Hệ quả cho tiến độ: **bản v28 chỉ phát hành được khi firmware đã có gói FW-01** (mục 3, D16 và ma trận tương thích ở KE-HOACH 7.2).

---

## 2. Phát hiện

Mức: **Nặng** — làm theo Rev 2 sẽ sai chức năng, an toàn hoặc chuẩn. **Vừa** — thiếu sót phải bổ sung trước cổng liên quan. **Nhẹ** — chỗ không nhất quán.

Mức bằng chứng: E2 = đã đọc mã nguồn/macro; E0 = chưa kiểm. Số dòng firmware theo bản đọc 04/10/2026 (mã băm ở mốc gốc Rev 3).

### 2.1 Nặng

| Mã | Chỗ trong hồ sơ | Vấn đề | Bằng chứng | Chuẩn | Sửa ở Rev 3 |
|---|---|---|---|---|---|
| S-01 | R-NAV-04, lưới 5.4, P08, Phụ lục C.4 | Ô chạm tối thiểu 44 px (9,5 mm), khe 8 px (1,7 mm), ô lệnh máy 64 px (13,8 mm), nút ± 56 px (12,1 mm), chip chế độ chạm được trong header 40 px (8,6 mm) — tất cả dưới chuẩn | Số trong Rev 2; quy đổi 0,2162 mm/px | VDI/VDE 3850 Blatt 3:2015 §6.2; DIN EN ISO 9241-410:2012 J.2.2.1, J.2.2.2: ô vuông/chữ nhật > 15 × 15 mm, ô tròn > 20 mm, khe không nhạy ≥ 3 mm; ô kích hoạt chức năng an toàn phải lớn hơn rõ; màn chính xác cao được phép nhỏ hơn | R-NAV-04 mới: ≥ 70 px, khe ≥ 14 px. Lưới 5.4 dựng lại, đã kiểm ngân sách: vùng vẽ đồ thị 710×460, bằng v27 trong 0,2 %. Dải trạng thái chỉ hiển thị. D19 |
| S-02 | R-MOD-06, R-SEM-06, C.4, C.6 #4 | Khoá ô ± gas/gió/trống/chân không chung theo `W40015`, trong khi `W40015` chỉ là nguồn **gas** | E2: `Modbus_Master.h:663-665` chỉ ghi `naviSourceGAS`. `Program.h:1845-1908`: từ START tới nạp, gas = tự động ở cả hai chế độ, trống/gió không đổi. `Program.h:1933-1947`: tới bước nạp mới đặt cả ba | EN ISO 9241-110 (đúng kỳ vọng, kiểm soát được) | R-MOD-06 tách từng cơ cấu: gas theo `W40015`; trống/gió chỉ khoá khi firmware báo nguồn riêng (FW-02). C.6 thêm kịch bản #13 |
| S-03 | R-MOD-07, C.5 | Macro nền ghi `W40001 = 0` mỗi khi AUTO mà `W40119 ≠ 1`, không xét mẻ đang chạy. Rev 2 giữ hành vi này và áp ra mọi màn | E2: macro v27 (C.3). Firmware hạ `W40119` về 0 khi ô chọn không hợp lệ (`Program.h:474-482`) hoặc nạp lỗi/không có file (`:691, :802, :815-818`). START = 0 lúc `progStep ≥ 1` là huỷ mẻ; gas còn cháy nếu `autoOff` = 0 (`:2316-2351`) | EN ISO 12100 (hành vi ngoài ý muốn); EN ISO 9241-110 | Macro nền chỉ tính khoá, không ghi `W40001`. Điều kiện "AUTO chưa nạp hồ sơ" kiểm lúc bấm START. FW-02 chặn đổi ô hồ sơ giữa mẻ. D18 |
| S-04 | R-MOD-04, T-MODE (a) | Khoá đổi chế độ viết là dùng B2/B3. B2 do firmware ghi; B3 là khoá START theo cửa xả, không phải "đang có mẻ" | Máy thật đang chạy firmware 02/10 có chiều khoá ngược: rảnh B2 = 1, đang rang B2 = 0. Bản sửa 03/10 chưa nạp (bộ nhớ `project_ban_giao_otl30_0210`) | Chỉ thị Máy Phụ lục I §1.2.2 | Coil riêng do macro HMI tính từ `W40001`; mọi phần tử ghi `W40023` dùng chung. D18. Ma trận tương thích (S-13) |
| S-05 | Thiếu yêu cầu | HMI không có cách nào biết board ngừng gửi: số đo đứng hình mà không báo | E2: HMI là Modbus slave. Mọi lệnh ghi xuống HMI đều có điều kiện "khác giá trị cũ" (`Modbus_Master.h:683-688, 755-891`). Chỉ có nhịp tim cho app PC (`PC_Link_Map.h:28`). Riêng lúc đồng hồ rang chạy, giây rang đổi mỗi giây (`:783-785`) | EN ISO 9241-110 (tự mô tả); hồ sơ Codex 04: FAT 3 và SAT-12 đòi thử mất truyền thông | R-SEM-07, thử T-HB (AP0), ca kiểm P20, nhịp tim trong FW-02 |

### 2.2 Vừa

| Mã | Chỗ trong hồ sơ | Vấn đề | Bằng chứng / chuẩn | Sửa ở Rev 3 |
|---|---|---|---|---|
| S-06 | Thiếu | Chưa phân tích panel khởi động lại hoặc mất truyền thông giữa mẻ. Firmware áp mọi thay đổi đọc được từ HMI: panel bật lại với thanh ghi về mặc định thì START = 0 → huỷ mẻ, chế độ về rang thường; trong lúc mất HMI thì gas bị cắt | E2: `Modbus_Master.h:28-66, 550-552, 671-679`; `Program.h:2319`. Chưa kiểm W40001/W40023 có nhớ qua tắt/bật không (E0). EN ISO 14118; EN 60204-1 §7.5 | R-SAF-05, P19, C.6 #9, rủi ro F13, FW-02 mục 4 |
| S-07 | C.3, C.5 | Nút START/STOP là một phần tử khoá bằng B3, mà `B3 = (cửa xả đang mở)`. Cửa xả mở là không bấm được, kể cả để dừng. Ở chế độ tự động có vòng mẻ, START vẫn = 1 trong lúc xả | E2: macro v27 (C.3); `Program.h:2263-2313`. Chỉ thị Máy Phụ lục I §1.2.4.1: lệnh dừng ưu tiên hơn lệnh chạy | R-SAF-04: B3 chỉ chặn chiều bật. C.6 #12. D18 |
| S-08 | Mục 8 | 29 trên 58 yêu cầu chưa được gán ca kiểm P-xx (toàn bộ R-CUS, R-SAF, R-ALM; phần lớn R-NAV, R-TXT) | Đếm cột "Yêu cầu" của P01–P18. V-Modell, VDI 2519: truy vết yêu cầu ↔ kiểm | Bảng truy vết 8.1; thêm P19–P24 |
| S-09 | Mục 9 | Dẫn FMEA AIAG-VDA nhưng xếp hạng bằng RPN. Sổ tay AIAG-VDA 2019 dùng mức ưu tiên hành động AP (H/M/L). Thiếu rủi ro cho S-01, S-03, S-05, S-06, S-18 | Bảng AP ghi theo trí nhớ của Claude — phải đối chiếu sổ tay trước khi đưa vào hồ sơ gửi khách | Thêm cột AP; thêm F13–F17 |
| S-10 | Thiếu | Chưa có yêu cầu "hộp xác nhận, bàn phím số, popup không che BT/ET/đồng hồ mẻ" và chưa xét bàn tay che số | VDI/VDE 3850 Blatt 3:2015 §6.5 (thông tin quan trọng không bị cửa sổ hoặc bàn tay che; chú ý thuận tay trái/phải) | R-NAV-07, thử T-KPD (AP0), P23 |
| S-11 | D2 ↔ D15 | D2 phương án (a) đẩy "thử với thợ" sang v28.1, trong khi D15 đưa yêu cầu B5 của khách vào v28 và đóng nó bằng P17 (người mới nhận đúng) | EN ISO 9241-210: phải đánh giá thiết kế với người dùng | D2: v28 = lõi + P14 + P17 |
| S-12 | D7, R-QA-03 | Hỏi có thêm tiếng Đức không — sai đích. Luật EU đòi thông tin và cảnh báo trên máy bằng ngôn ngữ do nước thành viên nơi dùng máy quy định. Khách hiện có ở Ba Lan | Chỉ thị Máy Phụ lục I §1.7.1 (dẫn theo trí nhớ; ngôn ngữ cụ thể phải xác nhận với khách/nhà nhập khẩu) | D7; T-FONT thêm ký tự Ba Lan; R-QA-03 |
| S-13 | Mốc gốc; thiếu ma trận | v28 phụ thuộc hành vi firmware (chiều B2, mã 413–421, `$M53`) nhưng không ghi firmware tối thiểu. 5 file firmware dùng làm bằng chứng chưa có mã băm (`MachineStatus.h`, `Config.h`, `Preheat.h`, `IOConfig.h`, `PC_Link_Map.h`). Danh sách file chưa commit thiếu `Config.h` | `git status`; mốc gốc Rev 2 | R-QA-05, P22, ma trận 7.2, mốc gốc Rev 3 |
| S-14 | AP6, AP7 | Chưa nối với kế hoạch FAT/SAT/phát hành/hoàn tác của Codex (hồ sơ 04). AP7 thiếu: gói phát hành đồng bộ có SHA-256, hoàn tác theo bộ, trang manual đổi theo màn mới, cập nhật đánh giá rủi ro, tờ hướng dẫn cho thợ | Hồ sơ Codex 04 §9, §10, §15–§19 ("rollback giao diện phải khớp register semantics") | Mục 7.1; AP7 bổ sung đầu ra |
| S-15 | F1, G5 | Hiệu năng panel thật chỉ đo ở G5, sau khi đã dựng xong mọi màn. Nếu panel chậm thì làm lại từ AP2 | Rủi ro F1 | Gói AP0-P thử sớm trên panel (D20) |
| S-16 | R-ALM-03 | Sau khi sửa bộ lọc, mã 413–421 lên được HMI, nhưng chưa có yêu cầu bảo đảm HMI có chữ EN/VI cho từng mã firmware phát ra | EN 62682 | R-ALM-04, P21 |
| S-17 | Token `brand` (5.2) | Cho phép đỏ thương hiệu làm vạch nhấn tiêu đề trên màn vận hành → đỏ không còn một nghĩa duy nhất | EN 60073; EN 60204-1 Bảng 4 | D1: đỏ thương hiệu chỉ ở logo và màn 1 |
| S-18 | D17 | Tham số bảo vệ (ngưỡng báo cháy, thời gian chờ lửa, giới hạn nhiệt…) ai cũng sửa được; v28 chỉ ghi chú | Chỉ thị Máy Phụ lục I §1.2.1 (lỗi thao tác không được dẫn tới tình huống nguy hiểm) | Kiểm kê nhóm "bảo vệ" ở AP0b; rủi ro F16; gói quyền sau v28 làm nhóm này trước |

### 2.3 Nhẹ

| Mã | Chỗ | Vấn đề | Sửa |
|---|---|---|---|
| S-19 | 00 §3.1 TK2 | Còn dẫn EN 746-2, trong khi KE-HOACH §3 đã đổi sang EN ISO 13577-2 (đã tra: thay từ 09/2024) | Cập nhật TK2 |
| S-20 | R-TXT-01 ↔ bảng 5.3 | R-TXT-01 ghi thời gian rang ≥ cỡ 48; bảng 5.3 ghi đồng hồ mẻ cỡ 32 | Chốt: BT/ET 48, đồng hồ mẻ 32 |
| S-21 | Mục 2 | Cột đích ghi "số trung tính", trái R-COL-05 của Rev 2 (BT/ET giữ màu kênh) | Sửa cột đích |
| S-22 | Mục 0; 00 §5, §6 | "8 gói, 6 cổng", "AP1 làm trước" chưa cập nhật theo Rev 2; AP6 và G5 còn ghi "P01–P15"; G3 hai cột lệch nhau | Sửa |
| S-23 | Mục 3 | Số điều khoản EN 60204-1 dẫn theo bản 2018 (DIN 2019-06), còn bảng phiên bản ghi 2026-06 (đã tra: bản 2026-06 có thật). Thiếu §10.3.3: nhấp nháy còn dùng cho "lệnh khác trạng thái thực" | Ghi chú phiên bản; R-COL-07 thêm §10.3.3 |
| S-24 | R-TXT | Chưa quy ước dấu thập phân (chữ trong hồ sơ dùng dấu phẩy; phần tử số của Delta nhiều khả năng dùng dấu chấm) | R-TXT-04; xác nhận ở T-FONT |
| S-25 | G5 | "Thao tác đeo găng" chưa có tiêu chí đạt | P14: 20 lần chạm mỗi ô dock, 0 lần nhầm |
| S-26 | R-TXT-01 | Ngoại lệ chữ trục cỡ 12 (dưới mức 16′ của EN ISO 9241-303) chưa lập thành biên bản lệch chuẩn | ABW-01 |

**UI/UX Pro Max** (tra ngày 04/10): skill khuyên ô chạm 44 px, khe 8 px — đó là chuẩn điện thoại. Theo quy tắc TK1 (chuẩn máy thắng), lấy 15 mm / 3 mm. Skill xác nhận hai điểm khác: giá trị hiện tại phải là số lớn; điểm bất thường đánh dấu bằng hình + chữ.

---

## 3. Sổ quyết định — đã chốt

Chủ máy uỷ quyền cho Claude quyết (L11). Chủ máy đổi được bất kỳ quyết định nào trước cổng liên quan; sau cổng thì qua ĐNTĐ. **Quyết định không thay cho lệnh "làm".**

| # | Quyết định | Lý do |
|---|---|---|
| D1 | "Đang chạy" = xanh lá. Đỏ chỉ cho lỗi/nguy hiểm và lệnh dừng. Đỏ thương hiệu chỉ ở logo và màn 1, không nằm trong vùng trạng thái hay vùng lệnh | EN 60204-1 §10.2.1, §10.3.2 Bảng 4; EN 60073: mỗi màu một nghĩa (S-17) |
| D2 | v28 = mức lõi **cộng** thử với người (P14 thợ rang, P17 người mới). Chỉ phần hợp lý hoá cảnh báo (AP4b) sang v28.1 | EN ISO 9241-210; gỡ mâu thuẫn với D15 (S-11) |
| D3 | Dock lệnh máy cố định ở thanh dưới. Không dùng ngăn kéo | Nạp/Xả dùng mỗi mẻ, phải luôn thấy; cùng chức năng cùng vị trí (VDI/VDE 3850) |
| D4 | (a) Xoá màn 3 ngay ở v28, sau khi kiểm 0 tham chiếu; lùi phiên bản bằng v27. (b) Khoá "AUTO chưa nạp hồ sơ" áp mọi màn, kiểm lúc bấm START. (c) Đảo/Làm nguội hiện ở cả hai chế độ; chỉ khoá kèm lý do nếu T-MODE cho thấy firmware tự động ghi đè | (a) Màn không đường vào là mã chết, còn macro START lỗi. (b) Vá lỗ hổng C.3. (c) Thao tác khay nguội không thuộc chương trình rang |
| D5 | Cảnh báo theo EN 62682 (AP4b) để v28.1. Trong v28 vẫn bắt buộc R-ALM-04: mọi mã firmware đều có chữ | Tách phần an toàn tối thiểu khỏi phần hợp lý hoá (S-16) |
| D6 | Đồ thị nâng cao (AP5) làm sau v28 | Cần sửa firmware |
| D7 | **Không làm tiếng Đức.** Khe 0 = EN, khe 1 = VI. Khe 3 dành cho ngôn ngữ nước dùng máy (khách hiện tại: tiếng Ba Lan), dịch khi giao bản v28 cho khách, do người dịch có chuyên môn và khách soát. v28 kiểm font đủ ký tự Ba Lan | Chỉ thị Máy Phụ lục I §1.7.1 (S-12). "Chuẩn Đức" là chuẩn kỹ thuật, không phải tiếng Đức |
| D8 | Nền `#DADDE1`, thẻ trắng. Kiểm chói trên panel thật ở G0-P/G5 | Chữ tối trên nền sáng đọc tốt trong xưởng sáng (EN ISO 9241-303) |
| D9 | Đóng — gộp vào D13. Khoảng cách thiết kế: 0,5 m khi thao tác, 1,5 m khi đứng nạp/xả; AP0b hỏi thợ để xác nhận | — |
| D10 | (1) Nhấp nháy cùng một màu, 1–2 lần/giây. (2) Vùng vẽ đồ thị giữ bằng v27 (±1 %); chỉ nhỏ hơn nếu thợ xác nhận cần sửa ngưỡng DE/FCs giữa mẻ. (3) Giữ chữ trục cỡ 12, lập biên bản lệch chuẩn ABW-01. (4) Nghĩa nhãn tra firmware ở AP0b | EN 60204-1 §10.3.3; EN 60073; chủ máy đã chê đồ thị nhỏ đi ở v27 |
| D11 | Mở gói **FW-02** (đi cùng v28): từ chối đổi chế độ giữa mẻ · nhịp tim board → HMI · báo nguồn trống/gió riêng · xử lý panel khởi động lại · chặn đổi ô hồ sơ giữa mẻ. Thiết kế chi tiết viết sau AP0b | S-02, S-03, S-05, S-06 |
| D12 | Ngữ nghĩa trước: AP0b → G0b → AP1 | Theo Codex; rủi ro F11 |
| D13 | BT, ET cỡ **48** đậm. Nếu T-FONT hoặc mockup cho thấy số cỡ 48 không vừa ô với lề 8 px: giữ BT cỡ 48 trong ô rộng hơn và hạ ET xuống cỡ 40 — không hạ BT. Đồng hồ mẻ cỡ 32 | EN ISO 9241-303: ở 1,5 m, cỡ 48 cho 17,0′ (đạt mức tối thiểu 16′); cỡ 40 chỉ 14,2′; cỡ 28 chỉ 9,9′. Cỡ nhỏ nhất đạt ngưỡng là 46 |
| D14 | Dải trạng thái gọn 40 px, chỉ hiển thị, đặt ở góc trên phải — cùng vị trí trên mọi màn. Màn vận hành không có header ngang toàn màn | Giữ đủ thông tin bắt buộc (chế độ, cảnh báo) mà đồ thị không mất chiều cao |
| D15 | Vào v28: B5, B6, B7, B10; B8 nếu T-CURSOR đạt; B4 phần hiển thị (chức năng theo FW-01); Q01 phần giải thích quyền điều khiển. B9 theo AP5 | Chỉ nhận phần làm được ở HMI và kiểm được |
| D16 | Mở gói **FW-01** (khẩn, độc lập với v28): cho mã 413–421 lên HMI · công tắc `$M53` · đưa bản sửa chiều khoá 03/10 vào bản phát hành · `enDebug = 0` · commit mốc gốc. **Ưu tiên cao nhất** | Mã 413 "báo cháy" không lên màn hình (F-01); rủi ro F12 mức H |
| D17 | v28 chỉ ghi chú "Cần quyền dịch vụ" và kiểm kê tham số nhóm bảo vệ (AP0b). Áp quyền thật là gói riêng sau v28, làm nhóm bảo vệ trước | Phân quyền là đổi chức năng; hệ mật khẩu cấp 2/3 hiện còn dở |
| D18 (mới) | Ba luật macro: (1) macro nền không bao giờ tự ghi `W40001` — không tự tắt mẻ đang chạy; (2) nút dừng mẻ luôn bấm được khi mẻ đang chạy; (3) khoá đổi chế độ bằng coil riêng tính từ `W40001`, không dùng B2/B3. AP0b xác minh firmware không có lý do buộc giữ hành vi cũ; nếu có thì lập ĐNTĐ | S-03, S-04, S-07. Đây là thay đổi hành vi so với v27 |
| D19 (mới) | Ô chạm ≥ 70 × 70 px, khe ≥ 14 px trên màn vận hành và mọi hộp lệnh máy. Không dùng nút tròn. Màn cài đặt/dịch vụ được ngoại lệ ≥ 56 px, khe ≥ 10 px, mỗi màn một biên bản ABW. Không nơi nào dưới 44 px | S-01. Chuẩn cho phép nhỏ hơn với màn chính xác cao, nên ngoại lệ phải ghi lý do |
| D20 (mới) | Thử sớm trên panel thật (AP0-P) sau G0, trước AP2. Cần lệnh riêng và một panel không đang chạy sản xuất, hoặc sao lưu rồi khôi phục | S-15: lùi rủi ro hiệu năng về sớm |

---

## 4. Còn mở — cần người hoặc thiết bị thật

Các việc sau không quyết được trên giấy; đã có chỗ trong kế hoạch:

- Thợ có sửa ngưỡng DE/FCs giữa mẻ không, và đứng đọc số từ bao xa (AP0b §7).
- Cỡ 48 có vừa ô không (T-FONT, mockup G1); đọc được từ 1,5 m không (P14).
- Người mới nhận đúng nút/trạng thái ≥ 90 % (P17).
- Hiệu năng, sọc màu, độ chói trên panel thật (AP0-P, G5).
- Khách Ba Lan cần ngôn ngữ nào trên màn hình (hỏi khi giao).
- Firmware có lý do buộc khoá nút dừng khi cửa xả mở, hoặc buộc tắt START khi hồ sơ mất hiệu lực hay không (AP0b).
- Bảng AP của FMEA phải đối chiếu sổ tay AIAG-VDA trước khi gửi khách.

---

## 5. Thay đổi Rev 2 → Rev 3

| File | Thay đổi |
|---|---|
| `KE-HOACH-v28.md` | Tóm tắt; chuẩn (thêm EN ISO 9241-410, 9241-210, §10.3.3, §1.2.4.1, §1.7.1); sửa R-MOD-01/04/06/07, R-SEM-06, R-COL-01/07, R-TXT-01/04, R-NAV-01/04, R-QA-03; thêm R-SEM-07, R-NAV-07, R-SAF-04, R-SAF-05, R-ALM-04, R-QA-05 (58 → 64 yêu cầu); lưới 5.4 mới; gói AP0-P, FW-01, FW-02; mục 7.1 nối hồ sơ Codex 04; ma trận tương thích 7.2; P19–P24; bảng truy vết 8.1; FMEA có cột AP và F13–F17; sổ quyết định D1–D20 |
| `00_HO-SO-CHUAN-BI.md` | L11–L12; TK2, TK3, TK6, TK10; sổ quyết định đã chốt; AP0 15 thử nghiệm; AP0-P; AP0b thêm 6 việc; AP6 P01–P24; AP7; tiêu chí cổng; mốc gốc; việc treo |
| `PHU-LUC-C_che-do-rang-man-chung.md` | C.2 nguồn theo giai đoạn; C.3 thêm 3 lỗ hổng; C.4 nút chế độ và ô ±; C.5 macro mới; C.6 13 kịch bản; C.7 chia FW-01/FW-02 |
| `trang-thai.json` | rev 3; quyết định đã chốt; gói và cổng mới; phát hiện S-01…S-26 |
| `NHAT-KY.md` | Phiên 04/10; lịch sử Rev 3; mốc gốc Rev 3 |
| `PHU-LUC-A`, `PHU-LUC-B`, `PHU-LUC-D` | Không đổi |

---

## 6. Nguồn tra cứu (04/10/2026)

Đã mở nguồn:

- Kích thước ô chạm, khe, che khuất, phản hồi chạm — bảng kiểm công thái học máy, mục 9.2.1, dẫn VDI/VDE 3850 Blatt 3:2015 §6.2, §6.4, §6.5 và DIN EN ISO 9241-410:2012 J.2.2.1, J.2.2.2: <https://resources-eu-prd.wk-onega.com/docmedia/attach/WKDE-LTR-DOCS-PHC/ccc_1900_checkliste31.pdf>
- VDI/VDE 3850 Blatt 3, bản 2015-11: <https://www.dinmedia.de/en/technical-rule/vdi-vde-3850-blatt-3/234798122>
- DIN EN 60204-1 (VDE 0113-1):2026-06: <https://www.vde-verlag.de/p/normen/din-en-60204-1-vde-0113-1-2026-06/0100955-DE-PR> · <https://www.fv-eit-bw.de/news/detailansicht/din-en-60204-1-vde-0113-1-aktualisierte-anforderungen-fuer-die-elektrische-maschinenausruestung.html>
- DIN EN 746-2 → DIN EN ISO 13577-2 (09/2024): <https://www.schlager-gmbh.de/en/din-en-746-2-becomes-din-en-iso-13577-2/>

Dẫn theo trí nhớ, chưa mở nguồn — phải đối chiếu trước khi đưa vào hồ sơ gửi khách: Chỉ thị Máy Phụ lục I §1.2.1, §1.2.4.1, §1.7.1; EN 60204-1 §7.5, §10.3.3; bảng AP của AIAG-VDA 2019; EN ISO 9241-210; EN ISO 14118.

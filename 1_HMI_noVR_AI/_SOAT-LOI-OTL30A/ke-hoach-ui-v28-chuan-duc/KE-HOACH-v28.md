# Kế hoạch nâng cấp giao diện HMI OTL-30A v27 → v28 — theo chuẩn Đức

| | |
|---|---|
| **Trạng thái** | **Rev 9 (05/10/2026) — vòng sửa cổng G3: ĐNTĐ-29…37 (lệnh L29).** Rev 8 (05/10/2026) — rút lại kết luận PH-58; bộ đo HMIApp chịu hai chế độ vẽ; cổng G2 duyệt có điều kiện (lệnh L25). Rev 7 (05/10/2026) — ĐNTĐ-20 (không nhấp nháy, kể cả cảnh báo chưa xác nhận) và bộ gác sau review G2 lần 2, lệnh L24. Rev 6 (05/10/2026) — áp 5 đề nghị thay đổi ĐNTĐ-15…19 do chủ máy quyết ở lệnh L22; cổng G2 đang chờ Codex review lại ([trả lời Codex](bao-cao/G2_tra-loi-Codex_2026-10-05.md)).** Rev 5 — cổng G1 đạt (04/10/2026): chốt thiết kế AP1 ([báo cáo G1](bao-cao/G1_thiet-ke.md)) và áp 5 đề nghị thay đổi ĐNTĐ-10…14. Rev 4 áp ĐNTĐ-01…09 sau thử khả thi AP0 ([báo cáo G0](bao-cao/G0_kha-thi.md)). Rev 3 đã soát lại 26 điểm theo [biên bản soát](SOAT-KE-HOACH-Rev2.md); 20 quyết định D1–D20 đã chốt và được chủ máy duyệt. Chưa sửa file `.dpa` thật nào. Chỉ thi công khi chủ máy ra lệnh "làm <gói>". |
| Ngày lập | 03/10/2026 · Rev 3: 04/10/2026 · Rev 4: 04/10/2026 · Rev 5: 04/10/2026 · Rev 6: 05/10/2026 · Rev 7: 05/10/2026 · Rev 8: 05/10/2026 · Rev 9: 05/10/2026 |
| Vai trò | Lập: Claude · Soát độc lập (đề nghị): Codex · Duyệt: Thành |
| Nguồn đã đọc | Nguồn chức năng `OTL-30A-AI-1002-v26.dpa` (SHA-256 `7351ef51786ad029…`) · hiện trạng giao diện `OTL-30A-AI-1002-v27.dpa` (SHA-256 `801db5371e62a714…`) · firmware nhánh `feat/roast-lab-datasource` (`include/Modbus_Master.h`, `Program.h`, `AnalogConfig.h`, `Define.h`, `PC_Link.h`) · runtime `HMIApp.exe` DIAScreen 1.8 dòng 100 (SHA-256 `b13ad61ead3f9fec…`) · 49 ảnh tham chiếu `F:\Kho-anh\images-giao diện 30kg hiện đại` |
| Phụ lục | [A — Phân tích giao diện tham chiếu của Sáng](PHU-LUC-A_phan-tich-giao-dien-Sang.md) · [B — Năng lực Delta ở cấp binary và runtime](PHU-LUC-B_nang-luc-Delta-binary.md) · [C — Nguyên lý chế độ rang trong firmware và màn vận hành chung](PHU-LUC-C_che-do-rang-man-chung.md) · [D — Ý kiến Codex và cách tiếp nhận](PHU-LUC-D_y-kien-Codex.md) · [Biên bản soát Rev 2 + sổ quyết định](SOAT-KE-HOACH-Rev2.md) |
| Công cụ thiết kế | Skill **UI/UX Pro Max**, bắt buộc ở mọi bước thiết kế (lệnh chủ máy 03/10/2026) |

---

## 0. Tóm tắt điều hành

1. **v27 trông "thô" hơn bản của Sáng vì cài đặt, không phải vì Delta yếu.** Đo trên ảnh runtime:
   - chữ và số chỉ có **2 màu** (không khử răng cưa);
   - góc thẻ là bậc thang.

   Nguyên nhân là cả 225 khung thẻ đặt `antialiasing=0`, cả 393 chữ tĩnh đặt `SmoothFont=0`, và cấp project đặt `ElementSmoothFont=0`. Đã biên dịch thử bằng DIAScreen rồi chạy trên HMIApp thật: bật lên thì chữ/số đạt 17–46 màu, góc thẻ từ 4 lên 22 màu ([Phụ lục B](PHU-LUC-B_nang-luc-Delta-binary.md)).
2. **Số quan trọng quá nhỏ.** BT/ET đang ở cỡ 24 (chữ cao 3,7 mm), chỉ đạt ngưỡng đọc 16′ của EN ISO 9241-303 trong vòng 0,8 m. Đích: cỡ 48, đọc được tới 1,6 m.
3. **Bản của Sáng là Siemens WinCC Unified 1280×800, không phải Delta.** Trong 51 kỹ thuật giao diện của bản đó:

   | Delta làm được | Số kỹ thuật |
   |---|---|
   | Ngay bằng phần tử gốc, đã chứng minh | **34** |
   | Có sẵn trong binary, chưa chạy thử | **2** |
   | Làm bằng cách khác (ảnh, macro) | **8** |
   | Không làm được | **7** |

   Số liệu sau thử khả thi AP0 (Rev 4; trước AP0 là 31 / 10 / 7 / 3). Bảy kỹ thuật không làm được: xuất Excel, hiệu ứng trượt/chuyển cảnh, nền mờ kiểu kính, nền mờ sau popup, đường nền hồ sơ trên đồ thị hiện tại, chú thích mốc chạy theo đường, bật/tắt từng đường trong chú giải. Bốn mục sau đã có cách thay trong v28 hoặc nằm ngoài v28 ([báo cáo G0](bao-cao/G0_kha-thi.md) mục 4).
4. **Đối chiếu chuẩn Đức lộ ra 5 điểm phải sửa** (có cả trong bộ màu đã duyệt lẫn trong bản của Sáng):
   - "ON = đỏ" trái EN 60204-1 §10.2.1/§10.3.2 và EN 60073, vì đỏ có nghĩa là nguy hiểm/khẩn cấp.
   - Nhiều cặp chữ/nền thấp hơn 4,5:1. Bản Sáng: chữ "KẾT THÚC MẺ" 2,31:1, dòng trạng thái đỏ trên header 1,47:1.
   - Cảnh báo không phân mức ưu tiên (EN 62682).
   - Có chỗ truyền thông tin chỉ bằng màu (EN 60073).
   - **Nút MANUAL/AUTO trên màn 2 không có khoá liên động**: đang rang vẫn đổi chế độ được, và firmware đổi `progStatus` ngay lập tức.
5. **Quy tắc mới của chủ máy: một màn vận hành chung cho rang thường và rang tự động.** Firmware chỉ có một trình tự mẻ; chế độ chỉ đổi người cầm gas/gió/trống. Kế hoạch:
   - gộp màn 2 và 3;
   - nút chế độ chỉ ghi W40023;
   - khác biệt hiển thị/khoá lấy từ trạng thái firmware báo về ([Phụ lục C](PHU-LUC-C_che-do-rang-man-chung.md)).
6. **11 gói việc, 8 cổng duyệt** (G0, G0-P, G0b, G1–G5) và 2 gói firmware tách riêng (FW-01 khẩn, FW-02 đi cùng v28). Thứ tự: AP0 song song AP0b → AP1 → AP2 → AP3 → AP4 → AP6 → AP7. Không đụng file thật cho tới khi qua G1.
7. **20 quyết định đã chốt** (mục 10). Chủ máy uỷ quyền cho Claude quyết ("quyết giùm luôn đi") rồi duyệt ("bắt tay vào sửa đi, duyệt") ngày 04/10/2026. Quyết định không thay cho lệnh "làm".
8. **Rev 2 — đã tham khảo Codex** ([Phụ lục D](PHU-LUC-D_y-kien-Codex.md)). Codex phản biện bản phân tích đầu của Claude và đã lập hồ sơ phản hồi khách Ba Lan. Những điểm tiếp nhận:
   - đổi thứ tự: **ngữ nghĩa trước, hình thức sau** (thêm gói AP0b);
   - nhóm yêu cầu R-SEM: nghĩa thật của nút dừng; lệnh khác phản hồi; mỗi số có tên, đơn vị, nguồn, quyền sửa;
   - đưa yêu cầu khách Ba Lan B5, B6, B7, B10 vào v28;
   - giữ màu kênh cho số BT/ET, với điều kiện đạt 4,5:1;
   - giữ ô ngưỡng DE/FCs tại chỗ;
   - header gọn;
   - thang bằng chứng E0–E5;
   - cập nhật phiên bản chuẩn.

   Claude đã tự kiểm lại các phát hiện firmware của Codex: **F-01** — bộ lọc `MachineStatus.h` chặn mã 413 "BÁO CHÁY", 414, 417 và các mã khác; **F-03** — công tắc `$M53` vô tác dụng do cờ ở `Config.h:610`.
9. **Rev 3 — soát lại theo chuẩn Đức** ([biên bản](SOAT-KE-HOACH-Rev2.md)): 26 điểm, trong đó 5 điểm nặng đã sửa trong bản này:
   - ô chạm nâng lên ≥ 15 mm, khe ≥ 3 mm theo VDI/VDE 3850 Blatt 3 (R-NAV-04, lưới 5.4);
   - ô ± khoá theo từng cơ cấu, không dùng nguồn gas để khoá trống/gió (R-MOD-06);
   - macro nền không còn tự tắt mẻ đang chạy (R-MOD-07);
   - khoá đổi chế độ bằng coil riêng, không phụ thuộc chiều khoá của firmware (R-MOD-04);
   - thêm yêu cầu báo "mất kết nối board" (R-SEM-07).

   **v28 chỉ phát hành được khi firmware đã có gói FW-01** (mục 7.2).

10. **Rev 4 — sau thử khả thi AP0** ([báo cáo G0](bao-cao/G0_kha-thi.md)): 15 thử nghiệm, cổng G0 đạt 04/10/2026, 9 đề nghị thay đổi ĐNTĐ-01…09 đã duyệt và áp vào bản này:
    - bỏ nét đứt, icon SVG gốc, nền mờ sau hộp xác nhận, nhãn mốc chạy theo đường, chú giải bấm được;
    - đường nền hồ sơ (yêu cầu khách B9) không làm được trên đồ thị hiện tại — AP5 phải thử riêng phương án đồ thị X-Y trước khi nhận lời với khách;
    - font Arial hoặc Noto Sans; cỡ chữ lớn chỉ có 40 / 48 / 64 / 72 / 96;
    - thêm ba việc làm bằng HMI, không chờ firmware: báo mất nhịp board giữa nạp và xả (AP3), giữ cảnh báo nghiêm trọng tới khi xác nhận (R-ALM-05, AP4), con trỏ đồ thị (R-CUS-B8).

    Các quyết định D13, D18 và D4 giữ nguyên: thử nghiệm xác nhận làm được như đã quyết.

11. **Rev 5 — sau thiết kế AP1** ([báo cáo G1](bao-cao/G1_thiet-ke.md)): cổng G0b đạt (lệnh L17), cổng G1 đạt 04/10/2026 (lệnh L18); 5 đề nghị thay đổi đã duyệt và áp vào bản này:
    - ngưỡng DE/FCs chạm được ngay trên màn vận hành: hàng mốc cao 70 px, phần tử đồ thị 710×422, nhỏ hơn v27 8,4 % (ĐNTĐ-10, lệch D10 đã duyệt); ô nhập nhiệt nạp chuyển sang màn hồ sơ (ĐNTĐ-11);
    - nhãn nguồn gió, trống khi máy chạy theo hồ sơ ghi "Hồ sơ" / "Profile" (ĐNTĐ-12);
    - icon ô lệnh máy cỡ 24; tiêu chí phủ mực icon thay bằng soát độ đậm đều (ĐNTĐ-13);
    - hai ngoại lệ lề chữ của R-QA-04 (ĐNTĐ-14); ba biên bản lệch chuẩn: ABW-01 mở rộng, ABW-02, ABW-03;
    - thang chữ đã quét đủ (T-FONT4): cỡ 18 chỉ dùng kiểu đậm; Arial Narrow chỉ cho chuỗi Latin-1 (PH-37, PH-38).

    Thiết kế đóng băng: mã băm ở `NHAT-KY.md` mục "Mốc thiết kế G1"; quy cách ở `thiet-ke\STYLEGUIDE.md`.

12. **Rev 6 — sau khi dựng thư viện AP2 và review G2** ([báo cáo G2](bao-cao/G2_review-codex.md), [trả lời Codex](bao-cao/G2_tra-loi-Codex_2026-10-05.md)): chủ máy quyết 5 đề nghị ở lệnh L22 (05/10/2026). Chỗ nào bản này khác chi tiết của mockup G1 thì bản này thắng; mockup và `STYLEGUIDE.md` giữ nguyên mã băm G1.
    - **ĐNTĐ-15, phương án A — chữ tĩnh vẽ lúc chạy.** Chữ tĩnh 10.6 đặt `UseBMPText=0`; khử răng cưa nhờ `ElementSmoothFont=1` (R-TXT-02 viết lại). Lý do đo ở AP2: ảnh chữ kiểu thường chỉ 2 màu, rộng hơn mockup 7–10 %, Arial Narrow vô hiệu. Còn nợ: kiểm dấu tiếng Việt và Arial Narrow của chữ vẽ lúc chạy trên panel thật (AP0-P).
    - **ĐNTĐ-16, phương án B — nút chế độ ẩn biển cấm của Delta.** Biển cấm thật 38 × 38 px đè lên dòng lý do (3 px) và nhãn chế độ (1 px). Nút chế độ màn vận hành khoá bằng coil B12 nhưng không hiện biển cấm Delta; thay bằng icon khoá 24 px ở giữa nút (đèn đọc cùng coil) và dòng lý do "Đang có mẻ". ~~Nút START giữ biển cấm Delta (nhãn nằm sát, không lấn).~~ Rev 9 (ĐNTĐ-29): START cũng ẩn biển cấm Delta — biển cấm đè nhãn và bị lớp che dòng hậu quả cắt (PH-71); thay bằng icon khoá 24 px + dòng lý do. Nút "Switch to AUTO" ở màn 1 giữ biển cấm Delta.
    - **ĐNTĐ-17 — duyệt 5 chỗ bản dựng khác mockup G1:** thẻ số con trỏ không có icon con trỏ; dòng "Thực" có ô số căn phải; dòng hậu quả của START đặt theo chữ dài nhất; tốc độ trống thực hiện số nguyên (bỏ ngoại lệ 5 px của ĐNTĐ-14); ô cài gas khi khoá không hiện biển cấm (biển cấm ở hai nút ±).
    - **ĐNTĐ-18, phương án A — gộp nút nhãn đôi theo nút icon.** Năm nút nhãn của màn 2 không cùng chức năng với nút icon (PH-51). Sau khi gộp: quạt làm nguội và cào trộn luôn theo khoá B6 (hết lối bấm vòng qua nút nhãn); nút Cài đặt giữ `SetLowSecurity = 1`; lệnh gas giữ `Order = 1`. Danh sách cho phép: DOCK-01b, 01c, 01d, DOCK-02.
    - **ĐNTĐ-19, phương án A — không dùng nhấp nháy của Delta.** `Twinkles` là đảo màu (nền trắng thành đen, viền xanh thành tím) nên trái R-COL-07; (PH-57). ~~Màn có ảnh chữ mượt cùng một phần tử `Twinkles` còn bị vẽ nhoè (PH-58).~~ Rev 8: câu này rút lại — "nhoè" là một trong hai chế độ vẽ của HMIApp, không do `Twinkles` (PH-59, PH-68); lý do đảo màu vẫn đủ cho quyết định. 15 phần tử của v26 đang mang `Twinkles = 1` được đưa về 0 khi dựng lại (mục COL-07); trạng thái hiện bằng mặt nút, màu và chữ.
    - Bộ gác sau review G2: so mọi khoá (mặc định chặn), macro kiểm theo đặc tả C.5 trên toàn bảng chân trị, xoá phải có điều kiện máy kiểm được. Công cụ `dpa_writer._rebuild_screen` đã sửa để giữ mục `[AuxKeyElement]` (PH-52).
13. **Rev 7 — sau review G2 lần 2** (Claude review thay Codex, lệnh L23; [báo cáo](bao-cao/G2_review-lan2_Claude_2026-10-05.md)), chủ máy quyết ở lệnh L24 (05/10/2026):
    - **ĐNTĐ-20, phương án A — v28 không nhấp nháy ở bất cứ đâu, kể cả cảnh báo chưa xác nhận.** Cảnh báo chưa xác nhận phân biệt với đã xác nhận bằng biểu tượng mức ưu tiên tô đặc + chữ "Chưa xác nhận" / "Unacknowledged"; đã xác nhận: biểu tượng viền rỗng. Sửa R-ALM-01, ca kiểm P10, quyết định D10 (các chỗ Rev 6 bỏ sót — PH-66). Lệch so với thông lệ EN 62682 (dùng nhấp nháy) được bù bằng chữ; ghi ở R-ALM-01.
    - Bộ gác thêm phần C — giao diện mang nghĩa (PH-60 … PH-64): nhãn của nút / ô nhập phải thuộc chức năng của nó (`thiet-ke\nhan-chuc-nang.json`), nút tăng / giảm không mang dấu ngược và không dùng chung ảnh mặt, phần tử có tác động nằm trong màn, ≥ 20 px, không chồng phần tử có tác động khác, phần tử hiển thị mới chỉ đọc địa chỉ đã khai, trùng nPartsID là lỗi, và `--phat-hanh` đòi 7 mục `bat_buoc` (R-MOD-04, R-MOD-06, R-MOD-07, R-COL-07). Khi cổng G2 đạt, mã băm thư viện AP2 và hai danh sách vào mốc gốc (PH-65).
14. **Rev 8 — lệnh L25 (05/10/2026):**
    - **PH-58 rút lại (PH-68).** HMIApp có hai chế độ vẽ, chọn theo từng phiên: S — nét ngang 1 px rơi đúng một hàng; X — nét ngang và mép chữ lệch nửa điểm theo chiều dọc. Ảnh "nhoè" của PH-58 chỉ là ảnh chế độ X. Đây là đặc điểm của bộ mô phỏng (E3); chế độ của panel thật kiểm ở AP0-P.
    - **Bộ đo HMIApp (`test_v28.py chay`) chịu được hai chế độ (PH-59):** xếp chế độ từng phiên bằng nét ngang của khung đồ thị (`thu-nghiem\AP2\che_do_ve.py`); chỉ so ảnh thật với ảnh đối chứng cùng chế độ — lệch thì chụp lại phiên đối chứng, tối đa 3 lần, số lần ghi vào kết quả; ở chế độ X lề dọc tối thiểu tính 1 px thay cho 2 px (lệch nửa điểm), lề ngang không đổi.
    - **Bản phát hành tự kiểm kiểu mọi màn có thay đổi (PH-67):** `ui_guard2 --phat-hanh` đưa mọi màn có byte thay đổi, kể cả chỉ đổi màu, vào phần B — kiểu (bắt chữ trùng màu nền). Hai chỗ hở còn lại của luật nghĩa — nhãn đặt ngoài hộp nút, đèn đọc địa chỉ có sẵn nhưng sai nghĩa — là giới hạn đã biết, bù bằng soát ảnh P10.
    - **Cổng G2 duyệt có điều kiện:** đạt khi bộ đo đã sửa và hai lượt `test_v28.py het` liền nhau đều đạt; khi đó mã băm thư viện AP2 và hai danh sách vào mốc gốc, B0 kiểm (PH-65).
15. **Rev 9 — lệnh L29 (05/10/2026), vòng sửa cổng G3 (Q5):** cổng G3 chưa đóng; chủ máy duyệt phương án A của ĐNTĐ-29…35 và phương án đề nghị của ĐNTĐ-36, ĐNTĐ-37.
    - **ĐNTĐ-29 — lý do khoá START.** START giữ khoá B3 của v26 nhưng ẩn biển cấm Delta; icon khoá 24 px ở giữa nút (đèn đọc B3) và dòng lý do ở chỗ dòng hậu quả (trống khi rảnh): "Chưa nạp hồ sơ" (coil B15) hoặc "Cửa xả đang mở" (B16). Macro nền tính B15, B16 với B3 = B15 hoặc B16.
    - **ĐNTĐ-30 + ĐNTĐ-34 — lý do khoá Tay đảo / Quạt làm nguội (B6, firmware ghi).** Dưới dock chỉ còn 8 px nên không đặt "dưới hai ô" được: khi B6 = 1 một dải chung che phần nhãn của hai ô, ghi "Bộ điều khiển đang khoá" / "Locked by controller"; ẩn biển cấm Delta của hai ô. Lý do chi tiết chờ FW-02. Luật che của bộ gác (PH-61) miễn đúng một trường hợp: đèn đọc CHÍNH coil khoá của nút, State 0 trong suốt.
    - **ĐNTĐ-31 + ĐNTĐ-36 — góc bo.** Đo trên HMIApp: `antialiasing` / `EnableCustomRadius` không làm khung có viền bo được (ảnh T1 của AP0 cũng vuông); khung không viền thì bo, mượt. `Kit.khoi` dựng khung có viền thành hai lớp; ngưỡng P06 theo bán kính (bo 8 ≥ 10 màu, bo 6 ≥ 8).
    - **ĐNTĐ-37 (PH-81)** — đồ thị 9.1 vẽ hộp vuông kín (viền + nền) nên trùng hộp thẻ thì phủ mất góc bo: đồ thị lùi 3 px mỗi phía trong thẻ nền, viền đồ thị lấy màu thẻ.
    - **ĐNTĐ-32 — bàn phím số** trên 6 ô nhập màn 2: khung (110, 100)–(620, 463) + `TitleHeight` 34 (thanh tiêu đề cộng thêm dưới khung, tổng tới y 497) — trong vùng đồ thị, không che BT, ET, đồng hồ mẻ, chế độ. Các màn AP4 đặt ở AP4.
    - **ĐNTĐ-33 — chỗ trống thiết kế:** (a) "Hồ sơ lỗi" ở dòng 1 ô hồ sơ khi đang có mẻ tự động và W40119 ≠ 1 (B17); (b) "Mẻ x/y" chờ FW-02; (c) chấm mốc TP (B18 = W40070 ≠ 0) và Xả (B19 = W40083 ≠ 0); (d) đồ thị một thang; (e) theo ĐNTĐ-35; (f) huy hiệu cảnh báo ở AP4.
    - **ĐNTĐ-35** — nhãn "Áp hút" dùng Arial Narrow đậm (chuỗi Latin-1, như "Vacuum"); khe tới chữ nguồn "Hồ sơ" 12 px (K5).
    - Năm coil B15…B19 chỉ để hiển thị; firmware đọc B1–B20 nhưng chỉ dùng coil 1–6 (`Define.h:918-923`).

---

## 1. Mục tiêu và phạm vi

### 1.1 Mục tiêu

Giao diện vận hành máy rang mà:

- đọc được số quan trọng từ chỗ đứng vận hành — kiểm bằng góc nhìn theo EN ISO 9241-303;
- mã màu và mã hình theo EN 60204-1 / EN 60073: mỗi màu một nghĩa cố định, không dùng màu đơn độc;
- **một màn vận hành cho cả hai chế độ**, chế độ luôn hiển thị, không đổi chế độ được giữa mẻ;
- một họ icon, một thang chữ, một lưới cho mọi màn; chữ và hình khử răng cưa;
- không đổi chức năng, ngoại trừ các điểm gộp màn đã liệt kê và được duyệt (mục 4.1).

### 1.2 Trong phạm vi

- 22 màn nguồn → bản `v28` còn **21 màn** (màn 3 xoá sau khi gộp — D4). Dựng lại bằng chuỗi script `_script\ui_*.py` từ **nguồn chức năng v26** (`OTL-30A-AI-1002-v26.dpa`, SHA-256 `7351ef51786ad029…`), không sửa tay. Đây cũng là chuỗi đã sinh ra v27 (`ui_g1` + `ui_g2` đợt A–E); v27 chỉ dùng làm mốc so sánh hiện trạng.
- Bộ token, thang chữ, lưới, bộ icon, thư viện thành phần (`_script\ui_*.py`).
- Gộp màn 2/3: thay đổi chức năng HMI **có kiểm soát** (macro nền, macro START, nút chế độ, nút điều hướng).
- Tài liệu: styleguide, biên bản thử, `v28_THAY-DOI.md`, cập nhật skill `dopsoft-dpa`.

### 1.3 Ngoài phạm vi — cần lệnh riêng

- Sửa firmware. Tách thành hai gói riêng, mỗi gói cần lệnh riêng: **FW-01** (khẩn — D16) và **FW-02** (đi cùng v28 — D11); nội dung ở mục 7.2. AP5 (đồ thị nâng cao) vẫn để sau v28.
- Nạp panel thật, nạp board thật.
- Nội dung câu cảnh báo (nguồn nằm ở firmware/alarm list): chỉ làm trong AP4b nếu chủ máy chọn.
- HMI WinCC của Sáng.

### 1.4 Nguyên tắc làm

- Thiết kế qua UI/UX Pro Max. Khi gợi ý của skill xung đột chuẩn máy công nghiệp thì **chuẩn máy thắng**, và ghi rõ lý do.
- **Một nguồn toạ độ/token** sinh cả mockup lẫn `.dpa` (cách đã làm khớp 56/56 khung ở màn 1 v19).
- Mỗi lần dựng lại đều đi từ nguồn v26, không chồng lên bản đã sửa. `ui_guard` (so v26 với bản ra) phải 0 vi phạm, ngoài **danh sách đổi chức năng đã duyệt** (R-MOD), khai báo trước trong bộ gác v2.
- Mọi con số trong bộ tài liệu này sinh từ script trong `script\`, chạy lại được (mục 11).

---

## 2. Hiện trạng đo được

Chi tiết và cách đo: Phụ lục A, Phụ lục B. Cột "Sáng" là số đo trên 1280×800; số trong ngoặc là quy về 1024×600 theo hệ số ×0,78.

| Hạng mục | v27 (ảnh runtime HMIApp) | Sáng (WinCC) | Đích v28 |
|---|---|---|---|
| Khử răng cưa chữ/số | **Không** (2 màu/vùng chữ) | Có (ClearType) | Có — ≥ 10 màu/vùng chữ |
| Góc thẻ | Bo 3–10 px, răng cưa (4 màu ở góc) | Bo ~6 px, mịn | Bo 8 px, mịn |
| Số BT/ET | Cỡ 24 → chữ cao 3,7 mm | ~56 px (≈ 44) | **Cỡ 48** → 7,4 mm, đọc 16′ tới 1,6 m |
| Nhãn | Cỡ 14 → 14,9′ ở 0,5 m (dưới 16′) | ~15 (≈ 12) | ≥ cỡ 16 → 17′ ở 0,5 m |
| Icon | 31–84 px; nét 1–8 px lẫn lộn; đen đặc; phủ mực 0,20–0,33; 3 họ | 22–28 px; nét 1–2 px; xám; phủ mực 0,09–0,21; 1 họ + icon thiết bị | 24/28/40 px, nét 2 px, 1 họ |
| Chữ chính | #141414 (15,8:1); nhãn #4A4F55 (7,1:1) | Một màu xám #5A656B cho cả nhãn lẫn số (6,0:1) | Số #1B1F24 (16,6:1), nhãn #474D55 (8,5:1) |
| Màu gắn vào con số | BT #0000FF, ET #FF0000 (3,44:1), trống xanh lá, gas #FF0080 (3,77:1) | Số trung tính; màu chỉ ở đường đồ thị | BT/ET giữ màu kênh tông đậm đạt ≥ 4,5:1 (R-COL-05); các số khác trung tính |
| Nền / thẻ | #C9CCD0 / #ECEEEF, viền #6E7378 1–2 px | #F5F6F8 / #FFFFFF, viền #E1E3E6 1 px | Đề xuất #DADDE1 / #FFFFFF (D8) |
| Dải đầu trang | Không có | Có, 62 px (≈ 48) | Dải trạng thái 40 px ở góc trên phải, chỉ hiển thị (D14) |
| Điều hướng và lệnh máy | Chung 1 hàng 10 nút 91×88, cùng kiểu | Tách: 4 tab trái / 3 tác vụ phải / lệnh máy trong ngăn kéo | Tách vùng + khác hình dạng; dock cố định (D3); ô chạm ≥ 15 mm (R-NAV-04) |
| Chế độ rang | 2 màn (2 = MANUAL, 3 = AUTO); nút chế độ màn 2 không khoá giữa mẻ | Chế độ ghi trên header | **1 màn**; chế độ trên dải trạng thái; khoá đổi giữa mẻ |
| Đồ thị | 768×426 (71 % cao); nền xám chuyển sắc; không chú thích mốc | 46 % cao; nền trắng; có chú thích mốc + đường nền | Phần tử đồ thị 710×422, nhỏ hơn v27 8,4 % vì hàng mốc cao 70 px để ngưỡng chạm được (lưới 5.4; Rev 5, ĐNTĐ-10); nền trắng; lưới nhạt; mốc ở hàng mốc cố định; đường nền chỉ có nếu AP5 đổi sang đồ thị X-Y (Rev 4) |
| Cảnh báo | Bảng 11.1, chưa phân mức | Tô đỏ cả hàng, không phân mức (2,6:1) | v28: đủ chữ cho mọi mã firmware (R-ALM-04). 3 mức theo EN 62682 ở v28.1 (D5) |

---

## 3. Cơ sở chuẩn

| Chuẩn | Điều khoản dùng | Áp vào HMI này | Tính chất |
|---|---|---|---|
| Chỉ thị Máy 2006/42/EC; từ **20/01/2027** thay bằng Quy định (EU) 2023/1230 | Phụ lục I §1.2.1 (lỗi thao tác); §1.2.2 (thiết bị điều khiển); §1.2.4.1 (dừng bình thường); §1.7.1, §1.7.1.1 (thông tin, thiết bị hiển thị, ngôn ngữ) | Nút rõ ràng, nhận biết được, có ký hiệu. Nút nhiều chức năng phải hiển thị rõ tác dụng và có xác nhận khi cần. **Lệnh dừng ưu tiên hơn lệnh chạy** (R-SAF-04). Thông tin "rõ ràng, dễ hiểu, không quá tải". Màn hiển thị "dễ hiểu, dễ dùng". **Thông tin và cảnh báo bằng chữ theo ngôn ngữ do nước dùng máy quy định** (D7). | Bắt buộc với máy bán vào EU |
| EN 60204-1 (IEC 60204-1) | §7.5 (mất và có lại nguồn); §10.2.1 màu nút bấm; §10.3 đèn và màn hiển thị, Bảng 4; §10.3.3 nhấp nháy | Đỏ = khẩn cấp/nguy hiểm · vàng = bất thường · xanh dương = bắt buộc thao tác · xanh lá = bình thường · trắng/xám/đen = trung tính. Nút START/ON **không được đỏ**. Nút bật/tắt luân phiên dùng trắng/xám/đen. Nhấp nháy dùng cho: thu hút chú ý, yêu cầu thao tác ngay, lệnh khác trạng thái thực, đang chuyển trạng thái. Có lại nguồn không được tự khởi động lại. | Bắt buộc với nút/đèn. Áp dụng tương ứng cho phần tử trên màn hình (§10.3 bao gồm màn hiển thị) |
| EN 60073 (IEC 60073) | Nguyên tắc mã hoá | Không truyền nghĩa chỉ bằng màu; thêm hình, chữ hoặc vị trí. Nhấp nháy dùng để thu hút chú ý. | Viện dẫn từ EN 60204-1 |
| EN 61310-1 | Tín hiệu nhìn, nghe | Thứ bậc tín hiệu, nhấp nháy, âm báo | Tham chiếu |
| EN ISO 9241-110 | 7 nguyên tắc tương tác | Phù hợp nhiệm vụ · tự mô tả · đúng kỳ vọng · dễ học · kiểm soát được · chịu lỗi thao tác · gắn kết người dùng | Chuẩn công thái học (khuyến nghị) |
| EN ISO 9241-112 / -125 | Trình bày thông tin; trình bày trực quan | Dễ phát hiện, không phân tâm, phân biệt được, súc tích, nhất quán; màu, tương phản, cỡ chữ | Khuyến nghị |
| EN ISO 9241-303 | Yêu cầu màn hình điện tử | Chữ cao tối thiểu **16′** góc nhìn, nên **20′–22′** | Dùng làm tiêu chí đo (mục 5.3) |
| VDI/VDE 3850 Blatt 1:2014, Blatt 2:2017, **Blatt 3:2015** | Blatt 1 §5.1.4 (phần tử không dùng được phải đánh dấu) · Blatt 2 §9.6 (cùng chức năng cùng vị trí) · **Blatt 3 §6.2 (kích thước và khe ô chạm), §6.4 (phản hồi ngay khi chạm), §6.5 (không che thông tin quan trọng)** | Ô chạm > 15 × 15 mm (ô tròn > 20 mm), khe không nhạy ≥ 3 mm → R-NAV-04. Phản hồi nhìn/nghe ngay khi chạm → R-NAV-05. Cửa sổ và bàn tay không che số quan trọng → R-NAV-07. | Hướng dẫn kỹ thuật Đức — **dùng làm tiêu chí đo** (Rev 3) |
| DIN EN ISO 9241-410:2012 | Phụ lục J.2.2.1, J.2.2.2 (màn cảm ứng) | Cùng số đo ô chạm và khe với VDI/VDE 3850 Blatt 3 | Tiêu chí đo (Rev 3) |
| EN ISO 9241-210 | Thiết kế lấy người dùng làm trung tâm | Phải đánh giá thiết kế với người vận hành thật → P14, P17 thuộc v28 (D2) | Khuyến nghị (Rev 3) |
| VDI 3699 Blatt 3 / 4 / 5 | Sơ đồ quy trình / đồ thị / thông báo | Sơ đồ máy, đồ thị rang, cảnh báo | Hướng dẫn kỹ thuật Đức |
| EN 62682 (IEC 62682) | Quản lý cảnh báo | Ít mức ưu tiên; trạng thái chưa/đã xác nhận; câu cảnh báo nêu nguyên nhân – hậu quả – cách xử lý | Khuyến nghị |
| ISO 3864-2, EN ISO 7010 | Nhãn và ký hiệu cảnh báo | Câu 3 phần (nguy hiểm → hậu quả → cách tránh) như manual đã duyệt; tam giác vàng-đen | Thống nhất với manual |
| EN ISO 13850, EN ISO 13849-1, EN ISO 13577-2 (thay EN 746-2) | Dừng khẩn cấp; an toàn chức năng; hệ đốt | **HMI không phải chức năng an toàn.** Không nút nào trên màn hình mang hình thức dừng khẩn cấp. Giám sát lửa nằm ở bộ điều khiển đốt. | Ranh giới bắt buộc |
| EN ISO 12100; EN ISO 14118 | Đánh giá rủi ro; ngăn khởi động bất ngờ | Lời nhắc trên màn không thay biện pháp thiết kế. Khôi phục điện/truyền thông không được tự phát lại lệnh mở cửa đang treo. | Cơ sở đánh giá rủi ro (Rev 2, theo Codex) |
| NAMUR NE 107 | Trạng thái thiết bị | 4 trạng thái (hỏng / kiểm tra chức năng / ngoài thông số / cần bảo trì) cho màn bảo trì sau này | Tuỳ chọn |
| VDI 2519 Blatt 1, V-Modell XT, FMEA (AIAG-VDA 2019) | Quy trình | Lasten-/Pflichtenheft, cổng nghiệm thu, truy vết yêu cầu ↔ ca kiểm (mục 8.1), phân tích rủi ro xếp ưu tiên bằng **AP (H/M/L)** thay cho RPN | Khung quy trình của tài liệu này |
| Thước đối chiếu (không bắt buộc) | WCAG 2.2 AA (qua EN 301 549); ISA-101.01 | 4,5:1 cho chữ thường; 3:1 cho chữ lớn và viền phần tử thao tác. HMI nền xám, màu chỉ cho bất thường. | Thước đo tương phản |

**Phiên bản chuẩn:** Claude đã tự tra 3 mục ngày 04/10/2026 (nguồn ở [biên bản soát §6](SOAT-KE-HOACH-Rev2.md)): DIN EN 60204-1 (VDE 0113-1):2026-06 có thật; DIN EN ISO 13577-2 thay DIN EN 746-2 từ 09/2024; VDI/VDE 3850 Blatt 3 bản hiện hành là 2015-11. Các dòng còn lại theo Codex (dẫn DIN Media / EUR-Lex), Claude chưa tự tra. **Số điều khoản EN 60204-1 trong tài liệu này dẫn theo bản 2018 (DIN 2019-06)**; khi lập hồ sơ CE phải đối chiếu lại với bản áp dụng.

| Chuẩn | Phiên bản |
|---|---|
| DIN EN 60204-1 | 2026-06 (thay 2019-06) |
| DIN EN ISO 13849-1 | 2023-12 |
| DIN EN ISO 9241-110 | 2020-10 |
| DIN EN IEC 62682 | 2023-12 |
| DIN EN ISO 13850 | 2016-05 |
| DIN EN ISO 14118 | 2018-07 |
| DIN EN ISO 12100 | 2011-03 |
| DIN EN ISO 13577-2 | 2024-09 (thay DIN EN 746-2:2011-02) |
| VDI/VDE 3850 Blatt 3 | 2015-11 |
| DIN EN ISO 9241-410 | 2012 |

Phải kiểm lại phiên bản được áp dụng hài hoà vào ngày đưa máy ra thị trường khi lập hồ sơ CE. Hồ sơ này không phải chứng nhận.

---

## 4. Bảng yêu cầu (Pflichtenheft)

Cách kiểm: **I** soát · **A** phân tích/đo bằng script · **T** chạy thử trên mô phỏng HMIApp (có board ảo khi cần) · **D** trình diễn cho chủ máy.

### 4.1 Chế độ rang và màn vận hành chung

Quy tắc chủ máy 03/10/2026; nguyên lý ở Phụ lục C.

| Mã | Yêu cầu | Căn cứ | Tiêu chí nghiệm thu | Kiểm |
|---|---|---|---|---|
| R-MOD-01 | Một màn vận hành duy nhất (SID 2) cho rang thường và rang tự động. Màn 3 không còn đường vào và **bị xoá khỏi v28** (D4); lùi phiên bản bằng v27. | Quy tắc chủ máy; ISO 9241-110 (đúng kỳ vọng, nhất quán) | `dpa_screen_refs(3)` = 0 tham chiếu trước khi xoá; sau khi xoá lint điều hướng treo = 0; chạm thử mọi đường vào | A, T |
| R-MOD-02 | Nút chế độ chỉ ghi `W40023` (0/1). Không mở màn khác. Phản hồi tại chỗ (chip chế độ đổi, popup 17/18 giữ nguyên). | `Modbus_Master.h:671-679` | Chạm → đọc lại `W40023` và `progStatus` trên board ảo | T |
| R-MOD-03 | Chế độ hiện thường trực trên dải trạng thái (góc trên phải) bằng chữ + ký hiệu + hình dạng chip, không chỉ bằng màu: "RANG THƯỜNG" / "RANG TỰ ĐỘNG". | EN 60073; ISO 9241-110 tự mô tả | Ảnh runtime ở cả 2 giá trị W40023, EN và VI | T |
| R-MOD-04 | **Khoá đổi chế độ khi đang có mẻ** (`W40001` = 1), có dấu khoá và lý do bằng chữ (Rev 6, ĐNTĐ-16: nút chế độ màn vận hành hiện icon khoá 24 px đọc cùng coil, không hiện biển cấm 38 px của Delta vì nó đè chữ; nút ở màn 1 giữ biển cấm Delta). Nguồn khoá là **coil riêng do macro HMI tính từ `W40001`** — không dùng B2 (do firmware ghi; chiều khoá phụ thuộc bản firmware) và không dùng B3 (khoá theo cửa xả). Mọi phần tử ghi `W40023` (màn 1 phần tử 35, nút chế độ màn 2) dùng chung coil này. Khoá này không ảnh hưởng tới dừng khẩn cấp phần cứng. (Rev 3, S-04, D18) | Chỉ thị Máy §1.2.2; ISO 9241-110 chịu lỗi; phát hiện F-05 | `W40001` = 1 → chạm nút chế độ thì `W40023` không đổi, trên cả firmware 02/10 lẫn firmware đã sửa chiều khoá | T |
| R-MOD-05 | Phần tử phụ thuộc chế độ dùng **trạng thái** (bit B5/B8 = AUTO; nguồn điều khiển `W40015`), không dùng số màn. | Nguyên lý firmware | Soát `InterLockVar`/`VisibleVar` toàn màn 2 | A |
| R-MOD-06 | Ô ± khoá **theo từng cơ cấu**, không dùng chung một thanh ghi. **Gas:** khoá (biển cấm + nhãn "TỰ ĐỘNG") khi `W40015` = 2, mở khi = 0 (Rev 6, ĐNTĐ-17: biển cấm ở hai nút ±; ô cài cũng khoá nhưng không hiện biển cấm để khỏi đè số cài). **Trống, gió, chân không:** `W40015` chỉ là nguồn gas nên **không được dùng để khoá** ba ô này; chỉ khoá khi firmware báo nguồn riêng (FW-02). Trước FW-02: để mở, và ghi nguồn bằng chữ theo quy tắc AP0b lập từ mã. Giá trị thực (%) luôn hiện cạnh giá trị cài. (Rev 3, S-02) | `AnalogConfig.h:313-374`; `Program.h:1845-1947`; `Modbus_Master.h:663-665` | Ma trận nguồn 0/1/2 × 2 chế độ × 3 giai đoạn (trước nạp · đang rang · sau xả): trước nạp, ô ± trống/gió vẫn chỉnh được | T |
| R-MOD-07 | Viết lại logic khoá START theo **chế độ + `W40119`** thay cho số màn (`W40022 == 2`). (1) **Macro nền chỉ tính khoá, không bao giờ ghi `W40001`** — không tự tắt mẻ đang chạy khi `W40119` về 0. (2) Điều kiện "AUTO mà hồ sơ chưa nạp thành công" kiểm **lúc bấm START** (macro nút START từ chối bật) và giữ khoá B3 khi chưa có mẻ. (3) Áp ở mọi màn. Khác v27 ở điểm (1) — đã duyệt (D18). (Rev 3, S-03) | Macro nền v27 dòng 7–30; `Program.h:474-482, 691, 802, 815-818, 2316-2351` | Kịch bản C.6 #3 và #10 trên mô phỏng có board ảo | T |
| R-MOD-08 | Không đổi số các màn hồ sơ 6/12/13 (firmware đọc SD theo `SCRNUM`). | `Program.h:487` | `dpa_screens` | A |

### 4.1b Ngữ nghĩa lệnh, trạng thái và số liệu

Thêm ở Rev 2 theo Codex; Claude đã kiểm lại phần firmware.

| Mã | Yêu cầu | Căn cứ | Tiêu chí nghiệm thu | Kiểm |
|---|---|---|---|---|
| R-SEM-01 | Nút dừng/huỷ/kết thúc ghi **đúng tác dụng firmware**: huỷ chương trình chỉ cắt gas khi bật Auto-off (`autoOff_R`), rồi trả quyền gas/gió/trống về thủ công. Hộp xác nhận nêu hậu quả thật. Chưa chốt nghĩa thì chưa đổi nhãn. | `Program.h:2316-2351`; Chỉ thị Máy §1.2.2 | Bảng nghĩa lệnh có dẫn dòng mã; thử `autoOff` = 0 và 1 trên board ảo | A, T |
| R-SEM-02 | **Lệnh ≠ phản hồi.** Nút theo bit lệnh ghi "Lệnh bật / Lệnh mở". Chỉ ghi "Có lửa", "Đã mở", "Đã đóng" khi có tín hiệu phản hồi đã xác minh (lửa: `gasSignal`; cửa: hiện chưa có cảm biến). | `IOConfig.h` | Bảng lệnh/phản hồi; soát chữ mọi State | I |
| R-SEM-03 | Mỗi số trên màn có **tên, đơn vị, nguồn, quyền sửa**. Cặp giá trị dùng nhãn Thực tế · Cài đặt · Ngưỡng · Đã ghi nhận. %, Hz, Pa, rpm không dùng lẫn nhau. | Codex C6; hồ sơ Codex 02 §7 | Từ điển số liệu (AP0b) | I |
| R-SEM-04 | Phần tử bị khoá/làm mờ phải nêu **lý do bằng chữ**: chưa tới · không áp dụng · bị khoá · mất dữ liệu · cần quyền dịch vụ · firmware không hỗ trợ. | Codex C13; hồ sơ 03 UI-P-09 | Ma trận trạng thái | T |
| R-SEM-05 | Tiến trình chỉ dựng từ **trạng thái bền vững** do firmware báo (`progStep`, `coolStep`, `abStep`, loader). Tách luồng "Trong trống / Khay nguội / Tách đá". Không suy từ luồng mã `STT_W`. TP ước lượng phải khác TP phát hiện. | `MachineStatus.h` (hàng đợi 10, lọc mã); hồ sơ 02 §10 | Soát nguồn tín hiệu từng ô tiến trình | A |
| R-SEM-06 | **Quyền điều khiển từng cơ cấu** hiện bằng chữ ngay tại ô của cơ cấu đó: Gas (Thợ · PC · Hồ sơ + bù BT · Làm nóng), Gió (% · Áp hút), Trống. Nguồn gas lấy từ `W40015`. Nguồn trống/gió: trước FW-02 chỉ ghi khi quy tắc AP0b xác định chắc chắn, còn lại ghi "theo firmware" — không suy từ nguồn gas. **Không hiện "Điều khiển RoR"** (firmware không có vòng RoR đang chạy). (Rev 3, S-02) | `AnalogConfig.h:313-374`; `Program.h:1845-1947`; hồ sơ 02 §4, §9 | Soát; thử nguồn 0/1/2 ở 3 giai đoạn | T |
| R-SEM-07 | **Dữ liệu đứng hình phải lộ ra.** Khi board ngừng gửi (treo, đứt cáp, mất nguồn board), trong ≤ 3 s HMI phải báo "MẤT KẾT NỐI BOARD" và đánh dấu mọi số đo là không còn hiệu lực (làm mờ + chữ). Cần nhịp tim board → HMI (FW-02). Trước FW-02: dùng giây rang làm nhịp tạm khi đồng hồ rang đang chạy, và ghi rõ giới hạn trong ghi chú phát hành. (Rev 3, S-05) **Rev 4 (ĐNTĐ-07):** nhịp tạm làm bằng macro HMI so giây rang với giờ hệ thống (`GETSYSTEMTIME`), có hiệu lực từ nạp tới xả; T-HB đo cờ bật trong 2,06–3,09 s nên AP3 phải đo lại và chỉnh ngưỡng để ≤ 3 s. | `Modbus_Master.h:683-688, 755-891` (firmware chỉ ghi khi giá trị đổi); EN ISO 9241-110 tự mô tả; hồ sơ Codex 04 FAT 3, SAT-12 | Dừng board ảo → lớp báo hiện trong ≤ 3 s; chạy lại → tự hết | T |

### 4.2 Màu và mã hoá

| Mã | Yêu cầu | Căn cứ | Tiêu chí | Kiểm |
|---|---|---|---|---|
| R-COL-01 | Màu trạng thái theo Bảng 4: đỏ = lỗi/nguy hiểm/dừng · vàng = bất thường · xanh lá = đang chạy bình thường · xanh dương = cần thao tác · trắng/xám/đen = trung tính. **Không dùng đỏ cho "đang bật".** Đỏ thương hiệu chỉ ở logo và màn 1, không nằm trong vùng trạng thái hay vùng lệnh (Rev 3, D1). | EN 60204-1 §10.3.2; EN 60073 | Bảng ánh xạ trạng thái → màu; soát 100 % đèn/nút trạng thái | I, A |
| R-COL-02 | Mặt nút START/ON không đỏ. Nút bật/tắt luân phiên màu trung tính. Trạng thái hiện bằng đèn/viên màu + chữ trên nút. | EN 60204-1 §10.2.1 | Soát | I |
| R-COL-03 | Mỗi trạng thái có chữ hoặc ký hiệu khác hình đi kèm màu. | EN 60073; UI/UX Pro Max `color-not-only` | Ma trận State | I, T |
| R-COL-04 | Tương phản chữ thường ≥ 4,5:1; chữ lớn (≥ cỡ 24, hoặc ≥ 19 đậm) ≥ 3:1; viền phần tử thao tác ≥ 3:1 với nền. | ISO 9241-125; đối chiếu WCAG 1.4.3 / 1.4.11 | Script đo trên ảnh runtime, 100 % cặp | A |
| R-COL-05 | Số BT/ET **được mang màu kênh** để nối với đường đồ thị, với điều kiện có nhãn chữ và đạt ≥ 4,5:1 (dùng tông đậm, ví dụ đỏ `#C62828`, xanh `#1565C0`). Các số khác màu trung tính. (Rev 2, Codex C8) | EN 60073; Codex C8 | Đo tương phản | A |
| R-COL-06 | Đường đồ thị phân biệt được với người mù màu đỏ–lục bằng độ sáng và bề dày nét. DOP-110 không vẽ được nét đứt (T-DASH), nên không dựa vào kiểu nét. Đường nền, nếu có ở AP5, vẽ nét liền màu nhạt. (Rev 4, ĐNTĐ-01) | VDI 3699-4; UI/UX Pro Max `color-guidance` | Mô phỏng mù màu trên ảnh | A |
| R-COL-07 | Nhấp nháy chỉ dùng cho 4 việc: thu hút chú ý · yêu cầu thao tác ngay · **lệnh khác trạng thái thực** · đang chuyển trạng thái. Nhấp nháy cùng một màu (không đảo sang màu khác nghĩa như đỏ ↔ xanh lơ hiện nay), 1–2 lần/giây, không quá 3 lần/giây. (Rev 3: thêm §10.3.3, D10) **Rev 6 (ĐNTĐ-19): không dùng khoá `Twinkles` của Delta — nó đảo màu chứ không nhấp nháy cùng màu; v28 không có phần tử nhấp nháy, trạng thái hiện bằng mặt nút, màu và chữ. Muốn nhấp nháy cùng màu về sau phải lập đề nghị riêng (hai mặt ảnh + coil nhịp).** | EN 60204-1 §10.3.3; EN 60073; EN 61310-1; WCAG 2.3.1 | Đo trên runtime nhiều khung | T |

### 4.3 Chữ và số

| Mã | Yêu cầu | Căn cứ | Tiêu chí | Kiểm |
|---|---|---|---|---|
| R-TXT-01 | Cỡ chữ theo góc nhìn (bảng 5.3): nhãn/nút ≥ cỡ 16; **BT, ET cỡ 48 đậm**; BT không bao giờ dưới cỡ 46 — ngưỡng 16′ ở 1,5 m (cách xử lý khi số không vừa ô: D13); **đồng hồ mẻ cỡ 32**. Ngoại lệ duy nhất: chữ trục đồ thị cỡ 12 (giới hạn phần tử), ghi thành biên bản lệch chuẩn ABW-01 (Rev 5: gồm cả 3 chữ đơn vị trục, duyệt ở G1). (Rev 3, S-20, S-26) | EN ISO 9241-303 | Quét `FontSize` theo vai trò | A |
| R-TXT-02 | Khử răng cưa: `ElementSmoothFont=1` cấp project; **chữ tĩnh 10.6 vẽ lúc chạy (`UseBMPText=0`)** như số, ô nhập và nút — không dùng ảnh chữ `SmoothFont=1` (Rev 6, ĐNTĐ-15: ảnh chữ kiểu thường chỉ 2 màu, rộng hơn mockup 7–10 %, Arial Narrow vô hiệu, dải nền sơn theo `FgColor`). | Thử T2/T3 (Phụ lục B); AP2: `thu-nghiem\AP2\thi_nghiem_chu.py`, `_font.py`, `_rt.py` | ≥ 10 màu/vùng chữ; 0 ô nền lệch màu | A, T |
| R-TXT-03 | Thứ bậc: giá trị thực > giá trị cài > nhãn. Mỗi giá trị có nhãn riêng (Thực tế / Cài đặt / Ngưỡng / Đã ghi nhận) — **không dùng dạng "/ 215,0" không chú thích** (Rev 2, Codex C6). | ISO 9241-112; Codex C6 | Soát | I |
| R-TXT-04 | Nhãn EN/VI rõ nghĩa, đơn vị trong ngoặc; ô nhập ghi khoảng cho phép. Nghĩa thanh ghi tra nguồn, không đoán. **Một dấu thập phân thống nhất** cho phần tử số và chữ tĩnh trên cùng màn (xác nhận khả năng của phần tử số Delta ở T-FONT). (Rev 3, S-24) | Quy tắc chủ máy 01/10; ISO 80000-1 | Lint ngôn ngữ; bảng nguồn nhãn | A |
| R-TXT-05 | Chữ đậm thật ở mọi cỡ có trên panel (T-FONT, T-FONT4). **Cỡ 18 chỉ dùng kiểu đậm**: kiểu thường trông gần như đậm (PH-38); cần chữ thường thì dùng 16 hoặc 20. Arial Narrow chỉ cho chuỗi Latin-1: font trên máy dựng thiếu chữ có dấu tiếng Việt (PH-37). (Rev 5) | Luật đo v27; T-FONT4 | Ảnh runtime | T |

### 4.4 Hình và icon

| Mã | Yêu cầu | Căn cứ | Tiêu chí | Kiểm |
|---|---|---|---|---|
| R-SHP-01 | Thẻ bo 8 px, nút và giếng bo 6 px, `antialiasing=1`. Rev 9 (ĐNTĐ-36): runtime vẽ VUÔNG khung 10.2 có viền phần tử — khung có viền dựng hai lớp (lớp ngoài tô màu viền, lớp trong lùi 1 px, đều không viền). | Thử T1; T-L29…T-L29c (L29) | Đếm màu ở góc: bo 8 ≥ 10, bo 6 ≥ 8 | A |
| R-ICO-01 | Một họ icon nét: lưới 24, nét 2 px đầu tròn ở mọi cỡ, một màu mực. Cỡ 24 (thẻ, ô lệnh máy), 28 (điều hướng, nút ±), 40 (ô thiết bị lớn, nếu có). Icon thiết bị tự vẽ cùng nét. (Rev 5, ĐNTĐ-13) | UI/UX Pro Max `icon-style-consistent`; Sáng | Đo nét 2 ± 0,5 px bằng thước chuẩn; độ đậm đều — soát trên tờ tổng hợp (Rev 5: bỏ tiêu chí số phủ mực) | A |
| R-ICO-02 | Điều hướng và lệnh máy luôn có nhãn chữ đi kèm icon. | UI/UX Pro Max `nav-label-icon`; Chỉ thị Máy §1.2.2 | Soát | I |
| R-ICO-03 | Trạng thái thể hiện bằng nền ô/viền/đèn, không đổi hình icon giữa các State (trừ ngọn lửa tắt/cháy). | Nhất quán | So ảnh các State | T |

### 4.5 Điều hướng và lệnh máy

| Mã | Yêu cầu | Căn cứ | Tiêu chí | Kiểm |
|---|---|---|---|---|
| R-NAV-01 | Khung cố định trên mọi màn chính: **dải trạng thái 40 px ở góc trên phải** (chế độ + huy hiệu cảnh báo, chỉ hiển thị), thân màn, thanh dưới (điều hướng + lệnh máy). Cùng chức năng thì cùng vị trí trên mọi màn. (Rev 3, D14) | VDI/VDE 3850 Blatt 2 §9.6; ISO 9241-110 | Soát lưới | A |
| R-NAV-02 | Tách điều hướng và lệnh máy: khác vùng, khác hình dạng (tab viền ↔ ô lệnh có đèn), khe ≥ 16 px hoặc có vạch chia. | VDI/VDE 3850; UI/UX Pro Max `destructive-nav-separation`, `nav-hierarchy` | Soát | I |
| R-NAV-03 | Điều hướng cấp 1 tối đa 5 mục; mục đang mở được đánh dấu (nền + chữ đậm). | UI/UX Pro Max `bottom-nav-limit`, `nav-state-active` | Soát | I |
| R-NAV-04 | **Ô chạm ≥ 70 × 70 px (15,1 mm); khe không nhạy giữa hai ô chạm ≥ 14 px (3,0 mm)** trên màn vận hành và mọi hộp chứa lệnh máy. Không dùng nút tròn (chuẩn đòi > 20 mm = 93 px). Phần tử nhỏ hơn 70 px (dải trạng thái, ô mốc) chỉ hiển thị, không nhận chạm; giếng ngưỡng DE/FCs trong hàng mốc là ô chạm 70 × 70 (Rev 5, ĐNTĐ-10). Màn cài đặt/dịch vụ dày ô nhập được ngoại lệ ≥ 56 px (12,1 mm) và khe ≥ 10 px, mỗi màn một biên bản lệch chuẩn ABW; không nơi nào dưới 44 px. Ngoại lệ đã duyệt ở G1: ABW-02 (vùng chạm đồ thị cách giếng ngưỡng 8 px), ABW-03 (ô tên hồ sơ 44 px). (Rev 3, S-01, D19; Rev 5) | VDI/VDE 3850 Blatt 3:2015 §6.2; DIN EN ISO 9241-410:2012 J.2.2.1, J.2.2.2 | `dpa_exact_lint` X6 đặt ngưỡng 70/14 + thử đeo găng ở G5 | A, T |
| R-NAV-05 | Mặt nút đổi ngay khi nhấn (≤ 100 ms). | ISO 9241-110 | Quan sát mô phỏng; đo ở G5 | T |
| R-NAV-06 | **Lệnh xếp theo dòng vật liệu** (khách Ba Lan B7): Nạp → Mở cửa trống (Drop) → Mở cửa xả khay (Escape). Giữ nguyên W40007/W40008/W40009; ảnh và State đi cùng đúng nút. (Rev 2) | Hồ sơ Codex 03 REQ-04 | Chạm + đọc lại địa chỉ từng nút | T |
| R-NAV-07 | **Không che thông tin quan trọng.** Hộp xác nhận, bàn phím số và popup không phủ lên BT, ET, đồng hồ mẻ, chế độ và huy hiệu cảnh báo; nếu buộc phải phủ thì hộp đó lặp lại BT và đồng hồ mẻ. Ô ± đặt dưới khối BT/ET để bàn tay (trái hoặc phải) không che số đang đọc. (Rev 3, S-10) | VDI/VDE 3850 Blatt 3:2015 §6.5 | Chụp từng popup/bàn phím trên màn vận hành | T |

### 4.6 An toàn và xác nhận

| Mã | Yêu cầu | Căn cứ | Tiêu chí | Kiểm |
|---|---|---|---|---|
| R-SAF-01 | Không phần tử màn hình nào trông giống dừng khẩn cấp (đỏ trên nền vàng, hình nấm). "Kết thúc mẻ"/"Dừng" là dừng vận hành. | EN ISO 13850; EN 60204-1 | Soát | I |
| R-SAF-02 | Lệnh có hậu quả (xả, nạp, dừng mẻ, xoá hồ sơ, dò PID) **giữ nguyên** cơ chế xác nhận/giữ hiện có; chỉ đồng bộ hình thức. Hộp xác nhận: tiêu đề là câu hỏi → hậu quả → nút phụ bên trái, nút chính bên phải. | Chỉ thị Máy §1.2.2; ISO 9241-110 | Chạm thử; `ui_guard` | T |
| R-SAF-03 | Chữ cảnh báo/xác nhận viết 3 phần: tình trạng → hậu quả → cách xử lý (như manual đã duyệt). Nội dung lấy từ nguồn chứng minh, không đoán. | ISO 3864-2; EN 62682 | Soát chữ | I |
| R-SAF-04 | **Lệnh dừng mẻ luôn bấm được khi mẻ đang chạy.** Khoá B3 chỉ chặn chiều bật (`W40001` = 0); khi `W40001` = 1 nút START/STOP không bị khoá bởi trạng thái cửa xả. Ngoại lệ chỉ khi AP0b tìm ra lý do firmware buộc phải khoá — khi đó ghi lý do lên màn (R-SEM-04). (Rev 3, S-07, D18) | Chỉ thị Máy Phụ lục I §1.2.4.1; ISO 9241-110 kiểm soát được | C.6 #12 | T |
| R-SAF-05 | **Panel khởi động lại hoặc mất truyền thông giữa mẻ:** HMI không tự phát lại lệnh nào; không cơ cấu nào tự chạy lại; sau khi nối lại, trạng thái trên màn khớp firmware. Hành vi firmware khi thanh ghi HMI về mặc định (START, chế độ) phải được ghi lại và đánh giá; nếu không chấp nhận được thì đưa vào FW-02. (Rev 3, S-06) | EN ISO 14118; EN 60204-1 §7.5; `Modbus_Master.h:28-66, 550-552, 671-679`; hồ sơ Codex 04 FAT 3 | C.6 #9 trên mô phỏng; lặp lại trên máy ở FAT/SAT | T |

### 4.7 Đồ thị

| Mã | Yêu cầu | Căn cứ | Tiêu chí | Kiểm |
|---|---|---|---|---|
| R-CHT-01 | Nền trắng, lưới nhạt, trục có đơn vị, chú giải sát đồ thị, BT/ET nét đậm. | VDI 3699-4 | Ảnh runtime | T |
| R-CHT-02 | (Tuỳ chọn, AP5) Đường nền hồ sơ, chú thích mốc, dải pha rang. | Sáng; UI/UX Pro Max chart | Qua AP0 trước | T |

### 4.8 Cảnh báo (R-ALM-01/02: AP4b, v28.1 · R-ALM-03/04/05: v28)

| Mã | Yêu cầu | Căn cứ | Tiêu chí | Kiểm |
|---|---|---|---|---|
| R-ALM-01 | 3 mức ưu tiên, mỗi mức một ký hiệu khác hình. Không tô đỏ kín cả hàng. Cảnh báo chưa xác nhận: biểu tượng mức ưu tiên **tô đặc** + chữ "Chưa xác nhận" / "Unacknowledged"; đã xác nhận: biểu tượng viền rỗng, không chữ. **Không nhấp nháy** (Rev 7, ĐNTĐ-20: `Twinkles` của Delta là đảo màu — PH-57; EN 62682 dùng nhấp nháy, v28 bù bằng hình đặc/rỗng + chữ). | EN 62682 | Soát | I, T |
| R-ALM-02 | Huy hiệu số cảnh báo đang có trên dải trạng thái/điều hướng. | Sáng | Chạy thử | T |
| R-ALM-03 | **Phụ thuộc firmware F-01:** mã 413–421 (gồm 413 báo cháy) đang bị bộ lọc `MachineStatus.h` chặn. Thiết kế đèn/huy hiệu/thông báo cảnh báo chỉ hoàn tất sau khi firmware được sửa (gói riêng, D16). v28 ghi rõ giới hạn này. (Rev 2) | `MachineStatus.h`; Codex C4 | Phát từng mã ưu tiên trên board ảo | T |
| R-ALM-04 | **Mỗi mã firmware có thể phát đều có chữ EN và VI trên HMI.** Đối chiếu bằng script: danh sách mã trong `MachineStatus.h` và các chỗ gọi `setMachineStatus`/`reportModbusStatus` ↔ bảng chữ trạng thái/cảnh báo của HMI. (Rev 3, S-16, D5) | EN 62682; R-ALM-03 | 0 mã thiếu chữ | A |
| R-ALM-05 | **Cảnh báo nghiêm trọng đứng trên màn tới khi thợ xác nhận.** Macro HMI chốt mã nghiêm trọng; dòng cảnh báo của mã đó còn trong bảng "đang có" kể cả khi firmware đã gửi mã khác, và chỉ mất khi thợ bấm xác nhận. Không cần firmware. Danh sách mã nghiêm trọng chốt ở AP4 theo `sttIsCritical` của firmware (bản thử dùng mã ≥ 401). (Rev 4, ĐNTĐ-08, PH-05) | EN 62682; T-ALM (AP0) | Phát mã nghiêm trọng rồi mã thường: dòng nghiêm trọng còn đứng; bấm xác nhận thì mất | T |

### 4.9 Chức năng và chất lượng

| Mã | Yêu cầu | Căn cứ | Tiêu chí | Kiểm |
|---|---|---|---|---|
| R-FN-01 | 0 thay đổi chức năng ngoài danh sách được duyệt (R-MOD-01…08). | `ui_guard` | 0 vi phạm | A |
| R-FN-02 | Thời gian vẽ màn và cập nhật số trên **panel thật** không tệ hơn v27 quá 20 %. Đo baseline v27 trước. | Rủi ro F1 | Đo ở G0-P (nếu có lệnh) và G5 | T |
| R-QA-01 | DIAScreen biên dịch 0 lỗi, không sập khi đóng; `dpa_validate` ok; đóng gói lại trùng byte. | — | Log | A |
| R-QA-02 | `dpa_exact_lint` cả EN và VI: 0 lỗi X1–X10. | — | Log | A |
| R-QA-03 | Khe 0 = EN, khe 1 = VI, cùng phiên bản; nhãn mới đủ hai ngôn ngữ. Khe 3 để trống cho **ngôn ngữ nước dùng máy** (khách hiện tại: tiếng Ba Lan), dịch khi giao bản cho khách (D7). | Chỉ thị Máy Phụ lục I §1.7.1 | Lint ngôn ngữ | A |
| R-QA-04 | Mọi kết quả ghi **mức bằng chứng E0–E5** (Phụ lục D). Chữ cách biên khung ≥ 8 px ngang, ≥ 4 px dọc; ngoại lệ đã duyệt ở G1: mục điều hướng "Cảnh báo" khi đang mở 6 px, "Thực 48.5 rpm" 5 px nếu AP2 không hiện được số nguyên (Rev 5, ĐNTĐ-14). Kiểm chữ ở **mọi State**, không chỉ State 0 (giới hạn của `dpa_exact_lint`). (Rev 2) | Codex C16; hồ sơ 03 MEAS-005; reviewer Russell | Báo cáo + script (K12 của `thiet-ke\kiem_mockup.py`) | A |
| R-QA-05 | **Ma trận tương thích HMI ↔ firmware và gói phát hành đồng bộ.** Ghi phiên bản firmware tối thiểu cho v28 (mục 7.2); bản phát hành kèm danh sách file + SHA-256; hoàn tác theo bộ (HMI + firmware + tham số). (Rev 3, S-13, S-14) | Hồ sơ Codex 04 §16–§19 | P22 | I, T |

### 4.10 Yêu cầu khách hàng — Lastenheft (khách Ba Lan)

Thêm ở Rev 2. Nguồn và phân tích: [Phụ lục D.3](PHU-LUC-D_y-kien-Codex.md) và hồ sơ Codex `03_DacTa_HMI_Va_TuongTac.md`. Phạm vi theo D15 (đã quyết).

| Mã | Nhu cầu khách | Yêu cầu v28 | Trong v28? |
|---|---|---|---|
| R-CUS-B5 | Người mới không hiểu icon | R-ICO-02, R-SEM-02, R-COL-04; kiểm bằng P17 | Có |
| R-CUS-B6 | Tên cài đặt khó hiểu | R-TXT-04 + dòng trợ giúp "tác động khi tăng/giảm"; nhãn chưa rõ nghĩa để "chờ xác minh" | Có |
| R-CUS-B7 | Drop/Escape ngược thứ tự | R-NAV-06 | Có |
| R-CUS-B8 | Giá trị con trỏ đồ thị đè số | Con trỏ native của đồ thị (`EnableAnchorLine` + `ValueCopyAddr`) → thẻ số riêng; chừa 40 px trên cùng của phần tử đồ thị cho lớp phủ số gốc. T-CURSOR đạt ở AP0 (Rev 4, ĐNTĐ-09) | Có |
| R-CUS-B10 | Giới hạn thời gian khó hiểu | Tên "Thời gian mở cửa …", hiện dải min–max, trợ giúp hậu quả; không bỏ giới hạn | Có |
| R-CUS-B4 | Không tắt được tự xả khay | Ô "Chế độ xả khay" hiện trên màn vận hành; nếu firmware bỏ qua `$M53` thì ghi "Firmware không hỗ trợ" | Phần hiển thị: có. Chức năng: chờ firmware (F-03, D16) |
| R-CUS-B9 | Hồ sơ tham chiếu trên nền | Đường REF nét liền màu nhạt, căn tại Charge. Đồ thị 9.1 không vẽ được đường nền và không bật/tắt được kênh (T-CURVE): AP5 phải thay bằng đồ thị X-Y 8.2 và thử riêng trước khi nhận lời với khách (Rev 4, ĐNTĐ-01, ĐNTĐ-05) | Chờ AP5 (D6) |
| R-CUS-Q01 | Auto dùng gì, ai được chỉnh | R-SEM-06 + trang giải thích quyền điều khiển | Một phần |

---

## 5. Khái niệm thiết kế — qua UI/UX Pro Max (đã chốt ở G1, Rev 5)

### 5.1 UI/UX Pro Max đã chạy (03/10/2026) và cách dùng tiếp

| Lệnh | Kết quả | Dùng / không dùng |
|---|---|---|
| `--design-system "industrial HMI machine control panel touchscreen monitoring" --density 8` | Mẫu "Real-Time Monitoring". Bảng slate công nghiệp: primary `#334155`, secondary `#475569`, accent `#059669`, destructive `#DC2626`, nền `#F8FAFC`, viền `#E6E8EA`. Font Inter. Style gợi ý **Dark Mode (OLED)**. | **Dùng** hướng slate (khớp xám của Sáng). **Không dùng** nền tối: xưởng sáng; tông tối đã thử và hỏng (`dopsoft-dpa/references/chi-tiet-ky-thuat.md`); HP-HMI dùng nền sáng xám. |
| `--domain typography` | Cặp "Dashboard Data": Fira Sans (nhãn) + Fira Code (số) | Dùng Arial (số: Arial Bold) hoặc Noto Sans — DIAScreen tự đóng gói TTF vào bản dịch (T-FONT). Không dùng DeltaSans (không có trên máy dựng) và Bahnschrift (bản đậm bị đóng gói thành Regular). Cỡ lớn chỉ có 40 / 48 / 64 / 72 / 96. (Rev 4, ĐNTĐ-06) |
| `--domain color` | Slate + xanh kho; hoặc xám + cam an toàn `#EA580C` | Màu trạng thái theo EN 60204-1 (mục 5.2) |
| `--domain style` | Flat design (không bóng, viền 0–4 px, nét icon 1–2 px) + Executive dashboard (KPI 24–48 px, viền trái màu cho trạng thái) | Dùng |
| `--domain ux` | Vùng chạm 44 + khe 8 (High); không dùng màu đơn độc (High); tương phản 4,5:1 (High) | Thành R-NAV-04, R-COL-03, R-COL-04 |
| `--domain chart` | Giá trị hiện tại thành KPI lớn; lịch sử nhạt dần; điểm bất thường đánh dấu bằng hình + chữ | Thành R-CHT, R-TXT-01 |

**Ở AP1:** mỗi thành phần và mỗi mockup chạy `--domain` tương ứng trước khi vẽ. Trước G1 và trước phát hành, chạy checklist Pre-Delivery §1–§3 của skill (bảng kiểm nằm trong biên bản).

### 5.2 Bộ token màu đề xuất

Tương phản đo bằng công thức WCAG.

| Token | Hex | Vai trò | Tương phản |
|---|---|---|---|
| `page` | `#DADDE1` | Nền trang | Thẻ/nền 1,36:1 — phân vùng bằng viền + khoảng trống |
| `card` | `#FFFFFF` | Thẻ | — |
| `well` | `#EEF0F2` | Giếng số cài | `ink-2` trên `well`: 7,47:1 |
| `line-card` | `#B9BEC4` | Viền thẻ 1 px | Trang trí |
| `line-ctrl` | `#6E757D` | Viền nút, ô nhập | 4,66:1 với thẻ (≥ 3:1 ✓) |
| `ink` | `#1B1F24` | Số, tiêu đề | 16,56:1 |
| `ink-2` | `#474D55` | Nhãn | 8,53:1 |
| `muted` | `#6B7178` | Đơn vị, phụ chú | 4,93:1 trên thẻ ✓ · 3,62:1 trên nền trang (chỉ cho chữ lớn) |
| `header` | `#23272C` | Nền dải trạng thái và tiêu đề màn | Chữ trắng 15,02:1 · phụ `#C9CED4` 9,49:1 |
| `state-fault` (đỏ) | `#C62828` | Lỗi / nguy hiểm / dừng | Chữ trắng 5,62:1 · đỏ trên thẻ 5,62:1 |
| `state-warn` (vàng) | `#F9A825` | Bất thường / cảnh báo | Chữ `ink` 8,40:1 |
| `state-run` (xanh lá) | `#2E7D32` | Đang chạy bình thường | Chữ trắng 5,13:1 |
| `state-act` (xanh dương) | `#1565C0` | Cần thao tác | Chữ trắng 5,75:1 |
| `brand` | Đỏ logo OTL | Chỉ ở logo và màn 1 (D1). Không dùng làm vạch nhấn trên màn vận hành; không mang nghĩa trạng thái | — |

Giữ tinh thần XÁM–ĐỎ–ĐEN chủ máy đã duyệt: xám là nền, đen là chữ, đỏ là lỗi/dừng và logo. Bỏ hai điều (D1): "đỏ = đang bật", và vạch nhấn đỏ trên màn vận hành.

### 5.3 Thang chữ theo góc nhìn

Panel DOP-110CS 10,1″, 0,2162 mm/px; chiều cao chữ hoa Arial = 0,716 cỡ chữ.

| Cỡ | Cao chữ hoa | Góc nhìn ở 0,5 m | Góc nhìn ở 1,5 m | Đọc tới (16′ / 20′) | Dùng cho |
|---|---|---|---|---|---|
| 12 | 1,86 mm | 12,8′ | 4,3′ | 0,40 / 0,32 m | Trục đồ thị (ngoại lệ) |
| 16 | 2,48 mm | 17,0′ | 5,7′ | 0,53 / 0,43 m | Nhãn, đơn vị — **tối thiểu** |
| 18 | 2,79 mm | 19,2′ | 6,4′ | 0,60 / 0,48 m | Chữ trên nút |
| 24 | 3,71 mm | 25,5′ | 8,5′ | 0,80 / 0,64 m | Tiêu đề trang, số phụ |
| 32 | 4,95 mm | 34,1′ | 11,4′ | 1,06 / 0,85 m | Số trong thẻ, đồng hồ mẻ |
| 48 | 7,43 mm | 51,1′ | 17,0′ | 1,60 / 1,28 m | **BT, ET** — đọc từ chỗ đứng |
| 64 | 9,91 mm | 68,1′ | 22,7′ | 2,13 / 1,70 m | Bậc kế tiếp sau 48 (không có cỡ 56). "215.0" rộng khoảng 155 px, không vừa ô 138 px (T-FONT) |

Khoảng cách thiết kế (D9, D13): thao tác ở 0,5 m; đứng nạp/xả nhìn số ở 1,5 m — AP0b hỏi thợ để xác nhận. Đã chốt: BT/ET cỡ 48 (17,0′ ở 1,5 m, đạt mức tối thiểu 16′). Cỡ 28 chỉ đạt 9,9′ ở 1,5 m nên loại. Cỡ 40 chỉ đạt 14,2′ nên không dùng cho BT; cỡ nhỏ nhất đạt 16′ ở 1,5 m là 46.

**Rev 4 (T-FONT, ĐNTĐ-06):** panel không có mọi cỡ chữ. Cỡ lớn chỉ có 40 / 48 / 64 / 72 / 96; khai 44, 52 hay 56 đều ra cỡ 48. Đo trên HMIApp: "215.0" Arial đậm cỡ 48 rộng 117 px, cao 35 px (7,57 mm, 17,3′ ở 1,5 m), vừa ô 138 px với lề 10,5 px — D13 giữ nguyên. Rev 5 (T-FONT4, AP1): cỡ có thật dưới 40 là 12, 14, 16, 18, 20, 22, 24, 28, 32, 36 (khai 26 hay 30 ra 28, khai 34 ra 36); mọi dòng của bảng trên đều có thật. Cỡ 18 chỉ dùng kiểu đậm (R-TXT-05). Dấu thập phân của phần tử số là dấu chấm (R-TXT-04).

### 5.4 Lưới màn vận hành chung 1024×600

Rev 3 — dựng lại theo ô chạm 70 px / khe 14 px (R-NAV-04) và dải trạng thái ở góc trên phải (D14). **Rev 5: chốt ở G1 (04/10/2026)** theo mockup `thiet-ke\mockup\` và bảng toạ độ `_script\v28_layout.py` — nguồn duy nhất; bảng dưới chỉ tóm tắt.

| Vùng | Toạ độ | Nội dung | Nhận chạm |
|---|---|---|---|
| Hàng mốc | x 8–718, y 8–78 | Ô đầu: tên hồ sơ · đồng hồ mẻ cỡ 32 · chế độ hoặc mẻ x/y. Các ô Charge · TP · DE · FCs · DEV · DROP (nhiệt và giờ ghi "Đã ghi nhận"; chấm đặc = đã qua). Giếng ngưỡng DE/FCs 70 × 70 ghi "Ngưỡng". Thanh tiến trình 3 đoạn y 80–84 theo cờ W40094–96 (Rev 5, ĐNTĐ-10, ĐNTĐ-04) | Chỉ 2 giếng ngưỡng |
| Đồ thị (phần tử 9.1) | x 8–718, y 86–508 | Vùng vẽ x 54–678, y 101–480. Lớp phủ số gốc của đồ thị chiếm 40 px trên cùng (y 86–126): không đặt phần tử khác chồng lên dải đó; giá trị tại con trỏ hiện ở thẻ số riêng (Rev 4, ĐNTĐ-09) | Cả phần tử (đặt con trỏ, T-CURSOR đạt); cách giếng ngưỡng 8 px — ABW-02 |
| Dải trạng thái | x 732–1016, y 8–48 | Chip chế độ (RANG THƯỜNG / RANG TỰ ĐỘNG) · huy hiệu cảnh báo. Cùng vị trí trên mọi màn. | Không |
| BT · ET | x 732–1016, y 56–140 | Hai ô 138 px: số cỡ 48 + nhãn + RoR | Không |
| Gas ± | y 154–224 | [−] 70 · ô giá trị 116 (cài · thực · nguồn điều khiển) · [+] 70 | Có |
| Gió ± | y 238–308 | Như trên (% hoặc áp hút) | Có |
| Trống ± | y 322–392 | Như trên | Có |
| Chế độ · START/STOP | y 406–476 | Nút chế độ 112 × 70 (khoá khi đang có mẻ) · khe 14 · START/STOP 158 × 70 (Rev 5) | Có |
| Thẻ số con trỏ | y 482–508 | 4 giá trị tại con trỏ đồ thị (ĐNTĐ-09). Nhiệt nạp hiện ở ô Charge của hàng mốc; ô nhập nhiệt nạp ở màn hồ sơ (Rev 5, ĐNTĐ-11) | Không |
| Thanh dưới | y 522–592 | Trái: 3 mục điều hướng 86 px (Cài đặt · Hồ sơ · Cảnh báo/Nhật ký). Vạch chia nằm giữa khe 14 px (Rev 5). Phải: dock 7 lệnh máy 88 px xếp theo trình tự mẻ và dòng vật liệu (Mồi lửa · Nạp · Xả · Thoát khay · Làm nguội · Đảo · Buồng đốt khói); mỗi ô có đèn trạng thái + chữ. | Có |

Kiểm ngân sách:

- Chiều dọc: 8 + 500 (thân) + 14 + 70 (thanh dưới) + 8 = 600 ✓.
- Cột phải: 48 → 56 → 140 → 154 → 224 → 238 → 308 → 322 → 392 → 406 → 476; thẻ con trỏ 482–508 ≤ 508 ✓.
- Bề ngang cột phải: 70 + 14 + 116 + 14 + 70 = 284 ✓; hàng nút 112 + 14 + 158 = 284 ✓ (Rev 5).
- Thanh dưới: 3 × 86 + 2 × 14 = 286; khe 14 có vạch chia; 7 × 88 + 6 × 14 = 700; tổng 1.000 ≤ 1.008 ✓ (Rev 5).
- Số BT/ET: "215.0" cỡ 48 đậm rộng khoảng 120 px trong ô 138 px → lề 9 px ≥ 8 px. Phải xác nhận bằng T-FONT; không vừa thì nới ô BT và hạ ET xuống cỡ 40, không hạ BT (D13).
- Ô ± nằm dưới khối BT/ET → bàn tay không che số đang đọc (R-NAV-07).

**Diện tích vùng vẽ đồ thị (D10):**

| Phương án | Vùng vẽ | Diện tích | So với v27 |
|---|---|---|---|
| v26 | 825×480 | 396.000 px² | +21 % |
| v27 | 768×426 | 327.168 px² | — |
| Rev 2 (header ngang 40 px, ô chạm 44–64 px) | 736×416 | 306.176 px² | −6,4 % — **loại**: ô chạm dưới chuẩn |
| Rev 3 (dải trạng thái góc phải, ô chạm 70 px; hàng mốc 32 px chỉ hiển thị) | 710×460 | 326.600 px² | −0,2 % |
| **Rev 5 — chốt ở G1:** thợ sửa ngưỡng DE/FCs giữa mẻ (G0b câu 1) → hàng mốc cao 70 px để chạm được (ĐNTĐ-10) | 710×422 | 299.620 px² | **−8,4 %** |

Ngưỡng DE/FCs nằm trong hàng mốc. Chủ máy trả lời ở G0b: thợ có sửa ngưỡng giữa mẻ → dùng dòng cuối bảng; lệch D10 (±1 %) đã duyệt qua ĐNTĐ-10 (Rev 5).

### 5.5 Icon

Theo R-ICO-01.

- **Nguồn:** Lucide (52 icon có sẵn ở `F:\Project\112_Quanly\mcp-dpa\assets\lucide`) cho icon chung. Icon thiết bị (lồng rang, phễu nạp, cửa xả, khay làm nguội, tay đảo, tách đá, buồng đốt khói, cyclone) vẽ lại trên cùng lưới và cùng nét.
- **Cách vẽ:** PIL ở 4×, thu nhỏ về cỡ đích. Mỗi icon có 2 bản màu: mực trung tính, và trắng trên nền trạng thái.
- **Định dạng:** PNG vẽ sẵn đúng cỡ từng ô, hoặc nguồn 4× thu nhỏ; cấm kéo giãn lên. Kho ảnh của `.dpa` không chứa vector (T-SVG không đạt; Rev 4, ĐNTĐ-02).

### 5.6 Thành phần (ui_parts v2)

Dải trạng thái · chip chế độ (chỉ hiển thị) · nút chế độ (có khoá) · huy hiệu cảnh báo · tab điều hướng · ô lệnh máy (đèn + nhãn + icon + khoá liên động) · thẻ (tiêu đề + icon góc phải) · khối PV (PV / RoR) · bộ ± (giá trị cài, giá trị thực, nguồn điều khiển, khoá theo từng cơ cấu) · công tắc phân đoạn · công tắc gạt · hộp xác nhận 3 phần · viên trạng thái · mục chú giải · ô mốc rang · lớp báo mất kết nối board.

**Rev 4 (sau AP0):** hộp xác nhận là màn phụ nhỏ, không có nền mờ (ĐNTĐ-03) · mục chú giải chỉ hiển thị, không bấm (ĐNTĐ-05) · ô mốc rang nằm ở hàng mốc cố định, kèm thanh tiến trình theo cờ W40094–96 (ĐNTĐ-04) · thêm thẻ số con trỏ đồ thị (ĐNTĐ-09) · vòng đếm ngược bằng Pie 13.2 · nút xác nhận cảnh báo nghiêm trọng (ĐNTĐ-08).

**Rev 5 (G1):** quy cách từng thành phần chốt ở `thiet-ke\STYLEGUIDE.md` mục 6; toạ độ ở `_script\v28_layout.py`.

---

## 6. Năng lực Delta

Tóm tắt; chi tiết và bằng chứng ở Phụ lục B.

- **Bằng chứng nhị phân** (HMIApp.exe, Qt 5.5.1 32-bit), trích từ bảng import và chỗ gọi hàm:
  - bo góc (`drawRoundedRect` 13 chỗ gọi, khoá `RoundRadius` và 4 khoá bo từng góc có bản động);
  - khử răng cưa (`setRenderHint(Antialiasing)` 59 chỗ gọi);
  - làm mượt chữ (`setStyleStrategy` NoAntialias/PreferAntialias);
  - độ trong (`setOpacity` 20 chỗ gọi);
  - bóng đổ (`QGraphicsDropShadowEffect`);
  - xoay (`rotate`);
  - chuyển sắc thẳng/toả/nón;
  - nét đứt và đầu nét tròn (hằng số có trong binary; runtime không vẽ nét đứt qua `Style`, `LineStyle`, `BdrDashType` — T-DASH, Rev 4);
  - cung/quạt (`drawArc`/`drawPie`);
  - GIF (`QMovie`), SVG (`QSvgRenderer`; kho ảnh của `.dpa` chỉ chứa bitmap — T-SVG, Rev 4), PDF (pdfium/poppler), Lua 5.3.6.
- **Không có** trong binary: làm mờ (blur), hiệu ứng chuyển màn, QtCharts, xuất .xlsx.
- **Đã chạy thử trên runtime thật** (bản sao v27, DIAScreen biên dịch, HMIApp chạy):
  - bo góc mịn ✓; chữ mượt ✓ (chữ tĩnh cần `BgColor` đúng nền); số/nút/trục mượt bằng một khoá project ✓;
  - bán trong suốt đúng phép trộn ✓; bóng đổ ✓; xoay 90° ✓ (bị cắt theo khung phần tử).
- **Thử khả thi AP0** (Rev 4; 15 thử nghiệm trên bản sao v26, mức E3; báo cáo `bao-cao\G0_kha-thi.md`):
  - làm được: font tự đóng gói, vòng tiến độ Pie 13.2, cảnh báo nghiêm trọng bền bằng macro, khoá bằng coil riêng, tên người đăng nhập bằng biến macro, chữ nút mượt, con trỏ đồ thị native, dời bàn phím số;
  - không làm được: vector trong kho ảnh, nét đứt, nền mờ sau màn phụ, toạ độ phần tử theo địa chỉ, bật/tắt kênh và đường nền trên đồ thị 9.1.
- **51 kỹ thuật của Sáng (sau AP0, Rev 4):** 34 làm bằng phần tử gốc · 8 cách khác · 7 không làm được · 2 chưa thử (K41, K44). Bảng đầy đủ ở Phụ lục B.8.

---

## 7. Gói việc và cổng duyệt (theo V-Modell)

Rev 3: thêm AP0-P, FW-01, FW-02; AP0 lên 15 thử nghiệm; AP0b thêm 6 việc; AP7 thêm đầu ra phát hành. Mọi gói đều cần lệnh "làm <gói>" của chủ máy.

Rev 4: AP0 xong, cổng G0 đạt 04/10/2026. AP1–AP4 nhận thêm việc từ ĐNTĐ-06…09 (sổ tay ở `00_HO-SO-CHUAN-BI.md` §5).

Rev 5: AP0b và AP1 xong; cổng G0b và G1 đạt 04/10/2026. AP2 nhận thêm việc: luật chữ đo ở AP1 vào bộ gác, thử hiện tốc độ trống bằng số nguyên (ĐNTĐ-14) — sổ tay ở `00_HO-SO-CHUAN-BI.md` §5.

| Gói | Nội dung | Đầu ra | Phụ thuộc | Cổng | Quy mô |
|---|---|---|---|---|---|
| **AP0** Thử khả thi | Trên bản sao, 15 thử nghiệm: **T-SVG** (SVG trong Picture Bank có vẽ vector không) · **T-DASH** (nét đứt `LineStyle`) · **T-FONT** (nhúng TTF; dấu tiếng Việt; đậm ở cỡ 40/48; Rev 3: đủ ký tự Ba Lan, dấu thập phân của phần tử số, bề rộng "215.0" cỡ 48 trong ô 138 px) · **T-SCRIM** (màn phụ toàn màn + khung bán trong suốt làm mờ nền) · **T-POS** (toạ độ động theo địa chỉ) · **T-ARC** (Pie/Meter làm vòng đếm ngược) · **T-CURVE** (ẩn/hiện kênh `CtrlCurve`, đường nền) · **T-ALM** (cảnh báo nâng cao, mức ưu tiên) · **T-MODE** (Rev 3: khoá đổi chế độ bằng **coil riêng tính từ `W40001`**; ẩn/hiện theo B5/B8; khoá ô gas theo `W40015`; Đảo/Làm nguội khi AUTO) · **T-USER** (địa chỉ tên người đăng nhập) · **T-BTN** (chữ nút nền đen) · **T-PERF** (thời gian đổi màn v27 so với bản bật mượt, trên mô phỏng — chỉ tham khảo) · **T-CURSOR** (con trỏ đồ thị native, 20 bước CURSOR-PROOF của Codex) · **T-HB** (Rev 3: HMI có tự biết board ngừng gửi không; dùng giây rang làm nhịp tạm) · **T-KPD** (Rev 3: vị trí và cỡ bàn phím số/popup — đặt được để không che BT/ET không) | Biên bản từng thử nghiệm: mục tiêu, cách làm, ảnh runtime, kết luận | — | **G0** | M |
| **AP0-P** Thử sớm trên panel thật (Rev 3, D20) | Nạp bản thử làm mượt lên một panel DOP-110CS không đang chạy sản xuất (hoặc sao lưu rồi khôi phục): đo thời gian vẽ và đổi màn khi bật ↔ tắt làm mượt; xem sọc màu 65k; xem độ chói nền sáng | Biên bản đo mức E4 | AP0 + **lệnh riêng** | **G0-P** | S |
| **AP0b** Đặc tả ngữ nghĩa và hợp đồng HMI–firmware | Từ firmware + hồ sơ Codex 01–04: (1) bảng nghĩa **mọi lệnh** — R-SEM-01/02; (2) từ điển **mọi số liệu** — R-SEM-03; (3) bảng lý do khoá — R-SEM-04; (4) nguồn tín hiệu tiến trình — R-SEM-05; (5) nhãn song ngữ dựa từ điển LBL của Codex; (6) truy vết yêu cầu khách B4–B10; (7) hỏi thợ: có sửa ngưỡng DE/FCs giữa mẻ không, đứng đọc số từ bao xa. **Rev 3 thêm:** (8) quy tắc nguồn điều khiển **từng cơ cấu theo giai đoạn** (S-02); (9) firmware phản ứng thế nào khi thanh ghi HMI về mặc định sau khi panel khởi động lại (S-06); (10) firmware làm gì khi đổi ô hồ sơ lúc mẻ đang chạy, và có lý do nào buộc khoá nút dừng khi cửa xả mở không (S-03, S-07); (11) danh sách mã firmware có thể phát ↔ bảng chữ HMI (S-16); (12) kiểm kê tham số nhóm bảo vệ (S-18); (13) đối chiếu ca thử FAT 3 / SAT-12 của hồ sơ Codex 04 | `thiet-ke\NGU-NGHIA.md` + bảng truy vết | AP0 (song song) | **G0b** — chủ máy duyệt | M |
| **AP1** Styleguide + mockup | Qua UI/UX Pro Max: token, thang chữ, lưới 5.4, bộ icon. 6 mockup PIL tỉ lệ 1:1: màn vận hành chung (2 chế độ × nguồn thợ/tự động), cài đặt (màn 5), hồ sơ (màn 6), hộp xác nhận, cảnh báo. Kèm bảng kiểm Pre-Delivery §1–§3, bảng đo tương phản, bảng đo ô chạm. **Mọi chữ trên mockup lấy từ bảng AP0b.** | Styleguide + ảnh mockup | AP0, AP0b | **G1** — chủ máy duyệt hình | M |
| **AP2** Thư viện thành phần | `ui_kit`/`ui_parts` v2. `ui_guard` v2 có **danh sách đổi chức năng được phép** (R-MOD-01…08, R-SAF-04), khai báo trước theo `sid:nPartsID` + khoá/macro. Mọi thay đổi chức năng ngoài danh sách đều bị chặn. Guard v2 kiểm thêm: `BgColor` chữ mượt khớp nền, `FontSize` theo vai trò, màu trạng thái đúng bảng ánh xạ, khoá đổi chế độ, **ô chạm ≥ 70 px và khe ≥ 14 px**. Có test. | Mã + test | AP1 | **G2** — Codex review | M |
| **AP3** Màn vận hành chung | Gộp màn 2+3 theo R-MOD-01…08 và R-SAF-04 (macro nền, macro START, nút chế độ, điều hướng 1 → 2, xoá màn 3) và dựng màn 2 mới. Thử 13 kịch bản C.6 trên mô phỏng có board ảo. Rev 4: thêm macro báo mất nhịp board giữa nạp và xả (ĐNTĐ-07) và con trỏ đồ thị kèm thẻ số (ĐNTĐ-09). | Bản v28 đợt 1 + biên bản thử | AP2 | **G3** | L |
| **AP4** 20 màn còn lại | Theo đợt: cấu hình (5/24/25/9/30) · hồ sơ (6/12/13/19) · nhật ký (10/23) · popup (8/11/14/15/16/17/18/20) · màn 1. Kèm R-ALM-04: đủ chữ cho mọi mã firmware. Rev 4: kèm R-ALM-05 — giữ cảnh báo nghiêm trọng tới khi xác nhận (ĐNTĐ-08). | Bản v28 đầy đủ (21 màn) | AP3 | **G4** | L |
| AP4b (v28.1 — D5) | Cảnh báo theo EN 62682: phân mức, câu 3 phần, trạng thái chưa/đã xác nhận. Đọc nguồn firmware cho từng alarm. | Danh sách alarm mới | v28 xong + lệnh | Riêng | M |
| AP5 (sau v28 — D6) | Đồ thị nâng cao: đường nền hồ sơ, dải pha. Cần firmware. Rev 4 (T-CURVE, T-POS): đồ thị 9.1 không vẽ được đường nền; chú thích mốc chạy theo đường không làm được trên model này. Phải thử riêng phương án đồ thị X-Y 8.2 trước khi nhận lời với khách (ĐNTĐ-04, ĐNTĐ-05). | Đề xuất + bản thử | v28 xong + lệnh sửa firmware | Riêng | L |
| **AP6** Kiểm chứng + thẩm định | P01–P24 (mục 8). Thử với 1–2 thợ rang (P14) và 3–5 người mới (P17) — D2. | Biên bản kiểm | AP4 | **G5** | M |
| **AP7** Phát hành | Gói phát hành đồng bộ: file `.dpa` + SHA-256 + phiên bản firmware tối thiểu (mục 7.2) · `v28_THAY-DOI.md` · styleguide · **trang manual đổi theo màn mới** · **tờ hướng dẫn 1 trang cho thợ** (màu "đang chạy" đổi, hai màn gộp một) · **hướng dẫn hoàn tác theo bộ** (HMI + firmware + tham số) · **mục cập nhật đánh giá rủi ro** · cập nhật skill `dopsoft-dpa`. Nạp panel thật chỉ khi có lệnh. | Bộ phát hành | AP6 | **Nghiệm thu** | S |

**Các cổng:**

| Cổng | Nội dung duyệt |
|---|---|
| G0 | 15 biên bản khả thi; chọn phương án cho các mục 🔷. **Đạt 04/10/2026** — báo cáo `bao-cao\G0_kha-thi.md`; ĐNTĐ-01…09 đã duyệt (Rev 4) |
| G0-P | Chỉ khi có lệnh AP0-P: số đo trên panel thật; quyết bật/tắt nhóm làm mượt |
| G0b | Bảng nghĩa lệnh, từ điển số liệu, quy tắc nguồn từng cơ cấu, nhãn song ngữ, truy vết yêu cầu khách. **Đạt 04/10/2026** (lệnh L17) — 7 câu trả lời ở `thiet-ke\NGU-NGHIA.md` mục 7.1; ĐNTĐ-10, ĐNTĐ-11 duyệt |
| G1 | Mockup + token — chỗ chủ máy chốt "nhìn". **Đạt 04/10/2026** (lệnh L18) — báo cáo `bao-cao\G1_thiet-ke.md`; ĐNTĐ-12…14, ABW-01 (mở rộng), ABW-02, ABW-03 đã duyệt (Rev 5) |
| G2 | Codex review thư viện + bộ gác |
| G3 | Màn vận hành chung trên mô phỏng (EN/VI, hai chế độ, 13 kịch bản) |
| G4 | Đủ 21 màn trên mô phỏng |
| G5 | Panel thật, chỉ khi có lệnh: hiệu năng, màu 65k, đọc dưới ánh xưởng, thao tác đeo găng; thử với thợ và người mới |
| Nghiệm thu | Gói phát hành đủ thành phần; biên bản chủ máy ký |

### 7.1 Nối với kế hoạch FAT/SAT/phát hành của Codex (Rev 3, S-14)

Hồ sơ Codex `04_KeHoach_FAT_SAT_Va_PhatHanh.md` là kế hoạch giao máy cho khách Ba Lan. Kế hoạch v28 chỉ lo phần HMI và cấp đầu vào cho hồ sơ đó:

| Hồ sơ Codex 04 | Trong kế hoạch v28 |
|---|---|
| FAT 0 — kiểm soát tài liệu, đóng mốc gốc | Bước B0 + mốc gốc mã băm; R-QA-05 |
| FAT 3 — thử điện và điều khiển: chuyển trạng thái bằng mô phỏng, mất truyền thông, bật lại nguồn, quyền truy cập, đối chiếu nhãn HMI với thanh ghi | P09, P12, P16, P19, P20 ở mức E3; lặp lại trên máy là E5 |
| FAT 4 — tích hợp nguội: Charge/Drop/Cooling/Escape, tự xả khay, phát lại hồ sơ bằng mô phỏng | P12 + ca thử của FW-01 |
| HP-03 đóng băng thiết kế · HP-06 thử điện điều khiển · HP-09 bản ứng viên phát hành | G1 · G4/G5 · Nghiệm thu |
| §17 R0 chỉ trên bàn thử · R1 mẫu nội bộ · R2 thí điểm một máy | G0–G4 (mô phỏng) · G5 (panel/máy xưởng) · giao khách |
| §18 chuyển đổi tham số (`autoEscape` cho HMI cũ không có ô) | FW-01 mục 2; ghi chú phát hành AP7 |
| §19 hoàn tác: giao diện hoàn tác phải khớp nghĩa thanh ghi | Hướng dẫn hoàn tác theo bộ (AP7); ma trận 7.2 |
| SAT-12 (cảnh báo, mất truyền thông, bật lại nguồn) · SAT-13 (thợ của khách dùng thử) | P19–P21 · P14/P17 lặp tại chỗ khách |

### 7.2 Gói firmware và ma trận tương thích (Rev 3, S-13)

Hai gói firmware tách khỏi v28. Mỗi gói cần lệnh riêng; nạp board chỉ khi có lệnh.

| Gói | Nội dung | Điều kiện và cách kiểm |
|---|---|---|
| **FW-01** — khẩn (D16) | 1. Bộ lọc `sttIsOperatorVisible`: cho mã 413–421 lên HMI; kiểm thêm dải 45–50; soát hàng đợi 10 mã để mã ưu tiên không bị rơi (F-01). 2. Công tắc tự xả khay `$M53`: cờ `MACHINE_HAS_AUTO_ESCAPE_SWITCH` theo cấu hình máy có ô gạt; quy tắc cho HMI cũ (F-03). 3. Đưa bản sửa chiều khoá B2/B6 ngày 03/10 (đã có trong mã, chưa nạp) vào bản phát hành. 4. `enDebug = 0`. | Vào: lệnh "làm FW-01"; commit mốc gốc trước khi sửa (cần chủ máy đồng ý vì cây mã đang có thay đổi chưa commit). Kiểm: build + `/memory-check` + phát từng mã trên board ảo + HMIApp. |
| **FW-02** — đi cùng v28 (D11) | 1. Từ chối đổi chế độ khi `progStep > 0`, ghi trả `W40023`. 2. Nhịp tim board → HMI 1 Hz (R-SEM-07). 3. Báo nguồn trống và gió riêng (R-MOD-06). 4. Không huỷ mẻ/đổi chế độ chỉ vì thanh ghi HMI về mặc định sau khi panel khởi động lại (R-SAF-05). 5. Bỏ qua đổi ô hồ sơ khi mẻ đang chạy. 6. Sửa chú thích `CONTROL_NAVI_W`. | Vào: qua G0b + lệnh "làm FW-02". Thiết kế chi tiết viết sau AP0b. Kiểm như FW-01. |

| HMI | Firmware đang trên máy (bản 02/10, khoá B2/B6 sai chiều) | Firmware có FW-01 | Firmware có FW-01 + FW-02 |
|---|---|---|---|
| v26 / v27 | Hiện trạng | Dùng được; mã 413–421 hiện khi HMI có chữ cho mã đó | — |
| **v28** | **Không phát hành** — các nút khoá bằng B2 (lưu/chọn hồ sơ) chạy ngược | **Phát hành được**, kèm giới hạn ghi rõ: máy rảnh mà mất board thì chưa báo; chưa khoá ô ± trống/gió theo nguồn | Đầy đủ |

---

## 8. Kế hoạch kiểm và nghiệm thu

| Mã | Kiểm gì | Công cụ | Đạt khi | Yêu cầu |
|---|---|---|---|---|
| P01 | Vân tay chức năng | `ui_guard2.py` | 0 vi phạm ngoài danh sách đổi chức năng đã duyệt | R-FN-01, R-SAF-02 |
| P02 | Cấu trúc file | `dpa_validate` | ok + đóng gói lại trùng byte | R-QA-01 |
| P03 | Biên dịch | `dia_compile_check.py` | 0 lỗi, không sập khi đóng | R-QA-01 |
| P04 | Tràn/đè/cắt chữ; đủ ngôn ngữ | `dpa_exact_lint` lang 0 + 1; lint ngôn ngữ | 0 lỗi X1–X10; 0 nhãn thiếu EN/VI | R-QA-02, R-QA-03, R-TXT-04 |
| P05 | Tương phản; phân biệt khi mù màu đỏ–lục | `ui_measure.py` trên ảnh runtime + mô phỏng mù màu | 100 % cặp đạt R-COL-04, ngoại lệ ghi rõ; đường đồ thị và đèn vẫn phân biệt được | R-COL-04, R-COL-05, R-COL-06 |
| P06 | Khử răng cưa; chữ đậm thật; nét icon | Đếm màu vùng chữ/góc; đo nét | Chữ ≥ 10 màu; góc bo 8 ≥ 10, bo 6 ≥ 8 màu (Rev 9, ĐNTĐ-36); 0 ô nền lệch; nét 2 ± 0,5 px | R-TXT-02, R-TXT-05, R-SHP-01, R-ICO-01 |
| P07 | Cỡ chữ theo vai trò | Quét `FontSize` | Đúng bảng 5.3; ngoại lệ có ABW | R-TXT-01 |
| P08 | Vùng chạm | Lint X6 ngưỡng 70/14 | ≥ 70 px, khe ≥ 14 px; ngoại lệ có ABW; không nơi nào < 44 px | R-NAV-04 |
| P09 | Chạm thử | `emu_tap` + đọc lại địa chỉ | 100 % nút ghi đúng địa chỉ; Nạp/Xả/Thoát khay đúng W40007/8/9 | R-FN-01, R-NAV-06, R-SAF-02, R-MOD-02, R-CUS-B7 |
| P10 | Ma trận trạng thái | Chụp mọi State, EN + VI; bộ gác kiểm 0 State có `Twinkles` ≠ 0 | Soát đạt; phần tử bị khoá có lý do bằng chữ; **không phần tử nào nhấp nháy** (Rev 7, ĐNTĐ-20); cảnh báo chưa xác nhận phân biệt bằng hình + chữ | R-COL-03, R-COL-07, R-ICO-03, R-SEM-04, R-MOD-03, R-ALM-01 |
| P11 | Màu theo EN 60204-1 | Script đọc màu đèn/nút trạng thái + soát | Đúng bảng ánh xạ; không có đỏ ngoài lỗi/dừng/logo | R-COL-01, R-COL-02 |
| P12 | Kịch bản chế độ (C.6) | HMIApp + board ảo | 13/13 kịch bản đạt; kịch bản phụ thuộc FW-02 ghi "chờ FW-02" | R-MOD-01…08, R-SAF-04, R-SEM-01, R-SEM-06 |
| P13 | Hiệu năng và phản hồi chạm | Mô phỏng (tham khảo) + panel thật (G0-P, G5) | ≤ +20 % so với v27; mặt nút đổi ≤ 100 ms | R-FN-02, R-NAV-05 |
| P14 | Thử với thợ rang | 5 nhiệm vụ: đọc BT/ET trong 5 s từ 1,5 m · đổi gas · xả mẻ · xác nhận cảnh báo · mở hồ sơ. Thêm: đeo găng đang dùng ở xưởng, chạm mỗi ô dock 20 lần | Ghi thời gian và lỗi; 0 lần chạm nhầm ô khi đeo găng; chưa có người thử thì ghi "chưa xác nhận" | ISO 9241-11; R-NAV-04, R-TXT-01 |
| P15 | Review độc lập | Codex | Không còn lỗi chặn | Toàn bộ |
| P16 | Ngữ nghĩa | Đối chiếu bảng nghĩa lệnh/số liệu với mã firmware (có dẫn dòng) | 100 % nút/ô có nghĩa đã đối chiếu; ô chưa rõ ghi "chờ xác minh" | R-SEM-01…06, R-CUS-B6, R-CUS-Q01 |
| P17 | Người mới nhận đúng | 3–5 người chưa học máy chỉ ra hành động/trạng thái trên ảnh runtime | Nhận đúng ≥ 90 % | R-ICO-02, R-SEM-02, R-CUS-B5 |
| P18 | Mức bằng chứng | Soát báo cáo | Mọi kết quả ghi E0–E5; không gọi E3 là "đã kiểm trên panel" | R-QA-04 |
| P19 | Panel khởi động lại, mất truyền thông, bật lại nguồn | Tắt/bật HMIApp giữa mẻ với board ảo; tắt/bật board ảo; ghi W/B trước và sau | HMI không tự phát lệnh; không cơ cấu nào tự chạy lại; trạng thái màn khớp firmware; hành vi ghi thành bảng | R-SAF-05 |
| P20 | Dữ liệu đứng hình | Dừng board ảo khi máy rảnh và khi đang rang | Lớp "MẤT KẾT NỐI BOARD" hiện ≤ 3 s. Trước FW-02: chỉ kiểm lúc đồng hồ rang chạy, phần còn lại ghi "chờ FW-02". Rev 4: đọc cờ với chu kỳ ≤ 0,2 s, vì T-HB (đọc mỗi giây) chỉ khoanh được 2,06–3,09 s | R-SEM-07 |
| P21 | Đủ chữ cho mọi mã; cảnh báo nghiêm trọng bền | Script đối chiếu mã firmware ↔ bảng chữ HMI; sau FW-01 phát từng mã ưu tiên trên board ảo; phát mã nghiêm trọng rồi mã thường, rồi bấm xác nhận (Rev 4) | 0 mã thiếu chữ EN/VI; mã 413, 414, 417 hiện đúng; dòng mã nghiêm trọng còn đứng tới khi xác nhận | R-ALM-03, R-ALM-04, R-ALM-05, R-CUS-B4 |
| P22 | Tương thích và gói phát hành | Chạy v28 với firmware đã có FW-01; soát danh sách file + SHA-256 + hướng dẫn hoàn tác | Đúng ma trận 7.2; gói đủ thành phần | R-QA-05 |
| P23 | Không che thông tin quan trọng | Chụp mọi popup, hộp xác nhận, bàn phím số trên màn vận hành | BT, ET, đồng hồ mẻ, chế độ, huy hiệu cảnh báo còn thấy hoặc được lặp trong hộp | R-NAV-07 |
| P24 | Soát theo bảng kiểm (bốn mắt: Claude lập, Codex soát) | Bảng kiểm từng màn cho các yêu cầu kiểm bằng soát | Mọi dòng "đạt" hoặc có ABW | R-MOD-05, R-MOD-08, R-TXT-03, R-TXT-04, R-ICO-02, R-NAV-01…03, R-SAF-01, R-SAF-03, R-CHT-01, R-CUS-B6, R-CUS-B8, R-CUS-B10 |

### 8.1 Bảng truy vết yêu cầu → ca kiểm → cổng (Rev 3, S-08)

Mỗi yêu cầu phải có ít nhất một ca kiểm và một cổng nơi nó được kiểm lần đầu.

| Yêu cầu | Ca kiểm | Cổng đầu tiên |
|---|---|---|
| R-MOD-01 | P12 | G3 |
| R-MOD-02 | P12, P09 | G3 |
| R-MOD-03 | P10 | G3 |
| R-MOD-04 | P12 | G3 |
| R-MOD-05 | P24 | G3 |
| R-MOD-06 | P12 | G3 |
| R-MOD-07 | P12 | G3 |
| R-MOD-08 | P24, P12 | G3 |
| R-SEM-01 | P16, P12 | G0b |
| R-SEM-02 | P16, P17 | G0b |
| R-SEM-03 | P16 | G0b |
| R-SEM-04 | P10 | G3 |
| R-SEM-05 | P16 | G0b |
| R-SEM-06 | P16, P12 | G0b |
| R-SEM-07 | P20 | G3 (đủ sau FW-02) |
| R-COL-01 | P11 | G1 |
| R-COL-02 | P11 | G1 |
| R-COL-03 | P10 | G3 |
| R-COL-04 | P05 | G1 |
| R-COL-05 | P05 | G1 |
| R-COL-06 | P05 | G1 |
| R-COL-07 | P10 | G3 |
| R-TXT-01 | P07, P14 | G1 |
| R-TXT-02 | P06 | G3 |
| R-TXT-03 | P24 | G1 |
| R-TXT-04 | P24, P04 | G0b |
| R-TXT-05 | P06 | G0 (T-FONT) |
| R-SHP-01 | P06 | G3 |
| R-ICO-01 | P06 | G1 |
| R-ICO-02 | P24, P17 | G1 |
| R-ICO-03 | P10 | G3 |
| R-NAV-01 | P24 | G1 |
| R-NAV-02 | P24 | G1 |
| R-NAV-03 | P24 | G1 |
| R-NAV-04 | P08, P14 | G1 |
| R-NAV-05 | P13 | G3 |
| R-NAV-06 | P09 | G3 |
| R-NAV-07 | P23 | G3 |
| R-SAF-01 | P24 | G1 |
| R-SAF-02 | P01, P09 | G3 |
| R-SAF-03 | P24 | G0b |
| R-SAF-04 | P12 | G3 |
| R-SAF-05 | P19 | G3 |
| R-CHT-01 | P24 | G3 |
| R-CHT-02 | Ngoài v28 (AP5) | — |
| R-ALM-01, R-ALM-02 | Ngoài v28 (AP4b, v28.1) | — |
| R-ALM-03 | P21 | Sau FW-01 |
| R-ALM-04 | P21 | G4 |
| R-ALM-05 | P21 | G4 |
| R-FN-01 | P01, P09 | G3 |
| R-FN-02 | P13 | G0-P, G5 |
| R-QA-01 | P02, P03 | G3 |
| R-QA-02 | P04 | G3 |
| R-QA-03 | P04 | G3 |
| R-QA-04 | P18 | Mọi cổng |
| R-QA-05 | P22 | G5 |
| R-CUS-B5 | P17 | G5 |
| R-CUS-B6 | P16, P24 | G0b |
| R-CUS-B7 | P09 | G3 |
| R-CUS-B8 | T-CURSOR (đạt ở AP0), P24 | G0 (đạt); trên màn 2: G3 |
| R-CUS-B10 | P24 | G4 |
| R-CUS-B4 | P21 | Sau FW-01 |
| R-CUS-B9 | Ngoài v28 (AP5) | — |
| R-CUS-Q01 | P16 | G0b |

---

## 9. Rủi ro (FMEA rút gọn)

S = mức nghiêm trọng, O = khả năng xảy ra, D = khả năng không phát hiện; thang 1–10. **AP** = mức ưu tiên hành động theo bảng AIAG-VDA 2019 (H cao · M vừa · L thấp), dùng để xếp thứ tự xử lý. RPN = S × O × D chỉ giữ để tham khảo (Rev 3, S-09). Bảng AP ghi theo trí nhớ của Claude; phải đối chiếu sổ tay trước khi đưa vào hồ sơ gửi khách.

| # | Rủi ro | Hậu quả | S | O | D | RPN | AP | Biện pháp |
|---|---|---|---|---|---|---|---|---|
| F1 | Panel thật (CPU ARM) vẽ chậm khi bật khử răng cưa/làm mượt/bóng trên ~1.200 phần tử | Số cập nhật trễ, chạm trễ | 7 | 4 | 6 | 168 | **M** | Thử sớm trên panel (AP0-P, D20) trước AP2; đo lại ở G5. Bật/tắt theo nhóm khoá để lùi nhanh. Không bật bóng đổ hàng loạt. |
| F2 | Màn 65.536 màu làm sọc dải chuyển sắc/độ trong/viền mượt | Xấu, khó đọc | 4 | 5 | 5 | 100 | L | Không dùng chuyển sắc; ít bậc màu; kiểm ảnh trên panel thật |
| F3 | Gộp màn 2/3 làm đổi hành vi START/khoá (macro nền đang dựa số màn) | AUTO không chạy được, hoặc chạy khi chưa nạp hồ sơ | 8 | 4 | 3 | 96 | **M** | Viết lại theo chế độ (C.5); thử 13 kịch bản C.6 với board ảo; Codex review |
| F4 | Đổi chế độ giữa mẻ (đang xảy ra được ở v27) | Hành vi xả/ghi log sai cho mẻ đang rang | 8 | 3 | 4 | 96 | L | R-MOD-04 khoá ở HMI bằng coil riêng, không phụ thuộc B2. FW-02 từ chối thêm ở firmware. |
| F5 | Mô phỏng khác panel (emulator báo DOP-110WS) | Lệch hiển thị | 5 | 3 | 5 | 75 | L | AP0-P và G5 trên panel thật |
| F6 | Trôi phạm vi sang firmware | Trễ tiến độ, rủi ro khi nạp | 6 | 4 | 3 | 72 | L | FW-01, FW-02, AP5 tách riêng, mỗi gói một lệnh |
| F7 | Chữ mượt sai `BgColor` (đã thấy ô màu lạ ở T1/T2) | Nhãn có hộp màu lạ | 5 | 6 | 2 | 60 | **M** | Kit tự tính nền theo thẻ bên dưới; `ui_guard2` chặn; lint ảnh |
| F8 | Đổi "ON đỏ" sang xanh lá làm thợ quen tay bỡ ngỡ | Nhầm trạng thái thời gian đầu | 4 | 5 | 3 | 60 | L | Tờ hướng dẫn 1 trang cho thợ (AP7); chữ ON/OFF luôn đi kèm |
| F9 | Font nhúng thiếu dấu tiếng Việt hoặc không chạy trên panel | Mất chữ | 6 | 3 | 3 | 54 | L | T-FONT kiểm đủ bộ ký tự VI (và Ba Lan) trên mô phỏng và panel |
| F10 | Khoá đặt sai vị trí làm DIAScreen sập (bài học khoá ảnh) | Mất phiên dựng | 5 | 3 | 2 | 30 | L | Chèn khoá đúng chỗ như cách Delta tự lưu (đã làm ở T1); `dia_compile_check` |
| F11 | Giao diện đẹp nhưng **sai nghĩa lệnh** (ví dụ gọi huỷ chương trình là "Dừng máy" trong khi gas có thể vẫn cháy) | Thợ hiểu sai hậu quả | 9 | 4 | 5 | 180 | **H** | AP0b + R-SEM-01; chưa chốt nghĩa thì chưa đổi nhãn |
| F12 | **Cảnh báo quan trọng không lên HMI** vì firmware lọc mã 413–421 (F-01, đã kiểm mã nguồn) | Không thấy báo cháy / cắt gas / kẹt cửa xả | 9 | 8 | 7 | 504 | **H** | FW-01 (D16, cần lệnh). R-ALM-04 bảo đảm HMI có chữ cho từng mã. v28 không tuyên bố hiển thị đủ cảnh báo khi chưa có FW-01. |
| F13 | Panel khởi động lại hoặc mất truyền thông giữa mẻ: firmware đọc START = 0 và chế độ = 0 (Rev 3, S-06) | Mẻ bị huỷ, chế độ đổi, gas bị cắt giữa chừng | 7 | 3 | 7 | 147 | **M** | R-SAF-05; P19; C.6 #9; FW-02 mục 4 |
| F14 | Board ngừng gửi mà HMI vẫn hiện số cũ (Rev 3, S-05) | Thợ tin vào nhiệt độ sai | 9 | 3 | 8 | 216 | **H** | R-SEM-07; T-HB; P20; nhịp tim ở FW-02 |
| F15 | Ô chạm nhỏ hoặc khít làm bấm nhầm lệnh kề nhau (Xả ↔ Thoát khay) (Rev 3, S-01) | Xả sai lúc, mất mẻ | 7 | 4 | 4 | 112 | **M** | R-NAV-04 (70/14 px); giữ cơ chế xác nhận/giữ (R-SAF-02); P14 thử đeo găng |
| F16 | Tham số bảo vệ bị người không có quyền sửa (Rev 3, S-18) | Mất tác dụng ngưỡng bảo vệ | 8 | 3 | 6 | 144 | **M** | Kiểm kê ở AP0b; v28 ghi chú "Cần quyền dịch vụ"; gói quyền sau v28 làm nhóm bảo vệ trước (D17) |
| F17 | Hồ sơ mất hiệu lực giữa mẻ tự động (đổi ô hồ sơ, lỗi thẻ SD) (Rev 3, S-03) | v27: macro tự huỷ mẻ. v28: mẻ chạy tiếp theo dữ liệu đã nạp | 8 | 3 | 6 | 144 | **M** | R-MOD-07; C.6 #10; khoá chọn hồ sơ khi đang có mẻ (B2, cần FW-01); FW-02 mục 5; AP0b đọc `sdRead` |

---

## 10. Sổ quyết định — đã chốt (Rev 3)

Chủ máy uỷ quyền cho Claude quyết ngày 04/10/2026 ("quyết giùm luôn đi") và duyệt cùng ngày ("bắt tay vào sửa đi, duyệt"). Lý do từng quyết định: [biên bản soát §3](SOAT-KE-HOACH-Rev2.md). Chủ máy đổi được bất kỳ quyết định nào trước cổng liên quan; sau cổng thì qua ĐNTĐ. **Quyết định không thay cho lệnh "làm".**

| # | Câu hỏi | Đã quyết |
|---|---|---|
| D1 | Màu "đang bật" | Xanh lá cho "đang chạy". Đỏ chỉ cho lỗi/nguy hiểm và lệnh dừng. Đỏ thương hiệu chỉ ở logo và màn 1 |
| D2 | Mức chuẩn cho v28 | Mức lõi + thử với người (P14, P17). Chỉ AP4b sang v28.1 |
| D3 | Lệnh máy ở đâu | Dock cố định ở thanh dưới; không dùng ngăn kéo |
| D4 | Chi tiết gộp màn | Xoá màn 3 ngay ở v28 (lùi bằng v27). Khoá "AUTO chưa nạp hồ sơ" ở mọi màn, kiểm lúc bấm START. Đảo/Làm nguội hiện ở cả hai chế độ, chỉ khoá kèm lý do nếu T-MODE cho thấy firmware ghi đè |
| D5 | Cảnh báo EN 62682 | AP4b để v28.1. Trong v28 bắt buộc R-ALM-04 |
| D6 | Đồ thị nâng cao | AP5 làm sau v28 |
| D7 | Ngôn ngữ thứ 3 | Không làm tiếng Đức. Khe 3 dành cho ngôn ngữ nước dùng máy (khách hiện tại: tiếng Ba Lan), dịch khi giao bản cho khách |
| D8 | Nền | `#DADDE1` + thẻ trắng; kiểm chói trên panel thật |
| D9 | Khoảng cách đọc | Đóng — gộp vào D13 (0,5 m thao tác; 1,5 m đứng nạp/xả; AP0b hỏi thợ để xác nhận) |
| D10 | 4 việc treo từ v27 | ~~Nhấp nháy cùng màu, 1–2 lần/giây~~ **Rev 7 (ĐNTĐ-19, 20): không nhấp nháy** · vùng vẽ đồ thị bằng v27 (±1 %) — **Rev 5: phần tử đồ thị 710×422 (−8,4 %) theo ĐNTĐ-10** · chữ trục cỡ 12 có biên bản ABW-01 · nghĩa nhãn tra firmware ở AP0b |
| D11 | Sửa firmware đi cùng v28 | Mở gói FW-02 (mục 7.2) |
| D12 | Thứ tự làm | Ngữ nghĩa trước: AP0b → G0b → AP1 |
| D13 | Cỡ số BT/ET | BT, ET cỡ 48 đậm. Nếu "215.0" cỡ 48 không vừa ô với lề 8 px: giữ BT cỡ 48 trong ô rộng hơn và hạ ET xuống cỡ 40 — không hạ BT (cỡ 40 chỉ đạt 14,2′ ở 1,5 m). Đồng hồ mẻ 32 |
| D14 | Header màn rang | Dải trạng thái 40 px ở góc trên phải, chỉ hiển thị, cùng vị trí trên mọi màn; không có header ngang toàn màn |
| D15 | Yêu cầu khách Ba Lan trong v28 | B5, B6, B7, B10; B8 (T-CURSOR đạt ở AP0 — vào v28, Rev 4); B4 phần hiển thị; Q01 phần giải thích quyền điều khiển. B9 theo AP5 |
| D16 | Gói firmware khẩn | Mở gói FW-01 (mục 7.2). Ưu tiên cao nhất |
| D17 | Phân quyền | v28 chỉ ghi chú + kiểm kê tham số nhóm bảo vệ; gói quyền riêng sau v28 |
| D18 | Luật macro (mới) | Macro nền không tự ghi `W40001` · nút dừng mẻ luôn bấm được khi mẻ đang chạy · khoá đổi chế độ bằng coil riêng tính từ `W40001` |
| D19 | Ô chạm (mới) | ≥ 70 × 70 px, khe ≥ 14 px; ngoại lệ màn cài đặt/dịch vụ ≥ 56 px, khe ≥ 10 px, có biên bản ABW; không nơi nào < 44 px; không nút tròn |
| D20 | Thử sớm trên panel (mới) | Gói AP0-P sau G0, trước AP2; cần lệnh riêng |

---

## 11. Hồ sơ và truy vết

```
ke-hoach-ui-v28-chuan-duc\
  KE-HOACH-v28.md                       ← tài liệu này
  PHU-LUC-A_phan-tich-giao-dien-Sang.md
  PHU-LUC-B_nang-luc-Delta-binary.md
  PHU-LUC-C_che-do-rang-man-chung.md
  PHU-LUC-D_y-kien-Codex.md             ← Rev 2: ý kiến Codex + yêu cầu khách Ba Lan
  SOAT-KE-HOACH-Rev2.md                 ← Rev 3: biên bản soát 26 điểm + sổ quyết định D1–D20
  bao-cao\      ← báo cáo cổng: G0_kha-thi.md (Rev 4), G1_thiet-ke.md (Rev 5)
  thu-nghiem\   ← AP0: bản thử, số đo, 15 biên bản BB_T-*.md · AP1: T-FONT4, BB_T-FONT4.md
  thiet-ke\     ← AP0b: NGU-NGHIA.md · AP1: tokens, icons, mockup, STYLEGUIDE.md, checklist-uiux.md, kiem_mockup.py (đóng băng ở G1)
  luu-tru\      ← bản Rev 2, Rev 3, Rev 4 của các file đã sửa; G0b: NGU-NGHIA trước G0b
  bang-chung\   ảnh runtime T1/T2/T3, ảnh phóng góc/chữ/bóng/xoay, bảng icon hai bên
  script\       script đã chạy (đường dẫn trong script trỏ scratchpad của phiên 03/10)
```

| Script | Sinh ra số liệu nào |
|---|---|
| `bin_hmiapp.py` | Import Qt, RTTI, khoá chuỗi, tham số tại chỗ gọi hàm của HMIApp.exe (Phụ lục B) |
| `ui_measure.py`, `ui_measure2.py` | Màu, tương phản, cỡ chữ, nét icon, lưới (Phụ lục A, mục 2) |
| `dpa_feature_stats.py` | Thống kê khoá hiển thị trong v27 và ví dụ chính hãng Delta (Phụ lục B) |
| `build_thu_hieu_ung.py`, `build_thu_T2.py`, `build_thu_T3.py` | Bản thử T1/T2/T3. Bản biên dịch nằm ở `F:\Project\112_Quanly\mcp-dpa\emu\builds\OTL30A-thu-*`, có thể xoá sau khi duyệt. |
| `codex_trich.py` | Trích lời chủ máy + câu trả lời Codex từ `~/.codex/sessions` (Phụ lục D, Rev 2) |
| `rev3_lib.py`, `sua_rev3_kehoach.py`, `sua_rev3_hoso_plc.py` | Các phép sửa Rev 2 → Rev 3 (mỗi phép sửa phải khớp đúng một vị trí) |
| `sua_rev4.py`, `kiem_rev4.py` | Các phép sửa Rev 3 → Rev 4 theo ĐNTĐ-01…09 và bộ kiểm (dùng `rev3_lib.py`) |
| `sua_rev5.py`, `kiem_rev5.py` | Các phép sửa Rev 4 → Rev 5 theo ĐNTĐ-10…14 sau cổng G1 và bộ kiểm |

Chưa có thay đổi nào trên file thật (v26, v27). Mọi thử nghiệm làm trên bản sao: T1/T2/T3 với bộ nhớ $M riêng `thu-hieu-ung`, AP0 với `v28-thu`.

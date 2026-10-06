# Đặc tả ngữ nghĩa và hợp đồng HMI–firmware (gói AP0b)

| | |
|---|---|
| Trạng thái | **Cổng G0b ĐẠT — chủ máy duyệt 04/10/2026 (lệnh L17).** Rev 5 (cổng G1, lệnh L18): mục 8 đổi nhãn nguồn gió, trống theo ĐNTĐ-12. Chủ máy đã trả lời 7 câu hỏi ở mục 7. Gói này chỉ đọc mã và viết tài liệu; không tạo, không sửa file `.dpa` hay firmware nào. |
| Cập nhật sau G0b | 04/10/2026: mục 5 (ba nhãn chủ máy chọn), mục 6 (dòng B8), mục 7 (câu trả lời và hệ quả), mục 14.2. Bản trước khi cập nhật (`329ab978ce314650`) lưu ở `luu-tru\G0b\NGU-NGHIA_truoc-G0b.md`. |
| Ngày | 04/10/2026 |
| Nguồn HMI | `OTL-30A-AI-1002-v26.dpa` (`7351ef51786ad029`). Đối chiếu thêm: v27 (`801db5371e62a714`) và bản đã giao khách `43_Update_CMS_26\100926\OTL-30H-100926_CMS.dpa` |
| Nguồn firmware | nhánh `feat/roast-lab-datasource` @ `9581e14` + thay đổi chưa commit, **sau gói FW-01** (mã băm ở `trang-thai.json`). Cấu hình build máy M03: `PREHEAT_USE_PID = 1`, `SOURCE_AI_VR_FROM_HMI`, có cân, có cảm biến áp hút, có rơ-le ngoài, `MACHINE_HAS_AUTO_ESCAPE_SWITCH = 0` (`Config.h:56-61, 301, 618, 643`) |
| Mức bằng chứng | **E2** = đã đọc mã nguồn / cấu trúc file, có dẫn dòng · **E3** = đã chạy trên HMIApp + board ảo · **E1** = suy theo vị trí hoặc tài liệu, chưa đối chiếu · **E0** = chưa kiểm |
| Cách kiểm | Mọi số dòng trong tài liệu này đã được mở lại và đọc trên mã nguồn hiện tại ngày 04/10 (không chép từ ghi chú cũ). Số dòng `Program.h`, `Modbus_Master.h`… là của cây mã nói trên; macro HMI dẫn theo dòng của `kiem-ke\macro-v26.txt`. |
| Độ phủ | 597 phần tử có địa chỉ hoặc hành động trên 22 màn; 132 địa chỉ ghi; 417 ô số; 77 macro. Danh sách đủ từng dòng nằm ở 4 file kiểm kê (mục 0). Tài liệu này ghi nghĩa cho **mọi lớp lệnh** và mọi ô số có vấn đề. |

---

## 0. Dữ liệu kiểm kê (sinh bằng script, chạy lại được)

| File trong `thiet-ke\kiem-ke\` | Nội dung | Sinh bằng |
|---|---|---|
| `phan-tu.csv` | 597 phần tử: màn, loại, đọc/ghi, khoá, ẩn/hiện, màn đích, cấp bảo mật, min/max, macro, chữ EN/VI từng State | `script\kiem_ke_hmi.py` |
| `dia-chi.csv` | 414 địa chỉ: tên trong `Define.h`, chú thích, màn dùng, khoá, **các dòng firmware có dùng** | `script\bang_lenh.py` |
| `tu-dien-so-lieu.csv` | 417 ô số: định dạng hiển thị, hệ số, khoảng nhập, hệ số `_CV` của firmware, nhãn đứng gần nhất (E1) | `script\tu_dien_so_lieu.py` |
| `macro-v26.txt` | Toàn bộ 77 macro của v26 (nền, đồng hồ, màn, phần tử, macro con) | công cụ `dpa_macro_export_text` |

Mã trạng thái ↔ dòng cảnh báo: `script\ma_chu.py <file.dpa>`.

---

## 1. Bảng nghĩa lệnh

Nguyên lý chung (E2): firmware **không lái cơ cấu bằng biến riêng** mà ghi vào chính thanh ghi nút của HMI; rơ-le chạy theo thanh ghi đó (`IOConfig.h:19-94`, `Modbus_Master.h:549-625`). Mỗi thanh ghi lệnh có tới 4 nguồn ghi: thợ bấm, chuỗi tự động của firmware, PC/Artisan (`Modbus_Slave.h:303-332`), app Roast Lab (`PC_Link.h:410-452`). Trạng thái nút trên màn là **lệnh đang có hiệu lực**, không phải vị trí thật của cơ cấu.

### 1.1 Lệnh vận hành

| Địa chỉ | Nút hiện tại (EN · VI) | Tác dụng thật trong firmware | Phản hồi thật | Khoá / xác nhận hiện có | Mức |
|---|---|---|---|---|---|
| W40151 → W40001 `START_BTN` | START · BẮT ĐẦU / STOP · DỪNG (màn 2, 3) | **Bật:** chạy trình tự mẻ từ bước chuẩn bị (`Program.h:1769-1841`): xoá số liệu mẻ trước, xoá đồ thị, khoá B2 = 1; rang thường thì xoá file của ô hồ sơ đang chọn và mở file ghi mới (`:1782-1789`, `:289-323`; không chọn ô thì ghi vào `0.csv`, `:264`). **Tắt giữa mẻ** (`:2316-2359`): dừng đồng hồ rang; **gas chỉ tắt khi Auto-off `$M37` = 1**; trình tự về 0; trả gas/gió/trống cho thợ; nhả B2. Firmware tự tắt START khi: hết giờ chờ lửa (`:1884-1899`; 60 s ở bộ đầu đốt thường, `Config.h:524`), xả ở rang thường (`:2266`), hết vòng mẻ hoặc hút liệu lỗi (`:2111, :2121`), cửa xả kẹt mở (`:2157-2166`). **Nút trên màn là công tắc W40151, không phải W40001:** firmware chỉ trả W40151 về 0 ở ba chỗ (`:2112, :2122, :2267`); khi tự dừng vì hết giờ chờ lửa hoặc cửa kẹt thì **không trả** → nút vẫn hiện "STOP · DỪNG" dù chương trình đã dừng (PH-22). | W40001 (trạng thái thật); W40151 chỉ là vị trí công tắc | Khoá B3 (mục 3). Macro nút (`macro-v26.txt:206-223`): rang thường **có** chọn ô hồ sơ → hỏi ghi đè (màn 16); các trường hợp khác ghi thẳng W40001 = 1. **Dừng: không hỏi.** | E2; E3 (B2 = 0 nghỉ / 1 đang rang / 0 sau dừng; dừng trước nạp với `$M37` = 1 → gas tắt — `fw-01\board-ao\fw01_N`) |
| W40002 `START_GAS_BTN` | Ignition · Bật lửa | Rơ-le gas CH1 **chạy theo bit lệnh** (`IOConfig.h:35-39`). Firmware tự ghi: **ép tắt mỗi vòng quét** khi mẻ đang chờ lồng nguội xuống dưới (nhiệt nạp − `$M9`) (`Program.h:1858-1860`); bật khi tới ngưỡng đó mà chưa có lửa (`:1849-1853`); tắt khi quá nhiệt (`:1692-1707`), hết giờ chờ lửa (`:1885`), BT vượt nhiệt nạp quá 5 lần dung sai (`:1926-1929`), xả hoặc dừng khi `$M37` = 1 (`:2274-2275, :2328-2330`), lỗi Modbus 5 lần liên tiếp — chốt tới khi mọi thiết bị trả lời lại (`Modbus_Master.h:28-82`, `Define.h:51`). | **Có:** tín hiệu lửa `gasSignal = !READ_CH1` → W40060 (`IOConfig.h:20`, `Modbus_Master.h:755-757`) | Không khoá | E2; E3 (kịch bản B: lửa không lên → 410, 414, gas tắt) |
| W40007 `CHARGE_BTN` | Charge · Nạp liệu | Rơ-le CH3 theo bit (`IOConfig.h:53-57`). **Ở bước chờ nạp của mẻ** (`Program.h:1933-1977`): bấm — hoặc firmware tự bấm khi BT vào dải nhiệt nạp ± `$M10` (chỉ khi `$M23` > 0, `:1917-1923`) — thì ghi nhiệt nạp, chạy đồng hồ rang, bật lấy mẫu đồ thị, **tự đóng sau `$M1` giây** (`:2604-2613`). **Bấm từ HMI ở mọi lúc khác: cửa mở tới khi bấm lại, không tự đóng.** Mở từ PC/app thì có tự đóng (`Modbus_Slave.h:311-316`, `PC_Link.h:414-418`). | Không có cảm biến vị trí | Không khoá, không hỏi | E2 |
| W40008 `DROP_BTN` | Drop · Mở trống | Rơ-le CH4 theo bit (`IOConfig.h:60-64`). **Trong mẻ, từ bước chờ nạp trở đi** (`Program.h:2263-2312`): bấm — hoặc tự xả ở rang tự động khi BT ≥ nhiệt xả và đã nạp quá `$M59` giây (`:2247-2254`) — thì: rang thường tắt START và chốt file ghi; gas tắt nếu `$M37` = 1; trả quyền cho thợ; chạy chuỗi làm nguội nếu `$M22` > 0; **tự đóng sau `$M2` giây** (`:2623-2636`). **Bấm trước bước chờ nạp hoặc ngoài mẻ: cửa mở tới khi bấm lại.** Mở từ PC/app có tự đóng (`Modbus_Slave.h:319-324`, `PC_Link.h:419-423`). | Không có cảm biến vị trí | Không khoá — "thợ phải bấm xả được mọi lúc" (`:2246`) | E2 |
| W40009 `ESCAPE_BTN` | Escape · Mở khay | Rơ-le CH5 theo bit (`IOConfig.h:67-71`). Chuỗi làm nguội tự mở khi hết `$M22` giây (nếu tự xả khay đang bật), tự đóng sau `$M3` giây (`Program.h:2906-2932, :2959-2980`). Mở tay ở chế độ "chỉ làm nguội" (`$M53` = 0, bản có cờ = 1): tự đóng sau `$M3 + $M60` giây, còi trước 5 giây (`:2708-2763`). **Bản M03 hiện tại (cờ = 0): mở tay từ HMI không tự đóng.** Mở từ PC/app khi PC Control đang bật: tự đóng sau `$M3` giây (`:2769-2788`). | Không có cảm biến vị trí | Không khoá, không hỏi | E2 |
| W40005 `COOLING_BTN` | Cooling · Làm nguội | Rơ-le CH2 theo bit (`IOConfig.h:46-50`). Chuỗi (`Program.h:2866-2982`): bật quạt làm nguội + cào trộn → (tách đá) → (mở khay) → tắt. Thợ tắt giữa chừng thì huỷ chuỗi và tắt cào trộn (`:2665-2674`). | Không | Khoá B6 (màn 1, 2) — hiện luôn mở | E2 |
| W40004 `MIXER_BTN` | Mixer · Cào trộn (màn 2); Mixer · Mixer (màn 1) | Rơ-le ngoài CH2, Modbus ID 7 (`Modbus_Master.h:570-576`). Chuỗi làm nguội tự bật/tắt cùng quạt (`Program.h:2871-2874, :2911-2914, :2963-2966`). | Không | Khoá B6 | E2 |
| W40003 `DRUM_FAN_BTN` | Drum + Air · Trống / Gió | Rơ-le ngoài CH1 (`Modbus_Master.h:561-567`). **Khi BT hoặc ET > 80 °C mà nút đang tắt, firmware tự bật lại trong khoảng 1 giây** (`Program.h:76-83, :1676-1689`) — tức là không tắt được khi máy còn nóng. | Không (tốc độ trống thực: W40085) | Khoá B6 | E2 |
| W40012 `AB_BTN` | Afterburner · Lọc khói | Rơ-le CH6 theo bit (`IOConfig.h:75-79`). Tự bật khi đã qua TP, đã nạp hơn 60 giây và BT ≥ `$M7` (`Program.h:2362-2372, :2823-2828`). Sau khi xả: chạy thêm `$M27` giây rồi tắt, `$M27` = 0 thì tắt ngay (`:2852-2860, :2647-2654`). Thợ tắt tay thì không tự bật lại trong mẻ đó (`:2843-2849`). | Không | Không khoá | E2 |
| W40010 `DESTONER_BTN` | Destoner · Tách đá | Rơ-le CH7 (`IOConfig.h:82-86`). Chuỗi làm nguội tự bật trước khi hết giờ `$M26` giây, chạy `$M19` giây (`Program.h:2897-2904, :2677-2687`); bỏ qua khi `$M19` = 0 hoặc ở chế độ chỉ làm nguội. | Không | Không khoá (màn 1) | E2 |
| W40006 `FEEDER_BTN` | Loader · Hút liệu | Rơ-le CH8 (`IOConfig.h:89-93`). Rang tự động nhiều mẻ tự bật sau DE khi cân còn đủ (`Program.h:2197-2216, :2381`). Tự tắt theo cân đích `$M32` / thời gian `$M14`. | Cân: W40084 | Khoá B6 | E2 phần bật; **E1 phần tắt** (chưa đọc `Program.h:2402-2599`) |
| W40040 `WU` | START / STOP (màn 14 Preheat) | Chạy/dừng làm nóng lồng (`Preheat_PID.h`). Không chạy khi START = 1 hoặc đang dò PID gió (`Program.h:1730`); bấm START mẻ thì làm nóng bị đóng, giữ nguyên trạng thái gas (`:1732-1749`). Macro nút: tắt dò PID gió (`macro-v26.txt:654-657`). | Mã trạng thái nhóm 21–47 | Không khoá | E2 khung; **E1 chi tiết** (chưa đọc hết `Preheat_PID.h`) |
| W40023 `MANUAL_AUTO` | MANUAL / AUTO (màn 2) · Switch to AUTO (màn 1) | Đổi `progStatus` **ngay, kể cả giữa mẻ** (`Modbus_Master.h:671-679`): 0 = rang thường (ghi file), 1 = rang tự động (phát lại hồ sơ). App cũng đổi được (`PC_Link.h:469-475`). | W40023 | Màn 1: khoá B2. **Màn 2: không khoá** (F-05). Sau khi bấm mở popup 17/18 (`macro-v26.txt:248-253, 262-269`) | E2 |
| W40014 `PC_CONTROL_BTN` | PC Control · Điều khiển PC | Cho PC/app cầm gas, gió, trống ở những trục **không** đang ở nguồn tự động (`Program.h:2790-2815`). | W40015 (chỉ nguồn gas) | Khoá B2 | E2 |
| W40032 `AUTO_PID_AIR_TU` | nút dò PID gió (màn 9) | Bật: quét gió; tắt: dừng (`Modbus_Master.h:690-694`). Bị huỷ nếu đang làm nóng (`Program.h:1716-1721`). Macro: mở popup tiến trình màn 20 (`macro-v26.txt:409-412`). | W40125 (%) | Khoá B2 | E2 |

### 1.2 Lệnh hồ sơ

| Địa chỉ | Nút | Tác dụng | Khoá / xác nhận | Mức |
|---|---|---|---|---|
| W40201…W40230 | 30 công tắc chọn hồ sơ (màn 6, 12, 13) | Macro HMI đặt W40016 = số ô và tắt các công tắc khác (`macro-v26.txt:287-356` và các khối tương tự). Firmware thấy W40016 đổi thì bật trình nạp (`Modbus_Master.h:628-633`); trình nạp chỉ chạy khi HMI đứng ở màn 6/12/13 hoặc app yêu cầu (`Program.h:487`). Kết quả: W40121 (% nạp), W40119 (1 = thành công). **Firmware không kiểm "đang có mẻ".** | Khoá B2 | E2 |
| W40039 | Refresh | Firmware quét lại ngày giờ các hồ sơ (`Modbus_Master.h:696-699`) | — | E2 |
| W40018 (màn 8) | Delete · Đồng ý | Firmware **xoá file của ô đang chọn rồi tạo lại một file khung chỉ có dòng tiêu đề** (`Modbus_Master.h:641-646` → `Program.h:289-323`); đường xoá hẳn file (`:267-286`) không có chỗ nào gọi. Macro nút: xoá 30 ô tên bắt đầu từ `$M100` — tức **luôn là tên của ô 1** (`macro-v26.txt:387-389`) → PH-13, PH-20 | Hộp Có/Huỷ (màn 8). Nút vào màn 8: khoá B4; có cấp 2 ở màn 6, **không có cấp ở màn 12, 13** (PH-15) | E2 |
| W40019 (màn 11) | Delete all · Xoá toàn bộ | Firmware xoá `0.csv`…`30.csv` (`Modbus_Master.h:649-655`, `Program.h:325-335`); macro xoá toàn bộ tên (`macro-v26.txt:393-396`) | Hộp riêng (màn 11); nút vào: khoá B2, cấp 2; chỉ có ở màn 6 | E2 |
| W40107, W40110 | Ô nhập mốc DE, FCs của hồ sơ (màn 6, 12, 13) | Sửa mốc nhiệt DE/FCs mà rang tự động dùng để chia vùng bù gas (`Program.h:926-931`). **Macro sau khi nhập: `if $M5>0 → $M4=0`** (`macro-v26.txt:342-349, 415-422`) → trần bù gas trước DE về 0 → PH-14 | Không khoá, cấp 0 | E2 |

### 1.3 Công tắc và ô ghi thẳng vào cài đặt `$M`

| Địa chỉ | Chỗ | Nghĩa (đã đối chiếu mã) | Mức |
|---|---|---|---|
| `$M33` | màn 1, công tắc không chữ | Bật hút liệu tự động theo cân (`Program.h:2201`) | E2 (nhãn E1) |
| `$M47` | màn 25 | Bật điều áp hút (PID gió). Khi bật, gió chạy theo `$M48`, bỏ qua `$M35` (`AnalogConfig.h:321-340`). Trình tự rang tự lưu lúc START và trả lại lúc xả/dừng (`Program.h:1774, :2288, :2353`) | E2 |
| `$M53` | màn 9, công tắc không tiêu đề | 1 = tự mở cửa xả khay sau làm nguội; 0 = chỉ làm nguội. **Firmware chỉ nghe khi build với cờ `MACHINE_HAS_AUTO_ESCAPE_SWITCH = 1`** (`Program.h:1661-1672`). Bản M03 hiện tại: cờ 0 → công tắc không có tác dụng, luôn tự mở | E2 |
| `$M29` | màn 25 | Loại đầu đốt: 0 = thường (chờ tín hiệu lửa), 1 = premix (không chờ) (`Program.h:1877, :1904-1908`). Macro nền: premix thì ép `$M28` ≤ 50 (`macro-v26.txt:52-56`) | E2 |
| `$M37` | màn 25 | Auto-off: tắt gas khi xả và khi dừng chương trình | E2; E3 |
| `$M34`, `$M35`, `$M36` | màn 2: ô số + nút ± trống, gió, gas | Giá trị thợ đặt; firmware dùng khi nguồn của trục đó là thợ (`AnalogConfig.h:331, :348, :364`). **Ở rang tự động firmware ghi đè ba ô này mỗi giây theo hồ sơ** (`Program.h:1105, :1113, :1132`) → ô hiện số máy đang dùng, thợ sửa sẽ bị ghi lại | E2 |
| `$M48` | màn 2, 3: ô số + nút ± áp hút | Áp hút đặt, Pa. Rang tự động: firmware ghi đè theo hồ sơ (`Program.h:1096-1101, :1119-1120`) | E2 |
| `$M51`, `$M52` | màn 14: ô số + nút ± | Thời gian làm nóng (2…60; đơn vị theo nhãn HMI — E1) và nhiệt đích (150…230 °C) | E2 |

### 1.4 Nút chỉ thuộc HMI (firmware không đọc)

`W40152` (Có/Không/OK ở popup 16, 17, 18) · `W40150` (Close ở màn 20) · `$10` (Setup — macro mở/đóng menu) · `$777` (Cancel). E2: không có tên trong `Define.h`, không dòng firmware nào dùng (`dia-chi.csv`).

### 1.5 Kết luận cho thiết kế

1. **Nút dừng mẻ phải ghi đúng hậu quả.** "DỪNG" hiện nay không nói gas có tắt hay không. Đề xuất: nhãn "Dừng chương trình" kèm dòng trạng thái theo `$M37`: "Gas sẽ tắt" / "Gas KHÔNG tắt — thợ cầm lại gas". **Chữ và màu của nút chạy/dừng phải lấy theo W40001** (trạng thái thật của firmware), không theo vị trí công tắc W40151; macro nền được phép ghi W40151 = 0 khi W40001 = 0 (không vi phạm D18, vì không ghi W40001).
2. **Nạp, Xả, Mở khay, Làm nguội, Đốt khói, Tách đá, Hút liệu đều không có phản hồi vị trí.** Chữ trạng thái chỉ được ghi "Lệnh mở / Lệnh đóng", "Lệnh bật / Lệnh tắt". Riêng gas có phản hồi lửa → hiện được "Có lửa / Không có lửa" cạnh "Lệnh gas".
3. **Cửa mở bằng tay từ HMI không tự đóng**, trừ lần nạp và lần xả của chính mẻ đang chạy. Màn phải cho thấy rõ cửa đang ở lệnh mở.
4. **Ba chỗ firmware "giành nút" mà HMI không báo lý do** (mục 3.2): trống + quạt hút bị giữ chạy khi nóng; gas bị ép tắt lúc chờ lồng nguội; gas bị chốt tắt khi lỗi truyền thông.
5. **Chưa có nút nào có bước xác nhận, trừ xoá hồ sơ và ghi đè hồ sơ.** R-SAF-02 viết "giữ nguyên cơ chế hiện có": với Nạp/Xả/Mở khay/Dừng thì cơ chế hiện có là **không có**. Có thêm hay không là quyết định của chủ máy (mục 7, câu 5).

---

## 2. Từ điển số liệu

Danh sách đủ: `tu-dien-so-lieu.csv` (81 ô nhập, 336 ô hiển thị). Nghĩa từng ô `$M1…$M61`: `Define.h:677-735` và skill `rang-ca-phe\references\registers-M.md` (có 1 chỗ sai đã thấy — PH-19). Luật hiển thị (E3 từ 03/10): **số hiện = giá trị thô × Gain / 10^số lẻ**.

Đã kiểm bằng script: **cả 51 ô nhập số đều có khoảng min–max.** Chưa rõ khoảng này tính theo giá trị thô hay giá trị hiển thị khi ô có số lẻ — kiểm ở T-KPD (AP0).

### 2.1 Số đo trên màn vận hành

| Địa chỉ | Tên firmware | Nghĩa · đơn vị | Thang thô | Định dạng HMI v26 | Nguồn |
|---|---|---|---|---|---|
| W40061 | `BT_HMI` | Nhiệt độ hạt, °C | ×10 | 3 số + 1 lẻ | Đo; chỉ ghi khi đổi (`Modbus_Master.h:683-685`) |
| W40062 | `ET_HMI` | Nhiệt độ khí thải, °C | ×10 | 3+1 | Đo (`:686-688`) |
| W40063, W40064 | `ROR_BT_HMI`, `ROR_ET_HMI` | Tốc độ tăng nhiệt, °C/phút | ×100 | Gain 0,1; 3+1 | Tính trong firmware (`:788-794`) |
| W40068, W40069 | `MIN_HMI`, `SEC_HMI` | Thời gian rang (phút : giây) từ lúc nạp | 1 | 2+0 | Firmware; **chỉ ghi khi không làm nóng** (`:776-786`) |
| W40065, W40066, W40067 | `AIRFLOW_HMI`, `DRUM_HMI`, `GAS_HMI` | **Giá trị firmware đang xuất** cho gió, trống, gas, % | ×10 | Gain 0,1; 3+0 (màn 3) | Firmware (`:759-774`) |
| W40085 | `DRUM_SPD` | Tốc độ trống thực, vòng/phút | tần số biến tần ×100 | Gain 0,098; 2+1 | Biến tần trống (`:873-877`) |
| W40086 | `DIFF_AIR` | Áp hút, Pa | 1 | 5+0 | Cảm biến áp (`:879-881`). **Dấu chưa rõ** (HMI đặt 50…250 dương; máy ảo dùng số âm) — E1 |
| W40084 | `NETW` | Khối lượng cân, kg | **×100** (`:868-871`) | **3+1 → hiện gấp 10** (PH-12) | Đầu cân |
| W40124 | — | Đèn "cân thấp" màn 1: macro nền bật khi W40084 < 45 (`macro-v26.txt:57-61`) | — | Đèn | Macro HMI; ngưỡng viết cho thang ×10 (PH-12) |
| W40060 | `GAS_SIGNAL_HMI` | 1 = có tín hiệu lửa | 0/1 | Đèn | Đầu vào `READ_CH1` |
| W40015 | `CONTROL_NAVI` | Nguồn điều khiển **gas**: 0 thợ · 1 PC · 2 tự động (`Define.h:1036-1038`) | 0–2 | Chữ Hand / PC / Auto | Firmware (`Modbus_Master.h:663-665`) |
| W40041 | `STT` | Mã trạng thái mới nhất (luồng sự kiện) | 1–421 | Bảng cảnh báo | Firmware: 1 mã/giây; mã nghiêm trọng giữ 3 giây (FW-01) |
| W40125 | `TUNE_PERCENT` | % tiến trình dùng chung cho làm nóng và dò PID gió | 0–100 | Thanh + số (màn 14, 20) | Firmware (`:796-799`) |

### 2.2 Mốc rang — "đã ghi nhận" (firmware ghi; về 0 ở đầu mỗi mẻ, `Program.h:1795-1822`)

| Mốc | Nhiệt | Giờ | Ghi chú |
|---|---|---|---|
| Charge | W40082 | — | Khác 0 ⇔ đã nạp trong mẻ này |
| TP | W40070 | W40071 : W40072 | Mã 415 = TP **ước lượng** (trượt cửa sổ dò hoặc hết hạn cứng), không phải TP phát hiện (`Program.h:2025-2051`) |
| DE (vàng) | W40073 | W40074 : W40075 | Chốt khi BT ≥ `$M20` (`:2061`) |
| FCs | W40076 | W40077 : W40078 | Chốt khi BT ≥ `$M21` (`:2075`) |
| DEV | W40079 (thô = phần nghìn; hiện % với 1 số lẻ) | W40080 : W40081 | `:2089-2092` |
| Drop | W40083 | — | Khác 0 ⇔ đã xả |

Ngưỡng do thợ đặt (khác "đã ghi nhận"): `$M20` (DE), `$M21` (FCs), `$M23` (nhiệt nạp). **Rang tự động dùng hai bộ mốc khác nhau:** chốt mốc DE/FCs theo `$M20`/`$M21` trên HMI, nhưng chia vùng bù gas theo mốc của hồ sơ W40107/W40110 (`Program.h:926-931`).

### 2.3 Ô có vấn đề về nghĩa, thang hoặc khoảng — xử lý ở AP1/AP4 hoặc vá riêng

| # | Ô | Vấn đề | Bằng chứng | Mức |
|---|---|---|---|---|
| 1 | W40084 khối lượng cân (màn 1) | Firmware gửi thang ×100 từ commit `60bed05` (22/07/2026); HMI v26, v27 và bản đã giao 100926 vẫn hiển thị 1 số lẻ → **hiện gấp 10**. Hai macro HMI dùng cùng số này cũng lệch thang: đèn cân thấp (W40084 < 45) và macro kẹp cân đích (`$M32 ≥ W40084`, `macro-v26.txt:254-257`) | `Modbus_Master.h:868-871`; ảnh mô phỏng 04/10 ("300.0" khi phễu 30 kg) | E3 hiển thị; E2 hai macro |
| 2 | `$M32` cân đích (màn 1) | Khoảng nhập 0…7 trên máy 30 kg, cả ở bản đã giao | `tu-dien-so-lieu.csv` | E2; kiểm đơn vị ở T-KPD |
| 3 | `$M48` áp hút đặt | Màn 2 cho 50…250, màn 3 cho 80…200. Firmware **không kẹp**; mã 134 "kẹp 90–250 Pa" có định nghĩa nhưng không có chỗ phát | CSV; `MachineStatus.h:149`; `Modbus_Master.h:409-412` | E2 |
| 4 | `$M9` "Gas turn-on temp (°C)" | Không phải nhiệt độ tuyệt đối mà là **khoảng lùi dưới nhiệt nạp**: bật gas khi BT ≤ nhiệt nạp − `$M9`; trên ngưỡng đó firmware ép gas tắt và đứng chờ, không báo mã nào lên màn (mã 53 bị lọc) | `Program.h:1846-1860`; rang thử 03/10 | E2; E3 |
| 5 | `$M23` nhiệt nạp | HMI lưu thang ×10 (ô 3+1), firmware dùng thẳng (`Modbus_Master.h:254-257`). Các ô nhiệt khác (`$M7`, `$M9`, `$M10`, `$M20`, `$M21`) lưu thang ×1 rồi firmware nhân 10 → **hai kiểu thang lẫn nhau** | `:175, :186, :192, :239, :245` | E2 |
| 6 | `$M30` "Early cooling offset (0.1°C)" | Đơn vị nhập 0,1 °C (2 = 0,2 °C); ô 2 số nguyên, 0…10 | `Modbus_Master.h:310`; `Program.h:2256` | E2 |
| 7 | `$M4`, `$M5`, `$M31` "max step (%)" | Là **trần mức gas được cộng/trừ so với gas của hồ sơ** ở ba vùng (TP→DE, DE→FCs, sau FCs), không phải bước mỗi lần. HMI cho 10…50 | `Program.h:918-931, :1111, :1126-1128` | E2 |
| 8 | `$M4` bị macro đưa về 0 | Sửa mốc DE hoặc FCs của hồ sơ (màn 6, 12, 13) là macro ghi `$M4 = 0` → từ đó rang tự động **không bù gas ở vùng trước DE**, cho tới khi có người nhập lại `$M4` ở màn 5 (PH-14) | `macro-v26.txt:342-349`; `Program.h:879-881, :926-927` | E2; thử ở T-KPD |
| 9 | `$M27` "Afterburner restart delay (s)" | Nhãn sai nghĩa: đây là **thời gian đốt khói chạy thêm sau khi xả** rồi mới tắt | `Program.h:2647-2654, :2852-2855` | E2 |
| 10 | `$M8` "Charge gas (%)" | Là mức gas firmware đặt **trong lúc gia nhiệt chờ nạp** (từ khi có lửa tới khi vào bước chờ nạp) | `Program.h:1880, :1906` | E2 |
| 11 | `$M1`, `$M2`, `$M3` thời gian mở cửa | Khoảng 10…100, 15…100, 15…250 giây; thợ không thấy khoảng này trên màn (khách B10) | CSV | E2 |
| 12 | `$M11` (màn 2, không nhãn) | Là **số mẻ lặp lại** ở rang tự động (1…15); chú thích `Define.h:687` ghi nhầm "Sample" | `Program.h:2120-2141` | E2 |
| 13 | `$M38…$M44` (màn 30) "W ThresHigh", "DifHigh"… | Ngưỡng cân, dung sai nạp ba mức, lực hút; nhãn viết tắt | `Define.h:712-718` | E1 — chưa đọc khối cân |
| 14 | `$M49`, `$M50` "MinPT", "MaxPT" | Giới hạn dưới/trên của cảm biến áp, Pa | `Define.h:723-724` | E2 |
| 15 | `$M22` (màn 1) | Thời gian làm nguội, giây (0…900). **0 = không chạy chuỗi làm nguội sau khi xả** (`Program.h:2293`) | CSV; mã | E2 |

Ghi chú: `$M13` (tốc độ Modbus PC) — HMI cho 9600…57600 và firmware dùng đúng giá trị đó (`Modbus_Slave.h:39-44`); không có vấn đề.

---

## 3. Bảng lý do khoá

### 3.1 Khoá của HMI v26

Một phần tử bấm được khi bit khoá = 0; bit = 1 thì hiện biển cấm (E3 từ 03/10). Đếm bằng `script\tom_tat_khoa.py`.

| Bit | Ai ghi | = 1 khi | Khoá gì | Chữ lý do đề xuất | Mức |
|---|---|---|---|---|---|
| B2 `LOCK_BUTTON` | Firmware | Mẻ đang chạy (`Program.h:1836`); về 0 khi dừng, xả ở rang thường, hết vòng mẻ, lỗi mồi, cửa kẹt (`:1898, :2113, :2123, :2161, :2268, :2358`) | 51 phần tử: chọn hồ sơ (màn 6, 12, 13), PC Control, Switch to AUTO (màn 1), Delete all, cài đặt màn 9, 14, 25 | "Đang có mẻ" | E2; E3 |
| B3 `LOCK_START` | Macro nền (`macro-v26.txt:10-33`) | **Ở màn 2:** chỉ khi cửa xả đang ở lệnh mở (W40008 = 1). **Ở màn khác:** hồ sơ đã nạp (W40119 = 1) thì cũng theo cửa xả; hồ sơ chưa nạp + chế độ tự động thì khoá **và ép START = 0** | START (màn 2, 3); nút sang màn hồ sơ ở màn 3 | "Cửa xả đang mở" · "Chưa nạp hồ sơ" | E2 |
| B4 `LOCK_DEL` | Macro nền (`:39-47`) | Đang có mẻ (W40001 = 1) **hoặc** chưa chọn ô hồ sơ (W40016 = 0) | Nút Delete (màn 6, 12, 13) | "Đang có mẻ" · "Chưa chọn hồ sơ" | E2; E3 (B4 = 1 khi chưa chọn ô) |
| B5 | Macro nền (`:34-38`) | Chế độ tự động (W40023 = 1) | **Không phần tử nào dùng** | — | E2 |
| B6 `LOCK_FEEDER` | Firmware ép = 0 mỗi vòng quét (`Modbus_Master.h:96-103, :491-501`) | Không còn trường hợp nào | Loader, Drum + Air, Mixer, Cooling | Khoá chết — **đề nghị bỏ ở v28** | E2 |
| B8 | Macro đồng hồ (`macro-v26.txt:72-76`) | Chế độ tự động | Nhiệt nạp `$M23` (bấm được khi = 0) · số mẻ lặp `$M11` (bấm được khi = 1) | "Lấy từ hồ sơ" · "Chỉ dùng ở rang tự động" | E2 |
| B10, B11 | Macro đồng hồ (`:77-84`) | B10 = (`$M47` = 1), B11 = (`$M47` = 0) | Ẩn/hiện nhóm "gió %" ↔ "áp hút Pa" (15 phần tử, màn 2, 3) | — | E2 |
| Coil mới `Bm` (v28, D18) | Macro nền | W40001 = 1 | Nút chế độ (màn 1, màn 2) | "Đang có mẻ — không đổi chế độ" | thiết kế |

Hệ quả đã biết (D4, D18): ở màn 2, chế độ tự động **bấm START được khi chưa nạp hồ sơ** (macro nút ghi thẳng W40001 = 1, macro nền ở màn 2 không xét hồ sơ).

### 3.2 Trạng thái do firmware giữ — HMI v26 không báo lý do

| Cơ cấu | Firmware làm gì | Khi nào | Chữ lý do đề xuất | Dẫn mã |
|---|---|---|---|---|
| Trống + quạt hút | Tự bật lại nếu thợ tắt | BT hoặc ET > 80 °C | "Máy còn nóng (> 80 °C) — giữ trống và quạt hút chạy" | `Program.h:76-83, :1676-1689` |
| Gas | Ép tắt mỗi vòng quét | Sau START, lồng còn nóng hơn (nhiệt nạp − `$M9`) | "Chờ lồng nguội tới … °C" | `Program.h:1858-1860` |
| Gas | Chốt tắt tới khi mọi thiết bị trả lời lại | Một thiết bị Modbus lỗi 5 lần liên tiếp | "Mất truyền thông — gas bị khoá" | `Modbus_Master.h:28-82` |
| Gas | Cắt | BT > 250 °C; ET > 350 °C; ET > 300 °C mà BT < 150 °C | theo mã 401 / 264 / 267 | `Program.h:86-91, :1692-1707` |
| Đốt khói | Không tự bật lại trong mẻ | Thợ đã tắt tay | "Đã tắt tay — không tự bật lại trong mẻ này" | `Program.h:2843-2849` |
| Dò PID gió | Huỷ | Đang làm nóng lồng | mã 418 | `Program.h:1716-1721` |
| Làm nóng lồng | Đóng lại | Bấm START mẻ | mã 31 | `Program.h:1732-1749` |

Ba dòng đầu cần **thanh ghi trạng thái từ firmware** mới hiện đúng lý do (đề nghị cho FW-02); trước đó v28 chỉ hiện được qua dòng mã trạng thái.

### 3.3 Sáu lý do chuẩn của R-SEM-04 và chỗ dùng

**Chưa tới** (mốc rang chưa xảy ra) · **không áp dụng** (số mẻ lặp ở rang thường) · **bị khoá** (đang có mẻ; cửa xả mở; chưa chọn hồ sơ) · **mất dữ liệu** (mất kết nối board — R-SEM-07) · **cần quyền dịch vụ** (nhóm cài đặt) · **firmware không hỗ trợ** (`$M53` khi cờ build = 0).

---

## 4. Nguồn tín hiệu cho thanh tiến trình

Firmware **không gửi số bước `progStep`, `coolStep`, `abStep` lên HMI**, và luồng mã trạng thái W40041 là sự kiện, không bền. Nhưng có hai nguồn bền dùng được ngay, không cần sửa firmware (E2):

**a) Ba cờ giai đoạn do firmware gửi sẵn — HMI v26 chưa dùng** (`updateRoastPhaseFlags()`, `Program.h:1638-1659`, gọi mỗi vòng ở `main.cpp:145`; chỉ ghi khi tổ hợp đổi):

| Thanh ghi | = 1 khi | Về 0 khi |
|---|---|---|
| W40094 `showPointDry` | START = 1 và đã qua bước nạp (đang ở pha làm khô trở đi) | START = 0 |
| W40095 `showPointMaillard` | START = 1 và đã qua DE | START = 0 |
| W40096 `showPointDEV` | START = 1 và đã qua FCs | START = 0 |

Ba cờ cộng dồn (đã vào pha nào thì giữ sáng tới hết mẻ). Lưu ý: rang thường tắt START ngay lúc xả nên ba cờ tắt cùng lúc với xả; rang tự động giữ tới khi hết vòng mẻ. W40093 `showPointCharge` chỉ có định nghĩa, firmware không ghi (`Define.h:420`).

**b) Suy từ thanh ghi lệnh và mốc đã ghi nhận:**

| Ô tiến trình | Điều kiện |
|---|---|
| Làm nóng | W40040 = 1 |
| Mẻ đang chạy | W40001 = 1 |
| Gia nhiệt chờ nạp | W40001 = 1 và W40082 = 0 |
| Đã nạp | W40082 ≠ 0 (hoặc W40094 = 1) |
| TP · DE · FCs | W40070 ≠ 0 · W40073 ≠ 0 (hoặc W40095 = 1) · W40076 ≠ 0 (hoặc W40096 = 1) |
| Đã xả | W40083 ≠ 0 |
| Khay nguội đang chạy | W40005 = 1 (là lệnh) |
| Tách đá · Đốt khói | W40010 = 1 · W40012 = 1 (là lệnh) |

Đã kiểm theo danh mục của gói: `autoEscapeEnabled()` (`Program.h:1661-1672`) chỉ đọc cờ build và `$M53`; `coolStep` (3 bước, `:2866-2982`) và `abStep` (2 bước, `:2821-2862`) không được gửi lên HMI.

Giới hạn: các bước "chờ lồng nguội", "chờ lửa", "gia nhiệt tới nhiệt nạp", "chờ thợ nạp", "vòng mẻ kế" không phân biệt được trên HMI (mã 53, 54, 56, 64, 65 bị lọc có chủ ý). Muốn hiện phải có thanh ghi bước (FW-02).

---

## 5. Nhãn song ngữ

Dựa từ điển LBL-001…055 của Codex (`112_Quanly\134_HoTro_KhachHang\260921_PhanHoi_KhachBaLan\261003_PhanTich_HMI_Auto_v1\03_DacTa_HMI_Va_TuongTac.md:392-612`), đã đối chiếu lại với firmware.

| Chỗ | Hiện tại (EN · VI) | Đề xuất (EN · VI) | Nguồn | Trạng thái |
|---|---|---|---|---|
| Nút chạy mẻ | START · BẮT ĐẦU | Start batch · Bắt đầu mẻ | mục 1.1 | Dùng được |
| Nút dừng mẻ | STOP · DỪNG | Stop program · Dừng chương trình (+ dòng "Gas: tắt / không tắt") | mục 1.5 | Dùng được |
| Chế độ | MANUAL / AUTO | MANUAL ROAST / AUTO ROAST · RANG THƯỜNG / RANG TỰ ĐỘNG | TK7 | Dùng được |
| Gas | Ignition · Bật lửa | Gas command · Lệnh gas; đèn riêng: Flame detected / No flame · Có lửa / Không có lửa | R-SEM-02 | Dùng được |
| Nạp | Charge · Nạp liệu | Charge · Nạp liệu | LBL-010 | Dùng được |
| Xả | Drop · Mở trống | Drum drop · Mở cửa trống | LBL-008 | Dùng được |
| Mở khay | Escape · Mở khay | Tray discharge · Mở cửa xả khay | LBL-009 | Chờ xác nhận cơ khí |
| Làm nguội | Cooling · Làm nguội | Cooling fan · Quạt làm nguội | LBL-012 | Dùng được |
| Tay đảo | Mixer · Cào trộn (màn 2); Mixer · Mixer (màn 1) | Mixer · **Tay đảo** (thống nhất hai màn) | Chủ máy tự đặt ở G0b (không chọn "Cào trộn", không chọn "Tay gạt" của LBL-011) | **Chủ máy chốt 04/10** |
| Đốt khói | Afterburner · Lọc khói | Afterburner · **Buồng đốt khói** | tên trong manual đã giao; LBL-034 dùng "bộ đốt khói" | **Chủ máy chốt 04/10** |
| Trống + gió | Drum + Air · Trống / Gió | Drum + exhaust fan · Trống + quạt hút | `Modbus_Master.h:565` | Chờ xác nhận |
| Làm nóng | Preheat · Sấy nóng | Preheat · **Làm nóng lồng** | chữ cảnh báo 021–044 | **Chủ máy chốt 04/10** |
| `$M1`, `$M2`, `$M3` | Charge door open (s) · Drum drop open (s) · Tray escape open (s) | Charge door open duration (s) · Thời gian mở cửa nạp (s); Drum door open duration · Thời gian mở cửa trống; Cooling tray discharge duration · Thời gian mở cửa xả khay — kèm "Allowed range · Dải cho phép" | LBL-022…025 | Dùng được |
| `$M4`, `$M5`, `$M31` | Before DE - max step (%)… | Auto gas correction limit before DE (%) · Trần bù gas tự động trước DE (%) — tương tự cho DE→FCs và sau FCs | LBL-028…030 (tạm, "bước") → **đã kiểm: là trần, không phải bước** (mục 2.3 #7) | Dùng được |
| `$M8` | Charge gas (%) | Gas while heating to charge (%) · Gas khi gia nhiệt chờ nạp (%) | LBL-032; mục 2.3 #10 | Dùng được |
| `$M9` | Gas turn-on temp (°C) | Gas restart temperature drop (°C) · Độ giảm nhiệt để bật lại gas (°C) + chú thích "so với nhiệt nạp" | LBL-033 — **đã kiểm firmware: đúng nghĩa** | Dùng được |
| `$M10` | Charge temp tolerance (°C) | Charge temperature tolerance (°C) · Dung sai nhiệt độ nạp (°C) | LBL-031; thang ×10 đã kiểm | Dùng được |
| `$M27` | Afterburner restart delay (s) | Afterburner run-on after drop (s) · Đốt khói chạy thêm sau khi xả (s) | LBL-035 sai nghĩa (mục 2.3 #9) | Dùng được |
| `$M30` | Early cooling offset (0.1°C) | Early cooling offset (°C) · Độ lệch bật làm nguội sớm (°C) | LBL-036; thang 0,1 °C đã kiểm | Dùng được nếu đổi ô sang 1 số lẻ |
| `$M53` | (không tiêu đề) OFF / ON | Tray discharge mode · Chế độ xả khay: Auto tray discharge / Cooling only · Tự động xả khay / Chỉ làm nguội | LBL-001, 002, 004 | Dùng được |
| `$M11` | (không nhãn) | Batches to repeat · Số mẻ lặp lại | mục 2.3 #12 | Dùng được |
| `$M38…$M44` | W ThresHigh, DifHigh… | — | — | **Chờ xác minh** (đọc khối cân) |
| `$M49`, `$M50` | MinPT, MaxPT | Pressure sensor lower / upper limit (Pa) · Giới hạn dưới / trên cảm biến áp (Pa) | mục 2.3 #14 | Dùng được |
| Ô bị khoá vì quyền | — | Service access required · Cần quyền dịch vụ | LBL-055; D17 | Dùng được |

Dấu thập phân: phần tử số của Delta dùng dấu chấm; chữ tĩnh trên màn cũng dùng dấu chấm cho thống nhất (xác nhận ở T-FONT).

---

## 6. Truy vết yêu cầu khách

| Mã | Nhu cầu | Trạng thái sau AP0b |
|---|---|---|
| B4 | Tắt được tự xả khay | **Nguyên nhân phàn nàn chưa rõ.** Phản hồi nêu máy CMS-12. Với máy 30 kg đã giao (`100926`): cờ firmware = 1 (`Config.h:598` của gói đó) và HMI có công tắc `$M53` ở màn 1, tiêu đề "Auto escape · Tự động escape", OFF/ON → về nguyên lý tắt được. Phải xác minh trên đúng bản của máy khách. Với v28: tiêu đề và hai lựa chọn rõ nghĩa (mục 5); hiện "firmware không hỗ trợ" khi cờ = 0 |
| B5 | Người mới không hiểu icon | Mọi nút có chữ (mục 5); kiểm bằng P17 |
| B6 | Tên cài đặt khó hiểu | 15 ô ở mục 2.3; còn `$M38…$M44` chờ xác minh |
| B7 | Drop/Escape ngược thứ tự | Thứ tự dock: Nạp → Mở cửa trống → Mở cửa xả khay; địa chỉ giữ W40007/8/9 |
| B8 | Giá trị con trỏ đồ thị đè số | Vào v28: con trỏ native của đồ thị + thẻ số riêng; chừa 40 px trên cùng của phần tử đồ thị (T-CURSOR đạt ở AP0; ĐNTĐ-09) |
| B9 | Hồ sơ tham chiếu | AP5 |
| B10 | Giới hạn thời gian khó hiểu | Hiện "Dải cho phép" cạnh ô (mục 2.3 #11) |
| Q01 | Auto dùng gì, ai được chỉnh | Mục 8 + chữ nguồn tại từng cơ cấu |

---

## 7. Câu hỏi cho thợ rang và chủ máy

1. Giữa mẻ có sửa ngưỡng DE/FCs (`$M20`, `$M21`) không? (quyết ô ngưỡng nằm ở đâu — lưới 5.4)
2. Đứng đọc BT/ET từ bao xa khi nạp và khi xả? (xác nhận 1,5 m — D13)
3. Có đeo găng khi bấm màn hình không, loại găng nào? (P14)
4. Nhiệt nạp có chỉnh giữa hai mẻ rang thường không? (ô nhập nằm trên màn vận hành hay màn hồ sơ)
5. Có muốn thêm bước xác nhận khi bấm Nạp, Xả, Mở khay, Dừng chương trình không? Hiện không có. *Ý kiến Claude:* Nạp và Xả là thao tác đúng giây, không nên chèn hộp hỏi; nên tách xa, làm to và ghi rõ trạng thái. Với "Dừng chương trình" có thể dùng kiểu giữ 1 giây như app Roast Lab nếu T-BTN cho thấy panel làm được.
6. Chọn từ: "Cào trộn" hay "Tay gạt"; "Làm nóng lồng" hay "Sấy nóng"; "Buồng đốt khói" hay "Bộ đốt khói".
7. Trên máy thật, khối lượng cân ở màn Setup đang hiện đúng hay gấp 10? (PH-12)

### 7.1 Trả lời của chủ máy — 04/10/2026, cổng G0b (lệnh L17)

| # | Trả lời | Hệ quả cho thiết kế v28 |
|---|---|---|
| 1 | **Có sửa ngưỡng DE/FCs giữa mẻ.** | Ô ngưỡng `$M20`, `$M21` phải nằm trên màn vận hành và chạm được (ô ≥ 70 px, khe ≥ 14 px). KE-HOACH §5.4 đã có sẵn phương án này: hàng mốc cao 70 px, vùng vẽ đồ thị 710 × 422 — nhỏ hơn v27 8,4 %, lệch D10 (±1 %) → **ĐNTĐ-10**. Bố cục cụ thể chốt bằng mockup ở G1. |
| 2 | **Khoảng 1,5 m.** | Đúng giả định của D13: BT, ET cỡ 48 đậm. Không đổi thiết kế. |
| 3 | **Không đeo găng.** | Ô chạm 70 px, khe 14 px là đủ. Phần "thử đeo găng" của P14 không áp dụng cho máy này. |
| 4 | **Hiếm khi hoặc không chỉnh nhiệt nạp giữa hai mẻ rang thường.** | Ô nhập nhiệt nạp `$M23` rời màn vận hành, chuyển sang màn hồ sơ; màn vận hành chỉ hiển thị nhiệt nạp → **ĐNTĐ-11**. |
| 5 | **Không thêm gì.** | Nạp, Xả, Mở khay, Dừng chương trình vẫn bấm là chạy ngay, không hộp hỏi, không giữ nút. R-SAF-02 "giữ nguyên cơ chế hiện có" = không có bước xác nhận cho bốn nút này. Chống bấm nhầm chỉ còn dựa vào ô chạm 70 px, khe 14 px và thứ tự nút (R-NAV-04, R-NAV-06). |
| 6 | **"Tay đảo"** (chủ máy tự đặt) · **"Làm nóng lồng"** · **"Buồng đốt khói"**. | Đã ghi vào bảng nhãn ở mục 5. Dùng thống nhất trên mọi màn và trong chữ cảnh báo. |
| 7 | Nguyên văn: **"như cũ, ko sửa gì thêm"**. | Claude hiểu là: ô khối lượng cân, đèn cân thấp và macro kẹp cân đích **giữ nguyên như v26, v28 không sửa** (PH-12 không xử lý ở v28). Nếu chủ máy muốn nói khác thì báo trước G1. |

Ngoài 7 câu hỏi: tài liệu này được duyệt nguyên trạng, nên đề nghị bỏ khoá chết B6 ở v28 (mục 3.1) được chấp nhận. Coil B5 giữ lại, vì v28 dùng nó để ẩn/hiện phần tử theo chế độ (T-MODE phần b).

---

## 8. Nguồn điều khiển từng cơ cấu theo giai đoạn

Luật trong firmware (E2): mỗi trục có nguồn riêng `naviSourceGAS / AIR / DRUM`; trục nào không ở nguồn tự động thì theo PC khi bật PC Control, ngược lại theo thợ (`Program.h:2790-2815`). **Chỉ nguồn gas được gửi lên HMI** (W40015, `Modbus_Master.h:663-665`).

| Giai đoạn | Gas | Gió | Trống | W40015 | Dẫn mã | Mức |
|---|---|---|---|---|---|---|
| Rảnh | Thợ | Thợ | Thợ | 0 | `Define.h:1032-1034` | E2 |
| Làm nóng (PID) | Tự động | Tự động | Thợ | 2 | `Preheat_PID.h:342-343`; trả lại ở `:275-276` | E2 |
| START → chờ lồng nguội → có lửa → gia nhiệt tới nhiệt nạp (cả hai chế độ; **chỉ khi `$M23` > 0**) | Tự động (mức `$M8`) | Thợ | Thợ | 2 | `Program.h:1845-1908` | E2; **E3** (đo W40015 = 2, gas 32 %, `fw01_N`) |
| START khi `$M23` = 0 (nạp tay) | Giữ như trước | Thợ | Thợ | giữ | `Program.h:1861-1863` | E2 |
| Bước chờ nạp → xả, rang thường | Thợ | Thợ | Thợ | 0 | `:1937-1941` | E2 |
| Bước chờ nạp → xả, rang tự động | Tự động | Tự động | Tự động | 2 | `:1943-1947`; phát lại hồ sơ `:1087-1133` | E2 |
| Sau xả, hoặc dừng chương trình | Thợ | Thợ | Thợ | 0 | `:2283-2286, :2348-2351` | E2 |

Ba điều cần biết khi vẽ màn:
1. Nguồn đổi ngay khi **vào bước chờ nạp**, trước lúc hạt vào lồng; W40082 (đã nạp) trễ hơn.
2. Ở rang tự động firmware **ghi đè `$M34`, `$M35`, `$M36`, `$M47`, `$M48` mỗi giây** (`Program.h:1105-1132`): ô ± hiện đúng số máy đang dùng, và thợ sửa thì bị ghi lại sau tối đa 1 giây.
3. Ở rang thường, lúc vào bước chờ nạp gas nhảy từ mức `$M8` về giá trị thợ đặt `$M36`.

Quy tắc cho v28 trước khi có FW-02:
- **Gas:** khoá ô ± và ghi "Tự động" khi W40015 = 2; "PC" khi = 1; "Thợ" khi = 0 (tiếng Anh: Auto / PC / Hand, theo dòng W40015).
- **Gió, trống:** không khoá. Ghi "Hồ sơ" / "Profile" chỉ khi W40023 = 1 và W40082 ≠ 0 và W40083 = 0 (xấp xỉ: trễ vài giây ở đầu so với nguồn thật); các lúc khác không ghi nguồn. Khi FW-02 gửi nguồn riêng thì khoá theo nguồn thật. (Rev 5, ĐNTĐ-12: chữ cũ "Tự động (theo hồ sơ)" rút thành "Hồ sơ" vì không vừa ô 116 px; nghĩa: máy đang chạy theo hồ sơ, thợ sửa sẽ bị ghi lại sau tối đa 1 giây.)

---

## 9. Panel hoặc board khởi động lại; mất truyền thông giữa mẻ

| Việc | Kết quả | Mức |
|---|---|---|
| W40001, W40023 có nhớ qua tắt/bật panel không | Trên panel thật, vùng `{Link2}` trùng bộ nhớ trong `$n` (không giữ điện); chỉ `$M` giữ điện → sau khi panel bật lại, START và chế độ về 0 | E1 (theo tài liệu mô phỏng); thử ở C.6 #9 |
| Firmware làm gì trong lúc mất HMI | Sau 5 lần đọc lỗi liên tiếp: cắt gas và chốt tới khi mọi thiết bị trả lời (`Define.h:51`, `Modbus_Master.h:28-82, :730-735`) | E2 |
| Firmware làm gì khi HMI trở lại với thanh ghi = 0 | Áp ngay: START = 0 → huỷ mẻ (`Program.h:2319`); chế độ = 0 → rang thường (`Modbus_Master.h:671-679`); các nút lệnh = 0 → rơ-le nhả | E2 |
| **Board** khởi động lại | Ghi 0 vào W40001…W40020, tắt lấy mẫu đồ thị, nhả B2 và B6, tắt chuông, tắt làm nóng và dò PID (`main.cpp:75`, `Modbus_Master.h:84-111`) — nhưng chỉ một lần và chỉ khi lần đọc HMI đầu tiên thành công | E2 |
| Có lệnh nào tự phát lại không | Không: mọi thanh ghi lệnh về 0 (phía dừng). `$M` (cài đặt) giữ nguyên | E2 |
| HMI có biết board ngừng gửi không | Không. Firmware chỉ ghi khi giá trị đổi (`Modbus_Master.h:683-688, :755-891`). Lúc đồng hồ rang chạy, giây rang đổi mỗi giây — dùng làm nhịp tạm được | E2; thử ở T-HB |

Đánh giá: hướng phản ứng là an toàn (dừng, cắt gas), nhưng **mẻ đang rang bị huỷ và thợ không được báo lý do**. Đề nghị FW-02 mục 4 quyết.

---

## 10. Đổi hồ sơ giữa mẻ; khoá nút dừng khi cửa xả mở

| Câu hỏi | Trả lời | Mức |
|---|---|---|
| Firmware có chặn nạp hồ sơ khi mẻ đang chạy không | **Không.** `sdRead()` chạy mỗi vòng quét (`Program.h:1767`), chỉ cần W40016 đổi và HMI ở màn 6/12/13, hoặc app yêu cầu (`:487`; `PC_Link.h:458-467`). Chặn duy nhất là khoá B2 trên công tắc hồ sơ của HMI | E2 |
| Luật macro nền "tự động + hồ sơ chưa nạp → ép START = 0" có bảo vệ ca đổi hồ sơ giữa mẻ không | Không. Đổi sang một hồ sơ **hợp lệ khác** thì W40119 vẫn = 1 suốt lúc nạp (firmware chỉ ghi 0 khi không có ô hoặc nạp lỗi: `Program.h:479-480, :691, :802, :818`) → dữ liệu phát lại bị thay giữa mẻ. Luật này cũng không chạy khi đứng ở màn 2. Bỏ nó (D18) không làm mất lớp bảo vệ có ý nghĩa nào | E2 |
| Firmware có lý do nào buộc khoá nút dừng khi cửa xả mở không | Không thấy. Nhánh dừng chương trình chạy ở mọi bước (`Program.h:2316-2359`). Khoá B3 là logic của macro HMI | E2 |

Kết luận: **không cần đề nghị thay đổi cho D18** — giữ ba luật macro. FW-02 mục 5 (firmware bỏ qua đổi ô hồ sơ khi đang có mẻ) là cần, vì app đi vòng qua khoá của HMI.

Luật bảo vệ khác đang nằm trong macro nền, **phải giữ nguyên khi sửa macro ở AP3**: premix (`$M29` = 1) thì ép trần gas `$M28` ≤ 50 (`macro-v26.txt:52-56`; PH-18).

---

## 11. Mã trạng thái ↔ dòng cảnh báo HMI

Chạy `script\ma_chu.py` trên v26 và v27 (kết quả giống nhau):

- Firmware định nghĩa 290 mã; 100 mã có chỗ phát trong mã nguồn.
- HMI có 275 dòng cảnh báo, kích hoạt khi W40041 **bằng** mã; mỗi dòng có EN và VI; không có dòng nào cho mã firmware không định nghĩa.
- **Thiếu dòng cho đúng 15 mã: 45–50 và 413–421.** Trong đó 12 mã vừa có phát vừa qua bộ lọc: 48, 49, 50, 413–421.
- Sau FW-01, mã có phát mà bị bộ lọc chặn còn 16, đều là chặn có chủ ý: 13, 22, 24, 45, 46, 53, 54, 56, 64, 65, 111, 113, 114, 242, 243, 327.
- Lưu ý cấu hình (PH-01): với làm nóng PID, `Preheat.h` không biên dịch nên 413, 48, 49, 50 không bao giờ phát; mã mới thật sự lên màn là 414–421.
- Bản thử `thu-nghiem\OTL30A-T-ALM15.dpa` (v26 + 15 dòng): 290 dòng, không còn mã thiếu chữ; đã biên dịch và chạy — hiện đúng.

Hai giới hạn đo được của bảng cảnh báo (E3): mã phải đứng yên từ khoảng 1,2 giây mới được ghi nhận (PH-04); màn 1 chỉ hiện **một dòng mới nhất** (PH-05).

---

## 12. Tham số nhóm bảo vệ và quyền sửa

Hiện trạng quyền (đếm bằng script): chỉ 5 phần tử có cấp khác 0 — nút Settings ở màn 1 (cấp 2), một phần tử hệ thống ở màn 5 (cấp 3), Delete và Delete all ở màn 6 (cấp 2), nút vào ở màn 15 Login (cấp 1). Mọi ô nhập đều cấp 0. Tức là **quyền chỉ chặn ở cửa vào; đã vào nhóm cài đặt thì sửa được mọi ô.**

| Tham số | Vì sao thuộc nhóm bảo vệ | Màn | Khoảng nhập | Khoá khi đang rang |
|---|---|---|---|---|
| `$M28` trần gas | Giới hạn công suất đốt; premix bị macro ép ≤ 50 | 24 | 10…100 | Không |
| `$M37` Auto-off | Quyết gas có tắt khi xả/dừng | 25 | công tắc | Có (B2) |
| `$M29` loại đầu đốt | Đổi cách chờ tín hiệu lửa | 25 | công tắc | Có (B2) |
| `$M9` khoảng lùi bật gas | Đặt sai thì máy đứng chờ, không báo | 24 | 10…100 | Không |
| `$M8` gas khi gia nhiệt chờ nạp | Mức đốt tự động trước nạp | 24 | 5…100 | Không |
| `$M7` nhiệt bật đốt khói | Xử lý khói | 24 | 100…500 | Không |
| `$M1`, `$M2`, `$M3` thời gian mở cửa | Cửa đóng sớm/muộn | 5 | mục 2.3 #11 | Không |
| `$M4`, `$M5`, `$M31` trần bù gas | Giới hạn bù gas tự động | 5 | 10…50 | Không |
| `$M24` giá trị đặt cho đồng hồ nhiệt BT | Ghi xuống đồng hồ nhiệt (`Modbus_Master.h:259-265`); **chưa rõ đồng hồ dùng để làm gì** | 25 | 180…300 | Không |
| `$M6`, `$M12`, `$M13`, `$M25` | Địa chỉ và thông số Modbus: sai là mất đo nhiệt, mất PC | 25 | — | Có (B2) |
| `$M47` bật điều áp hút | Đổi cách điều khiển gió | 25 | công tắc | Không |
| `$M49`, `$M50` | Thang cảm biến áp | 9 | −2000…2000 | Có (B2) |
| `$M53` chế độ xả khay | Tự mở cửa xả khay | 9 | công tắc | Không |
| `$M54…$M61` | Biên chỉnh nhiệt xả; hạn và dải làm nóng; ngưỡng cảnh báo phát triển; thời gian tối thiểu trước tự xả; thời gian đóng tay thêm; hạn chờ cửa xả đóng (`Define.h:728-735`) | **Không có ô trên HMI v26** | — | — |

Việc cho gói quyền sau v28: đặt cấp dịch vụ cho bảng trên; v28 chỉ ghi chú (D17).

Về `$M54…$M61`: `$M58`, `$M59`, `$M61` lấy mặc định khi ô = 0; `$M54`, `$M60` thì 0 = tắt / không cộng thêm (`Define.h:889-892`, `Program.h:949-951`); `$M55…$M57` chưa đọc. *Ý kiến Claude:* không đưa lên HMI ở v28 (ngoài phạm vi 64 yêu cầu; là tham số dịch vụ); đưa vào gói quyền/dịch vụ sau.

---

## 13. Đối chiếu kế hoạch FAT/SAT của Codex (hồ sơ 04)

| Hồ sơ 04 | AP0b cấp gì |
|---|---|
| FAT 3 "đối chiếu nhãn HMI với thanh ghi thực" | Mục 1, 2 và `dia-chi.csv` |
| FAT 3 "thử mất truyền thông, bật lại nguồn" | Mục 9 (hành vi theo mã); ca thử C.6 #9, #11 |
| FAT 3 "quyền truy cập" | Mục 12 |
| FAT 4 "tự xả khay, xả tay, hết giờ" | Mục 1.1 (Escape), mục 1.3 (`$M53`) |
| B04-R1…R6 | Mục 6; R5 "khôi phục nguồn không tự xả": đúng theo mục 9 (lệnh về 0) |
| §18 chuyển đổi tham số | Mục 12 (ô `$M54…$M61` chưa có trên HMI); mục 2.3 #5 (hai kiểu thang) |

---

## 14. Phát hiện mới và việc mở

### 14.1 Phát hiện ghi vào nhật ký (PH-12…PH-22) — không sửa trong gói này

| Mã | Tóm tắt | Mức | Có trên |
|---|---|---|---|
| PH-12 | Khối lượng cân: firmware gửi ×100, HMI coi là ×10 ở ô hiển thị, đèn cân thấp và macro kẹp cân đích | nặng — số liệu sai | v26, v27, bản đã giao 100926 |
| PH-13 | Xoá một hồ sơ: macro luôn xoá **tên của ô 1**, không phải ô đang chọn | nghi lỗi | v26 (v27 thừa hưởng) |
| PH-14 | Sửa mốc DE/FCs của hồ sơ → macro ghi `$M4 = 0` → rang tự động mất bù gas vùng trước DE | nghi lỗi — ảnh hưởng chất lượng mẻ | v26 (v27 thừa hưởng) |
| PH-15 | Nút Delete ở màn 12, 13 không đặt cấp 2 như màn 6 | ghi nhận | v26 |
| PH-16 | `$M32` cân đích: khoảng nhập 0…7 trên máy 30 kg | ghi nhận | v26, v27, 100926 |
| PH-17 | `$M48`: hai màn hai khoảng (50…250 / 80…200); firmware không kẹp; mã 134 không có chỗ phát | ghi nhận | v26; firmware |
| PH-18 | Luật "premix thì trần gas ≤ 50 %" chỉ nằm trong macro nền HMI; firmware không tự chặn (PC/app, hồ sơ tự động ghi `$M28` trực tiếp) | ghi nhận — đề nghị FW-02 | v26; firmware |
| PH-19 | Tài liệu/chú thích sai: `registers-M.md` ghi `$M13` là "mã"; chú thích macro B10/B11 ngược lệnh; `Define.h:687, :705` và chú thích "40013" | ghi nhận — tài liệu | repo; v26 |
| PH-20 | "Xoá hồ sơ" thực chất là tạo lại file khung trống; đường xoá hẳn trong firmware là mã không ai gọi | ghi nhận — ngữ nghĩa nút | firmware |
| PH-21 | `PC_Link.h:465, :474` in ra cổng PC không qua `enDebug`, chữ không phải tiếng Anh | ghi nhận — ngoài HMI | firmware |
| PH-22 | Firmware tự dừng vì hết giờ chờ lửa (414) hoặc cửa xả kẹt (417) nhưng không trả công tắc W40151 về 0 → nút vẫn hiện "STOP · DỪNG", phải bấm hai lần mới chạy lại | ghi nhận — hiển thị sai trạng thái | firmware + v26 |

### 14.2 Việc mở sau AP0b

| # | Việc | Ai quyết / làm |
|---|---|---|
| 1 | 7 câu hỏi ở mục 7 | **Đã trả lời 04/10 — mục 7.1** |
| 2 | PH-12, PH-13, PH-14: sửa ở v28 hay vá riêng sớm cho bản đang chạy | PH-12: giữ nguyên, không sửa (mục 7.1 câu 7). PH-13, PH-14: còn chờ chủ máy |
| 3 | Xác nhận PH-13, PH-14 và đơn vị khoảng nhập bằng mô phỏng (đưa vào T-KPD của AP0) | Claude, trong AP0 |
| 4 | Đọc nốt: khối cân/hút liệu (`Program.h:2402-2599`), `Preheat_PID.h`, nghĩa của `$M24` | Claude, trước AP3 |
| 5 | Sửa câu chữ hồ sơ theo PH-01, PH-02 và bổ sung FW-02 theo mục 3.2, PH-18 | Vòng sửa, khi chủ máy cho |
| 6 | Bỏ khoá chết B6 và coil B5 không dùng ở v28 | G0b: bỏ khoá B6; giữ B5 để ẩn/hiện theo chế độ (mục 7.1) |

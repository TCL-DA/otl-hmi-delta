# Phụ lục B — Năng lực của Delta (DOP-100 / DIAScreen 1.8) ở cấp binary và runtime

Mục đích: xác định **mỗi kỹ thuật giao diện của Sáng** có làm được trên HMI Delta DOP-110CS hay không, bằng bằng chứng từ mã máy và chạy thử thật — không suy đoán.

**Rev 4 (04/10/2026):** cập nhật theo kết quả 15 thử nghiệm AP0 ([báo cáo G0](bao-cao/G0_kha-thi.md); biên bản `thu-nghiem\BB_T-*.md`) ở các bảng B.4, B.7 (luật 8, 9), B.8 và B.9. Phần mổ binary và số liệu T1/T2/T3 giữ nguyên.

## B.1 Đối tượng mổ

| Thành phần | Đường dẫn | Ghi chú |
|---|---|---|
| Runtime panel bản PC | `C:\Program Files (x86)\Delta Industrial Automation\DIAStudio\DIAScreen 1.8\ScrEditApp\Emulator\100_Series\100\HMIApp.exe` | 8,8 MB · Qt 5.5.1 · 32-bit · SHA-256 `b13ad61ead3f9fec…`. Dòng `100` = DOP-110CS (`MODEL=0x10011002`). Có 8 bản theo dòng máy: 100, 100H, 112, 300, 300H, DUP, EcoHMI, HMC. |
| Thư viện kèm Emulator | `Lua_v536.dll`, `freetype6.dll`, `pdfium.dll`, `poppler-qt5.dll`, `QtWebApp1.dll`, `libssh2.dll`, `openjpeg.dll`, `DeltaDefaultEng.ttf`, `DeltaDefaultCht.ttf`, `STD_Fonts.bin` | Lua 5.3.6, FreeType, đọc PDF, máy chủ web, phông mặc định của Delta |
| Trình soạn | `DIAScreen.exe` 1.8 | Biên dịch `.dpa` → `HMI.cin` + `HMI.IMG` |

Giới hạn của phương pháp: đây là **bản Windows** của runtime. Panel thật chạy cùng mã nguồn trên ARM, màn **65.536 màu**. Về hiệu năng và độ sâu màu, panel thật phải kiểm riêng ở cổng G5.

## B.2 Phương pháp

1. **Bảng import** (`pefile`): tên hàm C++ đã mã hoá → lớp/hàm Qt mà runtime thực sự gọi.
2. **RTTI** (`.?AV<lớp>@@`): 820 lớp → danh sách phần tử runtime.
3. **Chuỗi khoá thuộc tính**: 5.956 khoá CamelCase, lọc 554 khoá liên quan hiển thị.
4. **Tham số tại chỗ gọi hàm** (`capstone`): giải mã ngược từ mỗi `call [IAT]` để đọc hằng số truyền vào (kiểu khử răng cưa, kiểu nét, góc cung…).
5. **Thống kê định dạng**: khoá hiển thị trong v27 so với 3 project mẫu chính hãng Delta (`Full_Element_Demo`, `Start interface template`, `Labeling machine`).
6. **Chạy thử runtime** T1/T2/T3: bản sao v27 → DIAScreen biên dịch → HMIApp chạy → chụp → đếm màu/điểm ảnh.

Script: `script\bin_hmiapp.py`, `script\dpa_feature_stats.py`, `script\build_thu_*.py`.

## B.3 Module HMIApp thực sự nạp

| Số hàm | DLL | Số hàm | DLL |
|---|---|---|---|
| 1.464 | Qt5Widgets | 40 | **Lua_v536** |
| 1.143 | Qt5Core | 33 | Qt5Sql |
| 493 | Qt5Gui | 22 | libssh2 |
| 232 | hmiKernelWin (lõi Delta) | 20 | QtWebApp1 |
| 132 | Qt5Network | 15 | **Qt5Multimedia** |
| 13 | **Qt5Svg** | 13 | Qt5PrintSupport |

**Không nạp:** Qt5Charts, Qt5Xlsx, Qt5Quick/Qml, Qt5WebEngine (dù có nằm trong thư mục DIAScreen).

## B.4 Khả năng vẽ — bằng chứng

"Chỗ gọi" = số lệnh `call` tới hàm đó trong mã máy.

| Khả năng | Bằng chứng nhị phân | Bằng chứng file / runtime | Kết luận |
|---|---|---|---|
| Bo góc | `QPainter::drawRoundedRect` 13 chỗ gọi; `QPainterPath::addRoundedRect` 14. Khoá `RoundRadius`, `RoundRadiusLT/RT/LB/RB` (+ bản `…Var` = đổi theo địa chỉ). | v27: 225 khung `RoundRadius` 3–10. **T1:** bo 16 px chạy được. | ✅ |
| Khử răng cưa hình | `setRenderHint(Antialiasing, true)` 59 chỗ gọi. Khoá phần tử `antialiasing`. | **T1:** góc thẻ 4 → 22 màu | ✅ |
| Làm mượt chữ | `QFont::setStyleStrategy(0x100 NoAntialias / 0x80 PreferAntialias)`. Khoá `SmoothFont` (chữ tĩnh), `ElementSmoothFont` (project), `ENABLE_FONT_ANTIALIAS`. | **T2/T3:** chữ tĩnh 2 → 46 màu; số 2 → 27; nút 2 → 33; trục 4 → 24 | ✅ (chữ tĩnh cần `BgColor` đúng nền — B.7) |
| Bán trong suốt | `QPainter::setOpacity` 20 chỗ gọi; `QColor::setAlpha/F`. Khoá `opacity` (sách: 50–255), `DynamicFillOpacity`, `RangeOpacity`, `TargetOpacity`. | **T1:** thẻ (236,238,239) → (217,220,223), khớp phép trộn 120/255 tính tay. Ví dụ Delta dùng 100/200/220. | ✅ |
| Bóng đổ | `QGraphicsDropShadowEffect` (`setBlurRadius/setColor/setOffset`). Khoá `EnableShadowEffect`, `ShadowBlurRadius`, `ShadowOffsetX/Y`, `ShadowColor`. | **T1:** bóng mờ dưới số BT. Sách: chỉ cho Numeric/Character Display. | ✅ cho ô số/chữ |
| Xoay | `QPainter::rotate` 11, `QTransform::rotate` 20 chỗ gọi. Khoá `nAngle`, `RotationAngle(+Var)`, `ElementRotatePaintVer`. | **T1:** chữ xoay 90° chạy, bị cắt theo khung phần tử. Ví dụ Delta dùng `nAngle=90`. | ✅ |
| Chuyển sắc | `QLinearGradient` 40, `QRadialGradient` 7, `QConicalGradient` 1 chỗ gọi. Khoá `FgFill*`, `LnrGradAngle`. Menu: Gradient / Solid / Pattern / **Glass**. | v27: 6 State `FgFillType=6` (mặt nút loang màu) | ✅ (không khuyến dùng — RGB565) |
| Nét đứt, đầu tròn | `QPen::setStyle` với hằng 2/3/4/5 (Dash / Dot / DashDot / DashDotDot); `setCapStyle(0x20 RoundCap)` 8; `setJoinStyle(0x80 RoundJoin)` 3; `setDashPattern`. Khoá `LineStyle`, `BdrDashType`. | **T-DASH (AP0):** 0/47 khung và 0/28 đường ra nét đứt. `Style` của đường 10.1 = hướng × 256 + bề dày (770 = ngang, dày 2 px — không phải nét đứt); `LineStyle` = kiểu đầu mút; `BdrDashType` không đổi viền | ❌ nét đứt bằng phần tử gốc (hằng `QPen` có trong binary nhưng không khoá nào đã thử dẫn tới) · 🟨 PNG tĩnh |
| Cung / quạt / elip | `drawArc` 27 chỗ gọi (hằng góc 90°/300°), `drawPie` 40, `drawChord` 4, `drawEllipse` 41. Khoá `StartAngle`, `EndAngle`, `InnerRadiusX/Y`. RTTI `HMIPie1..5`, `HMIMeter1..4`, `CircleProgress`. | **T-ARC (AP0):** Pie 13.2 vẽ đúng 0–100 %, sai số 0 điểm ảnh; đồng hồ kim 4.1 / 4.2 / 4.3 chạy | ✅ |
| Nhấp nháy | `setCompositionMode(0x1A = RasterOp_SourceXorDestination)` | Khớp hành vi `Twinkles` "đảo màu" đã đo ở v27 | ✅ (đảo màu, không phải bật/tắt cùng màu) |
| Ảnh | `QImage::convertToFormat(7 = RGB16 / 565)` 3 chỗ gọi; PNG/JPG/BMP/GIF; `TransColor` (màu khoá) | Một số đường vẽ hạ ảnh xuống 65k màu → viền alpha dễ ra quầng (đã gặp ở màn 1) | ✅ (dùng nền đặc + màu khoá) |
| SVG | `QSvgRenderer` (`render`, `isValid`); Picture Bank nhập được .svg | **T-SVG (AP0):** bản ghi kho ảnh là DIB 32 bit, không có chỗ chứa vector; ảnh kéo giãn lên thì mờ (tỉ lệ điểm trung gian 0,376 so với 0,178) | ❌ vector trong kho ảnh · 🟨 PNG vẽ sẵn đúng cỡ |
| GIF động | `QMovie` 23 hàm; RTTI `GIFPlayer`, `GIFPlayerCore` | Sách: GIF Viewer | ✅ |
| Hoạt ảnh nội bộ | `QPropertyAnimation`, `QVariantAnimation`, `QEasingCurve`; khoá `EnableAnimation`, `AnimationFPS` (v27 = 15), `SwitchEffectVar`; RTTI `SlideButton`, `SwitchButton`, `HMICurve*Animation` | Dùng cho công tắc trượt, đường cong | ✅ trong widget — **không có hiệu ứng chuyển màn** |
| Cuộn quán tính | `QScroller::grabGesture` | — | ✅ danh sách |
| Toạ độ/kích thước/màu động | Khoá `PosVary`, `SizeVary`, `ColorVary`, `RadiusVary`, `CenterVary`, `PositionOffsetVar` | Sách: X/Y/W/H lấy từ địa chỉ. **T-POS (AP0):** DIAScreen từ chối biên dịch — "This model doesn't support setting the Location address" | ❌ toạ độ theo địa chỉ trên model này · kích thước và màu theo địa chỉ: chưa thử |
| Đồ thị | RTTI `HMICurve1..5`, `CircularTrendSettingWidget`. Khoá `RefereceCurve`, `CurveFillColor`, `CurveHigh/LowColor/Value`, `CtrlCurve/CtrlCurveVar`, `EnableTimeLapseCurve`. | v27 dùng 9.1. **T-CURVE (AP0):** 9.1 không ẩn/hiện kênh lúc chạy và không có đường nền; `CtrlCurve` là từ điều khiển của đồ thị 8.x; `EnableTimeLapseCurve` là nén điểm mẫu; `RefereceCurve` là vạch giới hạn. **T-CURSOR (AP0):** con trỏ native + `ValueCopyAddr` chạy | ❌ đường nền và ẩn/hiện kênh trên 9.1 · ✅ con trỏ native |
| Cảnh báo nâng cao | RTTI `HMIAdvAlarm0..4` + ProxyModel + header sắp xếp, `AdvAlarmCSVCopy`, `WebHookAlarmItem` | **T-ALM (AP0):** bảng 11.1 / 11.2 cơ bản đã có màu theo từng dòng và nhiều dòng; giữ cảnh báo nghiêm trọng bằng macro chốt. Phần tử nâng cao (lọc ngày, sắp xếp) chưa thử | ✅ bảng cơ bản · 🔷 phần tử nâng cao (AP4b) |
| Danh sách/bảng | `HMIList1..9`, `HMITableView`, `HMIRecipeViewer`, `HMICSVTableModel`, `HMICalendarWidget`, `DatePickerProxyWidget`; khoá `SearchAddrVar/SearchDataVar/SearchTrigVar` | Màn hồ sơ dùng một phần | ✅ / 🔷 tìm kiếm |
| PDF, web, QR, âm thanh, camera | `HMIPdfViewer` + pdfium/poppler; `ExportReportAsPDF`, `CombineReportAsPDF`; `HMIWebAPI`, `WebHook`; `QrcodegenWrapper`; `QMediaPlayer`, `SoundIndex`, `Beep`; `HMIMultiMedia2..4`, `CameraIdx` | — | Ngoài phạm vi UI, ghi nhận |
| Lua | `Lua_v536.dll` 40 hàm; `CLuaAsyncAction`, `LuaThread` | Skill `delta-lua-hmi` | ✅ |
| **Không có** | Không import `QGraphicsBlurEffect`, `QGraphicsOpacityEffect`, `QTimeLine`, cử chỉ vuốt (`QSwipeGesture`), QtCharts, Qt5Xlsx | — | ❌ làm mờ, hiệu ứng chuyển màn, vuốt, xuất Excel |

## B.5 Lớp phần tử runtime (RTTI, trích)

| Nhóm | Lớp |
|---|---|
| Nút | `HMIButton`, `HMIStyleButton`, `StyledButton`, `FlatButton`, `VersatileButton`, `SlideButton`, `SwitchButton`, `EyeButton` |
| Hiển thị / nhập | `HMIDisplay1..9`, `HMIInput1..5`, `HMIKeypad1/6`, `SysNumKeypad`, `SysASCIIKeypad` |
| Chỉ thị | `HMILamp1..3`, `HMIBar1/2`, `HMIMeter1..4`, `HMIPie1..5`, `HMISlider`, `HMIGVSlider`, `HMIGVSwitch` |
| Đồ hoạ | `HMIMovement1..8` (vật di chuyển), `GIFPlayer`, `HMIPictureViewer`, `HMIImageWidget` |
| Dữ liệu | `HMICurve1..5` (đồ thị), `HMIHistory1..6`, `HMIList1..9`, `HMIRecipeViewer`, `HMIAdvAlarm0..4`, `HMITextEditor`, `HMIPdfViewer`, `HMICalendarWidget` |

## B.6 Thống kê khoá hiển thị — v27 so với ví dụ chính hãng Delta

| Khoá | v27 | "Labeling machine" (Delta) | "Start interface template" (Delta) |
|---|---|---|---|
| `antialiasing` | **225 khung = 0**, 1.043 khác = 1 | 207 = 1, 7 = 0 | 47 = 1, 23 = 0 |
| `SmoothFont` (chữ tĩnh) | **393 / 393 = 0** | 85 / 85 = 1 | 12 / 12 = 1 |
| `ElementSmoothFont` (project) | **0** | — | — |
| `RoundRadius` (khung) | 6×87, 8×58, 0×44, 10×18, 4×14, 3×4 | 10×19, 14×4, 20×2 | 0 |
| `opacity` | 1 phần tử (255) | 220×4, 200×2 | 200×2, 100×2 |
| `nAngle` (xoay) | 0 | 90×1 | — |
| `EnableShadowEffect` | 0 / 724 | 0 / 96 | 0 / 12 |
| Font | Arial 1.333, Tahoma 42 | Arial 234, **DeltaSans SemiBold 12**, Verdana 6 | Arial 66 |

Kết luận: chính Delta dựng ví dụ với khung bo góc có khử răng cưa, chữ mượt, nền bán trong suốt và xoay. **v27 tắt những thứ này** — vì chép phần tử đời cũ, không phải vì panel không làm được.

## B.7 Thử nghiệm runtime T1 / T2 / T3

Mỗi bản thử: bản sao v27 → DIAScreen 1.8 biên dịch (≈ 15 s) → HMIApp chạy (bộ nhớ $M riêng `thu-hieu-ung`) → mở màn 2 → chụp 1024×600.

| Bản | Thay đổi | Kết quả (đếm màu trong vùng; v27 → bản thử) | Ảnh |
|---|---|---|---|
| T1 | `antialiasing=1` mọi phần tử; `SmoothFont=1` 393 chữ tĩnh. Màn 2: thẻ bo 16; một thẻ `opacity=120`; chữ "DEV %" `nAngle=90`; số BT bật bóng đổ (mờ 8, lệch 3/3). | Góc thẻ 4 → 22 ✓ · chữ tĩnh 2 → 46 ✓ · số 5.1 2 → 3 (chưa mượt) · thẻ trong suốt trộn đúng ✓ · xoay ✓ (bị cắt khung) · bóng ✓ · **ô màu lạ sau nhiều nhãn** (xanh/cam/trắng) | `bang-chung\T1_*.png` |
| T2 | Như T1 (không hiệu ứng) + `FillStyle=0` cho 393 chữ tĩnh + `ElementSmoothFont=1` | Ô màu lạ **vẫn còn** → với `SmoothFont=1`, runtime luôn tô `BgColor` làm nền chữ. Số 5.1 2 → 28 · ô nhập 2 → 41 · nút 2 → 33/35 · trục đồ thị 4 → 24 ✓ | `bang-chung\T2_*.png` |
| T3 | `antialiasing=1` + `ElementSmoothFont=1`; **giữ `SmoothFont=0`** ở chữ tĩnh | Số / ô nhập / nút / trục vẫn mượt ✓; **chữ tĩnh vẫn 2 màu**; không có ô màu lạ | `bang-chung\T3_*.png` |

### Luật mới đo được

Đưa vào skill `dopsoft-dpa` khi phát hành (AP7):

1. `ElementSmoothFont=1` (cấp project) làm mượt **số, ô nhập, nút, trục đồ thị** — không ảnh hưởng chữ tĩnh 10.6.
2. Chữ tĩnh 10.6 muốn mượt phải `SmoothFont=1`. Khi đó runtime **tô kín `BgColor`** sau chữ, bất kể `FillStyle`. Vì vậy `BgColor` phải bằng đúng màu nền bên dưới — kit tự tính theo thẻ chứa chữ.
3. `antialiasing=1` làm mịn góc bo và hình tròn; bán kính lấy từ `RoundRadius`.
4. `opacity` (50–255) trộn đúng với lớp dưới.
5. `nAngle` xoay phần tử nhưng **cắt theo khung gốc** → chữ xoay cần khung vuông đủ lớn.
6. Bóng đổ chạy được trên ô số 5.1; sách giới hạn bóng cho ô số/chữ.
7. Khoá mới chèn **ngay trước `antialiasing=`**, đúng thứ tự Delta tự lưu. DIAScreen nhận và biên dịch không lỗi; không thử cách nối cuối khối.
8. Nút bấm 1.5 trên nền đen (START) vẫn 2 màu ở T2/T3. **T-BTN (AP0):** chữ nút chỉ mượt khi vẽ lúc chạy (`UseBMPText=0`) và project bật `ElementSmoothFont=1` — khi đó 23–45 màu.
9. (Rev 4) Luật runtime đo thêm ở AP0: `thu-nghiem\AP0_SO-DO-VA-KET-LUAN.md` mục 3 và từng biên bản `thu-nghiem\BB_T-*.md`.

## B.8 Bảng 51 kỹ thuật của Sáng → Delta

Ký hiệu: ✅ làm ngay bằng phần tử gốc (đã chạy thử hoặc đang chạy trong file OTL/Delta) · 🔷 có trong binary/định dạng, **chưa chạy thử** → AP0 · 🟨 làm bằng cách khác (ảnh PIL / ghép phần tử / macro) · ❌ không làm được trên DOP-110CS.

| # | Kỹ thuật | Delta | Cách / bằng chứng |
|---|---|---|---|
| K01 | Dải đầu trang cố định (logo, chế độ, hồ sơ/mẻ, giờ) | ✅ | Khung + Text + 5.2/5.3/5.4 (đang dùng) |
| K02 | Tên người đăng nhập trên header | ✅ | Biến macro `CurrentUserLevel`, `ACCOUNT` → ô chữ 5.2 (T-USER; nhánh tài khoản thật mới ở mức E2). Lua không làm được |
| K03 | Thanh điều hướng dưới, tab đang mở tô đậm | ✅ | 1.10 Goto + mặt chọn vẽ theo từng màn |
| K04 | Hàng tab con icon trên + chữ dưới + gạch chân | ✅ | Như trên |
| K05 | Huy hiệu đếm số cảnh báo | 🟨 | 5.1 + khung bo + ẩn theo bit; macro tính bit |
| K06 | Ngăn kéo điều khiển thủ công | 🟨 | Màn phụ sát mép phải; mở/đóng tức thì, không trượt |
| K07 | Đèn 3 màu trạng thái trang | ✅ | 2.1 / 10.3 (+ chữ đi kèm theo EN 60073) |
| K08 | Popup có thanh tiêu đề tối + nút ✕ | ✅ | Đang dùng |
| K09 | Nền mờ phía sau popup | ❌ | Màn phụ vẽ đặc; lớp `opacity` chỉ trộn với nền của chính màn phụ (T-SCRIM). v28: hộp nhỏ, không nền mờ |
| K10 | Thông báo nổi góc dưới, tự ẩn | 🟨 | Màn phụ + macro hẹn giờ, hoặc Alarm Moving Sign 11.4 |
| K11 | Thẻ trắng bo góc mịn, viền 1 px | ✅ | T1/T3 |
| K12 | Lưới đều, khe cố định | ✅ | Hình học |
| K13 | Xám đơn sắc + màu chỉ cho trạng thái | ✅ | Token |
| K14 | Giếng nền xám cho số cài | ✅ | Khung + 6.1 |
| K15 | Làm mờ mục chưa tới / không dùng | ✅ | Màu chữ theo State; độ mờ động 🔷 (`DynamicFillOpacity`) |
| K16 | Phần tử bán trong suốt | ✅ | T1 |
| K17 | Bóng đổ cho ô số | ✅ | T1 |
| K18 | Bóng đổ cho thẻ / popup | 🟨 | Khung PNG vẽ sẵn bóng (bóng gốc chỉ có cho ô số/chữ) |
| K19 | Chuyển sắc | ✅ | `FgFillType=6` đang có (không khuyến dùng) |
| K20 | PV rất lớn + SP nhỏ sau "/" | ✅ | 5.1 cỡ lớn |
| K21 | Chữ khử răng cưa | ✅ | T2/T3 + luật `BgColor` |
| K22 | Font sans hiện đại nhúng vào panel | ✅ | DIAScreen tự đóng gói TTF vào bản dịch; Arial và Noto Sans đủ dấu Việt và Ba Lan. DeltaSans không có trên máy dựng; cỡ lớn chỉ có 40 / 48 / 64 / 72 / 96 (T-FONT) |
| K23 | Nhãn kèm đơn vị + khoảng cho phép | ✅ | Text |
| K24 | Song ngữ toàn phần | ✅ | Đang có VI/EN |
| K25 | Icon nét mảnh một màu trong ô nền nhạt | 🟨 | PNG vẽ sẵn đúng cỡ, hoặc nguồn 4× thu nhỏ; cấm kéo giãn lên. SVG gốc ❌ (T-SVG) |
| K26 | Icon/ô đổi màu theo trạng thái | ✅ | Ảnh theo State |
| K27 | Hình thiết bị + đường ống mã màu | ✅ | Ảnh + 7.1 State Graphic; đường đổi màu theo địa chỉ 🔷 (`ColorVary`) |
| K28 | Đường nét đứt nối thẻ ↔ thiết bị | 🟨 | Nét đứt bằng phần tử gốc ❌ (T-DASH; `Style=770` là ngang, dày 2 px). Dùng PNG tĩnh hoặc nét liền |
| K29 | Thiết bị đổi màu khi chạy | ✅ | 7.1 |
| K30 | Bộ − / giá trị / + với bước ±5 % | ✅ | 1.8/1.9 (đang dùng) |
| K31 | Công tắc phân đoạn % \| Pa | ✅ | 1.5 hai trạng thái |
| K32 | Công tắc gạt | ✅ | Ảnh (đang dùng); `SwitchButton` có hiệu ứng trượt 🔷 |
| K33 | Nút tròn lớn START/DỪNG có vòng đồng tâm | ✅ | 10.3 + khử răng cưa, hoặc ảnh |
| K34 | Ô chọn thả xuống + danh sách có khoá | ✅ | 19.1/19.9; kiểu màn phụ Sáng đã làm trên HMI Delta Silo |
| K35 | Thẻ chọn chế độ (icon + mô tả + ✓) | ✅ | 1.7/1.5 + ảnh |
| K36 | Checkbox | ✅ | 1.16 |
| K37 | Danh sách hồ sơ: tìm, chọn nhiều, phân trang | 🟨 | ENRCP viewer / `HMIList` (khoá Search… 🔷); không giống hệt |
| K38 | Đồ thị nhiều kênh hai trục | ✅ | 9.1 |
| K39 | Đường nền hồ sơ cũ (nhạt) | ❌ | Không làm được trên đồ thị 9.1 (T-CURVE). Hướng thay 9.1 bằng X-Y 8.2: chưa chứng minh, thử riêng ở AP5; cần firmware cấp mảng |
| K40 | Chú thích điểm mốc trên đồ thị | ❌ | Model không hỗ trợ đặt địa chỉ vị trí (T-POS). v28: hàng mốc cố định + thanh tiến trình theo cờ W40094–96 |
| K41 | Dải pha màu phía trên đồ thị | 🔷 | `SizeVary` theo địa chỉ + Text: chưa thử ở AP0 (AP5). v28 dùng thanh 3 đoạn theo cờ W40094–96 |
| K42 | Bật/tắt từng đường trong chú giải | ❌ | Đồ thị 9.1 không ẩn/hiện kênh lúc chạy; `CtrlCurve` là từ điều khiển của đồ thị 8.x (T-CURVE). v28: chú giải chỉ hiển thị |
| K43 | Vòng đếm ngược tròn | ✅ | Pie 13.2 + đĩa che giữa, sai số 0 điểm ảnh (T-ARC) |
| K44 | Bảng cảnh báo lọc ngày ← → / Hôm nay, sắp xếp | 🔷 | Lọc ngày, sắp xếp (`HMIAdvAlarm0..4`): chưa thử, AP4b. Bảng 11.1 / 11.2 cơ bản ✅ có màu theo dòng; cảnh báo nghiêm trọng bền bằng macro ✅ (T-ALM) |
| K45 | Xuất báo cáo Excel theo job | ❌ | Không có Qt5Xlsx; thay bằng CSV ✅ / PDF 🔷 |
| K46 | Quản lý công thức (tạo/lưu/ghi/đọc/xoá) | ✅ | Recipe / ENRCP |
| K47 | Stepper quy trình nhiều bước | ✅ | 10.3 đổi màu + ảnh |
| K48 | Nút "BỎ QUA 3s" tự đếm ngược | 🟨 | Macro hẹn giờ + ô số |
| K49 | Hộp nhật ký trạng thái nhiều dòng | ✅ | 11.4 / Message display |
| K50 | Hiệu ứng trượt / chuyển cảnh / mờ dần | ❌ | Không có hiệu ứng chuyển màn |
| K51 | Nền mờ kiểu kính (blur) | ❌ | Không import `QGraphicsBlurEffect` |

**Tổng: 51 kỹ thuật** (Rev 4 — sau AP0; trước AP0: 31 / 10 / 7 / 3)

| Trạng thái | Số lượng |
|---|---|
| ✅ Làm ngay bằng phần tử gốc | 34 |
| 🔷 Có trong binary/định dạng, chưa thử (K41, K44) | 2 |
| 🟨 Cách khác | 8 |
| ❌ Không làm được | 7 |

→ Sau AP0: **42/51 (82 %) đã chứng minh làm được**; 2 mục chưa thử; 7 mục không làm được. Trước AP0 hồ sơ ước 48/51 với giả định cả 10 mục 🔷 đều đạt. Bốn mục mới chuyển sang ❌: K09, K40, K42 đã có cách thay trong v28; K39 thuộc AP5.

## B.9 Chưa chứng minh — phải làm ở AP0-P hoặc G5 (Rev 4)

- Hiệu năng trên panel thật khi bật khử răng cưa/làm mượt cho ~1.200 phần tử.
- Màu 65k: sọc dải ở chuyển sắc/độ trong.
- Hai mục 🔷 còn lại trong B.8 (K41, K44) và các phần phụ chưa thử: độ mờ động, màu và kích thước theo địa chỉ, công tắc trượt, tìm kiếm trong danh sách, xuất PDF.
- Font đóng gói trên panel thật; tiếng Việt và ngôn ngữ thứ ba lúc chạy (bộ mô phỏng không đổi được ngôn ngữ). Đậm thật ở cỡ 40 / 48 và dấu tiếng Việt, Ba Lan đã chứng minh trên bộ mô phỏng (T-FONT).
- Emulator ghi tiêu đề "DOP-110WS" trong khi `hmi.conf` đặt 110CS → đối chiếu trên máy thật.
- Chu kỳ macro đồng hồ và thời gian phản hồi của khối điều khiển trên panel thật (PH-27, PH-28).

# Mô phỏng HMI Delta THẬT ở cấp binary — HMIApp.exe + board ảo chạy firmware

Dựng 02/10/2026. Bộ công cụ: `F:\Project\112_Quanly\mcp-dpa\emu\`. Board ảo (firmware):
`F:\Project\100_OTL_06ALS - CMS - Cacao\tools\fw_sim\`.

Không cần VNC, không cần panel, không cần board STM32: chạy chính runtime của panel
(`HMIApp.exe` trong DIAScreen 1.8) với bản biên dịch của file `.dpa`, và chính mã
firmware (`src/main.cpp` + `include/`) biên dịch thành chương trình PC nối vào nó.

## Dùng nhanh

```powershell
# 1) biên dịch .dpa bằng DIAScreen (gửi WM_COMMAND, không bấm phím/chuột): nạp 10-12 s khi máy ấm
#    (lần đầu sau khởi động 2-4 phút) + 9 s dịch. Qua MCP: dpa_build (tự cache theo sha1)
python F:\Project\112_Quanly\mcp-dpa\emu\dia_compile.py <file.dpa>          # -> emu\builds\<tên>\
# 2) dựng board ảo (1 lần, hoặc sau khi sửa firmware) ~60 s
python "F:\Project\100_OTL_06ALS - CMS - Cacao\tools\fw_sim\build.py"
# 3) chạy trọn hệ HMI + firmware, chụp màn định kỳ vào emu\_run\
python F:\Project\112_Quanly\mcp-dpa\emu\run_system.py emu\builds\<tên> 30
# đo chiều khoá liên động trên màn 2 và 1
python F:\Project\112_Quanly\mcp-dpa\emu\probe_interlock.py <file.dpa> emu\builds\<tên>
```

Trong Python (`sys.path.insert(0, r"F:\Project\112_Quanly\mcp-dpa\emu")`):

| Việc | Lệnh |
|---|---|
| Bật HMI | `emu = Emu(); emu.prepare(build, model="DOP-110WS"); emu.start()` |
| Chụp màn (1024×600 client) | `emu.shot("x.png")` — PrintWindow vào đúng cửa sổ |
| Chạm màn | `emu.tap(x, y)`; giữ: `emu.press(x, y, giây)` — PostMessage vào đúng hwnd |
| W4xxxx / bit B của {Link2} | `lc = LinkClient().open(); lc.read_words(40061, 2); lc.write_bits(6, [1])` |
| $M (cài đặt), $ | `tm = TcpMaster(); tm.read_M(1, 61); tm.write_M(52, 215)` (Modbus TCP 502 của HMIApp) |
| Trọn hệ có firmware | `run_system.System(build).start()` — nạp `m_profile_30kg.json` vào $M trước |
| Gỡ lỗi sập HMIApp | `python emu_debug.py 15` — bắt ngoại lệ, thanh ghi, RTTI, tên luồng, khung ngăn xếp |
| Đọc OutputDebugString | `dbwin.DebugListener()` |

### Giữ mô phỏng sống cả phiên dài (rang thử, 03/10/2026)

`emu\emu_server.py <thư mục phiên>` (chạy nền) giữ HMIApp + board ảo trong MỘT tiến trình và ghi `log.csv` mỗi giây;
`emu\ec.py` gửi lệnh: `tap x y`, `rd W40016 [n]`, `wr`, `scr`, `shot tên`, `st`, `sleep`, hoặc `<tool> '<json>'`.
Đặt `OTL_EMU_PHIEN` = thư mục phiên cho cả hai. Cửa sổ HMIApp là cửa sổ thật: người dùng có thể tự bấm — chụp trước khi chạm.
Mẫu đầy đủ một mẻ: `F:\Project\113_HMI\1_HMI_noVR_AI\_SOAT-LOI-OTL30A\rang-thu-261003\KET-QUA.md`.

## Chuỗi biên dịch của DIAScreen (đã mổ)

- Bản dịch nằm ở `C:\ProgramData\Delta Industrial Automation\DIAStudio\DIAScreen 1.8\ScrEditApp\out\outNNNNNNNNNN\`:
  `HMI.cin` (gzip, **INI chữ đọc được**: [Screen] [Element] [State] [ElementEnd]…, màu ARGB
  có dấu kiểu Qt, nPartsID số lớn có dấu), `HMI.IMG` ("ZSB" + khối zlib ảnh), `HMI.sci`
  (gzip: dòng "Delta-HMI Screen Editor DOP V1010" + INI của .dpa XOR 0x64, bỏ kho ảnh),
  `HMI.mlu`, `HMI.rcp`, `EnRecipe.rcp`, `fonts.pkg` (zip TTF), `HMI.LOGO`, `DIFF_HMI.dpk`.
  Trung gian từng màn: `Screen_000NN.i` (INI XOR 0x64), `.ip` (PNG), `.it` (BMP chữ).
- `%APPDATA%\Delta Industrial Automation\DopSoft\{GUID}\BASE_HMI.*` = bản đã TẢI xuống panel
  lần gần nhất (làm gốc cho tải khác biệt bsdiff) — xem giờ file để biết panel đang chạy bản nào.
- Mã lệnh ribbon (XML trong DIAScreen.exe, bản 1.8): `ID_COMPILE=50067`, `ID_DOWNLOAD=50068`,
  `ID_ONLINE_EMULATOR=50070`, `ID_OFFLINE_EMULATOR=50071`, `ID_FILE_OPEN=57601`, `ID_FILE_SAVE=57603`.
  Gửi `PostMessage(hwnd_khung_chính, WM_COMMAND, id, 0)` là chạy lệnh.
- ⛔ **`DIAScreen.exe "<file>.dpa"` CÓ nạp file** (2–4 phút với file 10 MB). Bẫy cũ "không nhận
  đường dẫn" là do đo SAI: `GetWindowText` khung chính luôn trơ "DIAScreen" — dòng
  "DIAScreen - <file> - [2 - …]" là ribbon tự vẽ. Đã nạp ⇔ có cửa sổ con tên dạng `"<số> - <TÊN MÀN>"`.
- Đóng sau khi dịch: DIAScreen hỏi "Do you want to save the changes?" → bấm **No** bằng `BM_CLICK`
  vào đúng nút (`dia_compile.py` tự làm). File .dpa KHÔNG bị đụng.

## HMIApp.exe — runtime panel chạy trên PC

- Vị trí: `...\DIAScreen 1.8\ScrEditApp\Emulator\100_Series\100\HMIApp.exe` (Qt 5.5.1, 32-bit).
  Dữ liệu mẫu: `C:\ProgramData\...\ScrEditApp\Emulator\` (conf/hmi.conf, res/*.rcc, i18n, HMI-000\).
- Tham số: `-w <thư mục>` (QDir::setCurrent — phải dùng `/` và có `/` cuối), `-m <số>`, `-v`, `-q`, `-z`,
  `-u <cin>` (tính bộ nhớ). **Online/Offline = có file `LetMeRunOnlineMode` trong thư mục làm việc.**
- ⛔ PATH phải có thư mục DIAScreen (Qt5*.dll 32-bit) đứng TRƯỚC — không là 0xC000007B (nạp nhầm DLL 64-bit).
- `conf/hmi.conf`: `MODEL=0x10011000` (110WS) / `0x10011002` (110CS); thêm `LOG_LEVEL=31` để in log chi tiết
  (OutputDebugString), có cả `ENABLE_SERIAL_DUMP`, `SHOW_SCENE_CHANGE`, `ENABLE_TOUCH_LOG`.
- Nạp `HMI-000\HMI.cin` (gzopen), driver link `HMI-000\PLCComm<N>.o` (N = số COM của link, OTL-30A: `PLCComm2.o`).
- Có sẵn máy chủ **Modbus TCP cổng 502** (+12346 tải, 12348 remote). Bảng ánh xạ ở mục
  `[Modbus_TCP_Server]` / `[Modbus_COM_Server]` của HMI.cin — OTL-30A: 4x 1..1024→$0.., 4x 2001..3024→$M0..,
  coil 1..1024→$2000.0.., coil 1025..2048→$M200.0.. ; COM thêm 4x 4001→0x82, 5001..10000→0x83.
- Mô phỏng Offline của DIAScreen **không có driver Modbus Slave** (thư mục `Emulator\OffLine\100_Series` không có
  ModbusSlaveRTU) — project link "RTU (Slave)" như OTL-30A tự mô phỏng trong DIAScreen sẽ báo
  "COM 2 Fail to load the communication driver".

### Ba lỗi làm HMIApp sập và cách đã chữa

1. **Font**: Qt 5.5.1 (qwindows.dll) đọc vùng nhớ chưa khởi tạo khi duyệt một số font cài trên máy
   (họ ISOC* của AutoCAD/Inventor, "UTM Dinh Tran", "Dutch801 XBd BT"…) → 0xC0000005 / 0xC000041D trong
   callback EnumFontFamiliesEx. Chữa: bản sao `emu\qtplugins\platforms\qwindows.dll` vá import
   `GDI32.dll → OTLGD.dll` (cùng 9 ký tự); `OTLGD.dll` chuyển tiếp 41 hàm GDI, bọc `EnumFontFamiliesExW`
   theo danh sách CHO PHÉP `OTL_EMU_FONT_ALLOW` (mặc định: 5 font project dùng — Arial, Arial Black,
   Arial Narrow, Tahoma, Verdana — + font nền Windows/Delta). Nạp bằng `QT_QPA_PLATFORM_PLUGIN_PATH`.
2. **Driver slave thật** (`OnLine\100_Series\ModbusSlaveRTU.dll`): HMIApp sập ~2,5 s sau khi luồng hỏi dữ
   liệu chạy (PollingThd gọi hàm ảo của HMIBaseElement trên đối tượng sai kiểu — đang xử lý HMIInput1).
   Không chữa được bằng trễ khởi động. → dùng driver link riêng (dưới).
3. Chạy dưới trình gỡ lỗi thì heap debug tô 0xBAADF00D / 0xABABABAB — dùng để thấy đọc vùng nhớ sai.

### Driver link `otl_link.dll` (đặt tên `HMI-000\PLCComm2.o`) — cách đang dùng, ỔN ĐỊNH

- Bọc driver giả lập bộ nhớ `OffLine\100_Series\ModbusRTU.dll` (chép thành `otl_link_real.dll`), giữ nguyên
  cách Delta lưu bộ nhớ link; mở pipe `\\.\pipe\otl_hmi_link` (khung: u8 'R'/'W', u8 loại 0=word 1=bit,
  i32 địa chỉ W4xxxx hoặc n của Bn, u16 số lượng, [dữ liệu]) → trả u8 1=OK + dữ liệu.
- Giao diện driver (dịch ngược): `int read_command/write_command(void*, REQ*, void*)`, `force_command` =
  đặt REQ+8=1 rồi gọi write; REQ: +0 u32=1, +4 con trỏ khối địa chỉ, +8 kiểu (1 bit, 2 word, 3 dword,
  7 qword), +0xA 0, +0xC số phần tử, +0x10 bộ đệm. Bit: driver chỉ xử lý **1 bit mỗi lệnh**.
- Khối địa chỉ HMIApp đưa driver: `W4xxxx = 01 00 <int32 số thanh ghi>` (40033 = `61 9C FF FF`),
  `Bn = 01 80 00 00 <u16 n-1>`. Chuỗi trong HMI.cin có thêm byte link đầu: `{Link2}1@W40002 = 01 01 00 42 9C FF FF`,
  `{Link2}1@B10 = 01 01 80 00 00 09 00`, `$M10 = 84 0A 00`, `$10 = 8F 0A 00 00 00`.
- ⚠ Trên panel thật, link slave {Link2} TRÙNG bộ nhớ trong ($n ≡ W4(n+1), $2000.(n-1) ≡ Bn) qua bảng
  `[Modbus_COM_Server]`. Ở mô phỏng, W/B nằm trong driver otl_link, $M nằm trong HMIApp — macro OTL-30A
  chỉ dùng địa chỉ {Link2} (567 W + 16 B), nên vẫn trung thực.

### Cáp ảo cho driver slave (để nghiên cứu): `otlKernelWin.dll`

- Driver slave không tự mở COM; gọi `?COMM_Create/ReadData/WriteData/Release@@...` của hmiKernelWin.dll.
  Vá tên DLL nhập `hmiKernelWin.dll → otlKernelWin.dll` (cùng 16 ký tự) → 4 hàm COMM thay bằng
  named pipe `\\.\pipe\otl_hmi_com<N>`; `sc_*` chuyển thẳng bằng `jmp`. `ReadData` luôn trả 0 + số byte;
  driver đọc 1 byte/lần, hết khung khi im > 50000/baud ms (≥1 ms). `PipeMaster` = master RTU qua pipe.
- Địa chỉ trong driver slave thật: W4xxxx → địa chỉ Modbus xxxx−1 (cộng 0x63BF vào int16), Bn → coil n−1.

## Board ảo — firmware thật chạy trên PC (`tools/fw_sim`)

- Trình biên dịch: gói pip `ziglang` (`python -m ziglang c++`, clang 21, đích x86_64-windows-gnu).
  Chỉ có MinGW 4.8.1 32-bit **C** (không C++) kèm DIAScreen, đủ dựng DLL đệm cho HMIApp.
- `stub/`: Arduino.h (min/max/constrain là MACRO như Arduino), WString, HardwareSerial, ModbusMaster
  (mọi giao dịch → `sim_modbus_transact`), ModbusRTU (slave mbs → TCP 127.0.0.1:1502), SD (thư mục
  `tools/fw_sim/sdcard`), MCP4725, STM32TimerInterrupt (ngắt gọi bù theo thời gian thực), Wire, SPI.
  SimpleKalmanFilter dùng mã thật trong `.pio/libdeps`.
- Định tuyến: cổng HMI (Serial1) → thanh ghi <2000 = pipe otl_hmi_link (W40001+a), ≥2000 = TCP 502 ($M),
  coil c = B(c+1); cổng RS485 (Serial2, V400) → mô hình: BT (ID1), ET (2), trống (4: đọc 8451, ghi 8193),
  gió + áp ACI (5: 8451, 2048, 8716), relay ngoài (7). DAC 0x61 gas, 0x60 gió → mô hình nhiệt.
- Kênh điều khiển: pipe `\\.\pipe\otl_fw_sim` — `status` (JSON), `set amb|et|bt|hopper_kg|beans_kg|flame_fault|bt_fault|et_fault <số>`.
- Log: `tools/fw_sim/log/fw_*.log` ([FW] = SerialComputer, [IO] relay, [MAY] nạp/xả, [HMI] thanh ghi nút đổi).

## Kết quả đo được bằng mô phỏng (02/10/2026, bản v23)

- **Chiều khoá**: B6 = 1 → biển cấm trên Loader / Drum+Air / Mixer / Cooling (màn 1) và Mixer/Cooling
  hàng dưới (màn 2); B2 = 1 → biển cấm PC Control / Switch to AUTO. Firmware ghi coil 5 (LOCK_FEEDER_W−1)
  trúng đúng B6 (không lệch 1). ⇒ lệnh "ép B6=1 mỗi vòng quét" trong `rwHMICoil()` đang KHOÁ cụm nút.
  Trái với ghi chú "Interlock State=Off chỉ bấm được khi bit=1" — phải đối chiếu lại ảnh panel thật.
- Lỗi chỉ số firmware: `rwHMI_2()` dùng `getResponseBuffer(cnt_i-1)` với cnt_i từ 0 → ô đầu (W40059) đọc
  bộ đệm 255.

## Soát CHÍNH XÁC ĐIỂM ẢNH không cần chụp — `dpa_exact` (v7, 02–03/10/2026)

Giống Illustrator MCP hỏi thẳng cây đối tượng: hỏi thẳng **bản biên dịch** (HMI.cin + HMI.IMG) — đúng thứ
HMIApp vẽ. MCP `dpa`, nhóm `chinh-xac`: `dpa_build` (DIAScreen dịch, cache theo sha1) → `dpa_exact_lint`,
`dpa_exact_texts`, `dpa_exact_render`, `dpa_cin_info`. Nhóm `mo-phong`: `emu_start/stop/status/screen/tap/
shot/read/write/probe_interlock/board`. Thư viện: `dpa_cin.py`, `dpa_img.py`, `dpa_exact.py`; test `test_v7.py`.

### Luật runtime đã ĐO (đừng suy từ tên khoá)
- **Chữ tĩnh** UseBMPText=1 = ảnh 1 bit sẵn trong HMI.IMG (`TextOffset0` EN, `TextOffset1` VI). Đặt vào khung:
  trái dx=0, dy=ceil((H-bh)/2) · giữa dx=floor((W-bw)/2+0.5)+1, dy=floor((H-bh)/2) · phải dx=W-bw. 113/115 khớp từng điểm.
- **Chữ vẽ lúc chạy** (UseBMPText=0, vd màn 19) và **ô số**: font Windows cỡ FontSize×FontRatio/100 — đo bằng PIL ±2 px.
- **Mặt phần tử**: Style 3 (Invisible) và 32768 KHÔNG sơn mặt; Style 0/1/2 sơn FgFillColor (cả ô chữ 10.6).
  Nút chữ trắng Style 3 trên tấm trắng = tàng hình (Preheat màn 4, Config/PC Control màn 21/22, START popup 14).
- **Ảnh**: HMI.IMG lưu ảnh ĐÃ thu phóng đúng cỡ; vị trí = gốc phần tử + `PictureCoordX/Y` (DIAScreen tính lúc dịch
  theo PictureAlign 33 trái / 34 giữa). PictureStretch=1 = vừa khung (trừ lề 4) giữ tỉ lệ.
- **Ô số hiện = thô × GainValue / 10^DotNum**. 'Target' $M52: Gain 10 + DotNum 1 → "210.0" (đúng). ⛔ Chỉ đổi
  DotNum 1→0 mà quên Gain 10 → hiện 2100 bị cắt còn "100" (lỗi tôi tự gây ở bản nháp v24, bắt được nhờ chạy runtime).
- **Khoá CRC cin↔IMG**: DIAScreen ghi 1 số vào **trường MTIME header gzip** của HMI.cin (byte 4..7) và đúng số đó vào
  4 byte cuối HMI.IMG (khối đuôi "CM"). HMIApp so hai số, lệch là THOÁT ("check crc of cin/img was failed").
  Sửa cin để thí nghiệm: `dpa_cin.save_cin(cin, raw, img)` (nén lại với mtime = khoá IMG). Bản nạp panel vẫn phải do DIAScreen dịch.
- Ngôn ngữ runtime: sửa `[Multi-Language] DefaultLanguage=1` trong cin → log "setDefaultLang 1" rồi ~0,3 s sau bị đặt
  lại 0 (nguồn chưa rõ, không phải system.db). `DefaultLanguage` trong .dpa KHÔNG sang cin. → Soát VI bằng **`lang=1`**
  của `dpa_exact_lint` (dùng chính ảnh chữ VI), chưa chụp runtime VI được.
- Macro mở màn có thể reset thanh ghi: ghi giá trị thử **SAU** `emu_screen`, rồi `emu_read` khẳng định trước khi chụp.

### Mã lỗi `dpa_exact_lint`
X1 chữ tràn khung · X2 ra ngoài màn · X3 chữ đè chữ (mực thật; `co_the_loai_tru` khi 2 VisibleVar khác) ·
X4 chữ đè nút/ô có MẶT (bỏ qua nút Style 3 — phần thấy là icon, X10 lo) · X5 tương phản <3 với nền THẬT theo đúng
thứ tự vẽ (mặt + ảnh các phần tử trước + mặt/ảnh chính nó) · X6 vùng bấm <40 px (tham khảo) · X7 cùng địa chỉ hiện
ĐỘ LỚN khác nhau (Gain/10^DotNum) · X8 số dài nhất tràn ô · X9 số đè chữ · X10 chữ đè NÉT icon.
`value_ranges={"W40086":[-1000,1000],...}` (đơn vị thô) thay chuỗi 8 dài nhất theo IntNum → X8/X9 sát thực tế.

### Quy trình sửa HMI chuẩn (áp cho v24, 03/10/2026)
1. `dpa_build` → `dpa_exact_lint` **lang 0 VÀ lang 1** (bản VI dài hơn lộ thêm lỗi: v24 bắt 13 lỗi chỉ có ở VI).
2. Quét lỗi DỊCH theo loại: cùng 1 câu VI cho nhiều câu EN khác nhau (v23: "21"→"11", "1/2/3"→"Thống kê",
   "%"→"°C", "Set burner -"→"Set temp", "Time out"→"Tự động nạp liệu"…), nút EN rỗng mà VI có chữ (đè icon).
3. Sửa bằng script ra file MỚI (`_script/make_v24.py` là mẫu: set_prop/set_state/copy_element/macro_write/set_text,
   xoá phần tử ĐỂ CUỐI vì chỉ số lùi). Nút có icon trái + chữ: PictureAlign 33 + FontAlign 36 (chữ phải).
4. Dịch lại → lint lại cả 2 ngôn ngữ → `emu_start` + đổi màn + ghi giá trị THẬT (100 %, -1000 Pa, 999,9 kg) → xem ảnh.

## Gõ bàn phím ảo / đăng nhập trên HMIApp (đo 08/10/2026)
- **Tốc độ gõ: 0,25 s / phím** (`C.cham(x, y, cho=0.25)`) — chủ máy 08/10 yêu cầu nhanh gấp đôi mức 0,5 s cũ; đo lại: gõ 8 phím
  ở 0,25 s ra đủ 8 ký tự `********`. Mở bàn phím / bấm OK vẫn chờ 1–2 s (hộp thoại cần vẽ xong). Áp cho mọi bài thử nhập
  mật khẩu / số trên HMIApp; bàn phím số mặc định trong `kiem_be.go` đang 0,35 s.
- Bàn phím chữ của hộp Login Delta (1024 × 600): hàng số y = 248, `1`…`0` x = 67, 135, 204, 272, 340, 408, 477, 545, 613, 682;
  `ENT` (921, 466), `CLR` (921, 393), `DEL` (921, 248). Ô Password của hộp Login màn 15 OTL-30A: (630, 363); ô "Security Login" (588, 228).
- Hộp Login Delta: thiếu tên tài khoản → "One of the Account/Password is empty". Tick "Security Login" = chỉ mật khẩu (ô Account
  khoá, "Remember Account" mờ). **Không dò mật khẩu bằng script.** Tài khoản OTL-30A ĐÃ BIẾT (bảng ở bộ nhớ riêng
  `reference_tai_khoan_hmi_otl30.md`, đọc tên từ SQLite nhúng trong .dpa: bảng `PASSWORD` / `SIMPLE_PASSWORD`) — tra trước khi
  nói "không đăng nhập được" (08/10 đã hỏi chủ máy vô ích). Script mẫu: `thu-nghiem\AP4\thi_nghiem_acc1_dang_nhap.py`.
- Bàn phím CHỮ của hộp Login (panel thật, đo 08/10): 4 hàng y = 248 / 321 / 393 / 466, phím đầu x = 67, bước 68,3:
  `1234567890-=` · `QWERTYUIOP[]` · `ASDFGHJKL;'`` · `ZXCVBNM,./\`; ENT (921, 466). Ô Account (630, 313), Password (630, 363),
  OK (698, 411). Script gõ qua VNC: `thu-nghiem\AP4\panel_go.py <CHUOI>`.

## Bộ nhớ giữ điện $M của bộ mô phỏng (03/10/2026)
- HMIApp ghi $M **ngay** vào `work\MM.db` (sqlite, bảng `HMI_MM(addr, value)`), tắt ngang vẫn còn.
- `Emu.prepare(state=True)` khôi phục `emu\state\<máy>\MM.db` (máy = tên bản dịch bỏ `-vNN` → v24/v25 dùng chung, như
  nạp chương trình mới xuống cùng panel); `stop()` cất lại; phiên bị tắt ngang được cứu ở lần `prepare` sau
  (dấu `work\OTL_STATE_KEY.txt`). `fresh_state=True` = panel mới.
- MCP: `emu_start(m_profile="auto")` chỉ nạp bộ $M giả định khi máy CHƯA có $M nhớ; `emu_state` show/save/reset/list.
- ⛔ Test/thí nghiệm dùng `state="_tên_riêng"` + reset cuối — đừng ghi số thử vào máy thật (03/10 đã phải xoá $M52=222).

## Bảng lịch sử 9.2 / nhật ký thao tác 9.5 — thêm bằng `el_import` từ file mẫu (03/10/2026, v25 OTL-30A)
- Mẫu: 9.1/9.2/9.3 trong `C:\ProgramData\...\DIAScreen 1.8\ScrEditApp\Example\1\History function\History function.dpa`;
  9.5 trong `F:\HMI\...\17_CMS_2026\CMS_06_0426.dpa` (2 ngôn ngữ). Quét mẫu cả máy: decode mọi .dpa, tìm `Type=9 SubType=n`.
- **9.2** khoá: `ReadBuffer`=số bộ đệm, `nField`, theo cột `MemPosN/MemLenN/MemFmtN/IntNumN/DotNumN/ColumnWidthN/FillZeroN`,
  tiêu đề `wTitleLenNNN-000` (EN) + **chèn `-001` (VI)** ngay sau — DIAScreen nhận; `wTDateLen1/wTTimeLen1` tiêu đề ngày/giờ.
- **Mã định dạng .dpa → cin**: MemFmt **1 → 2 = có dấu**, **2 → 3 = không dấu** (cùng luật với ô số 5.x/6.x). Đặt 2 cho cột
  RoR là RoR âm hiện 65xxx. Đo runtime: RoR -350 → "-3.50".
- **9.5** cần `[LOG] LogEnable=1`; khoá `EnableColN/ColWidthN/DisplayOrderN/TitleTextLenN-000/-001`. Runtime GỘP giờ vào cột
  Date ("12:11:14 10/03/2026") → rộng ≥150. Cột Description = **tên mô tả phần tử** (`wDescTextLen0/1`) → phần tử chép
  sang phải đặt lại tên (vd "Afterburner button"), không thì nhật ký ghi "Multistate_011".
- Macro chu kỳ màn: `macro_write(kind="CycleMacro")` + khoá màn `EnableCycleMacro=1`, `CycleMacroDelayTime` (ms). Số học
  16 bit: `a*100` tràn khi a ≥ 656 → chia trước; phần dư giây = `t - (t/60)*60`.
- Thử dữ liệu thống kê hồ sơ OTL-30A trên mô phỏng: macro nền `FILL(W40103,0,16)` khi W40016=0, ClockMacro đặt W40016=0 khi
  công tắc hồ sơ W40200+n = 0 → phải ghi W40201=1 rồi W40016=1 trước.
- ⛔ `dia_compile` nay báo lỗi ngay khi file .dpa không có (trước: DIAScreen chờ trống 600 s). Đừng nối lệnh bằng `| tail`
  (nuốt mã lỗi của script sinh file).

## So A/B hai bản firmware trên board ảo — không đụng mã thật (03/10/2026)
- Chép `src/` + `include/` ra thư mục tạm, vá ở đó, rồi:
  `OTL_FW_SRC=<thư mục tạm> OTL_FW_OUT=otl_fw_sim_fix.exe python tools/fw_sim/build.py` (~4 s).
- Chạy hệ với bản đó: đặt `OTL_FW_EXE=<…\out\otl_fw_sim_fix.exe>` TRƯỚC khi import `run_system` (mỗi bản 1 tiến trình),
  `emu_start(firmware=True, state="_ab_test", fresh_state=True)`; đo bit (`emu_read B1 count 8`) + chụp lúc nghỉ và sau
  START (`emu_write W40001=1`); cuối cùng `emu_state reset _ab_test`. Mẫu: scratchpad `ab_lock.py`.
- Kết quả 03/10 (khoá B2/B6): bản 02/10 nghỉ B2=B6=1 (6 nút biển cấm), rang B2=0; bản sửa nghỉ 0/0, rang B2=1.
  → chiều khoá OTL-30A: **1 = KHOÁ**.

## Dọn gọn project (màn chết, phần tử chết) — có đối chiếu firmware (03/10/2026, ra OTL-30A v26)
1. **Sao lưu trước** (`_archive\<ngày>_truoc-don-gon\`, so sha1); làm ra file MỚI bằng script (`_script\make_v26.py` mẫu).
2. Màn chết: `dpa_lint_unused_screens`. Phải loại trừ đường vào ngầm:
   - firmware ghi CtrlScreenVar (OTL: W40050, `SCRNUM_CONTROL_W` chỉ #define, không ghi);
   - macro ghi W40050 hoặc OPENSCREEN;
   - Lua;
   - khoá cấu hình trỏ số màn.
   Xoá màn bằng `delete_screen(force)` chỉ khi mọi chỗ trỏ tới nó đều nằm trong nhóm màn chết.
3. Phần tử chết: **`dpa_lint_dead_objects`** (MCP, nhóm `don-gon`, `fw_include` = thư mục include/ firmware).
   - Cặp trùng bị che: xoá bản **dưới**, giữ bản trên, nên hình và chạm không đổi. Cờ `macro_khac`: bản dưới thường là macro đời cũ.
   - Ô hiển thị không ai ghi; ô nhập không ai đọc (đã tính firmware, macro, phần tử, lịch sử, cảnh báo).
4. Chứng minh không đổi: chụp runtime bản cũ/mới cùng điều kiện, so từng điểm ảnh.
   - Lệch do nhấp nháy ("Invalid") hoặc popup chưa kịp mở → chụp 3 khung mỗi bản, lấy cặp gần nhất.
   - Bấm thử chức năng còn giữ ở vùng vừa xoá.
- ⛔ Bẫy regex: 2 khoá liền nhau dùng chung `\r\n` (`BeforeExecMacroLen=0\r\nAfterExecMacroLen=235`). `finditer(rb"\r\n(K)=..\r\n")`
  bỏ sót khoá thứ 2 → dùng lookbehind `(?<=\r\n)` / lookahead `(?=\r\n)`.

## Bổ sung 12/10/2026 — đăng nhập sẵn, soi chữ bằng điểm ảnh, bộ chạy bài thử (OTL-30A v28)

- **Bản có màn khoá PIN mở lên là MÀN KHOÁ.** `emu_start(build=…, firmware=true, state='_thu_tai_khoan', fresh_state=true, dang_nhap=<PIN>)`
  bật + chờ + ghi PIN vào `$955` (đổi ô bằng `o_dang_nhap`). Quên đăng nhập thì mọi cú chạm và bài soi web trúng màn khoá.
- **`emu_lint_chu(screen_id)`**: đo trên ảnh màn đang chạy, theo hộp từng phần tử có chữ / số, tương phản giữa nền và lõi nét chữ;
  bỏ phần tử đang ẩn theo bit `VisibleVar` thật; trả `yeu` (hộp < 3 : 1) + tờ ghép `out_png`. `screen_id` phải là màn đang hiện.
  Chạy ở MỖI trạng thái đáng kể (rảnh · đang có mẻ: `emu_write W40001 = 1` · cảnh báo chờ xác nhận: `$990 = 414` · công nhân:
  `$955 = <PIN>` · bảng đang mở). Lõi: `emu/soi_chu.py` (dùng được cho ảnh đã chụp). Ba cách ước lượng màu mực đã thử và bỏ ghi
  ở đầu file đó.
- **Bộ chạy thường trực** (thư mục `…	hu-nghiem\AP4`): `python chay_bai_thu.py <bản biên dịch> <thư mục>` — 9 bài (8 bài chức năng
  + `soi_ban_dung_emu.py` 30 mục điểm ảnh), tuần tự, bài lỗi tự chạy lại một lần; dòng cuối `KET LUAN: DAT / LOI`. Không chạy việc
  nặng khác song song (nguồn của lỗi lẻ tẻ N4 / N6 / T13).
- **Phần tử chớp:** đọc bit pha (`$817`) ngay trước mỗi lần chụp và đếm cả hai pha; ảnh chụp cách đều dễ trùng pha.
- **Điểm ảnh tham chiếu bộ áo V7:** nền bảng `#E7E5E4`, mặt thẻ `#F5F5F4`, đỏ OTL `#B91C1C`, viền `#78716C`, chữ `#44403C`.

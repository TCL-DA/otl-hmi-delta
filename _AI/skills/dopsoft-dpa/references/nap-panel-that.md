# Nạp panel THẬT — chẩn đoán, bẫy, đường nạp không mở DIAScreen (22/11/2026)

Rút từ ca nạp HMI máy rang điện VX4 (DOP-110WS, `MayDien-VX4_DOP-110WS`) ngày 22/11/2026.

## 0. Luật chủ máy

- ⛔ **KHÔNG để DIAScreen hiện lên màn hình chủ máy khi nạp.** 22/11 chủ máy ngắt lệnh `dpa_nap_panel_mang` giữa chừng
  vì cửa sổ DIAScreen bật lên, và dặn: *"tìm cách nạp mà ko cần mở dia screen"*. Đường nạp phải chạy NGẦM (mục 5).
- Chủ máy bảo "cắm sẵn hết rồi / tự nạp hết" = tự làm trọn, không nhờ bấm. Việc tay (cắm thẻ SD, tắt/bật panel) thì
  nói rõ một lần, đúng việc.

## 1. Panel không thấy trên mạng — chẩn đoán theo thứ tự (không đoán)

1. `Get-NetAdapter -Name Ethernet` → `MediaConnectionState` (dây có link chưa). Máy Thành: card **Realtek** tên
   `Ethernet`, IP tĩnh `169.254.50.2/16` + `192.168.50.2/24`. Panel máy điện: `169.254.116.153`.
2. `Test-Connection <ip>` + `Get-NetNeighbor -IPAddress <ip>` — `Unreachable` = không ai trả lời ARP (không phải tường lửa).
3. **Nghe thụ động bằng `pktmon`** (cần admin, dùng `~/.claude/tools/chay-admin.ps1 -File job.ps1`):
   `pktmon start --capture --comp <id card Realtek> --pkt-size 256 -f cap.etl` → chờ → `pktmon stop` →
   `pktmon etl2txt cap.etl -o cap.txt`, lọc MAC Delta **`00-18-23-…`**.
   - `who-has <ip> tell 0.0.0.0` = panel đang **dò IP** (lúc khởi động). Thấy lặp **đúng 90 s** mà không bao giờ trả ARP
     ⇒ panel chưa chạy mạng (kẹt/khởi động lại) — tắt/bật nguồn panel.
   - `tell <ip>` (gratuitous) + `0.0.0.0:68 → 255.255.255.255:67` (DHCP) = panel vừa lên xong, nhận IP.
   - Ghi kèm `MediaConnectionState` 250 ms một lần: link `Disconnected → Connected` = panel vừa mất điện / khởi động lại.
4. Tường lửa: đã có rule `DIAScreen 1.9` (Inbound Allow, Public) — mạng Ethernet đang profile **Public**.

## 2. Biết panel đang chạy BẢN HMI nào — đọc Modbus TCP 502 (chỉ đọc)

Script mẫu: đọc FC3 `$0..` (PDU 0), `$M0..` (PDU 2000), `$M62` (PDU 2062) và các vùng map riêng của bản kho
(`dpa_network <file>` → `modbus_tcp_server.map`). Vùng có trong map của file kho mà panel trả **ngoại lệ 2** ⇒ panel
đang chạy **bản khác** file kho (22/11: vùng `$1100` ×6 của v28.99-LO99 báo EXC 2 → panel chưa phải bản kho).
Đọc được `$0/$M0` qua TCP = panel đang chạy bản BÀN THỬ / AI (cổng TCP mở); bản giao khách đóng TCP.

## 3. Bẫy của `dpa_nap_panel_mang` (DIAScreen 1.9)

- **Panel firmware 1.0142-4** (nạp bằng DIAScreen 1.8 trên máy cũ) + DIAScreen **1.9** ⇒ sau khi chọn panel, DIAScreen
  hỏi *"The HMI firmware version cannot support the downloaded screen correctly … updated from Ver 1.0142-4 to
  Ver 1.0144-5 … update the firmware?"*. Công cụ nạp KHÔNG xử lý hộp này → treo ở đó.
  `dia_compile.close_no_save()` bấm **No** cho MỌI hộp có nút No ⇒ bấm No hộp nâng firmware = **huỷ nạp, panel giữ
  nguyên** (an toàn). Muốn nạp bằng 1.9 thì phải trả **Yes** (nâng firmware vài phút, KHÔNG rút cáp / tắt nguồn).
- Lệnh bị ngắt giữa chừng ⇒ DIAScreen vẫn mở. Kiểm: `Get-Process DIAScreen`; liệt kê cửa sổ bằng UIA theo `ProcessId`
  (khung chính tên `DIAScreen - NAP - [...]`, `win32gui.GetWindowText` chỉ ra "DIAScreen"); đóng bằng
  `close_no_save(pid, <NativeWindowHandle khung chính>, print)` — đọc kỹ log hộp nó đã bấm No.
- Dò không thấy panel ("bảng đang có: KHÔNG panel nào") mà biên dịch đã đạt ⇒ quay lại mục 1, đừng nạp lại mù.

## 4. Kho bản biên dịch sẵn (dùng lại, khỏi biên dịch)

`F:\Project\112_Quanly\mcp-dpa\emu\builds\<tên file>\` — `HMI.cin`, `HMI.IMG`, `HMI.sci`, `HMI.mlu`, `HMI.rcp`,
`EnRecipe.rcp`, `HMI.LOGO` + `stamp.json` (`dpa` nguồn + `sha1`). So `sha1` của file kho với `stamp.json` để chắc
cùng bản (22/11: `T-R0-1015-LO99-DIEN` ≡ `2_HMI_MayDien-VX4_DOP-110WS_v28.99-LO99_151026.dpa`, sha1 `f244c36f…`;
biên dịch bằng DIAScreen **1.8**, 15/10). Bộ này THIẾU phông (`*.ttf`, `FontTable.bin`, `CRC.bin`, `fonts.pkg`),
`System.db`, `Mod.xml`, `PanelInfo.ini`, `TransInfo.DAT`, `PLCComm2.o`, firmware `.fwn` ⇒ chưa đủ làm gói nạp.

## 5a. ✅ ĐƯỜNG ĐÃ CHẠY THẬT 22/11/2026 — `emu\nap_kin.py` (DIAScreen chạy nhưng KHÔNG hiện)

```
python F:\Project\112_Quanly\mcp-dpa\emu\nap_kin.py <file.dpa> 169.254.116.153 --thu        # thử khô ~40 s, không nạp
python F:\Project\112_Quanly\mcp-dpa\emu\nap_kin.py <file.dpa> 169.254.116.153 [--nang_fw]  # nạp thật
```
- Móc `SetWinEventHook` (OUTOFCONTEXT, không tiêm DLL, không phím/chuột): mọi cửa sổ gốc của `DIAScreen.exe` vừa
  tạo/hiện/dời → `SetWindowPos` về **góc dưới-phải, chừa 1 điểm ảnh chạm màn** (dưới thanh tác vụ), `SWP_NOACTIVATE`.
  Rồi gọi `dia_download.nap_mang` như cũ (UIA + PostMessage chạy được với cửa sổ ở góc).
- `--nang_fw`: hộp nâng firmware panel → **Yes** (không cờ → No + dừng). Hộp "Disable Protection"/password → thử
  22121997 rồi 12345678, sai cả hai thì dừng. Hộp lạ → ghi lại, không bấm bừa (`dia_download._xu_ly_hop_truyen`).
- Kết quả 22/11 (máy điện VX4): biên dịch 21 s, nâng FW panel 1.0142-4 → 1.0144-5 + truyền, **xong 178 s**.
  Bộ nạp báo "chưa thấy khởi động lại" (cổng 502 không rớt trong 60 s chờ) ⇒ **kiểm bằng số thật**: vùng map chỉ bản mới
  có (`$1100` ×6) từ EXC 2 thành đọc được = panel đã chạy bản mới; `$60/$61` (BT/ET ×10) khớp board = đường board ↔ panel tốt.
- ⛔ Đã thử và HỎNG: (1) desktop ẩn `nap_an.py` (CreateDesktopW) → DIAScreen sập lặp `0xC0000090` (lỗi số thực) và
  tự bật lại thành nhiều tiến trình — phải `Stop-Process` hết rồi kiểm `kiem_ini()`; (2) đẩy cửa sổ hẳn ra ngoài
  (-30000,-30000) → sập y hệt. DIAScreen cần cửa sổ CHẠM một màn hình thật.

## 5. (cũ) Nạp KHÔNG hiện DIAScreen — `ScrDownload.exe`

- Có sẵn trong bộ cài: `C:\Program Files (x86)\Delta Industrial Automation\DIAStudio\DIAScreen 1.9\ScrEditApp\ScrDownload.exe`
  (+ `Download.exe`, `7z`, `bsdiff`, `PanelList.ini`). `ScrDownload.exe -dl all -o ketqua.txt` chạy trong thư mục gói =
  tự truyền, không hộp thoại, ghi `Result: N / Message`, mã thoát 0 = xong. `-dl fw` = firmware.
- Gói đầy đủ (mẫu bóc ngày 10/11, 39 tệp): phần màn hình (mục 4) + phông + `System.db` + `Mod.xml` + `PanelInfo.ini` +
  `TransInfo.DAT` + `PLCComm2.o` + `DOP<model>.fwn`. Gói này chỉ DIAScreen sinh ra được (ribbon Project ›
  `Download  Screen  Executable File`, 2 dấu cách) ⇒ cách gọn nhất: **cho DIAScreen chạy trên màn hình ảo ẩn**
  (`CreateDesktopW` + `STARTUPINFO.lpDesktop = "WinSta0\<tên>"`, và chạy cả script UIA điều khiển trên CÙNG màn ảo đó
  — UIA/PostMessage không với sang desktop khác) để dựng gói một lần, rồi nạp bằng `ScrDownload.exe`.
  ⛔ Desktop ẩn KHÔNG chạy (mục 5a) — đường gói `ScrDownload.exe` chưa làm; dùng `nap_kin.py` thay.
- `TransInfo.DAT` (INI): `[TRANSINFO] CommInterface` 0 = USB · 2 = Ethernet; `[ENVIRONMENT] StaticIP` / `SearchIP` /
  `CommEthPort=12346`; `[Application] ModelName/PanelName/FWVer` phải đúng model panel (gói 110CS ≠ 110WS — KHÔNG ghép
  tệp của gói máy khác vào).
- USB: 10/11 bốn lần `Result 26 USB Disconnect` (xem `reference_diascreen_nap_qua_mang` trong bộ nhớ dự án). Ethernet chưa thử.

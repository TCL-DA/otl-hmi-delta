---
name: reference-diascreen-nap-qua-mang
description: "Nạp HMI xuống panel QUA DÂY MẠNG bằng DIAScreen 1.8 không chuột/phím — Environment 50086, hộp HMI Selection (Qt) qua UI Automation + PostMessage; CẤM sửa tay DOPSoft.ini"
metadata:
  node_type: memory
  type: reference
  modified: 2026-11-10T10:36:44.671Z
---

Làm được 14/10/2026 (HMI máy điện lên panel 110WS 169.254.116.153). Các bước:

1. `nap_panel.py mo <bản SAO .dpa>` (DIAScreen tự lưu đè file khi Download).
2. Đường nạp chọn ở hộp **Environment** = `WM_COMMAND 50086` (ID_ENVIRONMENT) → `BM_CLICK` nút radio **Ethernet** → OK.
   (ID_COMM_PARAMETER 19999 là "Device Communication" của PROJECT — KHÔNG phải đường nạp; mở nhầm thì bấm Cancel.)
3. `nap_panel.py tai` (ID_DOWNLOAD 50068) → hộp **HMI Selection** vẽ bằng **Qt** (không có ô Win32):
   - `pip install uiautomation`; CheckBox "Automatic search" → `GetTogglePattern().Toggle()` → bảng hiện DOP-110WS 169.254.116.153.
   - Ô địa chỉ Qt KHÔNG nhận SetValue; chọn dòng bằng Legacy Select chỉ tô màu → "Please select a HMI".
   - Chọn THẬT: `PostMessageW(<hwnd Qt5QWindowIcon con của hộp>, WM_LBUTTONDOWN/UP, toạ độ ô IP đổi ScreenToClient)` rồi
     `ButtonControl('Start transfer').GetInvokePattern().Invoke()`.
4. Xác nhận: panel về màn khoá (khởi động lại); bản giao đóng TCP → đọc `$21`/`$870` bị ngoại lệ 2 (bản bàn thử đọc được).

⛔ **Không sửa tay `C:\ProgramData\Delta Industrial Automation\DIAStudio\DIAScreen 1.8\DOPSoft.ini`** để đoán `CommInterface`
(0 USB · 2 Ethernet · 1/3 ra COM rác). DIAScreen ghi lệch cả file khi thoát → `HMIPackagesInfoFileName`, `Language`, `SkinPath`,
`Compress` hỏng → MỌI biên dịch báo "Memory calculation failed (file (CIN) access error)". Chủ máy mất ~30 phút chờ.
Lỡ rồi: đóng DIAScreen, chép lại bản ini sạch (giữ CRLF), chỉ đổi `CommInterface=2`.

## Nạp QUA USB (DOP-110CS, không mạng) — làm được 10/11/2026
- `AP4/nap_usb.py <file.dpa>`: kiểm panel cắm USB ("HMI Mass Storage", đếm bằng `@(...).Count`), chép bản sao, mở DIAScreen
  (Popen tự thoát → DIAScreen chạy ở tiến trình CON, dò theo tên), Environment (50086) radio **USB**, rồi Download.
- ⛔ Panel firmware **1.0144**: lệnh từ NGOÀI — `WM_COMMAND 50068` (= Ctrl+F8, đọc bảng accelerator DIAScreen.exe) LẪN
  bấm nút ribbon "Download All Data" bằng UI Automation Invoke (`AP4/nap_ribbon.py`) — đều chỉ BIÊN DỊCH, KHÔNG truyền
  (thử 14:26, 14:41, 17:05 ngày 10/11; không hộp thoại ẩn nào chờ). Lần 14:55 panel lên được là do CHỦ MÁY bấm tay cùng lúc
  (ghi "ribbon truyền được" trước đó là SAI). → Chuẩn bị sẵn DIAScreen mở đúng file + đường USB (`AP4/mo_dia_usb.py`),
  nhờ chủ máy bấm Download; dấu hiệu xong = ổ USB "DELTA" (G:) của panel mất rồi có lại / giờ file trên G: mới.
- Chuyển thẻ ribbon MFC bằng UIA: `SelectionItemPattern.Select()` không ăn; `LegacyIAccessible.DoDefaultAction()` ('Switch') ăn.
- Panel firmware cũ 1.0110: hộp "nâng firmware lên 1.0144-5" (Yes) + "Disable Protection" nếu HMI cũ có khoá nạp.
- DIAScreen 1.9 không có CLI nạp. Ribbon có: Download All Data / Download Screen / Download All Data and Backup Area.

## Bộ nạp ĐỘC LẬP không cần DIAScreen (tìm 10/11/2026 — CHƯA nạp thành công lần nào)
- Ribbon Project › **"Download  Screen  Executable File"** (2 dấu cách) → hộp Win32 "Create Download Screen Exe. File"
  (ô 1936 = thư mục ra, 1937 = tên exe, nút 1 Create) → exe ~133 MB = vỏ + gói đuôi `1.00!IABU_RMT!`
  (38 file zlib: ScrDownload.exe, Download.exe, TransInfo.DAT [INI chữ thường], HMI.cin/IMG/sci, firmware .fwn…).
  Bóc gói: scratchpad phiên 0eb57854 `boc_goi.py` (mục lục ở cuối: [off,size,comp][tên UTF-16][độ dài tên], đếm 38).
- `ScrDownload.exe -dl all -o ketqua.txt` (chạy trong thư mục gói) = TỰ bấm Download, không hộp thoại, ghi
  "Result: N / Message" + mã thoát (0 = xong). `-dl fw` = firmware. Panel kiểu ổ đĩa (USB 0525:A4A5, nhãn DELTA)
  → nó gọi `Download.exe` ghi lệnh 10 byte vào `G:\DELTA_DOP1.HMI` (DELETE_ON_CLOSE) rồi đọc `DELTA_DOP2.HMI`.
- 10/11 17:26–17:32: 4 lần đều `Result 26 USB Disconnect` — panel KHÔNG trả lời (vùng DOP2 toàn 0). Đọc thô ổ G:
  thấy các lần nạp được trước đây lệnh nằm ở **cụm 2**; Windows Search tạo `System Volume Information` chiếm cụm 2
  ngay khi gắn ổ (xoá thì 1–2 s sau tạo lại). Xoá rồi chạy: lệnh đã vào cụm 2 mà panel vẫn im → nguyên nhân chưa chốt.
  Chủ máy chọn nạp tay. Thử tiếp: chặn Windows Search đánh chỉ mục ổ rời, tắt/bật panel rồi nạp ngay.

Liên quan [[feedback-khong-tu-bam-chuot-phim]] (PostMessage vào đúng hwnd, không SendInput), [[project-may-dien-vx4]].

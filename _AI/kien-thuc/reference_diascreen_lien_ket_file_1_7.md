---
name: reference-diascreen-lien-ket-file-1-7
description: "Bấm đúp file .dpa mở nhầm DIAScreen 1.7 nên báo \"not compatible\"; bản 1.8 lại không nhận đường dẫn dòng lệnh"
metadata:
  node_type: memory
  type: reference
  modified: 2026-10-02T16:34:02.977Z
---

Máy chủ máy có **DIAScreen 1.7.0.13** và **1.8.1.19** (không có bản nào cao hơn).

## Bẫy 1 — bấm đúp mở nhầm bản 1.7

Liên kết file của Windows: `.dpa` → `dpafile_1.7` → `...\DIAScreen 1.7\DIAScreen.exe`.
Project OTL-30 tạo bằng **1.8.1.19** (`NewVersion = 6.8.1.19` trong `[Application]`), nên bản 1.7
mở ra là hiện hộp thoại:

> *This project is not compatible with the software version, please open with a version above DIAScreen 1.8*

⛔ **Đừng tưởng file hỏng.** Đã kiểm 01/10/2026: mở **file gốc chưa ai đụng** cũng ra y hệt; header
container 2 file giống nhau **từng byte** (`14 00 00 00` + `ABPD`); khoá phiên bản giống nhau.
Hộp thoại đó là **bản 1.7 nói**, bảo dùng bản ≥ 1.8.

Sửa tận gốc (cần **Command Prompt quyền Administrator**):
```
ftype dpafile_1.7="C:\Program Files (x86)\Delta Industrial Automation\DIAStudio\DIAScreen 1.8\DIAScreen.exe" "%1"
```
Trả lại thì đổi `1.8` về `1.7`. **CHƯA chạy** — sửa registry toàn máy, chờ chủ máy gật.

## ⛔ SỬA 02/10/2026 (tối): Bẫy 2 bên dưới là ĐO SAI

`DIAScreen.exe "<file>.dpa"` (bản 1.8) **CÓ nạp** file — chỉ chậm 2–4 phút với file 10 MB. Kết luận cũ
sai vì `GetWindowText`/`MainWindowTitle` của khung chính LUÔN trơ "DIAScreen": tiêu đề có tên file là
ribbon tự vẽ. Đã nạp ⇔ có cửa sổ con tên "`<số> - <TÊN MÀN>`". Đã chụp PrintWindow xác nhận nạp v23
và biên dịch được bằng `WM_COMMAND ID_COMPILE=50067` (`emu\dia_compile.py`). Xem
[[project-mo-phong-hmi-binary]]. (Chuyện "giữ handle file" bên dưới là thật: lúc đang nạp, file bị mở.)

## Bẫy 2 — bản 1.8 không nhận đường dẫn dòng lệnh (CŨ, xem mục sửa ở trên)

Gọi `DIAScreen.exe "<file>.dpa"` (hoặc `Start-Process`, hoặc `dpa_editor_open`) thì app chạy nhưng
**đứng ở trang Index, không nạp file** — tiêu đề cửa sổ trơ `DIAScreen`, có nạp thì phải là
`DIAScreen - <tên file>`. Đã ghi trong skill `dopsoft-dpa`, chưa vá được.

→ **Cách mở chắc ăn:** mở `DIAScreen 1.8\DIAScreen.exe` trước, rồi bấm **Open file** trong app và
dán đường dẫn. Nên `Set-Clipboard` sẵn đường dẫn cho chủ máy khỏi gõ.

## Cách kiểm nhanh đã nạp chưa
```powershell
(Get-Process DIAScreen).MainWindowTitle   # chỉ "DIAScreen" = CHƯA nạp
(Get-Process DIAScreen).Path              # xem đang chạy bản 1.7 hay 1.8
```

Liên quan: [[project-hmi-dpa-ghi-duoc]] · [[project-hmi-otl30-ban-1001-final]]

**⛔ Luật chủ máy chốt 02/10/2026: mỗi lúc CHỈ MỘT bản DIAScreen được mở.**
`dpa_editor_open` đã vá để từ chối bật bản thứ hai (`action: "refused"`), và để
**không báo "opened" khi thực ra chưa nạp được** — nó chờ tiêu đề cửa sổ có tên file,
quá 12 s thì trả `"failed"`. Thấy `failed`/`refused` nghĩa là project CHƯA mở, cấm gửi
phím `F7` / `Ctrl+F8` vào cửa sổ đó.

Nạp xuống panel: `F7` biên dịch · **`Ctrl+F8` = Download All Data** · `Ctrl+F9` = Download Screen.

## Bẫy 3 — truyền đường dẫn còn KHOÁ luôn file (02/10/2026, đã vá)

Hậu quả thật của bẫy 2: `DIAScreen.exe "<file>.dpa"` tuy **không nạp** project, nhưng **vẫn mở
và giữ handle** file đó. Chủ máy bấm chính file ấy trong *Recent opened file* thì Windows báo:

> *The process cannot access the file because it is being used by another process.*

Lỗi lặp đi lặp lại mỗi lần AI "mở hộ" file — rồi chủ máy quay sang bấm **bản cũ** trong danh sách
Recent và dính tiếp lỗi **`Incorrect Model Name`** (xem dưới). Hai lỗi trông rời nhau nhưng cùng
một gốc.

✅ **Đã vá `F:\Project\112_Quanly\mcp-dpa\dpa_editor.py`** — cả **3** chỗ `subprocess.Popen` nay
chạy `[editor_path()]` **không kèm path** (dòng 150 · 211 · 241; bản cũ `.bak_<ngày>` cùng thư mục).
⚠ Phải **khởi động lại MCP `dpa`** mới ăn.

Dò xem đứa nào đang giữ file (Restart Manager, không cần Sysinternals): script
`ai_giu_file.ps1` — nhưng nó **chỉ thấy lúc handle còn sống**, kiểm sau khi app đã nhả thì ra
"không ai giữ". Cách chắc hơn là thử mở ghi độc quyền:
`[IO.File]::Open($p,'Open','ReadWrite','None')`.

## `Incorrect Model Name` = mở nhầm file model CŨ

Panel OTL-30A thật là **DOP-110WS** (`ModelName=268505088`). Các bản **trước v19**
(`0926`, `v17`, `v18`…) còn là **DOP-110CS** (`268505090`) → DIAScreen 1.8 mở ra là báo
**`Incorrect Model Name`**. Không phải file hỏng, là **lấy nhầm bản**.

→ Bản nạp máy: **`OTL-30A-AI-1001-v19.dpa`**. Kiểm trước khi mở: `dpa_model(path, kiem_ky=true)`
phải ra `DOP-110WS` + `khop: true`.

## MÁY MỚI 06/11/2026: chỉ còn DIAScreen 1.9.0.13

`C:\Program Files (x86)\Delta Industrial Automation\DIAStudio\DIAScreen 1.9\DIAScreen.exe`
— **không còn bản 1.7 / 1.8** trên máy mới ⇒ bẫy 1 (mở nhầm 1.7, "not compatible") không còn.
Bản 1.9 **nhận đường dẫn dòng lệnh**: `Start-Process ...\DIAScreen.exe -ArgumentList '"<file>.dpa"'`
nạp xong trong ~25 s với file 2,2 MB. Vẫn kiểm bằng **cửa sổ con** (`EnumChildWindows` thấy
`"<số> - <TÊN MÀN>"`, vd `2 - PROGRAM MANUAL`), KHÔNG tin `MainWindowTitle` (luôn trơ "DIAScreen").

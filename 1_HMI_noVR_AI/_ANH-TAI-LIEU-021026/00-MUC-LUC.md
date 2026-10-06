# Ảnh màn hình HMI OTL-30A — 02/10/2026

Dựng để làm tài liệu. Project: `OTL-30A-AI-1002-v21.dpa` / `v22.dpa`.
Panel: DOP-110WS, 1024×600, IP `169.254.116.153` (link-local, cáp Ethernet thẳng).

---

## ⚠ Đọc trước: bộ này CHƯA đủ như yêu cầu

Yêu cầu là **chụp thật từ panel qua Ethernet**, bấm mở từng màn. Hiện mới có **2 ảnh thật**;
20 ảnh còn lại là **render từ file**, không phải ảnh panel.

Lý do: sau khi nạp v22, **VNC trên panel đã tắt** — cổng 5900/5800 đóng.
Việc nạp project **có** áp cài đặt `[VNCCtrl] → VNCEnable = 0` của file xuống panel.

> Bật lại VNC thì chụp/quay được **toàn bộ 27 màn thật**. Xem mục *Cách mở lại* cuối file.

---

## 01_THAT-tu-panel-Ethernet — ảnh THẬT, chụp qua VNC

| File | Nội dung | Lỗi thấy được trên ảnh |
|---|---|---|
| `THAT_man2_PROGRAM-MANUAL_panel-that.png` | Màn rang tay, máy đang rảnh. BT 180,0 °C (số **mô phỏng** từ BT Serial Tester), ET 35,2 °C, trống 0 rpm | Chữ chồng nát ở góc trên-trái bảng mốc · ô nút trống không nhãn giữa *Escape* và *Drop* |
| `THAT_man1_SELECT_mo-tren-man2_panel-that.png` | Cửa sổ SELECT mở đè lên màn rang tay | **6 nút hiện biển cấm 🚫 trong khi máy rảnh** (Switch to AUTO · PC Control · Loader · Drum+Air · Mixer · Cooling) · biển cấm đè giữa dòng cảnh báo `287 - Mb Vacuum Error` · cửa sổ đặt lệch trái (x=103, đúng ra 162) |

Hai lỗi sau đã **sửa trong v22**; lỗi khoá 🚫 **chưa sửa** (còn chờ đo chiều khoá bằng cáp UART4).

## 02_RENDER-tu-file-v21 — vẽ lại từ file, KHÔNG phải ảnh panel

Dùng tạm để đối chiếu bố cục. Khác ảnh thật ở chỗ:
- **không** vẽ biển cấm 🚫 của khoá liên động;
- **không** thể hiện vị trí thật của cửa sổ phụ trên màn hình;
- số liệu là giá trị mẫu (`###`, `123.4`), không phải số máy đang chạy.

Thiếu 5 màn: **11** (DELETE ALL — sinh đôi với 8), **13** (PROFILE trang 3), **17** và **18**
(Mode confirm), **31** (sinh đôi với màn 2).

Màn ghi `TRONG` (10 History, 23 Operation logging) là **trống thật** — mỗi màn chỉ có đúng
một nút Back, chức năng chưa làm.
Màn ghi `mo-coi` là màn **không nút nào trỏ tới** (4, 7, 19, 21, 22, 31).

---

## Cách mở lại VNC để chụp/quay đủ 27 màn

Trên panel: **System Setting → Network App → VNC → Enable**.

- Mật khẩu VNC trong file là `12345678` (mặc định của Delta) và `VNCNoPassword = 0`,
  nên bật lên sẽ **hỏi mật khẩu** — kín hơn lần trước (lần trước panel để chế độ không
  mật khẩu, ai trong mạng cũng bấm được).
- `VNCEnableTLS = 0` nên công cụ chụp dùng được ngay.
- ⛔ **Bẫy:** lần nạp project sau sẽ lại tắt VNC, vì trong file `VNCEnable = 0`.
- ⛔ Trước khi giao máy cho khách thì **tắt VNC** và đổi mật khẩu mặc định.

Chụp một màn:

```bash
python -m vncdotool.command -s 169.254.116.153::5900 -p 12345678 capture out.png
```

Quay 3 giây mỗi màn: dùng `_script/quay_man_hinh.py` cạnh thư mục này.

---

## CẬP NHẬT sau khi nạp v23 (02/10/2026, 16:3x)

VNC đã bật lại (nạp v23). Chụp/quay THẬT qua Ethernet được. Nhưng **chỉ tới được
3 màn không khoá**; phần còn lại chặn bởi đăng nhập hoặc không có đường thoát an toàn.

### Đã chụp/quay THẬT (thư mục 03_ và 04_)
| Màn | Ảnh | Clip 3s | Ghi chú |
|---|---|---|---|
| man02 MANUAL (home) | ✅ | — | máy rảnh, BT 180 (mô phỏng), truyền thông OK |
| man01 SELECT | ✅ | ✅ | cửa sổ đã cân giữa (x=164), hết biển cấm đè cảnh báo |
| man15 LOGIN | ✅ | ✅ | ô đăng nhập hiện khi bấm Settings/Profile |

### KHÔNG tới được — và vì sao
- **Settings (config 5/24/25), PROFILE (6), tune** → bật ô **Login** (Level 1–2).
  Mật khẩu KHÔNG nằm trong .dpa (mã hoá AES) → cần chủ máy đăng nhập hoặc đưa đúng
  tài khoản+mật khẩu để gõ MỘT lần. KHÔNG dò mật khẩu.
- **Preheat (man14)** → mọi nút đều ghi lệnh máy ($M51/$M52/xoá hồ sơ), **không có
  nút thoát sạch** → không mở live trên máy thật.
- **AUTO (man3) + màn thiết bị** → chỉ tới được qua nút "Switch to AUTO"/thiết bị,
  là LỆNH MÁY → không bấm.

→ Các màn này dùng bản **RENDER từ file** ở thư mục `02_` để làm tài liệu.

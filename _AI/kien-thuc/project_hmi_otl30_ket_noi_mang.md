---
name: project-hmi-otl30-ket-noi-mang
description: "Nối mạng panel DOP-110WS OTL-30A: IP thật, bẫy link-local, Modbus TCP đọc được, VNC chưa bật"
metadata:
  node_type: memory
  type: project
  modified: 2026-10-02T11:05:12.445Z
---

Panel **DOP-110WS** máy OTL-30A, MAC **`00:18:23:76:1C:98`**, nối **thẳng dây mạng vào PC**.

## ⛔ Cài đặt mạng trong .dpa KHÔNG đè được menu panel

Đã thử: sửa section `Ethernet` trong file (`DHCP=0`, `EthIP=192.168.50.10`) rồi nạp — panel
**vẫn hiện `Mode: DHCP`**. Menu *System Setting → Network* của panel mới là nơi quyết định.
→ Muốn IP tĩnh thì **đặt tay trên panel**, đừng mất công sửa file.

Mã hoá IP trong .dpa (nếu vẫn cần): số nguyên 32-bit **big-endian có dấu**.
`192.168.50.10` = `-1062718966` · `255.255.255.0` = `-256`. Khoá nằm ở section `Ethernet`:
`DHCP` · `EthIP` · `EthMaskIP` · `EthGateIP` · `EthDNSIP`.

## IP thật đang dùng: `169.254.116.153` (link-local)

Panel để DHCP, dây cắm thẳng PC nên không ai cấp → nó tự lấy **link-local** `169.254.116.153`
mask `255.255.0.0`. Dùng được bình thường, nhưng **số có thể đổi** sau mỗi lần khởi động.

## ⛔ Hai cái bẫy làm tưởng panel chết

1. **Gán IP mới cho card mạng PC thì Windows GỠ mất địa chỉ `169.254` tự động của card đó.**
   Panel nhận được gói nhưng không có đường trả lời → im như chết. Chữa: gán thêm một địa chỉ
   cùng lớp, `New-NetIPAddress -InterfaceIndex <idx> -IPAddress 169.254.200.1 -PrefixLength 16`.
2. **Máy có nhiều card cùng mang `169.254.x.x`** (Bluetooth, 2 card ảo, Ethernet) → Windows không
   biết đẩy ra cổng nào, báo `PING: transmit failed. General failure.` Chữa: chỉ đường riêng
   `route add <ip panel> mask 255.255.255.255 0.0.0.0 if <ifIndex> metric 1`.

Dò panel khi chưa biết IP: nghe cổng **UDP 67** — panel để DHCP sẽ phát gói xin IP, lộ ngay MAC.
Chỉ NGHE thôi; dựng máy cấp phát IP thì bị chặn quyền.

## Cổng đang mở

| Cổng | Trạng thái |
|---|---|
| 502 Modbus TCP | **MỞ** — đọc được số liệu sống |
| 12346 liên lạc DIAScreen | **MỞ** |
| 5900 VNC | **MỞ** sau khi chủ máy bật tay ở tab **Network App → VNC** + tắt `Enable TLS` |
| 5800 VNC web | **MỞ** |
| 80 Web Monitor | đóng — chưa bật trên panel |

## Đọc số liệu sống qua Modbus TCP

Script `doc_hmi.py` (scratchpad): socket thuần, FC3, `unit=1`, **địa chỉ = số thanh ghi − 1**.
Bảng ánh xạ trong project: thanh ghi **2001** → `$M0` · **1** → `$0` · 1025 → `$M200.0`.
Đọc thử ra `$M1=15` (chargeDuration) · `$M2=35` (dropDuration) · `$M3=55` (escapeDuration) ·
`$M7=165` (afterburnerSet) — khớp bảng `registers-M.md`.

## ⛔ Mật khẩu: tự đọc trong file .dpa, KHÔNG hỏi chủ máy, KHÔNG dò

Mật khẩu **dịch vụ** nằm **plaintext** trong file (section `VNCCtrl`/`RemoteCtrl`/`WEB_OUTPUT`/`LuaData`).
Đọc bằng parser của MCP dpa (`F:\Project\112_Quanly\mcp-dpa`):

```python
import dpa_parser as P
d=P.load(r'F:/.../OTL-30A-AI-1002-v23.dpa')
def kv(sec):
    b=P._sections(d,sec); return P._kv(b[0]) if b else {}
kv('VNCCtrl')['VNCPWD']          # '12345678'  <- mat khau VNC
kv('VNCCtrl')['VNCEnable']       # '1'=bat, '0'=tat (trong file)
kv('VNCCtrl')['VNCEnableTLS']    # '0'=tat -> vncdotool chay duoc
kv('VNCCtrl')['VNCNoPassword']   # '0'=doi mat khau
kv('RemoteCtrl')['RemoPWD']      # '12345678'
kv('WEB_OUTPUT')['Password']     # 'otl30hmi'  <- la WEB MONITOR, KHONG phai VNC
kv('LuaData')['DebugHMIPassword']# '12345678'
```

Mật khẩu hiện tại (v21/v22/v23, chốt 02/10 chiều): **VNC = `12345678`** · Remote = `12345678`
· Lua debug = `12345678` · **Web Monitor = `otl30hmi`** (trước đây ghi nhầm cái này thành VNC).
Chụp: `python -m vncdotool.command -s 169.254.116.153::5900 -p 12345678 capture out.png`.

⛔ **Mật khẩu TÀI KHOẢN HMI (ADMIN/login Setup-Tune-Profile)**: lưu dạng **hash có salt**
trong file (sau chữ `ADMIN`: h1 64 b64 = 48 byte [salt16+hash32] · số 32 chữ số · h2 32 byte).
Scheme riêng của Delta (không khớp sha256/pbkdf2 thường) → **KHÔNG giả hash được, KHÔNG dò**.
Giả sai nạp vào máy = khoá luôn tài khoản Setup/Tune, rủi ro.
✅ **Mật khẩu đã biết (chốt 02/10 chiều, đăng nhập OK qua VNC): tài khoản `ADMIN` / mật khẩu `ADMIN`.**
Lần sau dùng thẳng, khỏi hỏi, khỏi sửa file.

Luồng login qua VNC (tọa độ 1024×600): ô Account sẵn `ADMIN` → bấm **ENT** (920,465) → hộp Login
hiện ô Password → bấm ô Password (630,362) → gõ `ADMIN` bằng bàn phím ảo: A(67,392) D(205,392)
M(478,465) I(546,319) N(409,465) → **ENT** (920,465) → **OK** (697,410). Vào màn Setup/Tune/Profile.
Bàn phím ảo QWERTY: hàng số y=247, QWERTY y=319, ASDF y=392, ZXCV y=465; cột ~68 px từ x=67.

Liên quan: [[reference-diascreen-lien-ket-file-1-7]] · [[project-hmi-otl30-ban-1001-final]]

## ✅ VNC đã chạy — chụp màn hình thật trong ~1 giây

```
python -m vncdotool.command -s 169.254.116.153::5900 capture out.png
```

⛔ Hai điều kiện **phải có**, đều đặt TRÊN PANEL (*Network App → VNC*), không phải trong file:
`Enable = ON` và **`Enable TLS = OFF`**. Để TLS bật thì vncdotool chết với
`unknown security types: (19, 18)`. (02/10 chiều: panel đã BỎ No-Password, VNC đòi mật khẩu
`12345678` — xem mục mật khẩu phía trên; đừng thử `otl30hmi`, đó là mật khẩu Web Monitor.)
⚠ `Viewonly = OFF` → VNC **bấm được** vào máy rang. Chỉ chụp, KHÔNG bấm.

Ảnh đầu tiên (02/10 13:41, màn PROGRAM MANUAL, máy đứng yên): BT **180,0 °C** mà ET chỉ
**35,2 °C**, trống 0 rpm → **nghi đầu đo BT sai**, chưa xử lý. Vacuum 0 Pa (khớp lỗi
`287 Mb Vacuum Error`). Hàng nút Ignition/Charge/Escape/Drop/Mixer/Cooling **hết biểu tượng cấm**
→ bản vá coil 6 bên firmware chạy đúng. Có **một ô trống không nhãn** giữa Escape và Drop.

## Đã ghi vào skill `dopsoft-dpa`

Lỗi **10–14** + bảng "Mẹo nhanh" ở đầu `SKILL.md`; mục **v6.7** trong `mcp-dpa/README.md`.


## Dòng chỉ mục đầy đủ (dồn từ MEMORY.md 02/10/2026)

[Nối mạng panel OTL-30A](project_hmi_otl30_ket_noi_mang.md) — panel ở 169.254.116.153 (link-local); ⛔ cài đặt Ethernet trong .dpa KHÔNG đè menu panel; Modbus TCP 502 đọc sống được; VNC 5900 chưa chạy; bẫy: gán IP mới làm mất 169.254 của card + nhiều card trùng link-local → transmit failed

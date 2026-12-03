> **Cập nhật 02/10/2026:** kết luận cũ “cài đặt mạng trong .dpa không đè panel” bên dưới đã bị thay thế bởi thực nghiệm mới. Một số cấu hình tồn tại cả INI và SQLite nhúng trong `100_SRAM_DATA`; sửa INI riêng chưa đủ. Việc nạp có thể đổi và lưu cấu hình mạng panel khi hai nơi khớp nhau. Luôn đối chiếu file, cấu hình panel và cổng thực tế; không khái quát từ một lần đo.
> **Cập nhật 02/10/2026:** kết luận cũ “cài đặt mạng trong .dpa không đè panel” bên dưới đã bị thay thế bởi thực nghiệm mới. Một số cấu hình tồn tại cả INI và SQLite nhúng trong `100_SRAM_DATA`; sửa INI riêng chưa đủ. Việc nạp có thể đổi và lưu cấu hình mạng panel khi hai nơi khớp nhau. Luôn đối chiếu file, cấu hình panel và cổng thực tế; không khái quát từ một lần đo.
# Nối vào HMI ĐANG CHẠY để soát lỗi — đo thật 02/10/2026

Bổ sung cho *Lỗi 13 / Lỗi 14* trong `SKILL.md`. Tất cả số trong file này là **đo được**,
không phải suy ra.

---

## 1. Tìm panel: đừng đoán IP, tra `arp -a`

Panel cắm thẳng vào cổng Ethernet của máy tính, **DHCP = 1 mà không có DHCP server**
→ nó tự lấy địa chỉ link-local `169.254.x.x`. Trong `.dpa` đọc `dpa_comm` chỉ thấy
`DHCP: 1`, `EthIP: 1` — **vô dụng để biết IP thật**.

Cách tìm chắc ăn:

```bash
ipconfig              # xem adapter nào có 169.254.x.x
arp -a                # tìm MAC bat dau 00-18-23  = Delta Electronics
```

> 02/10/2026: panel OTL-30A ở **`169.254.116.153`**, MAC `00-18-23-76-1c-98`,
> thấy trên interface `169.254.200.1`. Ping 1 ms.

Quét cổng để biết panel mở gì (1 s):

```python
import socket
for p in (80, 502, 21, 5900, 5800, 12346, 12348):
    s = socket.socket(); s.settimeout(1.2)
    try: s.connect(('169.254.116.153', p)); print('OPEN ', p)
    except Exception: print('closed', p)
    s.close()
```

Kết quả thật: **502, 5900, 5800, 12346, 12348 mở**; 80 và 21 đóng.

⚠ `dpa_network` đọc file nói `vnc_server.enabled = false` mà panel **vẫn mở 5900** —
đúng như *Lỗi 12*: cài đặt mạng trong `.dpa` không đè được menu System Setting của panel.
**Muốn biết panel đang mở gì thì quét cổng, đừng đọc file.**

---

## 2. VNC: chụp VÀ bấm được

Kiểm kiểu bảo mật trước khi nghĩ tới mật khẩu:

```python
s.connect((ip, 5900)); ver = s.recv(12); s.sendall(ver)
n = s.recv(1); print(list(s.recv(n[0])))   # [1] = None, [2] = VNC auth, (19,18) = TLS
```

> 02/10/2026 trả về **`[1]` = None** → không cần mật khẩu.
> Nếu ra `(19, 18)` thì là TLS, xem *Lỗi 13*.

```bash
python -m vncdotool.command -s 169.254.116.153::5900 capture out.png
```

**Bấm được thật** (`Viewonly: OFF`), đã kiểm chứng: bấm *Setup* ở (46,556) thì màn SELECT mở ra.

```python
from vncdotool import api
c = api.connect('169.254.116.153::5900'); c.timeout = 20
c.mouseMove(x, y); c.mousePress(1)        # ⛔ đây là bấm vào MÁY RANG THẬT
c.captureScreen('out.png')
```

⛔ **Hai rào phải qua trước khi bấm:**

1. **Máy có lửa thì cấm bấm.** Đọc `$M` qua Modbus 502 xác nhận máy rảnh trước.
2. **Auto mode của Claude Code chặn** thao tác này với lý do **`Remote Shell Writes`**.
   Chụp (`capture`) thì qua, bấm chuột thì bị chặn. Cần chủ máy thêm quyền Bash,
   hoặc chủ máy tự bấm rồi mình chụp. **Không được lách.**

---

## 3. ⛔ BẪY LỚN: coil Modbus TCP **KHÔNG PHẢI** B1–B20 của firmware

Suýt kết luận sai vì cái này. Bảng ánh xạ của panel (`dpa_network`):

| Modbus | Vùng HMI | Ghi chú |
|---|---|---|
| holding **2001**+ | `$M0`+ | ✅ tham số rang — đã đối chiếu khớp màn hình |
| holding **1**+ | `$0`+ | dữ liệu trong, đồng hồ ở `$32–$37` |
| coil **1**+ | `$2000.0`+ | ⛔ **nội bộ HMI** |
| coil **1025**+ | `$M200.0`+ | ⛔ **nội bộ HMI** |

**`B1–B20` mà interlock dùng (`{Link2}1@B6`) nằm trên link Modbus RTU tới STM32,
KHÔNG phơi ra cổng 502.** Đọc `read_coils` rồi bảo "B6 = 1" là **sai hoàn toàn**.

Đối chiếu đã khớp (nên tin được vùng holding): `$M20=160` (DE), `$M21=197` (FCs),
`$M34=70` (trống %), `$M35=100` (gas %) — đúng y hệt số trên màn.

```python
from pymodbus.client import ModbusTcpClient
c = ModbusTcpClient('169.254.116.153', port=502, timeout=3); c.connect()
c.read_holding_registers(2000, 60, slave=1).registers   # $M0..$M59  (gửi đi = số − 1)
```

### Vậy muốn biết chiều khoá interlock thì làm sao?

Ghép **ba** nguồn, không nguồn nào đủ một mình:

1. `dpa_element_detail` → `InterLockVar` (`{Link2}1@B6`) + `InterLockViewMode`.
2. Ảnh VNC → phần tử đó **có biển cấm 🚫 hay không** ngay lúc này.
3. `grep` firmware xem ai ghi coil đó và ghi giá trị gì.

> Ví dụ thật: `rwHMICoil()` ép **`B6 = 1` mỗi vòng quét, vô điều kiện**, mà nút *Loader*
> (`InterLockVar = B6`, `ViewMode = 1`) **đang hiện biển cấm** ⇒ với cấu hình này
> **bit = 1 là KHOÁ**. Tức bản vá 02/10 đảo chiều 9 lệnh `LOCK_*` là **ngược**,
> đang khoá chết Loader · Drum+Air · Mixer · Cooling.

---

## 4. Đo vị trí màn phụ trên ảnh thật

Màn phụ (`is_sub`) được vẽ ở toạ độ do nút gọi nó quyết định — **không tự căn giữa**.
Cách đo nhanh: tìm một vật **màu độc nhất** trong màn phụ (vạch accent đỏ/cam ở góc
trái tiêu đề là chuẩn nhất), so toạ độ giữa `dpa_preview` và ảnh VNC.

```python
m = (im[:,:,0] > 140) & (im[:,:,1] < 70) & (im[:,:,2] < 70)   # vạch đỏ
ys, xs = np.where(m[:60, :]); print(xs.min(), ys.min())
```

> Đo được: màn **1 SELECT** (700×510) đang đặt **(105, 0)**.
> Căn giữa đúng phải là **((1024−700)/2, (600−510)/2) = (162, 45)**.
> → lệch trái 57 px, dính sát mép trên, chừa nền trái 105 px / phải 219 px.

---

## 5. Vòng test kín: BT Serial Tester → firmware → HMI

`tools/bt_serial_tester_glass.py` (repo `100_OTL_06ALS`) giả lập đầu đo BT, **không cần
đốt lửa** vẫn đẩy được nhiệt độ lên để test HMI.

| Mục | Giá trị thật |
|---|---|
| Cổng | **COM3** — Silicon Labs CP210x |
| Tốc độ | **9600 8N1** |
| Chuỗi gửi | `BT:180.00` (một dòng mỗi lần đổi) |
| Phím tăng | `1` `2` `5` `9` = +0,1 / +0,2 / +0,5 / +1,0 °C |
| Phím giảm | `q` `w` `e` `r` = −0,1 / −0,2 / −0,5 / −1,0 °C |
| Chế độ | *Điều khiển tay* · *Replay profile* |

Vòng kiểm: đặt BT bằng app → firmware đọc → ghi `$M` lên HMI → mình đọc lại bằng
**Modbus TCP 502** và chụp **VNC** ⇒ kiểm được cả số lẫn hình mà máy vẫn nguội.

⛔ **COM3 là độc quyền.** App đang mở COM3 thì MCP `otl-serial-terminal` **không mở
được cùng lúc** — `serial_connect` sẽ lỗi `PermissionError`.

### ⚡ Lái app bằng MCP / API (dựng 02/10/2026)

Đã nhúng máy chủ điều khiển vào chính app, nên **vừa bấm GUI vừa cho máy lái** được.
App tự mở `http://127.0.0.1:8777` khi chạy, token dùng chung với OTL Serial Terminal.

| Cách | Lệnh |
|---|---|
| MCP `otl-bt-sim` | `bt_trang_thai` · `bt_dat` · `bt_doi` · `bt_replay` |
| CLI | `python tools/bt_api.py dat 185.0` · `doi -2.5` · `replay start` |
| HTTP | `GET /api/v1/status` · `POST /api/v1/set {bt}` · `/nudge {deg}` · `/replay {action}` |

Trần an toàn: `bt` trong **0–300 °C**, mỗi lần dời tối đa **50 °C** (bước nhảy vô lý
làm RoR vọt, có thể kích logic cắt gas của firmware).

Mã lỗi để rẽ nhánh: `chua_mo_cong` · `chua_biet_bt` · `buoc_qua_lon` · `ngoai_dai` ·
`hanh_dong_la` · `sai_token`.

Mã nguồn: `tools/bt_control_server.py` · `tools/mcp_bt_sim/` · `tools/bt_api.py`.
Kiểm (không cần phần cứng, 25 phép thử): `python tools/test_bt_control.py`.

> ⚠ Tkinter **không an toàn đa luồng**: HTTP chạy luồng nền, mọi việc đụng app phải
> đẩy về luồng chính bằng `app.after(0, …)` rồi chờ kết quả — xem `_tren_luong_ui()`.

⚠ BT/ET trên màn có thể là **số mô phỏng**. Thấy `BT = 180.0` đứng im trong khi
`ET = 35.2`, trống 0 rpm thì **hỏi trước**, đừng vội kết luận "đầu đo hỏng" —
đã mắc lỗi này 02/10/2026.

---

## 6. ⛔ `dpa_soat_nhanh` báo 0 lỗi vẫn có thể đầy lỗi chồng chữ

Phiên 02/10: `dpa_soat_nhanh` ra **`tong_loi: 0`**, mà soi ảnh thì màn 2, 3, 6, 9 chồng
chữ nát. Máy đã lọc chúng vào `cham_mep` (478) và `tam_lot_tron` (292) rồi bỏ qua.

> **`tong_loi: 0` KHÔNG phải là "sạch".** Vẫn phải `dpa_preview` từng màn rồi nhìn mắt.
> `dpa_lint_score` nói thật hơn: project này **66/100**.

Lưu ý khi đọc preview: nhãn đặt **trùng toạ độ** nhau nhưng khác điều kiện `Visible`
(ví dụ `Set airflow speed` theo `B10` và `Set vacumm` theo `B11`, cùng ở `(839,385)`)
thì preview vẽ **chồng cả hai** — đó là **báo nhầm**, trừ khi hai bit có thể cùng = 1.

---

## 7. An ninh — panel đang mở toang (02/10/2026, chưa vá)

| Cổng | Tình trạng | Hậu quả |
|---|---|---|
| 5900 VNC | **không mật khẩu**, `Viewonly: OFF` | ai trong mạng cũng bấm nút máy rang |
| 5800 | VNC qua web, mở | như trên, bằng trình duyệt |
| 502 Modbus TCP | mở, **ghi được** `$M0–$M1023` | đổi setpoint gas/trống từ xa, không xác thực |
| 12348 | Remote Control + Lua debug, **mật khẩu mặc định Delta** | toàn quyền panel |

`dpa_network` tự cảnh báo mục `remote_control`. Vá ở **menu System Setting của panel**,
sửa trong `.dpa` không ăn (*Lỗi 12*).

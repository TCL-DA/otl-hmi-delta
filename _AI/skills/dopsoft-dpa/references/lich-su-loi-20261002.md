---
name: dopsoft-dpa
description: Tra cứu DIAScreen, DOPSoft và tài liệu Delta HMI; đọc, so sánh và sửa project .dpa của O Tesla, gồm màn hình, đối tượng, địa chỉ PLC, cảnh báo, macro, Lua, mạng, history, recipe và Picture Bank. Dùng khi hỏi cách dùng DIAScreen/DOPSoft, phiên bản 1.8, tính năng hoặc lỗi HMI Delta, hay cần phân tích/chỉnh file .dpa. Tra tài liệu toàn văn trong kho Quanly và đối chiếu phiên bản trước khi áp dụng.
allowed-tools: Read, Bash, Glob, Grep, Write, Edit, mcp__dpa__*
---

# Đọc file project HMI Delta DOPSoft (.dpa) — O Tesla  (v2)

## ⛔⛔ SỔ LỖI ĐÃ MẮC THẬT — đọc TRƯỚC khi đụng file (01–02/10/2026)

**14 lỗi.** Lỗi 1–9 về **bố cục/ghi file**, lỗi 10–14 về **mở file, model, mạng, VNC, Modbus**.

Sáu lỗi dưới đây mắc liên tiếp trong **một phiên** trên `OTL-30A-AI-1001`, mất 6 lượt
ghi + chủ máy phải tự mở DIAScreen chụp màn 2 lần.
**Gốc rễ chung: không nạp skill này trước khi đụng file, gọi thẳng MCP rồi đoán
nghĩa từng khoá.**

### Luật 0 — quy trình bắt buộc

> Đụng `.dpa` → **nạp skill `dopsoft-dpa` TRƯỚC**, mở đúng file trong
> `references/diascreen/` theo bảng tra, **rồi mới** gọi `dpa_*`.
> Skill + MCP là MỘT bộ: MCP cho dữ liệu, skill cho **nghĩa** của dữ liệu.
> Đặt bất kỳ khoá nào mà chưa tra `dpa-khoa-theo-loai.md` = đang đoán mò.

### Lỗi 0b — ⛔ `dpa_find_key` KHÔNG index hết section `Screen` → đừng kết luận "không có"

**Đã mắc 02/10/2026.** Tra 8 lượt `dpa_find_key` (`Doc*`, `X|Y|Left|Top|Pos*`, `Win|Popup|
Frame|Place|Origin|Coord|Offset`…) đều không ra, bèn tuyên bố *"vị trí màn phụ không nằm
trong `.dpa`, phải mở DIAScreen sửa tay"*. **Sai hoàn toàn** — nó nằm ngay trong section
`Screen`, tên là `SubScreenX` / `SubScreenY` / `CenterSubScreen`.

> Trượt nhiều lần bằng **cùng một công cụ** không phải bằng chứng là không có.
> Trước khi nói "không có / không sửa được", **dump TOÀN BỘ khoá bằng parser gốc**:

```python
import sys; sys.path.insert(0, r"f:/Project/112_Quanly/mcp-dpa")
import dpa_parser as P
d = P.load(duong_dan)
for blk in P._sections(d, "Screen"):      # "Element", "Application"… cũng vậy
    kv = P._kv(blk)
    if kv.get("ID") == "1":
        for k, v in kv.items(): print(k, "=", v)   # IN HẾT, đừng lọc theo tên mình đoán
```

### ⭐ Vị trí màn phụ (sub-screen) — các khoá thật

| Khoá | Nghĩa |
|---|---|
| `IsSubScreen` | `1` = màn phụ |
| `Width` / `Height` | cỡ thật (giống `DocSizeX/Y`) |
| `CenterSubScreen` | `1` = Delta tự căn giữa **cả hai chiều**, bỏ qua X/Y |
| `SubScreenX` / `SubScreenY` | toạ độ khi `CenterSubScreen = 0` |
| `PanelSizeX/Y` | 1024×600 — lấy để tính giữa: `(1024 − Width) // 2` |

⚠ **Đừng vội bật `CenterSubScreen = 1` cho mọi màn.** Màn 1 SELECT (700×510) để
`Y = 0` là **cố ý**: căn giữa dọc sẽ đẩy xuống `y = 45`, che mất nửa trên hàng nút
dưới cùng của màn nền. Đúng cách: giữ `Y = 0`, chỉ sửa `X` cho cân ngang.

⚠ Đo trên ảnh VNC ra `x = 105`, file ghi `103` — lệch 2 px do khử răng cưa.
**Ảnh để PHÁT HIỆN, con số phải lấy từ file.**

### Lỗi 0c — ⛔ CÀI ĐẶT MẠNG NẰM **HAI CHỖ**: INI `[VNCCtrl]` *và* một CSDL SQLite nhúng

**Đo 02/10/2026.** Trong section `100_SRAM_DATA` của `.dpa` có nguyên một **CSDL SQLite**
(magic `SQLite format 3\0`, ~59 KB, 18 bảng). Đây mới là thứ **panel thật sự dùng**.

```python
import re, sqlite3, dpa_writer as W
head, ini = W.decode(path)
off = ini.find(b"SQLite format 3\x00")
hdr = ini[off:off+100]
ps = int.from_bytes(hdr[16:18], "big") or 65536
pc = int.from_bytes(hdr[28:32], "big")
open("tam.sqlite", "wb").write(ini[off:off + ps*pc])      # roi mo bang sqlite3
```

Bảng: `VER · SYSTEM · COMPORT · NET · NETAPP · NETAPP_VNC · SIMPLE_PASSWORD ·
PASSWORD_AES · NETPLC · FTP · SMTP · CONTACTS · MOBILENETWORK · PASSWORD …`

| Bảng | Cột | Ý nghĩa |
|---|---|---|
| `NETAPP` | `ID · APPNAME · ENABLE · INTERFACE · PASSWORD · PORT1..3` | bật/tắt từng dịch vụ: `VNC`(5900/5800) · `eServer`(12348) · `Download`(12346) · `EIP` |
| `NETAPP_VNC` | `NO_PASSWORD · VIEWONLY · MULTI_CONN · ENABLE_TLS · LATENCY` | chi tiết VNC |

> **Đối chiếu thật:** `NETAPP.ENABLE` = VNC 0 · eServer 1 · Download 1 · EIP 0 —
> **khớp 4/4** với kết quả quét cổng trên panel đang chạy.

⛔ **Sửa mỗi khoá INI `[VNCCtrl] VNCEnable` là KHÔNG đủ** — phải sửa **cả** hàng tương ứng
trong `NETAPP`. Đúng kiểu bẫy `ModelName` nằm hai chỗ.
⛔ `PASSWORD` trong `NETAPP` là chuỗi **đã mã hoá** (vd `\x08Yt2OSmFOGvk=`), không phải chữ
thường; `VNCPWD` bên INI mới là bản chữ thường. **Đừng in các bảng `PASSWORD*` ra ngoài.**

### ✏️ Sửa Lỗi 12 — nạp project **CÓ** đè cài đặt mạng của panel

Lỗi 12 trước đây viết *"cài đặt mạng trong .dpa KHÔNG đè được menu System Setting"* —
**sai**. Đo 02/10/2026: panel đang mở VNC không mật khẩu; nạp bản có `VNCEnable=0` +
`NETAPP.ENABLE=0` xong thì **5900/5800 đóng hẳn**, và **reset nguồn cũng không bật lại**
(cấu hình đã ghi vào panel). Muốn bật lại phải vào menu panel, hoặc sửa **cả hai chỗ**
trong file rồi nạp.

### Lỗi 1 — ⛔ `dpa_preview` BÁO SAI CỠ MÀN

`dpa_preview` luôn trả `"size": "1024x600"` — đó là **cỡ panel**, KHÔNG phải cỡ
khai báo của màn. Tin dòng đó rồi dựng bố cục 1024×600 cho một màn **700×510**
→ DIAScreen cắt mất header, đẩy lệch toàn bộ.

- Cỡ THẬT: `dpa_screens(path)` → `size` + `is_sub`. Hoặc **Properties → Width/Height**
  trong DIAScreen.
- `is_sub: true` = popup phủ lên màn nền → nhỏ hơn panel là **CỐ Ý**, đừng phóng to.
- File OTL-30A có **11 cỡ màn khác nhau**: 1024×600, 974×510, 960×600, 700×550,
  **700×510**, 575×550, 560×490, 440×330, 400×220, 325×200, 325×165.
- Nội dung gói gọn trong một góc **chưa chắc là lỗi** — rất có thể nó vừa khít
  khung thật. Kiểm cỡ màn trước khi kết luận "thừa chỗ".

### Lỗi 2 — ⛔ NÚT KHÔNG SƠN MẶT là do `Style=3` (**Invisible**), KHÔNG phải "nút không ảnh"

**Bản ghi cũ của mục này SAI nguyên nhân.** Đã truy tới gốc ngày 01/10/2026.

Hiện tượng: 5 nút chế độ màn 1 có `FgFillColor` = ember `#F2761A` nhưng DIAScreen vẽ
**ô trắng/xám trơn, mất hẳn chữ**. Lý do thật: khoá `Style` của chúng = **3**.

| `Style` | Ô trong tab Style | Hệ quả |
|---:|---|---|
| **0** | **Standard** (mặc định) | sơn mặt nút bằng `FgFillColor` → **màu ăn** |
| 1 | Raised | mặt nút nổi khối |
| 2 | Round | mặt nút bo góc |
| **3** | **Invisible** | **không sơn gì** → mọi khoá màu vô hiệu |

**Căn cứ** (3 nguồn độc lập, không phải suy đoán):
1. Manual V1.6.1 mục Button → Style liệt kê đúng 4 mục, theo thứ tự
   `Standard · Raised · Round · Invisible`, `Standard` là mặc định.
2. Trong `OTL-30A` buttons chỉ từng mang `Style` = 0 hoặc 3; `Style=0` là phổ biến
   nhất ⇒ 0 = Standard.
3. `display.md` ghi độc lập: *"Ô số/chữ **không nền**: `Style=3`"* ⇒ 3 = không sơn.
   Demo chính hãng `DOP100_FullDemo.dpa` có đủ cả 4 giá trị 0/1/2/3 trên nút.

→ **Cách làm đúng:** muốn nút có màu thì đặt `Style` = 0/1/2, **không cần vẽ PNG**.
`dpa_pic_add` + `dpa_el_set_picture` chỉ cần khi muốn icon/hoa văn riêng.

### Lỗi 2b — ⛔ `dpa_el_set_colors` để sót `FgFillStopColor0/1`

Mọi đối tượng hiện đúng màu trong project đều có `FgFillStopColor0` =
`FgFillStopColor1` = `FgFillColor`. `dpa_el_set_colors` chỉ đặt `FgFillColor` nên để
lại stop color = `0` (đen) — lệch chuẩn so với cả project.
(`dpa_restyle_screen` thì đặt đủ, xem `dpa_writer.py` dòng ~383.)

→ Đổi màu nền một đối tượng thì đặt **cùng lúc** `FgFillColor`, `FgFillStopColor0`,
`FgFillStopColor1`.

### ⛔ `FgFillType` — chưa chứng minh được số của Gradient, CẤM ghi đại

Đã mổ `HMIApp.exe` (pefile + capstone): hàm gradient `0x5b3fe0`, bảng rẽ nhánh
`0x5b53c0` (4 → gradient), `FgFillStyle` mới là khoá chọn kiểu. **Vẫn chưa đủ
chứng minh con số của `FgFillType`** → chưa được ghi đại.
Trận này là **ngõ cụt**: muốn đẹp thì vẽ sẵn bằng PIL (xem mục "Vì sao màn của
mình xấu"), đừng mổ tiếp. Toàn bộ nhật ký mổ:
[references/chi-tiet-ky-thuat.md](references/chi-tiet-ky-thuat.md).

### ⛔ ICON PICTURE BANK — nền phải TRÙNG ĐÚNG màu `TransColor`, và đừng để alpha

Delta **không trộn alpha**: PNG trong suốt bị bẹt xuống **đen**. Trong suốt trên máy
thật là do khoá màu: `TransEffect=1` + `TransColor` = **một màu duy nhất**, lệch 1 đơn vị
là không ăn.

Bắt được thật trên màn 1 `OTL-30A` (01/10/2026) — 6 ô thiết bị:

| Lỗi | Biểu hiện |
|---|---|
| Ảnh nền `#F8FCF8` nhưng `TransColor` = `#FFFFFF` | **ô vuông ngả xanh** quanh icon |
| Ảnh có alpha thật, `TransColor` = `#FFFFFF` | nền/viền ra **đen** trên máy thật |
| 2 trạng thái dùng ảnh **khác cỡ** (106×86 vs 91×74) | icon **nhảy cỡ** khi đổi trạng thái |

→ **Cách làm đúng:** bẹt ảnh xuống đúng màu tấm nền phía sau (ở đây thẻ là `#FFFFFF`),
**flood-fill từ mép** để nắn nền về đúng một màu (đừng lọc theo ngưỡng — ăn mất ruột
icon), cho mọi trạng thái **cùng kích thước**, rồi `dpa_pic_add(background=...)` +
`dpa_el_set_picture(stretch=false)` và đặt `TransColor` = đúng màu đó.
`pic_add` / `el_set_picture` **dùng được trong `dpa_batch`** (op bỏ tiền tố `dpa_`) nên
gộp được một lượt ghi; ảnh thêm vào nối đuôi bank nên số thứ tự đoán trước được.

**Kiểm lại phải xuất ảnh RA TỪ FILE ĐÃ GHI** (`dpa_pic_export`) rồi đo 4 góc + alpha —
đọc kết quả lệnh ghi là chưa đủ.

Ghi chú vẫn đúng: `FgColor`/`FgFillColor` chỉ đổi được ảnh khi đối tượng ở chế độ
Picture Bank (`states[*]['PIB Name']` có giá trị) — nhưng đó là chuyện **tô màu ảnh**,
khác với chuyện **sơn mặt nút** ở trên.

→ **Luật chung:** `dpa_preview` là bộ vẽ **gần đúng**, không phải DIAScreen. Nó bỏ qua
`FontAlign`, sơn theo thứ tự index, và tô nền nút bằng `FgFillColor` trong khi máy thật
không dùng khoá đó. **Preview xanh mướt 0 lỗi vẫn có thể vỡ trên máy.**

### Lỗi 3 — ⛔ CỠ CHỮ PHẢI CHẴN

`element-common.md`: *"cỡ **chẵn** (15 bị lưu thành 14)"*. Đặt **11** và **13** →
file lưu thành **10** và **12**, nhỏ hơn ý định. Luôn dùng 10/12/14/16/18/20/22/24.

### Lỗi 4 — ⛔ `FontAlign` mặc định là 34 (GIỮA), preview không cho thấy

Mọi nhãn/tiêu đề trong file này mặc định `FontAlign=34` = căn giữa. Dựng thẻ có
vạch nhấn bên trái mà để nguyên 34 thì **tiêu đề trôi ra giữa, vạch nhấn nằm chơ vơ**;
nhãn căn giữa còn số căn trái → so le. ~~Bộ vẽ bỏ qua `FontAlign`~~ — **đã vá
02/10/2026 (v6.5): `dpa_preview` nay vẽ đúng `FontAlign`**, cả căn ngang (1 trái ·
2 giữa · 4 phải) lẫn căn dọc (16 trên · 64 dưới · còn lại giữa), và vẽ được chữ
nhiều dòng. Nhìn ảnh preview là thấy lệch.

| Giá trị | Nghĩa |
|---|---|
| 33 | trái + giữa dọc |
| 34 | giữa + giữa dọc (mặc định) |
| 36 | phải + giữa dọc |

→ Nhãn tham số và tiêu đề thẻ: **33**. Chữ trong nút và số trong ô: giữ **34**.

### Lỗi 5 — ⛔ NỚI KHUNG NÚT MANG ẢNH = MÉO ICON (skill đã cảnh báo, vẫn mắc)

6 ô thiết bị có `Picture Name` + `PictureStretch: 1`. Đã resize 91×117 → 157×126 →
106×106, trong khi ảnh thật là **`PictureWidth 91 × PictureHeight 74`** (tỉ lệ 1,23).
Kéo về 106×106 là tỉ lệ 1,0 → icon bẹt.

→ Trước khi resize bất kỳ nút nào: `dpa_element_detail` → xem
`states[*]['Picture Name']` + `PictureWidth/Height`. Có ảnh thì **hoặc** giữ đúng tỉ lệ
ảnh, **hoặc** đặt `PictureStretch: 0` để vẽ 1:1 không kéo giãn.

### Lỗi 6 — nền icon ngả xanh không phải lỗi màu

Đã tốn 3 lượt chỉnh `FgFillColor` / `BgColor` vô ích. Icon có `TransEffect: 1` +
`TransColor: 16777215` (trắng trong suốt) — sắc ngả xanh nằm trong **chính file PNG**
ở Picture Bank. Muốn sạch thì `dpa_pic_export` → sửa ảnh → `dpa_pic_add`.

### Chủ máy chốt về CHỮ (01/10/2026)

> *"yêu cầu tiêu đề rõ ràng cho người 70 tuổi vẫn xem được"* ·
> *"chữ đen to rõ ràng, icon đẹp nét và sang trọng kiểu châu âu"*

| Vai trò | Cỡ (chẵn) | Màu |
|---|---|---|
| Tên trang | 22 đậm | `#14161A` |
| Tiêu đề thẻ | 14 đậm | `#14161A` |
| Nhãn tham số | 12 | `#14161A` |
| Nhãn ô thiết bị | 14 đậm | `#14161A` |
| Chữ trong nút | 14 đậm | `#14161A` (nền nút xám → phải đen) |
| Số đo quan trọng | 20–24 đậm | `#14161A` |
| Dòng phụ dưới tên trang | 12 | `#4A4F55` |

⛔ **Cấm dùng xám `#6E7378` cho chữ cần đọc.** Chỉ dùng cho dòng phụ.


### Lỗi 7 — ⛔ `dpa_set_text` truyền `vi=` là XOÁ BẢN DỊCH TIẾNG VIỆT (02/10/2026)

Dựng lại màn 1 OTL-30A, gọi `set_text(en=..., vi=en)` cho 25 đối tượng → **mất sạch** khe
tiếng Việt đã dịch ("Hút liệu", "Tách đá", "Trọng lượng tịnh (kg)"…). File vẫn `ok`,
`soat_nhanh` vẫn 0 lỗi — máy không coi đó là lỗi.

> **Chỉ truyền `en=`.** Khe VI không nhắc tới thì `_op_set_text` giữ nguyên.
> Đổi cả hai khe thì phải tự dịch, đừng chép tiếng Anh sang.

### Lỗi 8 — ⛔ Delta KHÔNG vẽ nổi hình chữ nhật rộng 1 px (02/10/2026)

Đường kẻ dọc ngăn 2 cột, ghi `(216,228,1,102)` → trong DIAScreen **không có gì**.
Nâng lên **2 px** là hiện. Mọi nét mảnh (đường kẻ, vạch nhấn) tối thiểu 2 px.

### Lỗi 9 — ⛔ Màu dạng chuỗi `"#RRGGBB"` KHÔNG tự đổi sang số khi khoá chưa có sẵn (02/10/2026)

Đặt màu cho đối tượng **vừa `copy_element`**: ghi `FgFillColor="#CDD0D3"` → trong file nằm
nguyên dạng chuỗi, Delta đọc ra **0 = đen**. Khoá đã có sẵn trong khe thì bộ ghi tự đổi,
khoá mới thì không.

> Ghi bằng **số**: `giá_trị = R + G*256 + B*65536` (Delta lưu kiểu BGR ngược).
> Ví dụ `#CDD0D3` → `205 + 208*256 + 211*65536 = 13881549`.
> Ghi xong **đọc lại bằng `hx()`**; thấy chuỗi `#...` là chưa ăn.

### Lỗi 10 — ⛔ Mở file bằng dòng lệnh thì DIAScreen GIỮ file, chủ máy KHÔNG mở được (02/10/2026)

Đã biết "1.8 bỏ qua đường dẫn dòng lệnh" nhưng **chưa biết hậu quả thật**: `DIAScreen.exe "<file>.dpa"`
tuy không nạp project, nhưng **vẫn mở và giữ handle** file đó. Chủ máy bấm chính file ấy trong
*Recent opened file* liền dính:

> *The process cannot access the file because it is being used by another process.*

Lỗi lặp lại **mỗi lần AI "mở hộ" file**. Chủ máy quay sang bấm bản cũ trong Recent → dính tiếp
**Lỗi 11**. Hai lỗi trông rời nhau nhưng cùng một gốc, và gốc đó là **do mình gây ra**.

✅ Đã vá `F:\Project\112_Quanly\mcp-dpa\dpa_editor.py`: cả **3** chỗ `subprocess.Popen` nay chạy
`[editor_path()]` **không kèm path**, chờ cửa sổ lên rồi **Set-Clipboard đường dẫn** và trả về ngay
`action: "editor_ready"` (bỏ 12 s chờ vô ích). ⚠ Phải **khởi động lại MCP `dpa`** mới ăn.

Đã kiểm bằng thực nghiệm: bật kèm path rồi **chờ 60 giây**, tiêu đề vẫn trơ `DIAScreen`. Registry
`.dpa` **không có DDE** → bấm đúp cũng chỉ là dòng lệnh, nên không có đường nào khác.

> **Cách mở nhanh nhất, ít lỗi nhất:** bật DIAScreen **trống** → file cần mở nằm **đầu danh sách
> Recent**, bấm một phát. Hoặc `File > Open` + `Ctrl+V`.

Dò xem đứa nào đang giữ file: thử mở ghi độc quyền
`[IO.File]::Open($p,'Open','ReadWrite','None')`. Restart Manager (`RmGetList`) cũng được nhưng
**chỉ thấy lúc handle còn sống** — kiểm sau khi app đã nhả thì ra "không ai giữ", dễ kết luận nhầm.

### Lỗi 11 — ⛔ `Incorrect Model Name` = LẤY NHẦM BẢN CŨ, không phải file hỏng (02/10/2026)

Panel OTL-30A thật là **DOP-110WS** (`ModelName=268505088`). Mọi bản **trước v19** (`0926`, `v17`,
`v18`…) còn là **DOP-110CS** (`268505090`) → DIAScreen 1.8 mở ra báo `Incorrect Model Name`.

> **Luật:** trước khi bảo chủ máy mở file nào, chạy `dpa_model(path, kiem_ky=true)` — phải ra
> đúng model panel **và** `khop: true`. Mất 0,1 giây, tránh được một vòng đổ lỗi cho file.

### Lỗi 12 — ⛔ Cài đặt MẠNG trong .dpa KHÔNG đè được menu System Setting của panel (02/10/2026)

Đã sửa section `Ethernet` trong file (`DHCP=0`, `EthIP=192.168.50.10`) rồi nạp — panel **vẫn hiện
`Mode: DHCP`**. Cũng vậy với VNC: bật trong file mà cổng 5900 vẫn đóng cho tới khi chủ máy bật tay
ở tab **Network App** trên panel.

> **Luật:** thứ gì thuộc về **mạng** thì *System Setting* của panel giữ quyền quyết định.
> Muốn đổi IP / bật VNC / Web Monitor → **bảo chủ máy chạm trên panel**, đừng mất công sửa file.
> Các khoá `vnc/web/remote` trong .dpa chỉ là **giá trị mặc định lúc nạp mới**.

Mã hoá IP trong .dpa (nếu vẫn cần): số nguyên **32-bit big-endian có dấu**, section `Ethernet`,
khoá `DHCP` · `EthIP` · `EthMaskIP` · `EthGateIP` · `EthDNSIP`.
`192.168.50.10` = `-1062718966` · `255.255.255.0` = `-256`.
Kiểm lại bằng `dpa_find_key(path, "(?i)^(dhcp|eth(ip|maskip|gateip|dnsip))$")`.

### Lỗi 13 — ⛔ VNC bật rồi vẫn không vào được: thủ phạm là `Enable TLS` (02/10/2026)

`vncdotool` báo `CRITICAL: unknown security types: (19, 18)` — 18/19 là **TLS / VeNCrypt**.
Panel để `Enable TLS : ON` thì chỉ nhận khách nói TLS, mà vncdotool không biết kiểu đó.

> Bảo chủ máy đặt **`Enable TLS` → `OFF`** (tab *Network App → VNC*). Không cần nạp lại gì.
> Chụp màn: `python -m vncdotool.command -s <ip>::5900 capture out.png` (~1 s, ảnh 1024×600 thật).
> `No Password Mode: ON` thì khỏi mật khẩu; tắt nó thì thêm `-p <mật khẩu>`.
> ⛔ `Viewonly: OFF` nghĩa là VNC **bấm được** vào máy rang đang có lửa. 02/10/2026 đã bấm
> thật (nút *Setup*, màn đổi) — nên trước khi bấm phải đọc `$M` qua Modbus 502 xác nhận
> máy rảnh. Auto mode của Claude Code chặn thao tác bấm với lý do **`Remote Shell Writes`**;
> chụp thì qua. Cần chủ máy cấp quyền hoặc tự bấm — **không lách**.

### Lỗi 14 — ⚡ Đọc máy ĐANG CHẠY khỏi cần VNC: Modbus TCP cổng 502 (02/10/2026)

Panel mở sẵn **502** từ lâu mà chưa bao giờ dùng. Đọc được **toàn bộ `$M0–$M61` + `$0…` + coil**
bằng socket thuần, không cần thư viện, không cần VNC, không cần chủ máy chụp ảnh.

| Thanh ghi Modbus | Vùng HMI |
|---|---|
| **2001** + | `$M0` + (62 ô tham số rang) |
| **1** + | `$0` + (dữ liệu trong, có cả đồng hồ ở `$32–$37`) |
| coil **1** + / **1025** + | `$2000.0` + / `$M200.0` + |

⚠ FC3/FC1: **địa chỉ gửi đi = số thanh ghi − 1**, `unit = 1`. Bảng ánh xạ đọc bằng `dpa_network`.
Mẫu chạy được: `doc_tat_ca.py` (ghép tên ô từ `rang-ca-phe/references/registers-M.md`).

⛔ **coil 1+ / 1025+ là `$2000.0` / `$M200.0` — vùng NỘI BỘ HMI.** `B1–B20` mà interlock
dùng (`{Link2}1@B6`) nằm trên link RTU tới STM32, **không phơi ra cổng 502**. Đọc
`read_coils` rồi kết luận "B6 = 1" là **sai** — đã suýt mắc 02/10/2026.

### 📖 Nối vào panel ĐANG CHẠY — xem [`references/hmi-truc-tuyen.md`](references/hmi-truc-tuyen.md)

Tìm IP bằng `arp -a` (MAC `00-18-23` = Delta), quét cổng, chụp + **bấm** bằng VNC,
đo lệch vị trí màn phụ bằng vạch accent đỏ, ghép 3 nguồn để biết chiều khoá interlock,
và vòng test kín bằng **BT Serial Tester** (COM3 @9600, chuỗi `BT:180.00`) để thử HMI
mà máy vẫn nguội. Kèm bảng an ninh panel đang mở toang.

### ⚡ Mẹo nhanh rút ra từ phiên 02/10/2026

| Việc | Cách nhanh | Đừng làm |
|---|---|---|
| Biết model / số màn / file lành không | `dpa_model` + `dpa_validate` (~0,1 s) | mở DIAScreen lên nhìn |
| Chứng minh "chỉ đổi đúng thứ định đổi" | `dpa_diff` bản cũ ↔ bản mới (so màn/địa chỉ/macro/cảnh báo) | nói miệng "tôi chỉ sửa mạng" |
| Xem máy thật đang hiện gì | VNC `capture` (~1 s) | nhờ chủ máy chụp ảnh điện thoại |
| Xem số liệu máy thật | Modbus TCP 502 | VNC rồi đọc chữ trong ảnh |
| Đổi nhiều thứ trong 1 file | gộp vào **một** `dpa_batch` | nối chuỗi file tạm (mất cache theo mtime) |

### ⭐ Cách dựng bố cục KHỚP 100% với bản thiết kế (02/10/2026)

Chủ máy bác bản v17: *"không giống, i want 100% giống nhau"*. Vẽ mockup một đằng rồi gõ số
vào file một nẻo thì **không bao giờ khớp**. Cách đã chạy được:

> **MỘT file Python giữ MỘT bảng toạ độ** — `python <file>.py ve` vẽ ra ảnh thiết kế,
> `python <file>.py ghi` sinh `.dpa`. Hai bên giống nhau **do cấu tạo**.
> Mẫu chạy được: `F:\Project\113_HMI\1_HMI_noVR_AI\_script\man1_layout.py`.

Ba con số đã đo, dùng để dịch mockup PIL sang Delta:

| Việc | Luật đã đo |
|---|---|
| Cỡ chữ | `FontSize` của Delta = **đúng cỡ pixel của PIL** ("ROASTER CONTROL" cỡ 22 → rộng 222 px cả hai bên) |
| Vị trí chữ | Delta **căn giữa theo chiều dọc** trong khung; `FontAlign` 33 = trái (x+1), 34 = giữa |
| Vị trí ảnh | ảnh **căn giữa** khung (ảnh 96 trong khung 106 → lệch 5 px mỗi bên) |

Kiểm xong thì đối chiếu: mọi khung trong bảng phải **có thật** trong file (đọc lại
`X/Y/Width/Height`, so bằng tập hợp).

⚠ **Ảnh chụp trong DIAScreen không dùng để đo được**: trình soạn thảo vẽ nét đứt quanh mọi
đối tượng và **viền 1 px** quanh vật thể — vật mỏng (vạch 7 px, đường kẻ 2 px) bị viền phủ
kín nên **trông đen**. Đã một lần kết luận nhầm "vạch đỏ bị đen" chỉ vì chấm 1 pixel trúng
viền. Đo thì đo **cả vùng**, và chốt bằng ảnh phóng ≥4× nhìn mắt.


## ⛔ VÌ SAO MÀN CỦA MÌNH XẤU CÒN CỦA SÁNG ĐẸP — là KHÁC CÁCH LÀM, không phải khác gu (02/10/2026)

Chủ máy 02/10: *"tôi thấy Sáng thiết kế rất đẹp, còn tôi dùng thì thiết kế như cức"*.
So hai bộ xong thì nguyên nhân rõ ràng — **hai phương pháp dựng khác hẳn nhau**:

| | Cách của mình (đang dùng) | Cách của Sáng |
|---|---|---|
| Ai vẽ ra cái đẹp | **bộ vẽ của Delta** — chỉnh `Style`, gradient, bóng qua khoá `.dpa` | **PIL (Python)** vẽ sẵn ra PNG, Delta chỉ dán ảnh |
| Trần chất lượng | kẹt ở vốn liếng của Delta: vát nổi 1 px không tắt được, viền Rectangle **luôn đen**, không bo góc thẻ, không có icon | **không trần** — thẻ bo 6 px, viền 1 px `#E1E6EC`, vẽ ở **4× rồi thu nhỏ** cho nét mịn |
| Icon | không có → ô trống hoặc ảnh chắp vá, mỗi cái một cỡ | bộ **Lucide** thống nhất, ô icon 34×34 trên nền `TILE` |
| Màu | chọn từng chỗ | **bảng token cố định** (`PAGE` `#F3F5F8` · `WHITE` · `CARD_LINE` `#E1E6EC` · `INK` `#1E2630` · `MUTED` `#5B6571`…) |
| Bố cục | căn tay từng phần tử | **lưới 1024×600 có tên vùng**, lề trong thẻ 16 px, mọi thứ trong cột thẳng lề `x 800..1000` |
| Cỡ chữ | tuỳ chỗ | **cặp cố định**: STATUS 18 · giá trị thẻ 24 · áp suất/thời gian 20 · thẻ nhỏ 16 · khối lượng lớn 64 |

**Bài học**: mình đã đốt cả buổi 01/10 đi mổ `HMIApp.exe` bằng pefile+capstone để tìm
hàm gradient — tức là đang **cố bắt bộ vẽ đời 2005 của Delta làm ra giao diện 2026**.
Sáng không đánh trận đó: cái gì Delta vẽ xấu thì **vẽ sẵn bằng PIL rồi dán vào**.

**Nhưng** Sáng cũng chốt luật ngược lại (30/09, lời chủ máy Sáng: *"sau này thiết kế hạn
chế hình ảnh lại nha"*, *"toàn hình vậy sao anh sửa?"*): cái gì **phần tử Delta làm được
thì phải dùng phần tử**, để người ta còn tự sửa trong DIAScreen. Ranh giới:

- **Phần tử Delta**: chữ tĩnh (Text 10.6), đường kẻ thẳng (Line 10.1), số/chữ động (5.x/6.x), nút.
- **Ảnh render sẵn**: mặt nút, icon, hình thiết bị/đường ống, khung thẻ bo góc — thứ Delta không vẽ nổi.
- Chữ **đổi theo ngôn ngữ** thì **không bao giờ** nằm trong ảnh.

Công cụ để làm theo cách này mình **đã có đủ**: `dpa_pic_add` · `dpa_pic_icons` ·
`dpa_el_set_picture` · `dpa_pic_export`, và 52 icon Lucide ở `mcp-dpa/assets/lucide`.
Bảng token + lưới + thành phần dựng sẵn: [references/phong-cach-hmi-delta.md](references/phong-cach-hmi-delta.md).
Quy trình một vòng sửa của Sáng: [references/quy-trinh-lam-viec-sang.md](references/quy-trinh-lam-viec-sang.md).

## 🎨 LÀM NÚT ĐẸP BẰNG TÍNH NĂNG SẴN CÓ — không cần vẽ ảnh (01/10/2026)

> Đây là **cách 2** — dùng khi muốn giữ nút là phần tử Delta thật để chủ máy tự sửa.
> Muốn đẹp hết cỡ thì dùng cách của Sáng ở mục ngay trên.

Chủ máy: *"style các kiểu nó phải đẹp chứ"* · *"dùng toàn bộ tính năng mà DIAScreen có"*.

Tra manual V1.6.1, mục **Button → Style** (bản toàn văn `-variant.md`, dòng ~3159–3200):

| Ô trong tab Style | Giá trị | Khoá `.dpa` |
|---|---|---|
| **Style** | `Standard` (mặc định) · `Raised` · `Round` · `Invisible` | `Style` (số) |
| **Foreground Color** | `Gradient Fill` — tối đa **5 stop point**, đặt góc / tâm, **gán được theo địa chỉ để đổi màu lúc chạy** · `Solid Color` · `Fill Pattern Style` (2 màu + hoa văn) | `FgFillType`, `FgFillColor`, `FgFillEndColor`, `FgFillStopPos0..4`, `FgFillStopColor0..4`, `FgFillStyle`, `FgFillAngleArg` |
| **Blink** | nháy; màu nháy là màu đối của foreground | `Twinkles` |
| **Use Text Pic** | vẽ chữ kiểu DOP-B | — |
| **Transparency** | **50–255**, càng nhỏ càng trong (mặc định 255) | — |
| **Shadow Settings** | Show shadow · Offset X/Y (−100…100) | `EnableShadowEffect`, `ShadowOffsetX/Y`, `ShadowColor`, `ShadowBlurRadius` |

→ **Công thức nút đẹp:** `Style = Raised` hoặc `Round` + `Foreground Color = Gradient Fill`
(2–3 stop point cùng tông ember) + `Shadow` nhẹ. **Không cần PNG mặt nút.**

### 8 tab của một element — tôi mới dùng 2

`Main` · `Style` · `Text` · `Picture` · `Operating conds.` · `User Security Level` ·
`Visibility` · `Macro`. Mỗi tab là một nhóm khoá `.dpa` chưa khai thác.
Bảng đầy đủ từng tab → [references/chi-tiet-ky-thuat.md](references/chi-tiet-ky-thuat.md).

## ⚡ TỐC ĐỘ — đã đo và tối ưu 01/10/2026

`dpa_parser._payload()` trước đây XOR bằng **vòng lặp Python**
`bytes(b ^ XOR_KEY for b in data)` trên payload ~10 MB → **590 ms mỗi lần giải mã
nguội**. Đổi sang bảng tra 256 byte + `bytes.translate()` (chạy bằng C):
**5,3 ms — nhanh gấp 111 lần**, kết quả trùng từng byte. Toàn chặng `p.load()` nguội:
**610 ms → 29 ms**. `test_all.py` 174/174 đạt. Bản cũ cất ở `dpa_parser.py.bak_speed`.

⚠ `dpa_writer.py` **đã** dùng `translate()` từ đầu — chỉ riêng `dpa_parser.py` còn sót
vòng lặp cũ. Viết thêm mô-đun đọc mới thì **đừng chép lại mẫu cũ**.

Số đo hiện tại (file OTL-30A, payload 10 MB, 1.544 đối tượng):

| Chặng | Thời gian |
|---|---:|
| `p.load()` nguội (giải nén + XOR) | 29 ms |
| `p.load()` có cache | ~0 ms |
| `_sections()` một section | 4–7 ms |
| `elements()` / `addresses()` | ~90 ms |

**Bẫy cache:** cache theo `(đường dẫn, mtime, kích thước)` — nên **ghi ra file MỚI là mất
cache**. Mỗi bản `v7`, `v8`, `v9`… lại giải mã nguội một lần. → **Gộp mọi sửa vào MỘT
`dpa_batch`** thay vì ghi nhiều bản trung gian; vừa nhanh vừa đỡ rác thư mục.

`elements()` ~90 ms là chi phí bóc 1.544 đối tượng (~58 µs/cái), **không phải** `_sections`
(chỉ 6 ms) — đã đo, không đáng tối ưu thêm. Đừng đoán hồ sơ nóng, **đo trước**.

## ⚡ v6.2 — ĐƯỜNG NHANH NHẤT để soát & sửa lỗi trình bày (01/10/2026)

Rút ra sau một lượt làm thật trên `OTL-30A-AI-0926`: mò tay mất rất nhiều lượt,
mà bộ soát cũ lại vừa báo thừa vừa bỏ sót. Nay gói thành **4 bước**.

### Bước 1 — một lệnh duy nhất

```
dpa_soat_nhanh(path)
```

Trả về: lỗi đã **phân loại + xếp nặng nhẹ**, danh sách `man_co_loi`,
`man_sinh_doi`, số lượng từng kiểu báo nhầm đã lọc, và `buoc_tiep` ghi sẵn lệnh
phải chạy tiếp. **Thay cho việc gọi 6 lệnh lint rồi tự lọc bằng script Python.**

Muốn riêng phần chồng lấn thì `dpa_lint_che_khuat(path)`.

### Bước 2 — soi bằng MẮT (bắt buộc)

```
dpa_preview(path, screen_id, out_png, scale=4, hide_types=["9","10.2"])
```

⛔ **Bộ vẽ sơn theo THỨ TỰ INDEX, không theo lớp thật của DIAScreen.** Vật nền có
index lớn sẽ phủ kín chữ có index nhỏ → ảnh xem trước **giấu mất cả khu vực**, soi
mấy cũng không thấy. Đo thật trên OTL-30A màn 2: dải mốc rang (TP/DE/FCs/DEV/DROP)
bị Historical Trend Graph (`Type 9`) và khung nền `Rectangle_034` (`10.2`) phủ trắng.

→ Không thấy chữ ở đâu thì **thêm `hide_types`**, đừng kết luận "màn trống".
`hide_types` / `hide_indices` chỉ đổi ảnh vẽ ra, **không đụng file .dpa**.

Bộ vẽ cũng bỏ qua `FontAlign` nên chữ lệch vài px so với máy thật — đừng kết luận
lỗi chỉ vì ảnh lệch, đối chiếu lại bằng toạ độ.

### Bước 3 — sửa, gộp vào MỘT `dpa_batch`

```
dpa_batch(path, out=<file MỚI>, steps=[{op:"el_move_to",...}, {op:"el_resize",...}, ...])
```

`sid` thay cho `screen_id`; hỏng 1 bước là không ghi gì.

### Bước 4 — kiểm

```
dpa_validate(out)   → phải ok:true VÀ repack_identical:true
dpa_diff(path, out) → địa chỉ / cảnh báo / macro phải KHÔNG đổi
dpa_preview(out, ...) → xem lại bằng mắt
```

---

### Bốn luật rút ra từ lượt làm thật

1. **`dpa_lint_overlap` cũ vừa thừa vừa thiếu — dùng `dpa_lint_che_khuat`.**
   Trên OTL-30A: cũ báo **85** cặp, soi tay chỉ **6** cặp là lỗi thật; đồng thời nó
   **bỏ sót** chữ/ký hiệu bị che vì chỉ xét đối tượng tương tác. Bộ mới ra **37**
   và bắt trúng cả 6 cặp đó. Năm nguồn báo nhầm nay lọc trong máy:
   - `VisibleVar` khác nhau (`B10` / `B11`) → hai lớp của cùng một chỗ, không bao giờ hiện cùng lúc;
   - khung nền / vạch kẻ ôm lấy chữ → đó là thiết kế;
   - tấm lót trơn (chữ nhật không chữ không địa chỉ) nằm dưới nút;
   - **đèn báo / icon đặt lên nút** → kiểu dựng cố ý của OTL;
   - màn sinh đôi → báo 1 lần.

2. **Màn sinh đôi: sửa 1 là phải sửa CẢ CẶP.** Trên OTL-30A: `2 ↔ 31` và `8 ↔ 11`
   (giống hệt nhau, chỉ khác địa chỉ `W40xxx` / `W41xxx`). `twin_map()` nhận ra bằng
   vân tay hình học. `dpa_soat_nhanh` trả sẵn ở khoá `man_sinh_doi`.

3. **`trung_lap` gộp theo màn.** Một lần dán chồng cả lớp sinh ra hàng chục cặp
   trùng; báo 78 dòng làm người đọc tưởng có 78 lỗi, trong khi chỉ có 1 việc: xoá
   lớp thừa. (Đo được trên OTL-30A: màn 12 và 13 đang bị dán chồng cả một lớp.)

4. **Ngưỡng `min_ratio` chỉnh được**: 0.25 (mặc định) → 37 lỗi; 0.5 → 13 lỗi. Siết
   lên khi muốn chỉ xem cái chắc chắn.

### Bẫy đường dẫn DIAScreen (đã vá trong `dpa_editor.py`)

**⛔ LUẬT CHỦ MÁY (02/10/2026): mỗi lúc CHỈ MỘT bản DIAScreen.**
`dpa_editor_open` nay **từ chối** bật thêm khi đã có bản đang chạy — trả `action: "refused"`
kèm danh sách cửa sổ, để người dùng tự `File > Open`.

**⛔ Và nó từng BÁO LÁO.** Bản 1.8 **bỏ qua đường dẫn trên dòng lệnh**: app lên nhưng
project không được nạp, tiêu đề chỉ là `DIAScreen`. Hàm cũ trả `"opened"` ngay sau
`Popen` nên báo cáo sai. Nay nó **chờ tới 12 s cho tới khi tiêu đề có tên file**, không
thấy thì trả `action: "failed"` kèm lời nhắc mở bằng `File > Open`.
→ Thấy `failed` / `refused` thì **project CHƯA mở** — đừng gửi phím F7 hay Ctrl+F8 vào đó.

**⛔ KHÔNG tự động hoá được hộp thoại của DIAScreen 1.8 (thử và thất bại 02/10/2026).**

- Hộp `Open file` của nó là **Qt** (`Qt5QWindowIcon`), widget không phải HWND thật →
  `EnumChildWindows` chỉ thấy 3 Static, **không có ô `Edit`** → `WM_SETTEXT` / `BM_CLICK`
  vô dụng. Cũng **không modal**, nên kích hoạt tiến trình là focus nhảy về cửa sổ chính.
- `SendKeys` từ phiên agent đi vào **cửa sổ đang giữ tiêu điểm bàn phím thật**, không phải
  cửa sổ mình nhắm. `SetForegroundWindow` trả về `true` và `GetForegroundWindow` khớp
  đúng hwnd **mà chữ vẫn không vào** (Windows khoá tiêu điểm với tiến trình nền).
  Một loạt phím đã rơi sang **ứng dụng khác** đang chạy nền và bật hộp thoại của nó.
- → **Mở project, biên dịch (F7) và Download (Ctrl+F8) phải do NGƯỜI bấm.** Việc của AI là
  chụp ảnh cửa sổ (`PrintWindow`) để soi khung Output và xác nhận kết quả.
- Chụp cửa sổ thì dùng `PrintWindow(hwnd, dc, 2)`; đọc tiêu đề bằng Python ctypes
  (`create_unicode_buffer`), **đừng** khai báo `GetWindowTextW` trong PowerShell thiếu
  `CharSet=Unicode` — chuỗi UTF-16 bị cắt còn 1 ký tự.

**Phím tắt nạp xuống panel** (sổ `project-tools.md`): `F7` biên dịch ·
**`Ctrl+F8` Download All Data** (màn hình + recipe) · `Ctrl+F9` Download Screen ·
Upload All Data cần mật khẩu cấp cao nhất.


`editor_path()` trước đây lấy thẳng liên kết shell của đuôi `.dpa` mà **không kiểm
file có thật không**. Gỡ một bản DIAScreen đi vẫn để lại liên kết trỏ vào thư mục đã
biến mất → `dpa_editor_open` ném `WinError 2` khó hiểu (đo trên máy chủ máy 01/10/2026:
liên kết còn trỏ `DIAScreen 1.6` trong khi chỉ còn 1.7 và 1.8). Nay kiểm file tồn tại,
không có thì quét `...\DIAStudio\DIAScreen *` lấy **bản mới nhất** (so sánh theo bộ số,
không theo chuỗi, để 1.10 đứng sau 1.9).

Còn treo: truyền đường dẫn `.dpa` làm tham số dòng lệnh cho DIAScreen **1.8** thì app
chạy nhưng đứng ở trang Index, không nạp file (tiêu đề vẫn trơ `DIAScreen`, có nạp thì
là `DIAScreen - <tên file>`). Chưa rõ vì sao — chưa sửa được `dpa_editor_open` cho 1.8.

### `Level` không phải thứ tự lớp

Đã đo trên OTL-30A: `Level` = 0 ở **1607/1608** đối tượng. Đừng trông vào nó để suy ra
thứ tự vẽ — thứ tự là theo index.

### ⛔ Bản sao y hệt: GIỮ bản index LỚN NHẤT (đo 01/10/2026, đã mắc lỗi thật)

`dpa_lint_ban_sao` tìm đối tượng bị dán chồng lên chính nó, giống nhau **từng khoá**
(kể cả khung và vạch kẻ không chữ — chỗ mà `dpa_lint_che_khuat` bỏ sót vì lọc "tấm
lót trơn": trên OTL-30A màn 12 nó chỉ thấy 67/80).

**Luật giữ/bỏ — làm ngược là màn trống hoác:**

> Hai bản **KHÔNG** nằm chồng trơ. Thường có một **tấm nền chen GIỮA** hai bản theo
> thứ tự index: bản index nhỏ bị tấm nền phủ lên, bản index lớn mới vẽ đè lên tấm
> nền đó. **Bản nhìn thấy là bản index LỚN.**

Đã mắc đúng lỗi này: giữ bản đầu rồi xoá bản sau → màn 12 mất trắng tiêu đề "Thống
kê", các dòng Nạp liệu/TP/DE/FCs/Xả liệu/DEV, thanh màu và hai nút Xoá. Giữ bản cuối
thì ảnh trước/sau chỉ lệch ở viền nét chữ.

**Cách tự bắt lỗi kiểu này — vẽ cả 25 màn trước/sau rồi so TỪNG ĐIỂM ẢNH:**

| Dấu hiệu | Nghĩa |
|---|---|
| Khác < 0,5% điểm, biên độ ≤ 40, **0 điểm khác mạnh** | Chữ trước vẽ hai lần nên đậm hơn → ĐÚNG |
| Khác > 4% điểm, biên độ > 150, **hàng nghìn điểm khác mạnh** | Có vật BIẾN MẤT → SAI, hoàn lại |

Đừng tin mỗi `dpa_validate` + `dpa_diff`: cả hai đều báo sạch ở bản SAI (địa chỉ,
cảnh báo, macro không đổi — vì bản sao dùng chung địa chỉ với bản gốc).

### Thứ tự lớp của DIAScreen KHÔNG hẳn theo index

Bộ vẽ của MCP sơn theo index, nhưng DIAScreen thật thì khác ở ít nhất một chỗ: trong
ảnh chụp DIAScreen của chủ máy, dải mốc rang màn 2 **hiện rõ** dù khung nền
`Rectangle_034` có index lớn hơn — nếu theo index thì nó phải bị phủ. Nhiều khả năng
Delta vẽ hình nguyên thuỷ (Type 10.1/10.2/10.3) ở lớp nền bất kể index.

→ Nên luật "giữ bản index lớn nhất" **an toàn dưới cả hai giả thiết**: nếu theo index
thì bản lớn là bản hiện; nếu hình nền luôn ở dưới thì hai bản đều hiện như nhau, giữ
bản nào cũng được.

### ⛔ Nới khung nút MANG ẢNH là làm méo icon

`dpa_el_resize` / `set_prop Width` kéo rộng một nút có `Picture Name` thì **ảnh bị
kéo giãn theo** — đo 01/10/2026: nới nút "Tắt nạp liệu" (màn 2/31/3, 65 → 100 px)
làm cái phễu nạp liệu bẹt hẳn ra. Trước khi nới khung để chữ khỏi bị cắt, **phải
kiểm `Picture Name` trong khối `[State]`**; có ảnh thì đừng nới — hoặc giảm cỡ chữ,
hoặc rút gọn nhãn (quyết định của chủ máy).

Cách kiểm nhanh: `dpa_element_detail` rồi xem `states[*]['Picture Name']`.

### Đo bề ngang chữ: dùng font thật, đừng dùng hệ số

`dpa_lint_text_fit` nay đo bằng chính `C:\Windows\Fonts\arial.ttf`. Công thức cũ
`len(chữ) × cỡ × 0,55` ước **quá tay**, nhất là với tiếng Việt có dấu và với chữ hẹp
(dấu `:`, chữ số): trên OTL-30A nó báo **46** chỗ tràn mà đo thật chỉ **14** — 32 báo
oan. Không có Pillow thì tự quay về công thức cũ.

## Ghi file — đã gỡ khoá (30/08/2026)

Cái tưởng là checksum **không tồn tại**. Đo trên 154 file thật:

- Header container chỉ có 8 mẫu cố định (12 hoặc 20 byte), đổi theo **phiên bản
  phần mềm** chứ không theo nội dung/kích thước payload.
- **Không có byte nào sau vùng gzip** ở cả 154 file.

Công thức tái tạo **trùng từng byte** (38/38 file thử, 100 KB → 1,26 MB):

```
zlib level 6 + raw deflate (wbits=-15)
+ tự ghép header  1f 8b 08 00 00000000 00 0b
+ trailer CRC32 / ISIZE
```

**Đã kiểm chứng thật:** DIAScreen 1.8.1 mở được file do AI sinh ra — mở đúng màn,
vẽ đúng màu, và tự đẻ `.bak` như file bình thường.

### Bốn điều phải nhớ khi ghi

1. **Element gắn màn hình theo THỨ TỰ nằm trong file**, không có ô đếm tổng nào
   phải đồng bộ. Thêm widget = chèn khối text vào đúng chỗ.
2. **Nút bấm mang 2 khối `[State]`** (tắt/bật), đèn báo cũng vậy. Nhân bản mà chỉ
   lấy 1 khối là nút mất trạng thái. `dpa_list_elements` có cột `states` để kiểm.
3. **Màu là COLORREF kiểu Win32 (BGR)**: `value = R | G<<8 | B<<16`. Đọc nhầm
   sang RGB là đỏ thành xanh. Xanh thương hiệu O Tesla = `#1187E9`.
4. **Chuỗi UTF-16LE luôn đi kèm ô độ dài** `w...Len=<số byte>` (tính cả 2 byte
   null cuối). Sửa chuỗi mà quên sửa ô này là hỏng cả màn hình. Dùng `dpa_set_text`
   thay vì tự thay chuỗi.

### Toạ độ tuyệt đối — không có reflow

`X`/`Y` là toạ độ tuyệt đối. Ẩn một widget thì chỗ đó **thành lỗ trống**, các
widget khác không tự dồn. Muốn một file dùng cho nhiều model máy thì phải thiết
kế theo **lưới ô cố định** để lỗ trống trông có chủ ý.

### `VisibleVar` — chưa kiểm chứng

Mọi element đều có ô `VisibleVar` (ẩn/hiện theo thanh ghi) nhưng O Tesla **chưa
dùng bao giờ**: 0/677 element ở project 30kg, 0/243 ở project 6kg. Cú pháp đặt là
`{Link2}1@W40131`. Chưa có gì xác nhận DIAScreen hiểu theo nghĩa "hiện khi khác 0"
— nếu ngược thì đảo lại, đừng vẽ lại từ đầu.

### Giao diện công nghiệp, không phải iPhone

Người vận hành 70 tuổi, đeo găng, xưởng chói nắng: chữ to, tương phản mạnh, nút
to, không hiệu ứng mềm. Bảng tông màu + luật đầy đủ →
[references/chi-tiet-ky-thuat.md](references/chi-tiet-ky-thuat.md).

## Tra cứu chuẩn DIAScreen (sách 767 trang, viết gọn tiếng Việt)

`references/diascreen/` — 20 file theo nhóm đối tượng + `00-bang-tra.md` là bảng tra.
**Mở đúng file trước khi đặt thuộc tính**, đừng đoán tên khoá.

| Đang làm | Mở |
|---|---|
| Thuộc tính chung mọi phần tử (offset, interlock, ẩn theo bit, macro trước/sau) | `element-common.md` |
| Nút các loại, Multiple Actions, Goto Screen | `buttons.md` |
| Ô số / ô chữ / Message / Moving Sign / QR | `display.md` · nhập: `input.md` |
| Đèn báo, State/Animated Graphic, ảnh | `indicator-graphic.md` |
| Đồng hồ, thanh, ống, đồ thị rang | `gauges-charts.md` |
| Cảnh báo · History · Công thức | `alarm.md` · `history.md` · `recipe.md` |
| Địa chỉ `$`, `$M` (giữ khi mất điện), `*$`, tham số nội bộ | `addresses.md` |
| COM/Ethernet, **mã lỗi truyền thông**, Modbus slave | `communication.md` |
| Macro: đủ loại, đủ lệnh, opcode `.dpa` | `macro.md` |
| Khoá `.dpa` thật theo từng mã loại (1.1…19.10) | `dpa-khoa-theo-loai.md` |

Mỗi mục có nhãn **Sách / Đã kiểm (ngày) / Chưa kiểm** — sách và thực tế lệch nhau thì
**tin thực tế** rồi sửa lại file. Phong cách giao diện (màu, lưới, thẻ, nút mặt ảnh):
`references/phong-cach-hmi-delta.md`.

## Tài liệu DIAScreen trong Quanly — cập nhật 01/10/2026

Khi hỏi cách dùng phần mềm, cài đặt, phiên bản, tính năng hoặc cần tra manual:
đọc [references/diascreen/tai-lieu-quanly.md](references/diascreen/tai-lieu-quanly.md).
Tài liệu đầy đủ nằm tại `F:/Project/112_Quanly/Manuals/Delta/`; văn bản tra cứu tại
`F:/Project/112_Quanly/Manuals/_md/Delta/`. Không cần nạp toàn bộ manual vào ngữ cảnh:
tìm từ khóa, mở đúng đoạn và đối chiếu PDF khi cần hình/bảng/sơ đồ.

Máy đã kiểm tra đang dùng **DIAScreen 1.8.1.19**. Bộ này có manual **V1.6.1**,
tài liệu DIAInstaller, FAQ mẫu project, tag/OPC UA, Lua và DOPSoft nền.
**Chưa có manual và Release Notes riêng V1.8.x**: trang Delta yêu cầu đăng nhập.
Không gọi manual 1.6.1 là manual 1.8, không suy diễn chức năng hỗ trợ theo số phiên bản.
Tóm tắt trong `references/diascreen/` là lớp hướng dẫn theo chủ đề, không chứa toàn bộ
chi tiết nguồn; khi thiếu thông tin phải tra lớp toàn văn trước khi kết luận.

## Cấu trúc file .dpa

| Vùng | Nội dung |
|---|---|
| `0 – 47286` | Thumbnail BMP 164×96, 24bpp |
| `~47286 + 20` | Header container, magic `ABPD` |
| còn lại | **gzip** → giải nén → **XOR 0x64** → INI thuần |

Giải xong ra `Delta-HMI Screen Editor DOP V1010`, định dạng INI với section.

### ⚠️ Mã hoá chuỗi KHÁC NHAU tuỳ chỗ — đọc nhầm là ra chữ Trung Quốc

| Chỗ | Mã hoá |
|---|---|
| Nhãn, tiêu đề, tên màn hình, **nội dung cảnh báo** | **UTF-16LE**, độ dài ghi ở dòng `w<Tên>Len...=<số byte>` |
| **Mã macro** | **văn bản 8-bit (latin1)**, lẫn byte điều khiển |

Đã mắc khi dựng v2: giải macro bằng UTF-16 ra `刂噅ด䨃` vô nghĩa. Macro phải đọc
latin1 rồi lọc lấy ký tự in được, mới hiện ra `IF $10 == 1 / OPENSCREEN(1) / ENDIF`.

### Section có trong file

Đo trên `CMS_30_0825.dpa`. Bảng đầy đủ từng section →
[references/chi-tiet-ky-thuat.md](references/chi-tiet-ky-thuat.md).

## Điều quan trọng nhất: không điều khiển được DOPSoft

DOPSoft 4.00.10 và DIAScreen 1.8 **không có API nào**. Đã kiểm hết 5 tầng
(08/08/2026), đừng dò lại:

| Tầng | Kết quả |
|---|---|
| COM/ActiveX | Không có `.tlb`, registry Classes trống |
| .NET | `DopSoft.exe` / `DIAScreen.exe` đều **native** |
| SDK/plugin | Thư mục `plugins` chỉ là plugin nội bộ Qt (imageformats, platforms, sqldrivers) |
| Win32 menu | `GetMenu()` trả **0** — menu tự vẽ |
| UIAutomation | 46 control, **toàn Pane, không control nào có pattern nào** |

Khác Inventor / AutoCAD / TIA Portal — những phần mềm đó hãng có làm API sẵn,
MCP chỉ là vỏ bọc quanh API. Delta không để lại API nào để bọc.

**Nếu người dùng đòi tự động hoá GUI** (bấm nút, gõ chữ vào DOPSoft): nói thẳng
là không có đường sạch. Chỉ còn cách click theo toạ độ pixel — vỡ khi đổi cỡ
cửa sổ, đổi version, hoặc gặp hộp thoại lạ, mà file project là file thật của máy.
Đừng giao thứ đó rồi gọi là "điều khiển DOPSoft".

Đường đi đúng: **đọc thẳng file `.dpa`**, không phụ thuộc version phần mềm.

## Hai câu hỏi hay gặp và cách trả lời nhanh

**"Máy báo lỗi X trên HMI nghĩa là gì?"** → `dpa_alarms`, tìm theo số hiệu hoặc
`dpa_search` theo chữ. Trả về đủ cả câu tiếng Anh lẫn tiếng Việt kèm địa chỉ
PLC kích hoạt, nên tra được luôn PLC đang xét bit nào.

**"Bản này khác bản kia chỗ nào?"** → `dpa_diff`. Nó so cả 4 lớp: màn hình, địa
chỉ, cảnh báo (đổi chữ), macro (đổi logic). Đừng chỉ so số lượng đối tượng.

## File .dpa của O Tesla ở đâu

Rải trong `F:\File-Manual\` và `F:\HMI\`. Dùng `dpa_find` với
`F:/File-Manual/**/*.dpa` để quét. Các bộ đã gặp: `CMS_12_*`, `CMS_30_*`,
`CMS_25_*`, `CMS-HMI-COM1*`, `OTL_03A_*`, `OTL_15AL_*`, `OTL_30AL_*`, `HMI_AThanh*`.

Đặc biệt hữu ích: các cặp file gần giống nhau để `dpa_diff` ra đúng khác biệt
tính năng — ví dụ `1_DrumSpeed` vs `2_NoDrumSpeed`, hay
`CMS_30_2025_Update_v3.5` vs `v3.5.3 (option_Auto_Turnoff_Burner)`.

## Nguyên tắc

- **Không bao giờ ghi đè file `.dpa` gốc.** Copy ra scratchpad rồi làm.
- Không bịa địa chỉ/thanh ghi. Chỗ nào file không ghi thì nói rõ là không có.
- Trước khi đọc file ngoài `112_Quanly` (F:\File-Manual, F:\HMI) thì xin phép
  — xem [[scope-limit-112-quanly]].

## Còn treo (làm tiếp từ đây)

1. ~~Ghi vào `.dpa`~~ — **XONG 30/08/2026**, xem mục "Ghi file" bên dưới.
2. `[State]` (778 khối) và `[TextBank]` chưa bóc thành dữ liệu có cấu trúc.
   `[SubMacro]` mới đọc được phần bảo vệ/mật khẩu, chưa lấy nội dung macro con.
3. Mới thử trên file DOPSoft 4.00.10 (`DOP-100 series`). File từ bản 2.00.07
   chưa kiểm.
4. `dpa_set_lua` và `dpa_set_alarm` chưa mở bằng DIAScreen xác nhận — cấu trúc
   đúng theo `dpa_validate`, nhưng phải mở DIAScreen + Compile trước khi nạp.
5. Ghi mã macro (có ô độ dài riêng, không theo luật UTF-16) — chưa làm.
6. Không có API/MCP chính hãng nào của Delta (tra web 23/09/2026) — MCP `dpa`
   này là thứ duy nhất đọc/ghi được `.dpa`.

## Tài liệu tách riêng (mở khi cần, không nạp sẵn)

| Cần gì | Mở |
|---|---|
| Danh mục 214 công cụ, mô tả từng đợt mở rộng v3/v4/v6/v6.1 | [references/cong-cu.md](references/cong-cu.md) — hoặc gọi thẳng `dpa_tools_catalog` |
| Lịch sử phiên bản, số liệu đã kiểm chứng trên file thật | [references/lich-su.md](references/lich-su.md) |
| Tra chuẩn DIAScreen theo nhóm đối tượng | [references/diascreen/00-bang-tra.md](references/diascreen/00-bang-tra.md) |
| Toàn văn manual Delta (tìm bằng `rg`) | [references/diascreen/tai-lieu-quanly.md](references/diascreen/tai-lieu-quanly.md) |

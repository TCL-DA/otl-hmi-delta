# Chi tiết định dạng .dpa — ghi lại để dò tiếp

Mổ ngày 08/08/2026 trên DOPSoft 4.00.10, panel `DOP-110CS 65536 Colors`.

## Cách mổ ra (để lặp lại được trên file khác)

```python
import gzip, io, re, collections, math

raw = open('x.dpa','rb').read()

# 1. Thumbnail BMP: header chuan BMP, w/h/bpp o offset 18/22/28
#    164 x 96 x 24bpp -> 54 + 164*96*3 = 47286 byte

# 2. Tim gzip (dung tim tu 0, thumbnail co the chua byte trung)
off = raw.find(b'\x1f\x8b\x08', 40000)

# 3. Giai nen
data = gzip.GzipFile(fileobj=io.BytesIO(raw[off:])).read()

# 4. Bo XOR
data = bytes(b ^ 0x64 for b in data)
```

## Vì sao biết là XOR 0x64

Sau khi giải gzip, entropy tụt còn 4.20 (thấp = không mã hoá thật) nhưng chuỗi
vẫn là rác. Brute-force 256 key, đếm số lần xuất hiện các từ HMI hay gặp
(`Screen`, `Element`, `Macro`, `Address`, `Button`) — key 100 (0x64) cho 39 hit,
các key khác 0. XOR một byte, không phải mã hoá thật.

Mẹo nhận biết ban đầu: chuỗi rác có `in` lặp lại bất thường (`in` XOR 0x64 = `M\x0b`...),
và các ký tự dịch đều — dấu hiệu điển hình của cipher dịch byte đơn.

## Header container (vùng cần dò để GHI được)

20 byte giữa cuối thumbnail và đầu gzip:

```
offset 47286: 04 00 0a 11 00 00 00 00 02 10 01 10 0c 00 00 00 41 42 50 44
                                                            └─ 'ABPD' ─┘
offset 47306: 1f 8b 08 ...  <- gzip bat dau
```

- `41 42 50 44` = `ABPD` (đọc ngược của `PDAB` thấy ở offset 6 vùng BMP).
- 51 byte đầu payload **giống hệt nhau** giữa 2 file project khác nhau
  (`CMS_30_0725` vs `0825`) → là header cố định, không phải dữ liệu.
- `0c 00 00 00` = 12, có thể là độ dài phần header còn lại.
- **Chưa xác định được ô nào là checksum/độ dài.** Đây là việc còn treo.

Hướng dò checksum khi làm tiếp:
1. Lấy 1 file, giải nén → sửa 1 byte vô hại trong INI → nén lại gzip → ghép lại
   → mở bằng DOPSoft xem báo lỗi gì. Thông báo lỗi sẽ gợi ý là checksum hay độ dài.
2. So các trường 4 byte trong header giữa nhiều file có kích thước khác nhau,
   xem trường nào biến thiên theo độ dài payload.
3. Thử CRC32 / tổng đơn giản của vùng gzip, đối chiếu với các ô 4 byte trong header.

## Các section INI đã thấy

Đếm trên `CMS_30_0725.dpa`:

| Section | Số lần | Ghi chú |
|---|---|---|
| `State` | 775 | trạng thái của đối tượng nhiều trạng thái |
| `Element` | 698 | đối tượng trên màn hình |
| `Screen` | 11 | màn hình |
| `AuxKeyElement` | 11 | |
| `Application` | 1 | cấu hình chung |
| `Tag`, `Alarm`, `Recipe`, `Recipe32`, `EnhanceRcp` | 1 | **chưa bóc** |
| `SubMacro`, `LuaData` | 1 | **chưa bóc** — macro logic |
| `Ethernet`, `Modbus_TCP_Server`, `FTP`, `VNCCtrl`, `RTC`, `LOG` | 1 | cấu hình dịch vụ |
| `TextBank`, `Picture`, `SysMessage` | 1 | tài nguyên |

## Trường quan trọng

### `[Application]`
`Name` (tên project, vd `HMI-OTL-ROASTER`), `PanelName`, `PanelSeries`,
`Version`, `DefaultScreen`, `ControllerSection0` (`Modbus`),
`ControllerName0` (`RTU (Slave)`), `baud0`, `databits0`, `stopbits0`,
`parity0`, `CommTimeout0`, `HMIStationNr0`, `CommPLCPassword0`.

### `[Screen]`
`ID`, `wTextLen=<n>` + UTF-16LE (**tên màn hình**), `DocSizeX/Y`,
`PanelSizeX/Y`, `IsSubScreen`, `IsKeypadScreen`, `IsTemplateScreen`.

### `[Element]`
`Type`, `SubType`, `X`, `Y`, `Width`, `Height`, `ReadVar`, `WriteVar`
(địa chỉ PLC, `None` nếu không có), `ReadMemType`, `WriteMemType`,
`MemLen`, `MemFmt`, `VisibleVar`, `nPartsID`,
`wDescTextLen0=<n>` + UTF-16LE (**nhãn đối tượng**).

Nút chuyển màn hình có thêm: `GoToScreenName`, `GoToScreenID`, `CloseScreen`.

## Dạng địa chỉ gặp trong project O Tesla

- `$M1`, `$M37`, `$M105` — bit nội bộ HMI
- `$10`, `$777` — thanh ghi nội bộ
- `{Link2}1@W40085` — thanh ghi Modbus qua cổng Link2, station 1

## Số liệu để đối chiếu khi nghi parser sai

`CMS_30_0725.dpa`: 260946 byte → payload giải nén 4248164 byte,
698 element, 249 địa chỉ, 11 màn hình.

Màn hình: `PROGRAM MANUAL` (ID2, 1024x600), `SELECT` (ID1, sub),
`CONFIGURATION` (ID5, sub), `MULTI PROFILE` (ID6, sub), `PROGRAM AUTO` (ID3),
`SAVE PROFILE` (ID7, sub), `YES/NO` (ID8, sub), `DELETE ALL` (ID11, sub),
`Screen_5` (ID9, sub), `History` (ID10, sub), `Screen_12` (ID12, sub).

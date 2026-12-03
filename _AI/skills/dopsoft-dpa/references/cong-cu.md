# Danh mục công cụ MCP `dpa` — tách khỏi SKILL.md để skill nạp nhanh

> Danh mục đầy đủ luôn lấy bằng `dpa_tools_catalog` (lọc theo nhóm).
> File này giữ phần mô tả dài của từng đợt mở rộng.

## Dùng

MCP server tên `dpa` đã đăng ký sẵn (scope user) — gọi thẳng công cụ:

| Công cụ | Việc |
|---|---|
| `dpa_info` | Tên project, model HMI, phiên bản, số lượng từng thứ |
| `dpa_screens` | Màn hình: ID, tên, mô tả, kích thước, phụ/bàn phím/mẫu |
| `dpa_elements` | Đối tượng **có gắn màn hình chứa nó** + địa chỉ đọc/ghi (lọc `screen_id`) |
| `dpa_addresses` | Địa chỉ PLC + ai đọc, ai ghi, ở màn hình nào (lọc theo tiền tố) |
| **`dpa_alarms`** | **Bảng cảnh báo song ngữ Anh–Việt + địa chỉ kích hoạt** |
| **`dpa_macros`** | **Mã macro điều khiển HMI** (lọc theo `kind`) |
| `dpa_macro_calls` | Thống kê lệnh macro dùng nhiều nhất |
| `dpa_comm` | Cấu hình COM + Ethernet + Modbus TCP server |
| `dpa_recipes` | Cấu hình công thức |
| `dpa_sections` | Đếm mọi section — biết còn gì chưa đọc |
| `dpa_diff` | So 2 project: màn hình / địa chỉ / **cảnh báo** / **macro** |
| `dpa_find` | Tìm file `.dpa` theo glob |
| `dpa_search` | Tìm một chuỗi khắp project (nhãn, cảnh báo, địa chỉ, macro) |

### Công cụ GHI + VẼ (v3, 30/08/2026)

| Công cụ | Việc |
|---|---|
| **`dpa_preview`** | **Vẽ màn hình ra PNG — KHÔNG cần mở DIAScreen.** `caps` giả lập cờ năng lực tắt để xem máy thiếu đồ trông thế nào |
| `dpa_list_elements` | Liệt kê đối tượng **kèm index** — index này dùng cho 2 công cụ sửa bên dưới |
| `dpa_clone_screen` | Nhân bản màn hình sang ID mới, giữ nguyên mọi địa chỉ |
| `dpa_restyle_screen` | Sơn lại theo tông `industrial-light` hoặc `dark`, giữ nguyên vị trí + địa chỉ |
| `dpa_set_text` | Đổi nhãn (khe 0 = Anh, khe 1 = Việt), tự sửa ô độ dài UTF-16 |
| `dpa_set_prop` | Đặt X/Y/Width/Height/ReadVar/VisibleVar… khoá `*Color` nhận `#RRGGBB` |

### Thêm ở v4 (23/09/2026) — tổng 27 công cụ

| Công cụ | Việc |
|---|---|
| `dpa_lua` | Mã **Lua** (base64 trong XML của `[LuaData]`) + địa chỉ `$` điều khiển Lua. Mọi file OTL hiện là **mẫu trống** |
| `dpa_network` | Cổng mạng HMI mở khi chạy: **bảng ánh xạ Modbus TCP**, FTP, VNC, Web Monitor `/RemoteMon/`, Remote Control, Lua debug, DIACloud, MQTT + **cảnh báo mật khẩu mặc định**. Không trả mật khẩu |
| `dpa_history` | Bộ đệm ghi dữ liệu: địa chỉ, chu kỳ, số mẫu, tên cột (CMS_30: Drum/Air/Gas từ `W40060`) |
| `dpa_validate` | Kiểm file: ô độ dài, trùng ID màn, `[END]`, Lua XML, đóng gói lại trùng byte. **Chạy sau mỗi lần ghi** |
| `dpa_export` | Xuất địa chỉ / cảnh báo / đối tượng ra CSV (UTF-8 BOM, Excel mở đúng tiếng Việt) |
| `dpa_set_lua` | Thay mã Lua, tự tính lại `LuaXmlFileLen`. **Chưa thử nạp HMI thật** |
| `dpa_set_alarm` | Sửa cảnh báo: chữ Anh/Việt, địa chỉ kích hoạt, bật/tắt |
| `dpa_replace_address` | Đổi địa chỉ **hàng loạt** mọi ô `*Var*` (giữ `{Link2}1@`, bit `.n`). Mặc định `dry_run`. **Macro không tự sửa** — chỉ báo chỗ nhắc tới |

**Mọi công cụ ghi BẮT BUỘC có tham số `out`** — không bao giờ đè lên file nguồn
(v4: `out` trùng `path` là **bị từ chối**), và tự sao lưu `.bak` nếu file đích
đã tồn tại. Từ v4, **trước mỗi lần ghi tự kiểm cấu trúc** (mọi ô độ dài UTF-16,
Lua XML, trùng ID, `[END]`) — hỏng là không ghi gì.

Giao thức v4: thương lượng `2025-06-18`/`2025-03-26`/`2024-11-05`, `ping`,
`annotations` (readOnlyHint), `dpa_preview` **trả luôn ảnh PNG** cho AI nhìn.

Nếu server chưa chạy:
```
claude mcp add dpa --scope user -- python f:/Project/112_Quanly/mcp-dpa/server.py
```

Hoặc gọi trực tiếp thư viện:
```python
import sys; sys.path.insert(0, r'f:\Project\112_Quanly\mcp-dpa')
import dpa_parser as p
d = p.load('duong/dan/file.dpa')
p.app_info(d); p.screens(d); p.elements(d); p.addresses(d)
p.alarms(d); p.macros(d); p.diff(a, b)
```

Kiểm bộ công cụ (trong `f:/Project/112_Quanly/mcp-dpa/`): `test_server.py` →
**18/18**, `test_writer.py` → **8/8**, `test_v4.py` → **21/21** (ghi xong đọc lại
so giá trị). Bản v3 cất ở `_bak_v3/`.

## v6 — 200 công cụ (23/09/2026)

Danh mục đầy đủ: gọi `dpa_tools_catalog` (lọc theo nhóm). Chi tiết file nhóm:
README của `mcp-dpa`. Việc hay dùng:
- Soát 1 project: `dpa_health` → `dpa_lint_score` (điểm theo TỈ LỆ lỗi) → từng `dpa_lint_*`.
- Chỉ chỗ cần sửa: `dpa_render_overlay` (mode=indices) rồi `dpa_el_*` theo index.
- Nhiều sửa cùng lúc: `dpa_batch` — hỏng 1 bước là không ghi gì.
- Đối chiếu firmware: `dpa_fw_crosscheck` (đọc `#define *_W N` = 400NN trong `Define.h`).

Bẫy mới (đo trên `F:\Project\113_HMI\1_HMI_noVR_AI\OTL-30A-ALS-0926-warm-up-noVR.dpa`):
- **Macro con** ở `[SubMacro]` khoá `SubMacroNNNLen` — v6 đã gộp vào mọi công cụ macro
  và đổi địa chỉ. Quên nó là đổi địa chỉ bỏ sót chương trình con.
- **PLC đổi màn qua `CtrlScreenVar`** (file này `W40050`) → màn "không ai trỏ tới"
  chưa chắc thừa. `dpa_lint_unused_screens` có ghi chú.
- **Viết macro mới: ĐƯỢC** (23/09). `dpa_macro_get` → trường `text` → sửa →
  `dpa_macro_write` (nút / màn / chung / macro con). `dpa_macro_compile` để thử
  trước. Bộ biên dịch `dpa_macro_compiler.py` khớp 20.409/20.409 dòng của 11 file thật.
  Chỉ nhận lệnh ĐÃ GẶP; ELSEIF chỉ `==`; `IF..THEN GOTO` chỉ `==`; phép gán số học
  chỉ `+` hoặc biểu thức (lưu dạng hậu tố). Lệnh lạ → báo lỗi, không đoán.
- Sửa khoá tuỳ ý trong section cài đặt: `dpa_set_section_key` (khoá phải có sẵn, đúng 1 lần).
- ~~thêm/sửa ảnh `[Picture]`~~ — **XONG 30/09/2026**, xem mục v6.1 bên dưới.
- Chưa có: tạo đối tượng/màn từ số 0 (chép mẫu trong file, hoặc `dpa_el_import`
  lấy từ file .dpa khác — file 113_HMI ở trên có đủ 23 loại, dùng làm thư viện),
  bảng Tag, tài khoản đăng nhập.
- Công cụ ghi v4–v6 mới qua `dpa_validate` + đọc lại, **chưa mở DIAScreen xác nhận**.

## v6.1 — ảnh + thư viện đối tượng + DIAScreen (30/09/2026)

Gộp từ repo **SangTDH-HT/DIA_MCP_Sever** (xem `mcp-dpa/NOTICE-DIA_MCP.md`).
10 công cụ mới → **210**.

### Bank ảnh (`[Picture]`)

Bank = `Size=<n>` rồi khối `DOP-100IMAGE1.0`, mỗi ảnh một record
`uint32 độ dài + BITMAPINFOHEADER 40B + điểm ảnh BGRA dòng-dưới-lên-trên`.
Bank **không lưu tên**: đối tượng trỏ vào ảnh bằng `Picture Name` = `<tên app>` +
số thứ tự 1-based, `PIB Name` = bank nào.

| Việc | Công cụ |
|---|---|
| Xem bank có ảnh nào | `dpa_pic_list` |
| Lấy ảnh ra PNG để sửa / để soi | `dpa_pic_export` |
| Thêm ảnh (PNG/JPG/BMP/SVG) | `dpa_pic_add` |
| Thêm icon Lucide kèm sẵn (40 cái, `assets/lucide`) | `dpa_pic_icons` |
| Gán ảnh trong bank cho 1 đối tượng | `dpa_el_set_picture` |

- ⚠ **Màn Delta KHÔNG trộn alpha.** PNG trong suốt phải cho `background` là màu
  chỗ nó sẽ nằm, không thì viền icon ra đen.
- Độ rộng số thứ tự **khác nhau từng project** (OTL-30 dùng 3 chữ số:
  `HMI-OTL-ROASTER094`) — công cụ tự suy từ tên đang có, đừng ghi cứng.
- `PicBank01` là bank riêng của project; `$Modern*.pib` là thư viện sẵn của Delta,
  **không nằm trong file** nên không xuất/không đổi được.
- `dpa_preview` / `dpa_render_*` nay **vẽ ảnh thật** trong bank, không để ô trống nữa.

### Thư viện đối tượng

`dpa_el_import` — chép 1 đối tượng từ file `.dpa` **khác** sang màn này (nút, đồ thị,
bảng đã chuẩn thì khỏi vẽ lại). Tự cấp `nPartsID` mới, bỏ `GroupID` cũ, và cảnh báo
nếu đối tượng trỏ vào bank ảnh của file nguồn (bank bên này không có ảnh đó).

### Cửa sổ DIAScreen

`dpa_editor_windows` · `dpa_editor_open` · `dpa_editor_close` · `dpa_editor_reload`
(mọi cái có `dry_run` để xem trước mà không đụng gì).

- DIAScreen đọc hết file khi mở rồi nhả handle → ghi đè được, nhưng nó **không tự biết**.
  Nạp lại = đóng cửa sổ tài liệu rồi gọi lại `DIAScreen.exe <file>`.
- **Thứ tự đúng:** `dpa_editor_close` *trước* khi ghi (hỏi lưu thì trả lời Có, việc
  đang gõ xuống đĩa), ghi xong thì `dpa_editor_open`. Dùng `dpa_editor_reload` khi
  file đã ghi rồi — nó KHÔNG trả lời hộp thoại nào, gặp hộp thoại là từ chối, vì
  bấm "lưu" sẽ ghi bản CŨ trong editor đè lên file vừa sinh.

### Lỗi cũ tìm ra nhờ gộp (đã sửa)

- `nPartsID` là **số thứ tự đối tượng trong màn**, duy nhất trong màn đó (đo trên
  OTL-30A-2909: 1.473 đối tượng, 24/24 màn không trùng, không cái nào =0).
  `dpa_copy_element` / `dpa_el_array` / `dpa_el_copy_many` trước đây chép nguyên số
  cũ → trùng số. Nay cấp số mới.
- Khối ảnh trong `[Picture]` (OTL-30: 3,9 MB / 8,7 MB) **không nằm trong vùng bảo vệ**
  của `_protected()` vì khoá tên `Size`, không phải `*Len` → regex đổi địa chỉ/tìm chuỗi
  có thể lạc vào giữa điểm ảnh. Nay đã bảo vệ.

## 07/10/2026 — đồ thị lịch sử + biên dịch bắt lỗi nhanh (235 công cụ)

- `dpa_trend_get(path, screen_id?)` — đọc mọi đồ thị 9.1: kênh (bật, `MemPos`, **màu vẽ thật** `CurveGradColor`, độ dày, min/max), lưới, vạch chia, ô thu phóng X, kèm bộ ghi History (ReadVar, số word, chu kỳ, điều kiện ghi, ô xoá, nơi lưu).
- `dpa_trend_set(path, out, screen_id, parts_id, kenh=[{kenh, bat, mempos, mau, day, min, max}], luoi, zoom_in, zoom_out, zoom_reset)` — ghi đủ bộ khoá màu; dùng được trong `dpa_batch` với `op='trend_set'`.
- `dpa_build` hỏng trả `loi_bien_dich` (nguyên văn ô Output DIAScreen), `output_cuoi`, `anh` sau ~30 s.
- Luật mới trong kiểm cấu trúc: `DataClearVarNN` phải là bit.

Luật panel thật: [đồ thị lịch sử 9.1](do-thi-lich-su-9-1.md).

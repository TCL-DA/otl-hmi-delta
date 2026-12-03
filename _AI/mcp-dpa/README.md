# MCP server — Delta DOPSoft (.dpa)

**v6.4 (01/10/2026).** `dpa_lint_text_fit` nay đo bề ngang chữ bằng **chính font
Arial của máy** thay vì ước `len × cỡ × 0,55` — cách ước cũ quá tay với tiếng Việt có
dấu và chữ hẹp: trên OTL-30A nó báo 46 chỗ tràn khung mà đo thật chỉ **14** (32 báo
oan). Trả thêm `thieu_px`. ⛔ Bẫy khi sửa: **nới khung một nút có `Picture Name` thì
icon bị kéo giãn** — phải kiểm ảnh trước khi nới.

---

**v6.3 (01/10/2026) — 213 công cụ.** Thêm `dpa_lint_ban_sao`: tìm đối tượng bị dán
chồng lên chính nó, giống nhau **từng khoá** (kể cả khung/vạch kẻ không chữ — chỗ
`dpa_lint_che_khuat` bỏ sót vì lọc "tấm lót trơn"). Trả `xoa_index` đã xếp **giảm
dần**, dùng thẳng cho `dpa_batch`. Trên `OTL-30A-AI-0926`: **91 bản thừa** (màn 12 =
80, màn 13 = 11); màn 6 `PROFILE` là bản gốc được chép ra thì sạch 0 → lỗi sinh lúc
clone màn.

⛔ **Luật giữ/bỏ — làm ngược là màn trống hoác: GIỮ bản index LỚN NHẤT.** Hai bản
không nằm chồng trơ; thường có một tấm nền chen GIỮA theo thứ tự index, nên bản nhìn
thấy là bản index lớn. `dpa_validate` và `dpa_diff` **không** bắt được lỗi này (bản sao
dùng chung địa chỉ nên không mất địa chỉ nào) — phải vẽ cả 25 màn trước/sau rồi so
từng điểm ảnh: khác <0,5% và 0 điểm khác mạnh là đúng; khác >4% với hàng nghìn điểm
khác mạnh là có vật biến mất.

---

**v6.2 (01/10/2026) — 212 công cụ. Đường nhanh để soát & sửa lỗi trình bày.**

| Công cụ | Việc |
|---|---|
| `dpa_soat_nhanh` | **Soát một phát.** Gộp 6 phép soát, phân loại + xếp nặng nhẹ, gộp màn sinh đôi, kèm sẵn `buoc_tiep`. Thay cho việc gọi 6 lệnh lint rồi tự lọc bằng script. |
| `dpa_lint_che_khuat` | **Che khuất thật** — thay `dpa_lint_overlap`. Phân 4 loại (`chu_bi_che`, `nut_chong_nut`, `trung_lap`, `chu_de_chu`), lọc 5 nguồn báo nhầm, bắt cả chữ/ký hiệu bị che. |

Đo trên `OTL-30A-AI-0926`: `dpa_lint_overlap` báo **85** cặp mà soi tay chỉ **6**
cặp là lỗi thật, đồng thời **bỏ sót** chữ/ký hiệu bị che (nó chỉ xét đối tượng
tương tác). `dpa_lint_che_khuat` ra **37** và bắt trúng cả 6 cặp đó, kể cả 2 cặp
bộ cũ bỏ sót. Năm nguồn báo nhầm nay lọc trong máy: `VisibleVar` loại trừ nhau
(`B10`/`B11`), khung nền ôm lấy chữ, tấm lót trơn dưới nút, **đèn báo/icon đặt lên
nút** (kiểu dựng cố ý của OTL), và màn sinh đôi.

**v6.7 (02/10/2026) — `dpa_editor_open` thôi giữ file.**

`subprocess.Popen([editor_path(), path])` tuy **không nạp được project** (DIAScreen 1.8 vứt bỏ
đường dẫn dòng lệnh — đã đo lại: chờ **60 giây** tiêu đề vẫn trơ `DIAScreen`), nhưng **vẫn mở và
giữ handle** file đó. Chủ máy bấm chính file ấy trong *Recent opened file* thì Windows báo
*"The process cannot access the file because it is being used by another process."* — lỗi lặp lại
**mỗi lần AI mở hộ file**, rồi chủ máy bấm nhầm bản cũ và dính tiếp `Incorrect Model Name`.

Đã bỏ tham số `path` ở **cả 3** chỗ `Popen` (`open_document`, `reload_document` × 2) trong
`dpa_editor.py`. `open_document` nay:

1. bật DIAScreen **trống**, chờ cửa sổ lên (tối đa 10 s thay vì 12 s chờ vô ích),
2. **`Set-Clipboard`** đường dẫn file cho chủ máy dán,
3. trả về `action: "editor_ready"` kèm `duong_dan` + `da_chep_clipboard`.

Registry `.dpa` **không có khoá `ddeexec`** → bấm đúp cũng chỉ là dòng lệnh, không có đường nào
khác. Cách mở nhanh nhất: bật app trống, file cần mở nằm **đầu danh sách Recent**, bấm một phát.

---

Hai thứ khác sửa cùng đợt:

- `dpa_preview` thêm **`hide_types`** / **`hide_indices`**. Bộ vẽ sơn theo **thứ tự
  index**, không theo lớp thật của DIAScreen, nên vật nền index lớn phủ kín chữ
  index nhỏ và ảnh xem trước giấu mất cả khu vực. Không thấy chữ ở đâu thì
  `hide_types=["9","10.2"]` rồi vẽ lại. Chỉ đổi ảnh, **không đụng file**.
- `editor_path()` trước đây lấy thẳng liên kết shell `.dpa` mà không kiểm file có
  thật → gỡ một bản DIAScreen đi là `dpa_editor_open` ném `WinError 2`. Nay kiểm
  tồn tại, không có thì quét `...\DIAStudio\DIAScreen *` lấy bản mới nhất.

Test: `test_all` 172/172 · `test_writer` 8/8 · `test_v4` 21/21 · `test_v5` 18/18 ·
`test_server` 18/18.

---

**v6.1 (30/09/2026) — 210 công cụ.** Gộp repo
[SangTDH-HT/DIA_MCP_Sever](https://github.com/SangTDH-HT/DIA_MCP_Sever) —
xem [NOTICE-DIA_MCP.md](NOTICE-DIA_MCP.md). Thêm nhóm `t_anh.py` (10 công cụ):

| Công cụ | Việc |
|---|---|
| `dpa_pic_list` / `dpa_pic_export` | Xem bank ảnh `[Picture]`; lấy ảnh ra PNG |
| `dpa_pic_add` / `dpa_pic_icons` | Thêm ảnh (PNG/JPG/BMP/SVG); thêm icon Lucide kèm sẵn (`assets/lucide`, 40 cái) |
| `dpa_el_set_picture` | Gán ảnh trong bank cho 1 đối tượng (`Picture Name` + `PIB Name`) |
| `dpa_el_import` | Nhập 1 đối tượng từ file `.dpa` **khác** — dùng file mẫu làm thư viện |
| `dpa_editor_windows` / `_open` / `_close` / `_reload` | Cửa sổ DIAScreen đang mở (có `dry_run`) |

Bank ảnh = `Size=<n>` rồi `DOP-100IMAGE1.0`, mỗi ảnh một record
`uint32 dài + BITMAPINFOHEADER + BGRA dòng-dưới-lên-trên`; đối tượng trỏ vào ảnh
bằng `<tên app><số thứ tự>` (OTL-30: 3 chữ số — **tự suy từ file**, đừng ghi cứng).
Màn Delta KHÔNG trộn alpha → PNG trong suốt phải cho `background`.
`dpa_preview` / `dpa_render_*` nay vẽ ảnh thật trong bank.

**Hai lỗi cũ tìm ra nhờ gộp, đã sửa:** `nPartsID` (số thứ tự đối tượng trong màn,
duy nhất) bị chép trùng bởi `copy_element` / `el_array` / `el_copy_many`; khối ảnh
3,9 MB trong `[Picture]` không nằm trong vùng bảo vệ của `_protected()` nên regex
đổi địa chỉ có thể lạc vào giữa điểm ảnh.

---

**v6.0 (23/09/2026) — 200 công cụ, ĐỌC + GHI.** 40 công cụ lõi trong `server.py`
+ 160 công cụ theo nhóm đăng ký qua `dpa_core.py`:

| File | Nhóm | Số |
|---|---|---|
| `t_lint.py` | soát lỗi (chạm, tương phản, dịch, xung đột ghi, bảo mật, điểm sức khoẻ) | 19 |
| `t_addr.py` | địa chỉ (dùng ở đâu, trống, dời dải, đổi chéo, đổi Link) + đối chiếu firmware `Define.h` | 19 |
| `t_screen.py` | màn hình (điều hướng Mermaid, đánh số lại + sửa tham chiếu, nhập từ file khác, co giãn, đổi màu) | 13 |
| `t_element.py` | đối tượng (căn lề, dàn đều, nhân mảng + tăng địa chỉ, giới hạn, phông, màu, xác nhận) | 25 |
| `t_alarm_macro.py` | cảnh báo (thêm/xoá/CSV/dịch/mã lỗi) + macro (đọc từng dòng, **biên dịch + ghi macro dạng chữ**, chép, sửa hằng) | 23 |
| `t_lua_project.py` | Lua + dự án (ngôn ngữ, ảnh thu nhỏ, bản lưu, báo cáo, bảo vệ màn hình) | 22 |
| `t_misc.py` | chữ/dịch, vẽ ảnh, nhiều file, công thức/History/Modbus TCP, tra cứu | 39 |
| `t_anh.py` | ảnh (bank `[Picture]`, icon, gán ảnh), nhập đối tượng từ file khác, cửa sổ DIAScreen | 10 |

Mọi công cụ ghi là hàm thuần `fn(ini) -> (ini, kết quả)`, dùng được trong
`dpa_batch` (nhiều bước, ghi 1 lần). Test: `test_all.py` chạy **đủ 160 công cụ
nhóm** qua MCP bằng ví dụ khai báo sẵn + `test_server/test_writer/test_v4/test_v5`.
Bộ biên dịch macro `dpa_macro_compiler.py`: `test_compiler.py` biên dịch lại **20.409/20.409 dòng** macro của 11 file thật trùng mã + chuỗi, khứ hồi 115/115 macro.
Sao lưu: `_bak_v3/` (v3, v4 writer), `_bak_v5/` (trước khi cắt về 200).

Macro đã biên dịch: header `REV`, mỗi dòng = mã 4 byte + 5 chuỗi (uint32 LE
độ dài) + 12 byte cờ + CRLF; dòng trống = mã + CRLF. MỖI lệnh 1 mã cố định
(IF== `140e0348`, gán hằng `2507031e`, FILL `04070720`, OPENSCREEN `25020184`...).
Macro con nằm ở `[SubMacro]` khoá `SubMacroNNNLen` — cùng định dạng.

---


**v4.0 (23/09/2026) — 27 công cụ, ĐỌC + GHI.** Chạy bằng `python` (vẽ ảnh cần Pillow).
Công cụ ghi luôn ra file mới qua `out`, cấm ghi đè file nguồn, tự kiểm cấu trúc
trước khi ghi. Chi tiết đầy đủ + bẫy: skill `dopsoft-dpa`. Bản v3 cất ở `_bak_v3/`.

## Mới ở v4

| Công cụ | Việc |
|---|---|
| `dpa_lua` / `dpa_set_lua` | Đọc / thay mã Lua (base64 trong XML, tự tính `LuaXmlFileLen`) |
| `dpa_network` | Modbus TCP map, FTP, VNC, Web Monitor, Remote, Lua debug, DIACloud, MQTT + cảnh báo mật khẩu mặc định |
| `dpa_history` | Bộ đệm ghi dữ liệu |
| `dpa_validate` | Kiểm ô độ dài, trùng ID, `[END]`, Lua XML, repack trùng byte |
| `dpa_export` | CSV địa chỉ / cảnh báo / đối tượng (UTF-8 BOM) |
| `dpa_set_alarm` | Sửa chữ Anh/Việt, địa chỉ, bật/tắt cảnh báo |
| `dpa_replace_address` | Đổi địa chỉ hàng loạt, mặc định dry_run; macro chỉ báo, không sửa |

Giao thức: thương lượng 2025-06-18 / 2025-03-26 / 2024-11-05, `ping`,
`annotations.readOnlyHint`, `dpa_preview` trả thêm ảnh PNG.

Test: `test_server.py` 18/18 · `test_writer.py` 8/8 · `test_v4.py` 21/21.

---

## Lịch sử v2 (bên dưới giữ nguyên để tra)

```
mcp-dpa/
  server.py          giao thức MCP (stdio JSON-RPC), 13 công cụ
  test_server.py     bộ test qua đúng giao thức — 18/18 đạt
  dpa_parser.py      giải mã & bóc dữ liệu
```

Đã đăng ký trong `~/.claude.json` với tên **`dpa`**.

---

## Cấu trúc file `.dpa`

```
[0 : ~47286]   thumbnail BMP 164x96x24bpp
[.. : +20]     header container ('ABPD' magic ở offset 16)
[.. : ]        gzip -> giải nén ra dữ liệu INI đã XOR với 0x64
```

### ⚠️ Mã hoá chuỗi KHÁC NHAU tuỳ chỗ

| Chỗ | Mã hoá |
|---|---|
| Nhãn, tiêu đề, tên màn hình, **cảnh báo** | **UTF-16LE**, độ dài ghi ở dòng `w<Tên>Len...=<số byte>` |
| **Mã macro** | **văn bản 8-bit (latin1)** |

Đọc macro bằng UTF-16 sẽ ra chữ Trung Quốc vô nghĩa — đã mắc khi dựng.

---

## 13 công cụ

| Công cụ | Trả về |
|---|---|
| `dpa_info` | tên project, model HMI, phiên bản, số lượng từng thứ |
| `dpa_screens` | màn hình: ID, tên, mô tả, kích thước, phụ/bàn phím/mẫu |
| `dpa_elements` | đối tượng **có gắn màn hình chứa nó** + địa chỉ đọc/ghi |
| `dpa_addresses` | địa chỉ PLC, ai đọc, ai ghi, nằm ở màn hình nào |
| **`dpa_alarms`** | **bảng cảnh báo song ngữ Anh–Việt + địa chỉ kích hoạt** |
| **`dpa_macros`** | **mã macro điều khiển HMI** (IF / OPENSCREEN / BMOV...) |
| `dpa_macro_calls` | thống kê lệnh macro dùng nhiều nhất |
| `dpa_comm` | cấu hình COM, Ethernet, Modbus TCP server |
| `dpa_recipes` | cấu hình công thức |
| `dpa_sections` | đếm mọi section — biết còn phần nào chưa đọc tới |
| `dpa_diff` | **so 2 bản: màn hình / địa chỉ / cảnh báo / macro** |
| `dpa_find` | tìm file `.dpa` theo glob |
| `dpa_search` | tìm một chuỗi khắp project |

---

## So với v1

v1 chỉ có 5 công cụ và bỏ sót phần lớn nội dung file:

| | v1 | v2 |
|---|---|---|
| Công cụ | 5 | **13** |
| Cảnh báo song ngữ | ❌ | ✅ 35 cái |
| Mã macro | ❌ | ✅ 58 khối |
| Đối tượng ↔ màn hình | ❌ rời rạc | ✅ gắn đúng |
| Cấu hình truyền thông | một phần | ✅ đủ COM + Ethernet + Modbus TCP |
| Công thức / section census | ❌ | ✅ |
| Tìm kiếm toàn project | ❌ | ✅ |
| `notifications/initialized` | ❌ thiếu | ✅ |
| stdio UTF-8 | ❌ hỏng với tiếng Việt | ✅ |

---

## Kiểm chứng trên máy thật

```bash
python test_server.py       # 18/18 đạt
```

Đo trên `CMS_30_0825.dpa` (DOP-110CS, 4,2 MB payload):
11 màn hình · 700 đối tượng · 250 địa chỉ · **35 cảnh báo** · **58 macro**

Thử `dpa_diff` giữa **v3.5** và **v3.5.3 (option_Auto_Turnoff_Burner)**:
khác đúng **1 địa chỉ mới `$M37`** và **1 macro** — khớp chính xác tên tính năng.

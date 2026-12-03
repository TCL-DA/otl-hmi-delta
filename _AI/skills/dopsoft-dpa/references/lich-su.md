# Lịch sử phiên bản + số liệu đã kiểm chứng — tách khỏi SKILL.md

> Chỉ mở khi cần truy nguyên "tính năng này có từ bản nào" hoặc đối chiếu số đo cũ.

## Đã kiểm chứng

Đo trên `CMS_30_0825.dpa` (DOP-110CS, payload 4,2 MB):
11 màn hình · 700 đối tượng · 250 địa chỉ · **35 cảnh báo song ngữ** · **58 macro**.

Ba cặp độc lập, kết quả khớp đúng thực tế:
- `CMS_30_0725` vs `CMS_30_0825` → thêm đúng `$M37` + 1 macro đổi (khớp option
  Auto Turnoff Burner).
- `CMS-HMI-COM1` vs `...-NoDrumSpeed` → thiếu đúng `{Link2}1@W40085` (tốc độ
  lồng) + 6 đối tượng.
- Cảnh báo bóc ra khớp bảng lỗi thật: `W40001` → "Start/End roasting program",
  `W40060` → "Burner stopped/running".

## Lịch sử

- **v6.6** (02/10/2026) — **216 công cụ**. Thêm `dpa_model` (đọc model panel +
  độ phân giải, **2,9 ms** nhờ tra bảng mã + quét 64 KB đầu + cache mtime; cách cũ
  decode-rồi-quét-4MB mất 37,8 ms → **nhanh ×13**) và `dpa_set_model` (đổi model bằng
  file, sửa ĐỦ cả khoá số `ModelName` lẫn chuỗi ASCII trong payload). Bảng mã đo từ
  32 file: `268505088`=DOP-110WS · `268505090`=DOP-110CS. `dpa_editor_open` nay
  **từ chối** bật bản DIAScreen thứ hai và **chờ tiêu đề có tên file** rồi mới dám báo
  `opened` (trước đó báo `opened` ngay sau `Popen` — báo láo, vì bản 1.8 bỏ qua đường
  dẫn dòng lệnh). Test 176/176.
- **v6.5** (02/10/2026) — gộp đợt 2 từ repo `SangTDH-HT/DIA_MCP_Sever`
  (2 commit mới `b0ff042` + `004d96b`). Macro ghi thêm **FMOV** (`25 01 03 41`,
  số thực 2 word, cờ 12 byte riêng), **FILLASC** (`04 00 03 21`, toán hạng 3–4
  để RỖNG) và **IF `<=`** (`0x4D`) — cả ba đối chiếu TRÙNG BYTE với
  `dpa/macro.py` của Sáng. `dpa_preview` nay nhận **`lang`** (chữ + cỡ phông theo
  `wTextLen<lang>`/`FontSize<lang>`) và **`state`**, tôn trọng **`FontAlign`**
  (ngang 1/2/4 · dọc 16 trên / 64 dưới / mặc định giữa) và vẽ **chữ nhiều dòng** —
  bỏ được dòng cảnh báo "bộ vẽ bỏ qua FontAlign". Thêm 12 icon Lucide (52 tổng).
  Sổ tra nhận 4 nhóm kiến thức đã kiểm của Sáng (alarm, trend không PLC, tham số
  nội bộ, popup mở bằng macro) + tài liệu quy trình. Test 174/174 · macro
  20409/20409 dòng trùng byte · 672/672 khối.
- **v6.4** (01/10/2026) — `dpa_lint_text_fit` đo bằng font Arial thật thay vì hệ
  số 0,55 (OTL-30A: 46 → 14 chỗ, bỏ 32 báo oan), trả thêm `thieu_px`. Ghi bẫy
  "nới khung nút mang ảnh = méo icon".
- **v6.3** (01/10/2026) — **213 công cụ**. Thêm `dpa_lint_ban_sao` (bản sao y hệt,
  so toàn bộ khối, trả `xoa_index` xếp giảm dần dùng thẳng cho `dpa_batch`). Trên
  OTL-30A: 91 bản thừa (màn 12 = 80, màn 13 = 11; màn 6 gốc sạch 0). Kèm luật GIỮ
  BẢN INDEX LỚN NHẤT. Test 173/173.
- **v6.2** (01/10/2026) — 212 công cụ. Thêm `dpa_lint_che_khuat` (che khuất
  thật, phân 4 loại, lọc 5 nguồn báo nhầm; trên OTL-30A: 85 → 37 và bắt trúng cả
  6 cặp mà soi tay tìm ra, trong đó có 2 cặp bộ cũ bỏ sót hoàn toàn) và
  `dpa_soat_nhanh` (soát một phát, gộp 6 phép soát + gộp màn sinh đôi + kèm bước
  tiếp). `dpa_preview` thêm `hide_types` / `hide_indices` để giấu lớp nền khi vẽ.
  Vá `editor_path()` không kiểm file có thật. Test: 172/172 · 8/8 · 21/21 · 18/18 · 18/18.
- **v6.1** (30/09/2026) — **210 công cụ**. Gộp repo SangTDH-HT/DIA_MCP_Sever:
  bank ảnh (thêm/xuất/gán icon), `dpa_el_import` lấy đối tượng từ file khác,
  điều khiển cửa sổ DIAScreen, renderer vẽ ảnh thật. Kèm bộ tra cứu DIAScreen
  1.6.1 trong `references/diascreen/`. Sửa 2 lỗi cũ: `nPartsID` trùng khi chép,
  khối ảnh không được bảo vệ khỏi regex. `test_all.py` 170/170 đạt.
- **v6** (23/09/2026) — 200 công cụ (40 lõi + 160 theo 14 nhóm), `test_all.py` chạy đủ.
  Sửa: macro con bị bỏ sót, điểm sức khoẻ chấm theo số tuyệt đối.
- **v4** (23/09/2026) — 27 công cụ. Đọc Lua / dịch vụ mạng / History; kiểm file;
  xuất CSV; ghi Lua / cảnh báo / đổi địa chỉ hàng loạt. Kiểm cấu trúc trước mỗi
  lần ghi, cấm `out` trùng nguồn. Giao thức mới + preview trả ảnh. 10/10 file thật
  qua `dpa_validate` và đóng gói lại trùng byte.
- **v3** (30/08/2026) — **GHI ĐƯỢC**. Gỡ khoá container (không có checksum),
  thêm 6 công cụ ghi/vẽ (`dpa_writer.py`), bộ kiểm 8/8 đạt, phần đọc vẫn 18/18.
  Kiểm chứng DIAScreen 1.8.1 mở được file sinh ra. Chốt tông màu công nghiệp.
- **v2** (09/08/2026) — nâng MCP từ 5 lên **13 công cụ**. Bóc thêm: **cảnh báo
  song ngữ kèm địa chỉ PLC**, **mã macro điều khiển**, cấu hình truyền thông đầy
  đủ, công thức, section census, tìm kiếm toàn project; đối tượng nay **gắn đúng
  màn hình** chứa nó. `dpa_diff` so thêm cảnh báo và macro. Sửa 2 lỗi hạ tầng:
  thiếu `notifications/initialized` và stdio cp1252 làm hỏng tiếng Việt.
  Tìm ra: **macro mã hoá latin1, không phải UTF-16**. Bộ test 18/18.
- **v1** (08/08/2026) — giải mã cấu trúc file, dựng MCP 5 công cụ.

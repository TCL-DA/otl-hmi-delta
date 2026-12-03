---
name: panel-w-trung-o-noi-bo
description: Panel Delta RTU Slave — word board W400nn CHÍNH LÀ ô nội bộ $(nn-1); board ghi $0–$439 và $600–$810 → cấm cấp ô $ của HMI trong hai vùng đó
metadata:
  node_type: memory
  type: reference
  modified: 2026-10-10T15:28:38.578Z
---

**Panel OTL (Delta DOP, link "Modbus RTU (Slave)") dùng CHUNG bộ nhớ: `{Link2}1@W400nn` ≡ `$(nn−1)`.**
Đo trên panel + board thật 10/10/2026 (đọc qua Modbus TCP): `$40` = mã trạng thái (W40041), `$60` = BT×10 (W40061),
`$67/$68` = phút/giây rang (W40068/69).

Vùng board GHI (không được dùng làm ô nội bộ của HMI):
- `$0–$439` — word điều khiển (firmware `dAddress[500]`, Define.h `*_W` tới ~440).
- `$600–$810` — bảng ngày giờ 30 hồ sơ (`PROFILE_DATE_BASE_W 600`, 30 khe × 7 word; `LOAD_DATE_PROFILE_W 810`).
  `loadAllProfileDates()` chạy lúc khởi động, lúc bấm "Làm mới" màn Hồ sơ, và **mỗi lần cửa xả đóng ở chế độ rang thường**.
  Khe không có file → ghi 0.

Vùng trống đã kiểm: `$440–$499`, `$516–$599`, `$811–$919` (v28 dùng `$500–$515` USB/web, `$920+` cờ, `$1700+` đồ thị).

**Từ bản ZOOM51 (10/10/2026 tối): cả khối v28 đã DỜI `$600–$699 → $820–$919`** (`_script/ui_doi_khoi.py`, gác chặn sót).
Trong `$811–$919` nay đã dùng: `$811` bảng Phụ trợ mở · `$814` ô giả (nút chắn chạm) · `$819` ô đánh dấu (= 820) ·
`$820–$873`, `$880–$887`, `$890–$913` (trừ 903, 904, 909, 910 do Lua thẻ tiến trình dùng qua `PHA_RA + n`), `$914–$919`.
Còn trống thật: `$812`, `$813`, `$815–$818`, `$874–$879`, `$888`, `$889`. Công cụ đọc TCP phân biệt bản cũ / mới bằng `$819`.

**Why:** rang thật LO47/LO49, lúc cửa xả đóng dòng Sấy/Maillard về 0 — mất ~2 giờ lần theo Lua / macro / firmware mới ra:
ô `$680–$690` nằm trong bảng ngày giờ. Hệ quả thứ hai: màn Hồ sơ hiện ngày giờ rác ("01/88/57 86:86") vì v28 dùng
`$600–$699` (khối chép `$600–$627`, tài khoản `$628–$653`, thợ `$660–$673`, làm nóng `$674–$678`). HMIApp không lộ (không có board ghi).

**How to apply:** cấp ô `$` mới → chỉ lấy trong vùng trống ở trên; thấy ô `$` "tự về 0 / tự đổi" trên panel thật → nghĩ ngay tới
board ghi đè, thử bằng: ghi 77 qua TCP → bấm "Làm mới" màn Hồ sơ → đọc lại (`thu_ghi_de.py` kiểu 10/10). Bài mô phỏng phải có ca
"board ghi đè `$600..$809`" (xem `AP4/thu_pha_emu.py` P4b). Dời khối còn lại: quy tắc +220 (`$6dd → $(6dd+220)`), xem
[[project-ban-thu-board-panel-that]].

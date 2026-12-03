---
name: project-hmi-otl30-ban-1001-final
description: "Bản HMI OTL-30A-AI-1001-FINAL.dpa — làm gì rồi, còn nợ gì, chưa nạp máy"
metadata:
  node_type: memory
  type: project
  modified: 2026-10-01T14:19:27.195Z
---

File: **`F:\Project\113_HMI\1_HMI_noVR_AI\OTL-30A-AI-1001-FINAL.dpa`** (01/10/2026).
Gốc `OTL-30A-AI-0926-EURO-1001-v3.dpa` giữ nguyên + snapshot ở `_dpa_snapshots\`.

✅ **DIAScreen 1.8 ĐÃ MỞ VÀ LƯU ĐƯỢC** (01/10 17:46: 535.722 → 539.996 byte do DIAScreen chuẩn hoá
thêm, kèm `.bak` của nó). Bản trên đĩa hiện là bản DIAScreen đã lưu — `dpa_validate` vẫn `ok` +
`repack_identical`, đủ 27 màn, mọi thay đổi còn nguyên. ⚠ **CHƯA NẠP XUỐNG MÁY THẬT.**

## Đã làm

| Màn | Việc |
|---|---|
| **1** SELECT | hàng trên thành **5 nút cam đều nhau** `126×55` (thêm "Chế độ tự động" → màn 3) |
| **9** | `Screen_5` → **SYSTEM / HỆ THỐNG**, 685×460 → 960×600, dựng theo bộ luật màn 5; header có **Khoá · Cân · Thoát** |
| **30** | `Screen_5` → **SCALE / CÂN**, dọn còn mỗi khối Cân (`$M38–$M44`), nối từ nút "Cân" màn 9 |
| **2 + 31** | 4 nhãn `Set …` kẹt giữa 2 hàng `-/###/+` (khe chỉ 15 px, hộp nhãn 30 px) → hạ xuống khe, thu h còn 13 |
| **3·4·7·21·22** | thu/dời nhãn cho hết đè |
| **5** | thêm nút **Tài khoản** (12.2 Password Table) + **Đăng xuất** (12.5), nhập từ `F:\HMI\2025\1_Sang\HMI_AThanh.dpa` |
| **5·24·25** | nới 560 → 600 px cho đều |

**Bảo mật + nhật ký:** `Level` = 2 cho Cài đặt / Xoá hồ sơ / Xoá toàn bộ, = 3 cho nút Tài khoản.
Cố ý KHÔNG khoá gì trên màn rang. Bật `LogEnable=1` + cột Date/Level/Screen/Description/Action/
Pre/Change/Time. Chủ máy chọn **Simple Password 7 cấp**, không dùng hệ tài khoản nhiều người.

**Số liệu:** chữ bị che 25 → 1 (1 còn lại là false positive màn 1: ô "---" nằm dưới nút bấm cả thẻ
"Hồ sơ" — kiểu dựng cố ý của OTL). Màn mồ côi 8 → 6. `ok` + `repack_identical`, 440 địa chỉ đủ,
cảnh báo không đổi, 79 macro y hệt. Mọi phép lint khác giữ nguyên hoặc tốt hơn bản gốc.

## Còn nợ

1. ⚠ **Đặt mật khẩu cấp 2 và 3 trong DIAScreen TRƯỚC KHI NẠP** — chưa đặt là thợ không vào được
   Cài đặt / Xoá hồ sơ.
2. **Màn 23 (Operation logging) vẫn trống** — cần phần tử *Operation Log Table* (type `9.5`).
   Quét toàn máy: **không file `.dpa` nào có sẵn** để `dpa_el_import`, mà MCP chưa tạo được đối
   tượng từ số 0. Nhật ký vẫn ghi ra CSV. Chủ máy kéo 1 lần trong DIAScreen là dựng tiếp được.
3. Simple Password **không có tên người dùng** → cột User trong log trống (đã tắt cột đó).
4. `dpa_lint_security` còn 4 điểm CHƯA động: mật khẩu PLC vẫn `12345678` mặc định,
   **remote_control đang BẬT với mật khẩu mặc định** — đổi trước khi nối mạng.

Liên quan: [[project-hmi-otl30-man-chet-dieu-huong]] · [[reference-diascreen-lien-ket-file-1-7]] ·
[[reference-dpa-khoa-level-la-cap-bao-mat]] · [[feedback-dpa-el-delete-where-xoa-nham-ca-loai]]

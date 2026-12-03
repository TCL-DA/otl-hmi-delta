---
name: reference-dpa-khoa-level-la-cap-bao-mat
description: "Trong file .dpa Delta, khoá Level của đối tượng là CẤP BẢO MẬT người dùng 0-10, không phải thứ tự lớp"
metadata:
  node_type: memory
  type: reference
  modified: 2026-10-01T09:58:41.210Z
---

Khoá **`Level`** trong khối `[Element]` của file `.dpa` = **User Security Level (0–10)**, KHÔNG phải
thứ tự lớp vẽ (thứ tự vẽ là theo index).

Bằng chứng (01/10/2026): `F:\HMI\2025\1_Sang\HMI_AThanh.dpa` có đúng 2 đối tượng `Level = 9`
(màn 2, element 5 và 9) giữa hàng nghìn đối tượng `Level = 0`. Sổ tay skill `dopsoft-dpa` trước
đây chỉ ghi "`Level` không phải thứ tự lớp, = 0 ở 1607/1608 đối tượng" mà chưa biết nó là gì.

**Cách dùng:** `Level = 0` là ai cũng bấm được; `Level > 0` thì không đủ cấp sẽ hiện hộp đăng nhập.
Đặt bằng `dpa_set_prop(sid, index, props={"Level": "2"})`.

**Mật khẩu từng cấp KHÔNG nằm trong file `.dpa`** — đặt trong DIAScreen (Password Table) hoặc trên
panel. Nên bật cấp bảo mật mà chưa đặt mật khẩu = khoá chính mình ngoài máy.

Hai nút hệ thống liên quan, có sẵn trong `HMI_AThanh.dpa` để `dpa_el_import`:
`12.2` = Password Table (màn 2, index 9) · `12.5` = Set Low Security / đăng xuất (màn 4, index 20).
⛔ Nút type `12.x` **không tự vẽ nhãn** — phải đặt chữ tĩnh riêng bên cạnh, như kiểu thẻ của OTL.

Liên quan: [[project-hmi-otl30-man-chet-dieu-huong]] · [[feedback-dpa-set-text-tham-so-im-lang]]

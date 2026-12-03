---
name: feedback-dpa-el-delete-where-xoa-nham-ca-loai
description: "dpa_el_delete_where lọc type chỉ khớp Type, BỎ QUA SubType — gõ \"10.1\" là xoá sạch mọi type 10"
metadata:
  node_type: memory
  type: feedback
  modified: 2026-10-01T10:21:41.310Z
---

⛔ `dpa_el_delete_where(sid, type="10.1")` **chỉ so Type, bỏ qua SubType**.
Định xoá 1 vạch kẻ `10.1` trên màn 9 (01/10/2026) → nó **xoá 20 đối tượng**: mọi `10.2` (thẻ,
vạch cam) và mọi `10.6` (tiêu đề, phụ đề, toàn bộ nhãn). Màn gần như trắng.

**Why:** tool không tách SubType, mà `dpa_validate` sau đó vẫn `ok:true` + `repack_identical:true`
— file vẫn hợp lệ, chỉ là mất sạch nội dung. Không có gì tự bắt được.

**How to apply:**
- **Đừng dùng `el_delete_where` để xoá theo type** trên màn còn đồ. Nếu buộc phải, chạy thử ra
  file riêng rồi `dpa_list_elements` đếm lại TRƯỚC khi dùng.
- Đọc kỹ danh sách `deleted` tool trả về — nó liệt kê đủ index; thấy nhiều hơn dự tính là **vứt
  file đó ngay**, đừng sửa chữa tiếp.
- Muốn bỏ 1 đối tượng lẻ mà không xoá: thu còn 2×2 px, tô trùng màu nền, giấu vào vùng trắng
  trong thẻ — an toàn hơn xoá vì không làm xô lệch index của các đối tượng sau.
- Xoá MÀN thì `dpa_delete_screen` an toàn hơn (không đánh số lại màn khác, tự từ chối nếu còn
  tham chiếu) — **nhưng vẫn phải `dpa_diff` sau khi xoá**: xoá màn 30 làm mất hẳn 6 địa chỉ
  `$M38 $M39 $M41–$M44` vì chỉ màn đó mới có, suýt mất đường chỉnh ngưỡng cân.

Liên quan: [[feedback-dpa-set-text-tham-so-im-lang]] · [[reference-dpa-khoa-level-la-cap-bao-mat]]

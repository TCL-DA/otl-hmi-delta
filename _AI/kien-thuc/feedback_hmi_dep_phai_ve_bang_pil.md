---
name: feedback-hmi-dep-phai-ve-bang-pil
description: "Muốn màn HMI Delta ĐẸP thì vẽ sẵn bằng PIL rồi dán ảnh, đừng cố bắt bộ vẽ của Delta làm đẹp"
metadata:
  node_type: memory
  type: feedback
  modified: 2026-10-02T01:34:01.978Z
---

Chủ máy 02/10/2026, sau khi xem bản của Sáng (`SangTDH-HT/DIA_MCP_Sever`):
*"tôi thấy Sáng thiết kế rất đẹp, còn tôi dùng thì thiết kế như cức"*.

Nguyên nhân **không phải gu thẩm mỹ — là khác PHƯƠNG PHÁP DỰNG**:

- **Mình (sai hướng)**: chỉnh `Style` / gradient / bóng qua khoá `.dpa` để bộ vẽ của
  Delta tự sơn. Trần chất lượng rất thấp: vát nổi 1 px không tắt được, viền Rectangle
  **luôn đen bất kể khoá màu**, không bo góc thẻ, không có icon.
- **Sáng (đúng hướng)**: vẽ sẵn bằng **PIL ở 4× rồi thu nhỏ** → PNG, Delta chỉ dán ảnh
  (`Style=3` Invisible). Thẻ bo 6 px, viền 1 px `#E1E6EC`, icon **Lucide** 34×34, bảng
  **token màu cố định**, **lưới 1024×600 có tên vùng**, cỡ chữ theo cặp cố định.

**Why:** 01/10 đã đốt cả buổi mổ `HMIApp.exe` bằng pefile+capstone để dò hàm gradient —
công sức đó vô ích, vì đang cố bắt bộ vẽ đời 2005 làm ra giao diện 2026. Xem
[[project-hmi-otl30-man1-thiet-ke-lai]].

**How to apply:** trước khi dựng/làm đẹp bất kỳ màn Delta nào, mở
`~/.claude/skills/dopsoft-dpa/references/phong-cach-hmi-delta.md` lấy token + lưới, và
`quy-trinh-lam-viec-sang.md` lấy quy trình một vòng sửa. Ranh giới do chủ máy của Sáng
chốt (phải tôn trọng): **cái gì phần tử Delta làm được thì dùng phần tử** (chữ tĩnh =
Text 10.6, đường kẻ = Line 10.1, số/chữ động = 5.x/6.x) để người ta còn tự sửa trong
DIAScreen; **ảnh chỉ dùng cho** mặt nút, icon, hình thiết bị/đường ống, khung thẻ bo góc.
Chữ đổi theo ngôn ngữ thì KHÔNG BAO GIỜ nằm trong ảnh. Công cụ đã có đủ: `dpa_pic_add`,
`dpa_pic_icons`, `dpa_el_set_picture`, `dpa_pic_export` + 52 icon Lucide ở
`F:\Project\112_Quanly\mcp-dpa\assets\lucide`. Xem [[feedback-hmi-bo-cuc-the-va-nhan-en]].


## Dòng chỉ mục đầy đủ (dồn từ MEMORY.md 02/10/2026)

[🎨 HMI ĐẸP = vẽ bằng PIL rồi dán ảnh](feedback_hmi_dep_phai_ve_bang_pil.md) — đừng bắt bộ vẽ Delta làm đẹp (mổ HMIApp.exe là vô ích); token + lưới + Lucide ở skill dopsoft-dpa; nhưng chữ/đường kẻ vẫn phải là phần tử Delta để chủ máy tự sửa

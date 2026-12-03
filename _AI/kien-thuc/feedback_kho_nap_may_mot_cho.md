---
name: feedback-kho-nap-may-mot-cho
description: "⛔ Mọi bản nạp máy (firmware .bin + HMI .dpa) phải nằm ở KHO 1 CHỖ 43_Update_CMS_26\\00_NAP-MAY_BAN-MOI-NHAT\\<máy>\\ (1_FIRMWARE + 2_HMI + HUONG-DAN), tên ghi rõ MÃ MÁY + KHÁCH + PHIÊN BẢN — chủ máy 10/11: 'nãy t kiếm muốn chết'"
metadata:
  node_type: memory
  type: feedback
  modified: 2026-11-10T07:58:32.796Z
---

Chủ máy 10/11/2026: *"mấy cái file dpa, m sắp xếp rõ ràng gọn gàng dễ hiểu, ghi rõ tên máy và phiên bản… nãy t kiếm
muốn chết, cả firmware cũng v… các file dpa phải chuẩn bị sẵn hết, t chỉ việc phải nạp vô thôi"*.

**Why:** bản nạp máy 6 kg M10 nằm sâu trong `113_HMI\1_HMI_noVR_AI\_SOAT-LOI…\thu-nghiem\AP4\nap\` lẫn 600+ file thử,
firmware chỉ nằm trong `.pio\build`; bản 30 kg cacao nạp 06/11 không hề được cất kho; thư mục HMI theo máy để bản cũ.

**How to apply — mỗi lần dựng / nạp bản cho máy nào:**
1. Kho nạp: `F:\Project\112_Quanly\43_Update_CMS_26\00_NAP-MAY_BAN-MOI-NHAT\<mã>_<cỡ>_<khách>_<panel>_board-<Vxxx>\`
   chỉ gồm `1_FIRMWARE_<tên .bin>` · `2_HMI_<máy>_<cỡ>_<panel>_<bản HMI>_<DDMMYY>.dpa` · `HUONG-DAN-NAP.txt`
   (trạng thái ĐÃ NẠP / CHƯA THỬ / CHƯA NẠP + việc làm ngay sau khi nạp + **mục MẬT KHẨU** — chủ máy 10/11: "mỗi folder
   ghi chép phần mật khẩu cho rõ ràng": nạp HMI cấp 10, PIN đăng nhập, khôi phục PIN, VNC/web). Sửa dòng máy +
   bảng Mật khẩu trong `00_DOC-TRUOC_BANG-MAY.md`. Script dựng: `00_NAP-MAY_BAN-MOI-NHAT\_cong-cu\viet_huong_dan.py`
   (sửa khối MAY trong script rồi chạy lại — đừng sửa tay HUONG-DAN-NAP.txt, lần chạy sau sẽ đè).
2. Bản gốc + `.elf` + `_Config.h` + README (SHA-256) → thư mục theo ngày cùng cấp `<DDMMYY>_<máy>_<ver>\`.
3. `113_HMI\<N>_HMI-<panel>_<cỡ>_<máy>\` giữ ĐÚNG 1 file `NAP-CAI-NAY_…dpa`; bản cũ → `_ban-cu\` (không xoá).
4. Chép xong kiểm SHA-256 khớp nguồn. Máy chưa có mã M → đặt mã kế tiếp + thêm dòng `112_Quanly\BANG-TRA-MA-MAY.md`;
   repo firmware (public) chỉ ghi mã, KHÔNG ghi tên khách.
5. Phiên bản: firmware dòng HMI v28 ($M62) = **v3.15.x**; dòng HMI đời CMS = v3.10–v3.14. HMI v28 ghi `v28.<số bản dựng>`.
   ⛔ Không nạp chéo dòng (FW v3.15 + HMI CMS → chặn rang).

Liên quan: [[project-danh-so-phien-ban-firmware]] · [[feedback-luu-hmi-113]] · [[project-may-6kg-110cs-nap-mai]]

---
name: reference-web-voi-mo-phong
description: "Web 6081 / bản thử 6092 với bộ mô phỏng (ở nhà, không panel): 3 thứ phải chạy cùng lúc; bố cục hai ray dọc; cách KIỂM sau mỗi lần sửa web (soi_bo_cuc_web.py 20 bước, pytest phải tắt 6092); 2 việc chờ chủ máy quyết"
metadata:
  node_type: memory
  type: reference
  modified: 2026-10-11T06:01:25.779Z
---

Chủ máy 11/10/2026 (ở nhà): "mở mô phỏng vô rồi đăng nhập tôi xem thử" → "xài web đc ko" → "thấy gì đâu" (khung giữa web trống)
→ "sắp xếp lại cho tối ưu nhất, dùng UI/UX promax".

**Chạy web với máy ảo — 3 thứ chạy cùng lúc:**
1. Mô phỏng: MCP `emu_start(build=…\emu\builds\T-R0-1010-LO53, firmware=true, state='_xem_LO53')`; đổi tiếng Việt = chạm
   (823, 70) ở màn đăng nhập; đăng nhập = `emu_write('$955', [<PIN>])` (chủ xưởng) / `<PIN>` (công nhân).
2. Web thử cổng 6092 (KHÔNG đụng web thật 6081, dữ liệu riêng): chạy `panel_web.py` trong `112_Quanly\noVNC` với biến môi trường
   `OTL_WEB_PORT=6092 OTL_PANEL_IP=127.0.0.1 OTL_WEB_DATA=<thư mục tạm>\du-lieu OTL_WEB_TK=<tạm>\tk.json OTL_WEB_NHAT_KY=<tạm>\nk.csv`.
3. VNC cho máy ảo: `python F:\Project\112_Quanly\mcp-dpa\emu\vnc_mo_phong.py` (127.0.0.1:5900, không mật khẩu, chỉ máy này).
   Bộ mô phỏng KHÔNG có VNC — thiếu bước này thì khung giữa web báo "Mất kết nối màn panel". Hình = PrintWindow cửa sổ
   "Delta … Emulator", chuột = PostMessage (nhấn giữ được); đừng thu nhỏ cửa sổ mô phỏng xuống thanh tác vụ (hình đen).
Mở bằng Chrome: `http://127.0.0.1:6092/`.

**Bố cục web (`noVNC\ui.html`, đọc lại mỗi lần tải trang — sửa không cần khởi động web; dùng chung cho 6081 thật):**
màn ngang rộng (`min-aspect-ratio 7/4`, rộng ≥ 1100, cao ≥ 600) → hai RAY DỌC 152 px: trái = tên + điều hướng dọc + trạng thái /
quyền, phải = số liệu sống xếp chồng + thẻ "Cảnh báo" (viền đỏ khi có cảnh báo chưa xem) + thẻ "Mẻ gần nhất / Đang rang";
màn panel cao gần hết cửa sổ (1920 × 975: 1352 × 797 → 1588 × 930). Màn hẹp / dọc: thanh trên TỰ XUỐNG HÀNG + thanh dưới.
Bản trước: `noVNC\_luu-tru\ui_truoc-ray-doc_261011-0226.html`, `_luu-tru\truoc-cham-diem_261011-0240\`.

**Kiểm sau MỖI lần sửa web (11/10/2026 — chủ máy chấm kiểu "kỹ sư Đức": 56 → 79 → 85 / 100):**
- `python kiem\soi_bo_cuc_web.py` — 21 bước bằng Chrome chạy ngầm (B9c = con trỏ trên màn panel) (cần 3 thứ trên đang chạy): bố cục 4 cỡ cửa sổ, chữ ≥ 13 px,
  tương phản ≥ 4,5 : 1, vùng bấm ≥ 44 px, huy hiệu cảnh báo, phân trang, font trong máy, tiếng Anh không sót câu, bấm panel qua web, lỗi tải + Thử lại, gom sự kiện lặp "× n",
  ô đỏ "máy đang báo lỗi" (mục `tt` của /api/song = mã trạng thái board đang hiện).
- `python -m pytest kiem -q` — ⚠ PHẢI TẮT bản web thử 6092 trước (bộ kiểm tự bật web riêng ở đúng cổng 6092, trùng là 13 lỗi giả).
- Sửa `panel_web.py` / `su_kien.py` / `cau_vnc.py` thì web 6081 thật phải khởi động lại: tắt tiến trình `panel_web.py` đang nghe
  6081, `giu_web_song.pyw` tự bật lại sau ~6 s (sửa riêng `ui.html` thì không cần).
- Chữ mới trong `ui.html`: viết tiếng Việt trong `t('…')` và thêm câu vào bảng `EN` — thiếu là bước B14 báo.
- Font nằm ở `noVNC\font` (tải một lần bằng `font\tai_font.py`), web KHÔNG gọi Google Fonts.
- Cầu VNC giữ cú bấm tối thiểu 80 ms (`GIU_TOI_THIEU_S`): nhấn + nhả dồn một gói thì HMI có lúc bỏ qua (mô phỏng rơi 2 / 12).
- Con trỏ trên màn panel = con trỏ HỆ THỐNG (`noVNC-1.5.0\panel.html`, CSS `!important` thắng style noVNC tự gán; `showDotCursor`
  luôn false). Chủ máy 11/10: chấm 3 px mặc định của noVNC "không thấy, nó nhỏ". Mũi tên = bấm tới máy, vòng cấm = không tới
  (ui.html `veQuyen` → postMessage `{bam_duoc}` vào khung panel).
- Phiên Claude kết thúc là mô phỏng + VNC 5900 + web 6092 tắt theo — phiên sau phải dựng lại cả ba (mục trên).
- Hai việc CHỜ CHỦ MÁY QUYẾT, chưa làm: bắt buộc đăng nhập web mới được bấm; hỏi xác nhận trước khi nhận quyền điều khiển.

Liên quan [[project-rang-qua-web-6081]], [[project-mo-phong-hmi-binary]], [[feedback-thiet-ke-dung-ui-ux-pro-max]].

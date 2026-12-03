---
name: feedback-dpa-so-loi-va-toc-do
description: "Làm .dpa / HMI: ĐỌC hai sổ lỗi trong skill dopsoft-dpa trước khi đụng (02–03/10 và TUẦN 05–12/10/2026); lỗi đã đóng vào MCP / kit / bài thử; soi ĐIỂM ẢNH mọi trạng thái bằng emu_lint_chu + chay_bai_thu trước khi báo xong"
metadata:
  node_type: memory
  type: feedback
  modified: 2026-10-11T22:52:19.093Z
---

Trước khi làm bất cứ việc gì với file `.dpa` / HMI Delta / máy mô phỏng / panel thật, đọc trong `~/.claude/skills/dopsoft-dpa/references/`:
- `so-loi-va-luat-toc-do.md` (02–03/10: 26 dạng lỗi + 10 luật tốc độ + bảng "đã đóng vào công cụ");
- `so-loi-tuan-0510-1210.md` (TUẦN 05–12/10: P panel thật ≠ HMIApp 15 mục · M macro / Lua 8 · G giao diện 13 · K kit / công cụ 10 · T bài thử 10 · C 10 luật tốc độ · D đã đóng 12/10).
Lua thì thêm skill dự án `delta-lua-hmi` (mục bổ sung 05–12/10).

**Why:** Thành yêu cầu 03/10 ("soi hết tất cả các lỗi … lưu vào api/mcp/skills … tăng tốc tối đa") và lặp lại 12/10/2026: "lưu lại toàn bộ lỗi về HMI trong 1 tuần nay … vào skill, api và mcp dpa để sau này không lặp lại, cải tiến chất lượng làm việc, cải tiến tốc độ làm việc". Quét tuần 05–12/10: 101 phiên, 14.443 lệnh, 685 lệnh lỗi, 1.531 lần đọc ảnh (~11 triệu ký tự — tốn nhất).

**How to apply:**
- Lỗi cấu trúc file: công cụ tự chặn (`dpa_writer.save`, `dpa_validate`, `dpa_build`) — tin công cụ.
- ⛔ "Bài thử chức năng đạt" chưa phải xong: đêm 12/10 chữ 'Gas shuts off' và mã cảnh báo tối trên đỏ lọt 4 bản dựng dù 8 bài đạt. Trước khi báo xong chạy `python …\thu-nghiem\AP4\chay_bai_thu.py <bản biên dịch> <thư mục>` (9 bài, có `soi_ban_dung_emu.py` soi 5 trạng thái, bài lỗi tự chạy lại) và / hoặc MCP `emu_lint_chu(màn)` ở từng trạng thái.
- Đổi màu một MẶT (nhất là mặt ảnh) → đổi mọi chữ / đèn / ô số đè lên; ảnh mép cong vẽ lại bằng màu đích, không đổi màu từng điểm ảnh.
- Tìm một lỗi → quét CẢ LOẠI ở mọi trạng thái → sửa hết → dựng MỘT lần (đêm 12/10 dựng 5 bản LO64→LO68 vì sửa lẻ).
- Tiết kiệm token: kết luận bằng SỐ (đếm điểm ảnh, đọc ô), chỉ mở tờ ghép vùng lỗi khi có LOI; in gọn (`| head`, lọc `^LOI|KET`).
- Công cụ mới 12/10: `emu_start(dang_nhap=<PIN>)`; `dpa_lua_check` biên dịch thật bằng lupa + cảnh báo bẫy panel; `kit.them_icon` tự xoay khi thiếu mẫu ảnh; bàn thử `rang-that\kiem_ban_thu.py` (chỉ đọc).
- Script có `\`, `'`, tiếng Việt: Write ra file rồi chạy, `PYTHONIOENCODING=utf-8` (xem [[feedback_so_loi_ai_da_mac]]).
- Sửa công cụ MCP xong: phiên Claude MỚI mới nạp bản mới; trong phiên hiện tại gọi thẳng bằng `python` (`sys.path` + `import server, t_emu`).
- Sau khi sửa mcp-dpa: `python test_all.py` (178/178), `test_cau_truc.py`, `test_v7.py` (15), `python -m unittest test_soi_chu test_mcp_regressions test_history_regressions test_trend`.
- Soát lại sau này: `mcp-dpa\quet_phien.py <thư mục projects> <từ ngày> <ra.json>`.

Liên quan: [[project-ao-v7-hmi-web-app]] · [[project-ban-thu-board-panel-that]] · [[reference-delta-luat-runtime-ap2]] · [[reference-panel-w-trung-o-noi-bo]]

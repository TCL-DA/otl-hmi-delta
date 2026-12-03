# _AI — bộ công cụ + kiến thức để Claude Code làm HMI Delta

Mọi thứ AI dùng để đọc, sửa, kiểm, chạy giả lập và nạp project HMI Delta (`.dpa`, DIAScreen 1.9 / DOPSoft 4)
của máy rang O Tesla. File HMI thật và toàn bộ lịch sử của chúng nằm ở các thư mục máy ngoài gốc repo.

| Thư mục | Là gì |
|---|---|
| `skills/dopsoft-dpa/` | Skill chính: cấu trúc `.dpa`, tra DIAScreen, quy trình sửa, nạp panel qua mạng, mô phỏng HMIApp, sổ lỗi |
| `skills/delta-lua-hmi/` | Skill viết Lua chạy trên panel Delta |
| `mcp-dpa/` | MCP `dpa` (Python): ~250 lệnh `dpa_*` đọc/ghi/soát/render `.dpa`, `emu_*` chạy giả lập. Một phần gộp từ `SangTDH-HT/DIA_MCP_Sever` (xem `NOTICE-DIA_MCP.md`) |
| `kien-thuc/` | Ghi chú Claude tích luỹ qua các phiên: luật chủ máy đã chốt, việc đã làm, bẫy DIAScreen/runtime. Bắt đầu ở [`00-MUC-LUC.md`](kien-thuc/00-MUC-LUC.md) |
| `LICH-SU-GIT.md` | Tóm tắt mọi commit của repo (bản đầy đủ: `git log`) |
| (ngoài repo) | Thư mục này do `112_Quanly\_github\dong_bo_hmi_ai.py` trên máy Thành dựng lại và che bí mật. Đừng sửa tay ở đây, sửa nguồn rồi chạy lại |

## Cài trên máy khác (Windows, Python 3.11, Claude Code)
```powershell
pip install mcp pillow numpy
powershell -ExecutionPolicy Bypass -File _AI\cai-dat.ps1
```
Script chép 2 skill vào `~/.claude/skills`, đặt biến `OTL_MCP_DPA` trỏ vào `_AI\mcp-dpa`, đăng ký MCP `dpa`. Mở phiên Claude Code mới là dùng được.

## Không có trong repo
- **Mật khẩu, PIN panel, bí mật khôi phục PIN**: đã che thành `<PIN>`, `<bí mật khôi phục PIN>`. Hỏi Thành.
- **Bản dựng giả lập** (`mcp-dpa/emu/builds`, ~385 MB, chứa số bí mật của máy): lệnh `emu_*` phải tự dựng lại bằng `emu/dia_compile.py` từ file `.dpa`.
- Đường dẫn trong các file test và `FW_DEFAULT` (`t_addr.py`, `t_lean.py`) là của máy Thành; truyền đường dẫn của mình khi gọi.

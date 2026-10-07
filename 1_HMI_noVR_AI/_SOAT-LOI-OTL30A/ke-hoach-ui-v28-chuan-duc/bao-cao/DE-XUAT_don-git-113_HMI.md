# Đề xuất dọn git repo 113_HMI (08/10/2026 đêm — việc 18, CHỜ DUYỆT, chưa chạy lệnh nào)

Hiện có **334 tệp chưa track** (~41 MB). Đều là sản phẩm phụ của 2 ngày thử xưởng 06–07/10 và mô phỏng. Không tệp nào là mã HMI phát hành —
bản phát hành `OTL-30A-AI-1007-v28-AP4I.dpa` và mã dựng `_script/ui_g4*.py` đã commit (`41e343a`, `2e880b4`).

## Đề nghị theo nhóm

| Nhóm | Tệp | Dung lượng | Là gì | Đề nghị |
|---|---|---|---|---|
| A | `thu-nghiem/AP4/thi_nghiem_b1…b7u.py`, `thi_nghiem_lua_emu.py`, `thi_nghiem_usb_emu.py`, `thu_me_ngan.py` | 10 tệp, nhỏ | Script dựng các bản thử xưởng T-B1…T-B7U, thử Lua / USB trên máy ảo | **Commit** — để dựng lại được đúng bản đã nạp panel |
| B | `thu-nghiem/rang-10me/rang10.py`, `rang10_i.py` | 2 tệp | Mô phỏng trọn hệ 10 mẻ (AP4G và AP4I) | **Commit** |
| C | `thu-nghiem/AP4/nap/*.dpa` + `*.dpa.v28.json` | 58 tệp, 26 MB | Bản thử để nạp panel (T-B1…T-B14, AP4G, AP4I) | **KHÔNG commit** (nhị phân, dựng lại được từ nhóm A + `ui_g4*.py`). Thêm `.gitignore`; ghi mã băm bản đã nạp panel vào `nap/README.md` |
| D | `thu-nghiem/AP4/nap/*.png` (15), `panel-B11/*.json` | nhỏ | Ảnh / số đo panel thật lúc nạp | **Commit** — bằng chứng thử trên máy thật |
| E | `thu-nghiem/AP4/panel-G/` | 112 tệp, 7,2 MB | Ảnh VNC panel thật ngày 07/10 (bíp, B6, đồ thị, mốc, zoom) + nhật ký | **Chuyển ảnh sang `F:\Kho-anh\10_Video\HMI-v28-panel\panel-G-0710\`** (quy tắc media), commit nhật ký + `README` trỏ đường dẫn |
| F | `thu-nghiem/AP4/style/` | 8 tệp, 2,9 MB | 3 bản thử T-B6U / T-B7U / T-LUA chạy 1 s + 2 `.bak` | **KHÔNG commit** `.dpa`; xoá 2 `.bak` (đã có `*.bak` trong `.gitignore` gốc nhưng thư mục này chưa áp — kiểm lại) |
| G | `thu-nghiem/rang-10me/2610xx-xxxx/` | 5 phiên, ~5 MB | Kết quả mô phỏng (log.csv, su-kien.txt, ket-qua.json, ảnh) | **Commit** `ket-qua*.json`, `su-kien.txt`, `log.csv`; ảnh để lại trên đĩa (thêm `rang-10me/*/*.png` vào `.gitignore`) |
| H | `thu-nghiem/rang-10me/*.log`, `AP4/panel-*/` nhật ký lúc chạy | nhỏ | Đầu ra tạm | Bỏ qua (`*.log` chưa có trong `.gitignore` của repo này) |
| I | `1_HMI_noVR_AI/Assets/261004_v28-kit/g-test-mat_65x57.png` | 1 tệp | Ảnh thử mặt nút, không bản nào dùng | **Hỏi chủ máy**: xoá hay giữ |

## Lệnh sẽ chạy khi được duyệt (KHÔNG `git add -A`)

```powershell
cd F:\Project\113_HMI
$k = '1_HMI_noVR_AI/_SOAT-LOI-OTL30A/ke-hoach-ui-v28-chuan-duc/thu-nghiem'
# .gitignore thêm (nhóm C, F, G, H):
#   $k/AP4/nap/*.dpa  ·  $k/AP4/nap/*.dpa.v28.json  ·  $k/AP4/style/*.dpa  ·  $k/rang-10me/*/*.png  ·  *.log
git add -- "$k/AP4/thi_nghiem_b*.py" "$k/AP4/thi_nghiem_lua_emu.py" "$k/AP4/thi_nghiem_usb_emu.py" "$k/AP4/thu_me_ngan.py"
git add -- "$k/rang-10me/rang10.py" "$k/rang-10me/rang10_i.py" "$k/AP4/nap/*.png" "$k/AP4/panel-B11"
git add -- "$k/rang-10me/*/ket-qua*.json" "$k/rang-10me/*/su-kien.txt" "$k/rang-10me/*/log.csv"
# nhóm E: chép ảnh panel-G sang Kho-anh, kiểm đủ số tệp + mã băm, rồi mới xoá bản trong repo
```

## Cần chủ máy trả lời

1. Duyệt cả bảng trên? (hoặc chỉ ra nhóm nào khác ý)
2. Nhóm I: xoá ảnh thử `g-test-mat_65x57.png`?

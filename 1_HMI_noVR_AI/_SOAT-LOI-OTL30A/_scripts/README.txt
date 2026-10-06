SOAT LOI HMI OTL-30A — cach tai lap bao cao
File nguon: F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1002-v23.dpa
Parser/lint: F:/Project/112_Quanly/mcp-dpa (t_lint.py, dpa_core.py)
Chay (PYTHONIOENCODING=utf-8, cwd = mcp-dpa):
  python gen_report.py    -> PHAN A (548) + bao_cao_loi.md goc
  python gen_report2.py   -> PHAN C (417) loi_pass2.json
  python append2.py       -> ghi PHAN C vao bao cao
  python gen_report3.py   -> PHAN D (229) loi_pass3.json
  python append3.py
  python gen_report4.py   -> PHAN E+F loi_pass4.json
  python append4.py
Anh man: dpa_render_all -> screens/ ; video: ffmpeg -f concat (DUONG DAN WINDOWS tuyet doi!)
LUU Y: "###"/"####" trong render KHONG phai loi (o chua co du lieu song).
       Mat khau VNC = 12345678 ; tai khoan HMI = ADMIN/ADMIN.

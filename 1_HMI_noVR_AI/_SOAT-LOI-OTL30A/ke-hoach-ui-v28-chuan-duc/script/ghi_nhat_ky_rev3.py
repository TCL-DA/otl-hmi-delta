# -*- coding: utf-8 -*-
"""Ghi phien 04/10/2026 + moc goc Rev 3 vao NHAT-KY.md (chi THEM dong). Tu tinh ma bam."""
import os, sys, json, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rev3_lib import Doc

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FW = 'F:/Project/100_OTL_06ALS - CMS - Cacao/include'
HMI = 'F:/Project/113_HMI/1_HMI_noVR_AI'


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


json.load(open(os.path.join(HS, 'trang-thai.json'), encoding='utf-8'))  # phai doc duoc

ho_so = ['00_HO-SO-CHUAN-BI.md', 'KE-HOACH-v28.md', 'SOAT-KE-HOACH-Rev2.md', 'PHU-LUC-A_phan-tich-giao-dien-Sang.md',
         'PHU-LUC-B_nang-luc-Delta-binary.md', 'PHU-LUC-C_che-do-rang-man-chung.md', 'PHU-LUC-D_y-kien-Codex.md', 'trang-thai.json']
doi = {'00_HO-SO-CHUAN-BI.md', 'KE-HOACH-v28.md', 'PHU-LUC-C_che-do-rang-man-chung.md', 'trang-thai.json'}
moi = {'SOAT-KE-HOACH-Rev2.md'}
fw = ['Modbus_Master.h', 'Program.h', 'AnalogConfig.h', 'Define.h', 'PC_Link.h', 'MachineStatus.h', 'Config.h', 'Preheat.h', 'IOConfig.h', 'PC_Link_Map.h']
fw_moi = {'MachineStatus.h', 'Config.h', 'Preheat.h', 'IOConfig.h', 'PC_Link_Map.h'}
sc = ['rev3_lib.py', 'sua_rev3_kehoach.py', 'sua_rev3_hoso_plc.py', 'sua_rev3_bo_sung.py', 'sua_rev3_bo_sung2.py', 'kiem_rev3.py', 'ghi_nhat_ky_rev3.py']

dong = ['| Đối tượng | Mã băm |', '|---|---|']
dong.append('| `OTL-30A-AI-1002-v26.dpa` | `%s` (không đổi) |' % h16(HMI + '/OTL-30A-AI-1002-v26.dpa'))
dong.append('| `OTL-30A-AI-1002-v27.dpa` | `%s` (không đổi) |' % h16(HMI + '/OTL-30A-AI-1002-v27.dpa'))
for f in ho_so:
    ghi = ' (mới ở Rev 3)' if f in moi else '' if f in doi else ' (không đổi)'
    dong.append('| `%s` | `%s`%s |' % (f, h16(os.path.join(HS, f)), ghi))
for f in fw:
    dong.append('| Firmware `include/%s` | `%s`%s |' % (f, h16(FW + '/' + f), ' (bổ sung vào mốc gốc ở Rev 3)' if f in fw_moi else ' (không đổi)'))
for f in sc:
    if f != 'ghi_nhat_ky_rev3.py':
        dong.append('| `script\\%s` | `%s` |' % (f, h16(os.path.join(HS, 'script', f))))
bang = '\n'.join(dong)

n = Doc(os.path.join(HS, 'NHAT-KY.md'))
n.chen_sau('| Bản hiện hành |', r'''| Bản hiện hành (04/10) | **Rev 3** (04/10 00:41) — đã soát lại theo chuẩn Đức; **20 quyết định D1–D20 đã chốt và được chủ máy duyệt**. Vẫn **chưa thi công**: mỗi gói chờ lệnh "làm <gói>". Xem mục "Phiên 04/10/2026" và "Mốc gốc (Rev 3)". |''')
n.chen_sau('| 2 | 23:48 |', r'''| 3 | 04/10 00:41 | Soát lại Rev 2: 26 điểm (5 nặng, 13 vừa, 8 nhẹ) — `SOAT-KE-HOACH-Rev2.md`. KE-HOACH: sửa R-MOD-01/04/06/07, R-SEM-06, R-COL-01/07, R-TXT-01/04, R-NAV-01/04, R-QA-03; thêm R-SEM-07, R-NAV-07, R-SAF-04, R-SAF-05, R-ALM-04, R-QA-05 (58 → 64 yêu cầu); lưới 5.4 mới (ô chạm 70 px, khe 14 px, dải trạng thái góc phải); gói AP0-P, FW-01, FW-02; mục 7.1 nối hồ sơ Codex 04; ma trận tương thích 7.2; P19–P24 + bảng truy vết 8.1; FMEA thêm cột AP và F13–F17; sổ quyết định D1–D20 đã chốt. Hồ sơ tổng hợp: L11–L13, TK2/TK3/TK6/TK10/TK11, KT8, AP0 15 thử nghiệm, AP0-P, AP0b thêm 6 việc, tiêu chí cổng. Phụ lục C: C.1–C.7. `trang-thai.json` rev 3. | Lệnh L11, L12, L13 |''')
n.chen_truoc('## Thi công — chưa bắt đầu', r'''## Phiên 04/10/2026 — quyết thay chủ máy, soát lại, lên Rev 3

Làm đúng quy trình Q5 cho chính bộ hồ sơ: soát xong 100 % → ghi biên bản → chủ máy duyệt và ra lệnh sửa → sửa một lượt bằng script → kiểm lại toàn bộ.

| Giờ | Lệnh / việc | Chi tiết | Kết quả | Bằng chứng |
|---|---|---|---|---|
| ~00:05 | **L11** "quyết giùm luôn đi, đọc lại kế hoạch 1 lần nữa đi xem có gì bất ổn ko, chuẩn đức" | Kiểm mã băm 8 file hồ sơ, v26, v27, 5 file firmware với mốc gốc Rev 2 | Khớp toàn bộ | Mốc gốc (Rev 2) |
| ~00:10 | Đọc lại hồ sơ | `KE-HOACH-v28.md` (521 dòng), `00_HO-SO-CHUAN-BI.md` (293 dòng), Phụ lục C; trích Phụ lục D; hồ sơ Codex 04 (§9, §10, §15–§19) | 26 điểm | `SOAT-KE-HOACH-Rev2.md` §2 |
| ~00:15 | Đối chiếu firmware (mức E2) | `Modbus_Master.h:14-82, 530-560, 663-679, 739-922`; `Program.h:467-490, 1840-1950, 2314-2358`; tìm `FA_SUC`, `START_BTN_R`, nhịp tim | S-02, S-03, S-05, S-06, S-07 | SOAT §2.1, §2.2 |
| ~00:20 | Tra nguồn chuẩn | VDI/VDE 3850 Blatt 3:2015 §6.2/§6.4/§6.5 + DIN EN ISO 9241-410:2012 (đọc bảng kiểm PDF); DIN EN 60204-1:2026-06; DIN EN ISO 13577-2 | S-01, S-10, S-19, S-23 | SOAT §6 |
| ~00:22 | UI/UX Pro Max `--domain ux`, `color`, `chart` | Skill khuyên ô chạm 44 px / khe 8 px (chuẩn điện thoại) → theo TK1, chuẩn máy thắng | Lấy 15 mm / 3 mm | SOAT §2 |
| ~00:25 | **L12** "tiếp đi" | Viết biên bản soát + sổ quyết định D1–D20, **trước khi sửa** hồ sơ | `SOAT-KE-HOACH-Rev2.md` | — |
| ~00:33 | **L13** "bắt tay vào sửa đi, duyệt" | Chủ máy duyệt biên bản và 20 quyết định; ra lệnh sửa **hồ sơ**. Không phải lệnh thi công gói nào (Q1) | Bắt đầu vòng sửa | — |
| 00:34–00:38 | Vòng sửa | Sao lưu Rev 2 vào `luu-tru\Rev2\` (mã băm khớp mốc gốc Rev 2). `sua_rev3_kehoach.py`: 50 phép sửa. `sua_rev3_hoso_plc.py`: 38 phép (00) + 16 phép (Phụ lục C). Mỗi phép sửa phải khớp đúng một vị trí | Rev 3 | `script\` |
| 00:39 | Kiểm lại lần 1 — `kiem_rev3.py` (28 mục) | 1 lỗi: P09 thiếu R-CUS-B7. Bộ kiểm còn cho thấy D13 "lùi về cỡ 40" trượt ngưỡng: cỡ 40 chỉ đạt 14,2′ ở 1,5 m | 2 điểm phải sửa — do chính vòng sửa đưa vào | — |
| 00:40–00:41 | Sửa bổ sung + kiểm lại | `sua_rev3_bo_sung.py` (7 phép), `sua_rev3_bo_sung2.py` (11 phép: chữ còn sót theo cách nói Rev 2) | **Đạt toàn bộ 28 mục** | `kiem_rev3.py` |

Không mở DIAScreen/HMIApp, không tạo bản dựng thử, không sửa firmware. v26, v27, HMIApp và 10 file firmware giữ nguyên mã băm.

**Việc Claude tự bắt lỗi mình trong phiên:** quyết định D13 ban đầu cho lùi BT về cỡ 40. Bộ kiểm tính góc nhìn cho thấy cỡ 40 không đạt 16′ ở 1,5 m, nên D13 đổi thành "không hạ BT; nới ô BT và hạ ET".

## Mốc gốc (Rev 3)

16 ký tự đầu của SHA-256. Tính bằng `script\ghi_nhat_ky_rev3.py`.

''' + bang + r'''

Tham chiếu ngoài (hồ sơ Codex 01–04, PDF phản hồi khách): như mốc gốc Rev 2; phiên này chỉ đọc thêm hồ sơ 04.

Bước B0 của mỗi phiên thi công so với **mốc gốc Rev 3**. Lệch là dừng.

---
''')
n.luu()
print(bang)

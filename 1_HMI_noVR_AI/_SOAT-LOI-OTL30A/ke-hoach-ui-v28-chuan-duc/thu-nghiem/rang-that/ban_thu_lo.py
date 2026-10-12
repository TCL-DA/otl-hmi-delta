# -*- coding: utf-8 -*-
"""09/10/2026 — bản THỬ cho bàn thử board + panel thật có lò ảo (lo_nhiet.py): = bản phát hành + bảng Modbus TCP rộng (AP4I)
+ 3 dòng cuối macro đồng hồ chép word board sang ô nội bộ để lò ảo biết relay gas / mẻ / làm nóng (mã trạng thái W40041 chỉ
mang mã 'thợ cần thấy' -> mã làm nóng không lên, không suy được relay):
  $870 = W40002 (relay gas, START_GAS_BTN) · $871 = W40001 (START) · $872 = W40040 (làm nóng)   [Z40 10/10: trước là $650..$652]
KHÔNG dùng làm bản phát hành.
    python ban_thu_lo.py <bản phát hành.dpa> <bản thử.dpa>"""
import os
import sys

sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/ke-hoach-ui-v28-chuan-duc/thu-nghiem/AP4')
import ui_kit_v28 as K  # noqa: E402
import ui_g3 as G3  # noqa: E402
import ban_thu_tcp_rong as TR  # noqa: E402

MACRO_LO = '''#ban thu lo ao (09/10): chep relay gas / START / lam nong cho may tinh doc qua TCP
$870 = {Link2}1@W40002
$871 = {Link2}1@W40001
$872 = {Link2}1@W40040
'''


def lam(src, out):
    kit = TR.tcp_rong(K.Kit28(src=src, kiem_nguon=False))
    import ui_ip_web as IPW              # Z52 (12/10): bảng TCP rộng của AP4I không phủ $1100 -> thêm lại dòng địa chỉ web
    IPW.them_dong_tcp(kit)
    n = G3.noi_cuoi_macro(kit, 'ClockMacro', MACRO_LO)
    o, h = kit.save(out)
    return o, h, n


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    print(lam(sys.argv[1], sys.argv[2]))

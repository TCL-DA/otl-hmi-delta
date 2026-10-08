# -*- coding: utf-8 -*-
"""08/10/2026 — bản THỬ của gói R0 với bảng Modbus TCP rộng của AP4I. R0 thu hẹp bảng (mạng không ghi $M) nên bộ thử HMIApp
không đặt được số liệu nền T3.NEN qua TCP (ngoại lệ 2, FC 16). Bản thử chỉ khác bản phát hành ở khối [Modbus_TCP_Server] — giao
diện giữ nguyên. KHÔNG nạp panel bản này.
    python ban_thu_tcp_rong.py <bản R0.dpa> <bản thử.dpa> [<gói json, vd R0cham>]"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
AP4I = 'F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1007-v28-AP4I.dpa'


def tcp_rong(kit):
    """Thay khối [Modbus_TCP_Server] của kit bằng khối của AP4I."""
    import ui_kit_v28 as K
    from ui_kit_v28 import W
    goc = K.Kit28(src=AP4I, kiem_nguon=False)
    goc.flush()
    kit.flush()
    a0, b0 = W._sec(goc.ini, 'Modbus_TCP_Server')
    a, b = W._sec(kit.ini, 'Modbus_TCP_Server')
    kit.ini = kit.ini[:a] + goc.ini[a0:b0] + kit.ini[b:]
    return kit


def lam(src, out, goi=None):
    import ui_kit_v28 as K
    kit = tcp_rong(K.Kit28(src=src, kiem_nguon=False))
    o, h = kit.save(out)
    if goi:
        json.dump({'ban': o, 'ghi_chu': 'bản thử TCP rộng của %s' % os.path.basename(src)},
                  open('%s/dung_%s.json' % (HERE, goi), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return o, h


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    print(lam(*sys.argv[1:4]))

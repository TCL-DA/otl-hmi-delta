# -*- coding: utf-8 -*-
"""09/10/2026 — chủ máy: "thực tế gas 100 % thì tầm 2 phút là nhiệt đạt khoảng 220 °C" (lồng rỗng, làm nóng từ nguội).
Mô hình lo_nhiet (= sim_core.cpp) khớp theo mẻ CÓ hạt; lồng rỗng chậm ~5 lần. Tìm hệ số F_RONG nhân công suất bếp khi lồng rỗng
sao cho: nguội 30 °C, gas 100 %, gió 20 % (firmware làm nóng PH_HEAT_AIR ≤ 20) -> BT 220 °C ở giây 120. In thêm vài kiểm chéo."""
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/ke-hoach-ui-v28-chuan-duc/thu-nghiem/rang-that')
import lo_nhiet as LN  # noqa: E402


def chay(f, gas, gio, giay, bt0=30.0, et0=None, vach0=None):
    LN.F_RONG = f
    lo = LN.Lo(bt0)
    lo.et = et0 if et0 is not None else bt0
    lo.wall = vach0 if vach0 is not None else bt0
    lo.relay, lo.flame = True, True
    ra = []
    for _ in range(giay):
        lo.buoc(1.0, gas, gio, 0, 0, 1)
        ra.append((lo.probe, lo.et, lo.wall))
    return ra, lo


lo_, hi = 1.0, 20.0
for _ in range(50):
    m = (lo_ + hi) / 2
    if chay(m, 100, 20, 120)[0][-1][0] < 220:
        lo_ = m
    else:
        hi = m
F = (lo_ + hi) / 2
print('F_RONG = %.3f' % F)
ra, _ = chay(F, 100, 20, 180)
for t in (30, 60, 90, 120, 150, 180):
    print('  gas 100 gió 20  t=%3d s  BT %5.1f  ET %5.1f  vách %5.1f' % (t, *ra[t - 1]))
ra, _ = chay(F, 40, 20, 300)
for t in (60, 120, 180, 240, 300):
    print('  gas  40 gió 20  t=%3d s  BT %5.1f  ET %5.1f  vách %5.1f' % (t, *ra[t - 1]))
# gas mồi -> nạp: BT 190 vách 180 sau làm nóng, gió 43, gas mồi 35 %
ra, _ = chay(F, 35, 43, 240, bt0=190, et0=195, vach0=185)
for t in (30, 60, 90, 120):
    print('  gas mồi 35 gió 43 từ 190  t=%3d s  BT %5.1f' % (t, ra[t - 1][0]))

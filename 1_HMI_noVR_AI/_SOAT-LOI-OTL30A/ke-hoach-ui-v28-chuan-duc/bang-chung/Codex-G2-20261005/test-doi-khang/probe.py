# -*- coding: utf-8 -*-
"""Probe độc lập cho review AP2/G2; không gọi GUI và không ghi vào hồ sơ."""

import contextlib
import io
import json
import sys

from PIL import Image, ImageDraw


SCRIPT_DIR = r"F:/Project/113_HMI/1_HMI_noVR_AI/_script"
sys.path.insert(0, SCRIPT_DIR)

import test_v28 as T  # noqa: E402
import ui_kit_v28 as K  # noqa: E402
from ui_kit_v28 import W  # noqa: E402


def probe_anh_trang():
    """Ảnh không có chữ phải làm phép kiểm coverage thất bại."""
    im = Image.new("RGB", (1024, 600), (255, 255, 255))
    ds = T.do_le(im, T.BAN["chay"], T.T90, 0)
    T.KQ.clear()
    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        thieu = T.kiem_le("PROBE_BLANK", ds, bat_buoc=True)
    return {
        "do_le_count": len(ds),
        "thieu_count": len(thieu),
        "kiem_result": list(T.KQ),
        "stdout": log.getvalue().strip(),
    }


def probe_muc_sat_vien():
    """So mực cách mép 1 px với đối chứng cách mép 7 px trên chip thật."""
    key = "90:1"
    hop = (738, 13, 902, 43)
    out = {"target_key": key, "target_hop": list(hop), "cases": {}}
    for ten, x0 in (("edge_margin_1", hop[0] + 1), ("control_margin_7", hop[0] + 7)):
        im = Image.new("RGB", (1024, 600), (255, 255, 255))
        ImageDraw.Draw(im).rectangle(
            (x0, hop[1] + 12, x0 + 3, hop[1] + 16), fill=(0, 0, 0)
        )
        ds = T.do_le(im, T.BAN["chay"], T.T90, 0)
        hit = [x for x in ds if x[0] == key]
        out["cases"][ten] = {"target_hit": hit, "all_count": len(ds)}
    return out


def probe_ngat_dong():
    """Chứng minh cận trên vượt rong_dong nhưng hàm vẫn nhận một dòng."""
    chu = "WWWWW"
    muc = 72
    avg = K.rong_chu(chu, 16, 0, 0, "chay", False)
    upper = K.rong_chu(chu, 16, 0, 0, "chay", True)
    dong = K.ngat_dong(chu, 16, 0, 80, "chay", 0, muc)
    return {
        "input": chu,
        "box_width": 80,
        "rong_dong_contract": muc,
        "avg_width": avg,
        "upper_width": upper,
        "ngat_dong_returned": dong,
        "accepted_despite_upper_gt_contract": upper > muc and dong == [chu],
    }


def probe_interlock_link():
    """Mô phỏng phần tử đã có InterLockVar nhưng InterLockLink đang tắt."""
    kit = K.Kit28()
    idx = kit.idx("2", "10")
    kit.op("set_prop", sid="2", index=idx, props={"InterLockLink": 0})
    kit.khoa("2", idx, "{Link2}1@B12")
    el = kit.el("2", idx)[0]
    return {
        key: W.getk(el, key)
        for key in (
            "InterLockLink",
            "InterLockVar",
            "InterLockLevel",
            "InterLockViewMode",
        )
    }


def main():
    ket_qua = {
        "pham_vi": "Chỉ đọc DPA, ảnh PIL trong RAM, không GUI, không ghi hồ sơ AP2",
        "blank_image_false_pass": probe_anh_trang(),
        "edge_ink_excluded": probe_muc_sat_vien(),
        "wrap_upper_bound_gap": probe_ngat_dong(),
        "interlock_link_not_reenabled": probe_interlock_link(),
    }
    print(json.dumps(ket_qua, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

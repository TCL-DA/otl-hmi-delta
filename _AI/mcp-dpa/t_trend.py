# -*- coding: utf-8 -*-
"""Nhóm ĐỒ THỊ LỊCH SỬ (Historical Trend Graph 9.1) — đọc/ghi kênh đường cong, lưới, ô thu phóng.

Luật đo trên DOP-110WS thật + HMIApp (07/10/2026, xem skill dopsoft-dpa -> references/do-thi-lich-su-9-1.md):
  * màu VẼ THẬT là CurveGradColor<n> (không phải CurveColor<n>) -> công cụ ghi cả CurveColor, CurveGradColor,
    CurveGradStopColor0<n>/1<n> cho chắc.
  * MemPos<n> = số word trong bản ghi của bộ ghi History (ReadVar + ReadMemLen), đếm từ 0.
  * XZoomInVar/XZoomOutVar/XZoomResetVar: bit, panel thật cần GIỮ bit >= 3 s; phóng theo bội số nguyên của khung gốc
    (khung gốc = SampleCycle x số mẫu ngang; 9 s -> 25,2 phút trên đồ thị rộng ~660 px).
  * HMIApp lấy mẫu nhanh hơn panel và bỏ qua DefScaleFactor -> đo khung thời gian chỉ tin được trên panel thật.
  * GridNumber = số vạch lưới ngang.
"""
from dpa_core import tool, optool, group, ini_of, S, I, O, A_I  # noqa: F401
import dpa_writer as dpw

group("do-thi")

KENH = 9
_ZOOM = ("XZoomInVar", "XZoomOutVar", "XZoomResetVar")


def _hex(v):
    try:
        n = int(v)
    except (TypeError, ValueError):
        return v
    return "#%02X%02X%02X" % (n & 255, (n >> 8) & 255, (n >> 16) & 255)


def _la_do_thi(e):
    return b"\r\nCurveEnable1=" in e or e.startswith(b"CurveEnable1=")


def _doc_do_thi(e):
    g = lambda k: dpw.getk(e, k)  # noqa: E731
    kenh = []
    for n in range(1, KENH + 1):
        if g("CurveEnable%d" % n) == "":
            break
        kenh.append({"kenh": n, "bat": g("CurveEnable%d" % n) == "1", "mempos": int(g("MemPos%d" % n) or 0),
                     "mau_ve": _hex(g("CurveGradColor%d" % n)), "mau_curvecolor": _hex(g("CurveColor%d" % n)),
                     "day": int(g("CurveWidth%d" % n) or 1),
                     "min": g("LineCurveMin%d" % n), "max": g("LineCurveMax%d" % n)})
    return {"parts_id": g("nPartsID"), "truc": [g("CurveMin"), g("CurveMax")], "luoi": g("GridNumber"),
            "mau_luoi": _hex(g("GridColor")), "vach_chia": [g("MainScale"), g("SubScale")],
            "def_scale_factor": g("DefScaleFactor"), "thu_phong": {k: g(k) or "None" for k in _ZOOM},
            "chung_thang": g("GlobeMinMax"), "kenh": kenh}


@tool("dpa_trend_get", "Đọc đồ thị lịch sử 9.1: từng kênh (bật, MemPos = word trong bản ghi History, MÀU VẼ THẬT = "
      "CurveGradColor, độ dày, min/max), lưới, vạch chia, ô thu phóng X, và bộ ghi History (chu kỳ, ReadVar, "
      "điều kiện ghi, ô xoá). Bỏ screen_id = quét mọi màn.", {"screen_id": I}, ["path"],
      example={"path": "{SRC}"})
def dpa_trend_get(path, screen_id=None):
    _head, ini = ini_of(path)
    sids = [str(screen_id)] if screen_id is not None else [s.decode() if isinstance(s, bytes) else str(s)
                                                            for s in dpw.screen_ids(ini)]
    out = []
    for sid in sids:
        for idx, (e, _sts) in enumerate(dpw.elements_of(ini, sid)):
            e = bytes(e)
            if _la_do_thi(e):
                out.append(dict(_doc_do_thi(e), man=int(sid), index=idx))
    his = {}
    try:
        a, b = dpw._sec(ini, "History")
        blk = ini[a:b]
        his = {"so_bo_ghi": dpw.getk(blk, "HistoryCount"), "xoa_chung": dpw.getk(blk, "HistoryClearVar"),
               "bo_ghi": []}
        for n in range(1, int(his["so_bo_ghi"] or 0) + 1):
            k = "%02d" % n
            his["bo_ghi"].append({"so": n, "doc": dpw.getk(blk, "ReadVar" + k), "so_word": dpw.getk(blk, "ReadMemLen" + k),
                                  "chu_ky_ms": dpw.getk(blk, "SampleCycle" + k),
                                  "dieu_kien": dpw.getk(blk, "InterlockVar" + k) if dpw.getk(blk, "EnableInterlock" + k) == "1"
                                  else "None", "o_xoa": dpw.getk(blk, "DataClearVar" + k),
                                  "noi_luu": dpw.getk(blk, "HoldPlace" + k)})
    except dpw.DpaWriteError:
        pass
    return {"do_thi": out, "history": his,
            "luu_y": "panel thật: điều khiển History bằng word/coil {Link2} KHÔNG chạy — chép sang ô $ bằng macro "
                     "đồng hồ; ô xoá từng bộ ghi phải là BIT ($n.0)."}


@optool("dpa_trend_set", "Sửa đồ thị lịch sử 9.1 (màn screen_id, phần tử parts_id): kenh=[{kenh, bat, mempos, mau "
        "'#RRGGBB', day, min, max}] — màu ghi đủ CurveColor + CurveGradColor (màu vẽ thật) + stop color; luoi = "
        "GridNumber; zoom_in/zoom_out/zoom_reset = ô BIT phóng/thu/về gốc (panel cần giữ >= 3 s).",
        {"screen_id": I, "parts_id": I, "kenh": {"type": "array", "items": O}, "luoi": I,
         "zoom_in": S, "zoom_out": S, "zoom_reset": S}, ["screen_id", "parts_id"],
        example={"path": "{SRC}", "screen_id": 2, "parts_id": 77, "kenh": [{"kenh": 6, "mau": "#1828D2", "day": 3}],
                 "luoi": 8, "out": "{TMP}/trend.dpa"})
def op_trend_set(ini, sid, parts_id, kenh=None, luoi=None, zoom_in=None, zoom_out=None, zoom_reset=None):
    sid = str(sid)
    items, sua = [], None
    for e, sts in dpw.elements_of(ini, sid):
        e, sts = bytes(e), [bytes(s) for s in sts]
        if dpw.getk(e, "nPartsID") == str(parts_id):
            if not _la_do_thi(e):
                raise dpw.DpaWriteError("màn %s phần tử %s không phải đồ thị lịch sử" % (sid, parts_id))
            for k in kenh or []:
                n = int(k["kenh"])
                if not 1 <= n <= KENH:
                    raise dpw.DpaWriteError("kenh %d ngoài 1..%d" % (n, KENH))
                if "bat" in k:
                    e = dpw.setk(e, "CurveEnable%d" % n, int(bool(k["bat"])))
                if "mempos" in k:
                    e = dpw.setk(e, "MemPos%d" % n, int(k["mempos"]))
                if "mau" in k:
                    c = dpw.color(k["mau"])
                    for key in ("CurveColor%d", "CurveGradColor%d", "CurveGradStopColor0%d", "CurveGradStopColor1%d"):
                        e = dpw.setk(e, key % n, c)
                if "day" in k:
                    e = dpw.setk(e, "CurveWidth%d" % n, int(k["day"]))
                for kk, key in (("min", "LineCurveMin%d"), ("max", "LineCurveMax%d")):
                    if kk in k:
                        e = dpw.setk(e, key % n, k[kk])
            if luoi is not None:
                e = dpw.setk(e, "GridNumber", int(luoi))
            for key, v in zip(_ZOOM, (zoom_in, zoom_out, zoom_reset)):
                if v is not None:
                    e = dpw.setk(e, key, v)
            sua = _doc_do_thi(e)
        items.append((e, sts))
    if sua is None:
        raise dpw.DpaWriteError("không thấy phần tử nPartsID=%s ở màn %s" % (parts_id, sid))
    return dpw._rebuild_screen(ini, sid, items), {"man": int(sid), "do_thi": sua}

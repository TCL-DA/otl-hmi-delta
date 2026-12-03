"""Nhóm KIỂM CHÍNH XÁC TỚI ĐIỂM ẢNH trên bản biên dịch (HMI.cin + HMI.IMG) — không chụp màn.

Nguyên lý (02/10/2026): chữ tĩnh của panel là ảnh 1 bit DIAScreen render sẵn trong HMI.IMG;
luật đặt ảnh vào khung đã hiệu chuẩn trên runtime thật (113/115 phần tử trùng từng điểm ảnh).
Xem skill dopsoft-dpa -> references/mo-phong-hmiapp.md.
"""
import hashlib
import json
import os
import sys

from dpa_core import tool, group, S, I, B

HERE = os.path.dirname(os.path.abspath(__file__))
EMU = os.path.join(HERE, "emu")
BUILDS = os.path.join(EMU, "builds")
if EMU not in sys.path:
    sys.path.insert(0, EMU)

group("chinh-xac")

BUILD = {"type": "string", "description": "Thư mục bản biên dịch (có HMI.cin, HMI.IMG) — từ dpa_build"}


def _sha(path):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_dir_for(path):
    return os.path.join(BUILDS, os.path.splitext(os.path.basename(path))[0])


def build_fresh(path):
    """Bản biên dịch còn khớp file .dpa (so SHA1 lưu trong stamp.json)?"""
    d = build_dir_for(path)
    st = os.path.join(d, "stamp.json")
    if not os.path.exists(os.path.join(d, "HMI.cin")) or not os.path.exists(st):
        return None
    try:
        if json.load(open(st, encoding="utf-8")).get("sha1") == _sha(path):
            return d
    except Exception:  # noqa: BLE001
        pass
    return None


@tool("dpa_build", "BIÊN DỊCH file .dpa bằng chính DIAScreen 1.8 (gửi WM_COMMAND ID_COMPILE, không bấm "
      "phím/chuột) -> thư mục bản biên dịch HMI.cin/HMI.IMG dùng cho dpa_exact_* và emu_*. Mất 3-5 phút "
      "(DIAScreen nạp file 10 MB). Có sẵn bản khớp SHA1 thì trả ngay. LUẬT: chỉ 1 DIAScreen — đang mở thì từ chối.",
      {"force": B}, ["path"], readonly=False)
def dpa_build(path, force=False):
    import dia_compile
    path = os.path.abspath(path)
    if not force:
        d = build_fresh(path)
        if d:
            return {"build": d, "cache": True}
    # Kiểm cấu trúc TRƯỚC khi mở DIAScreen (mili giây so với ~30 s): các dạng lỗi này làm DIAScreen
    # báo thiếu kho ảnh rồi sập ngẫu nhiên khi đóng (đo 03/10/2026) — không biên dịch file hỏng.
    import dpa_writer
    errs = dpa_writer.structure_errors(dpa_writer.decode(path)[1])
    if errs:
        return {"build": None, "loi_cau_truc": errs[:8],
                "goi_y": "sửa file rồi biên dịch lại; xem references/so-loi-va-luat-toc-do.md mục A"}
    d = build_dir_for(path)
    logs = []
    try:
        dia_compile.compile_dpa(path, d, log=logs.append)
    except dia_compile.CompileError as e:
        # 07/10/2026: lỗi biên dịch không bật hộp thoại — trước đây chờ 420 s rồi để DIAScreen mở chặn lần sau
        return {"build": None, "loi_bien_dich": e.errors[:10], "output_cuoi": e.rows[-12:], "anh": e.png,
                "log": logs[-6:], "goi_y": "đọc dòng lỗi; ID trong '(ID:n)' thường là số bộ ghi/số mục bị sai"}
    json.dump({"dpa": path, "sha1": _sha(path)}, open(os.path.join(d, "stamp.json"), "w", encoding="utf-8"))
    return {"build": d, "cache": False, "log": logs[-6:], "sap_khi_dong": dia_compile.LAST["sap"],
            "canh_bao_kho_anh": dia_compile.LAST["canh_bao_kho_anh"]}


@tool("dpa_nap_panel_mang", "NẠP .dpa XUỐNG PANEL THẬT QUA DÂY MẠNG (DIAScreen 1.8, một lệnh ~1-2 phút, không chuột/phím): "
      "kiểm DOPSoft.ini sạch -> mở BẢN SAO -> chọn Ethernet (Environment) -> Download -> dò panel trong 'HMI Selection' (Qt, "
      "UI Automation) -> Start transfer -> chờ panel khởi động lại -> đóng DIAScreen không lưu. ⛔ CHỈ khi chủ máy BẢO nạp: "
      "nạp thật phải truyền xac_nhan='NAP'; không có thì chạy THỬ (dò thấy panel rồi Close). ⛔ KHÔNG BAO GIỜ sửa tay DOPSoft.ini "
      "(14/10/2026: làm hỏng cả DIAScreen, mọi biên dịch báo 'file (CIN) access error').",
      {"ip": S, "xac_nhan": S}, ["path"], readonly=False)
def dpa_nap_panel_mang(path, ip="169.254.116.153", xac_nhan=None):
    import dia_download
    logs = []
    try:
        kq = dia_download.nap_mang(os.path.abspath(path), ip, thu=(xac_nhan != "NAP"), log=logs.append)
    except dia_download.LoiNap as e:
        return {"nap": False, "loi": str(e), "log": logs[-10:]}
    kq["log"] = logs[-10:]
    return kq


def _resolve(build=None, path=None):
    if build:
        return build
    if path:
        d = build_fresh(path)
        if d:
            return d
        raise ValueError("chưa có bản biên dịch khớp %s — gọi dpa_build trước" % os.path.basename(path))
    raise ValueError("cần 'build' hoặc 'path'")


@tool("dpa_exact_lint", "KIỂM CHÍNH XÁC ĐIỂM ẢNH trên bản biên dịch — không cần chụp màn. Mã: X1 chữ tràn khung · "
      "X2 chữ ra ngoài màn · X3 chữ đè chữ (giao mực thật, có cờ loại trừ ẩn/hiện) · X4 chữ đè nút/ô · "
      "X5 tương phản thấp với NỀN THẬT dưới chữ (đúng thứ tự vẽ: mặt nút Style≠3, ảnh tại PictureCoord) · "
      "X6 vùng bấm nhỏ · X7 cùng địa chỉ hiện ĐỘ LỚN khác nhau (GainValue/10^DotNum) · X8 số dài nhất tràn ô · "
      "X9 số đè chữ · X10 chữ đè lên nét icon. Kiểm cả chữ vẽ lúc chạy (UseBMPText=0, ±2 px). "
      "Truyền 'build' hoặc 'path' (.dpa đã dpa_build).",
      {"build": BUILD, "path": S, "screens": {"type": "array", "items": {"type": "integer"}}, "lang": I,
       "codes": {"type": "array", "items": {"type": "string"}}, "limit": I,
       "value_ranges": {"type": "object", "description": "Dải THẬT từng thanh ghi (đơn vị thô) cho X8/X9, vd "
                        "{\"W40086\": [-1000, 1000], \"W40084\": [-50, 9999]} — thay cho số 8 dài nhất theo IntNum"}},
      [])
def dpa_exact_lint(build=None, path=None, screens=None, lang=0, codes=None, limit=300, value_ranges=None):
    from dpa_exact import Build
    d = _resolve(build, path)
    stamp = os.path.join(d, "stamp.json")
    dpa = path or (json.load(open(stamp, encoding="utf-8")).get("dpa") if os.path.exists(stamp) else None)
    r = Build(d, dpa).lint(screens=screens, lang=lang, value_ranges=value_ranges)
    if codes:
        r["loi"] = [x for x in r["loi"] if any(x["code"].startswith(c) for c in codes)]
    r["loi_tong"] = len(r["loi"])
    r["loi"] = r["loi"][:limit]
    return r


@tool("dpa_exact_texts", "Mọi chữ tĩnh của 1 màn với toạ độ TUYỆT ĐỐI trên panel: khung phần tử, khung MỰC thật "
      "(đúng từng điểm ảnh runtime vẽ), màu chữ, nền thật dưới chữ, tỉ lệ tương phản.",
      {"build": BUILD, "path": S, "screen_id": I, "lang": I}, ["screen_id"])
def dpa_exact_texts(screen_id, build=None, path=None, lang=0):
    from dpa_exact import Build, contrast
    d = _resolve(build, path)
    stamp = os.path.join(d, "stamp.json")
    dpa = path or (json.load(open(stamp, encoding="utf-8")).get("dpa") if os.path.exists(stamp) else None)
    b = Build(d, dpa)
    out = []
    for t in b.texts(int(screen_id), lang):
        bg = b.under_color(int(screen_id), t["index"], t["ink"])
        out.append({"index": t["index"], "state": t["state"], "text": b.label(int(screen_id), t["index"], lang),
                    "box": t["box"], "ink": t["ink"], "mau_chu": "#%02X%02X%02X" % t["color"],
                    "nen": "#%02X%02X%02X" % bg, "tuong_phan": round(contrast(t["color"], bg), 2),
                    "an_hien": t["visible"]})
    return {"screen": screen_id, "origin": b.origin(int(screen_id)), "texts": out}


@tool("dpa_exact_render", "Vẽ lại ĐÚNG lớp chữ tĩnh của 1 màn (ảnh mực thật từ HMI.IMG) — để người xem; "
      "AI không cần ảnh này để kiểm (dùng dpa_exact_lint).",
      {"build": BUILD, "path": S, "screen_id": I, "out_png": S, "lang": I}, ["screen_id", "out_png"])
def dpa_exact_render(screen_id, out_png, build=None, path=None, lang=0):
    from dpa_exact import Build, render_texts
    b = Build(_resolve(build, path))
    render_texts(b, int(screen_id), lang, out_png)
    return {"png": out_png}


@tool("dpa_cin_info", "Đọc bản biên dịch: số màn/phần tử, màn mặc định, KHỐI ĐIỀU KHIỂN (CtrlScreenVar = ghi số màn "
      "để đổi màn; ReadStatusVar), bảng ánh xạ Modbus Server COM/TCP.", {"build": BUILD, "path": S}, [])
def dpa_cin_info(build=None, path=None):
    import dpa_cin as C
    m = C.load_cin(os.path.join(_resolve(build, path), "HMI.cin"))
    app = m["app"]
    ctrl = {k: C.decode_addr(v) for k, v in app.items() if k.startswith(("Ctrl", "ReadStatus")) and "Var" in k}
    return {"so_man": len(m["screens"]), "so_phan_tu": sum(len(s["elements"]) for s in m["screens"].values()),
            "man_mac_dinh": app.get("DefaultScreen"), "khoi_dieu_khien": ctrl,
            "modbus_com_server": m["sections"].get("Modbus_COM_Server", {}),
            "modbus_tcp_server": m["sections"].get("Modbus_TCP_Server", {}),
            "man": {sid: {"ten": s["name"], "phan_tu": len(s["elements"]),
                          "phu": s["props"].get("IsSubScreen") == "1"} for sid, s in sorted(m["screens"].items())}}

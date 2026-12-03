"""Nhóm BỘ MÔ PHỎNG HMI THẬT (HMIApp.exe của DIAScreen) + BOARD ẢO chạy firmware thật.

Một phiên sống trong suốt đời MCP server: emu_start -> emu_screen / emu_tap / emu_read / emu_write
-> emu_stop. Toàn quyền thao tác (chủ máy cho phép 02/10/2026) nhưng chỉ PostMessage vào đúng cửa sổ
bộ mô phỏng, không phím/chuột hệ thống. Xem skill dopsoft-dpa -> references/mo-phong-hmiapp.md.
"""
import ctypes
import ctypes.wintypes as wt
import os
import re
import sys
import time

from dpa_core import tool, group, S, I, B

HERE = os.path.dirname(os.path.abspath(__file__))
EMU = os.path.join(HERE, "emu")
if EMU not in sys.path:
    sys.path.insert(0, EMU)

group("mo-phong")

_S = {"emu": None, "sys": None, "link": None, "tcp": None, "build": None, "ctrl_screen": None}


def _need():
    e = _S["emu"]
    if not e or not e.alive():
        raise RuntimeError("bộ mô phỏng chưa chạy — gọi emu_start")
    return e


def _link():
    from otl_emu import LinkClient
    if _S["link"] is None:
        _S["link"] = LinkClient().open()
    return _S["link"]


def _tcp():
    from otl_emu import TcpMaster
    if _S["tcp"] is None:
        _S["tcp"] = TcpMaster()
    return _S["tcp"]


def _parse(addr):
    """'W40061' | '{Link2}1@W40061' | 'B6' | '$M52' | '$10' -> (loai, so)."""
    a = addr.strip().split("@")[-1].upper()
    m = re.fullmatch(r"W(\d+)", a)
    if m:
        return "W", int(m.group(1))
    m = re.fullmatch(r"B(\d+)", a)
    if m:
        return "B", int(m.group(1))
    m = re.fullmatch(r"\$M(\d+)", a)
    if m:
        return "M", int(m.group(1))
    m = re.fullmatch(r"\$(\d+)", a)
    if m:
        return "$", int(m.group(1))
    raise ValueError("địa chỉ không hiểu: %s (dùng W40061, B6, $M52, $10)" % addr)


@tool("emu_start", "BẬT bộ mô phỏng HMI THẬT (HMIApp.exe Delta) với 1 bản biên dịch (từ dpa_build). "
      "firmware=true: chạy kèm BOARD ẢO (firmware src/main.cpp biên dịch cho PC) nối vào HMI như board STM32. "
      "$M NHỚ QUA CÁC LẦN TẮT/BẬT như panel thật (emu/state/<máy>/MM.db, máy = tên bản dịch bỏ -vNN). "
      "m_profile: 'auto' (mặc định) chỉ nạp bộ $M giả định 30 kg khi máy chưa có $M đã nhớ; true = ép nạp đè; "
      "false = không nạp. fresh_state=true: xoá $M đã nhớ (panel mới). state: khoá máy tự đặt. "
      "dang_nhap=<PIN> (vd <PIN> chủ xưởng / <PIN> công nhân của OTL v28): chờ HMI lên rồi ghi PIN vào o_dang_nhap "
      "(mặc định $955) — bản v28 mở lên là MÀN KHOÁ, chưa đăng nhập thì mọi cú chạm / bài thử web trúng màn khoá.",
      {"build": S, "path": S, "firmware": B, "m_profile": {"type": ["boolean", "string"]}, "fresh_state": B,
       "state": S, "dang_nhap": I, "o_dang_nhap": S, "cho_s": I}, [], readonly=False)
def emu_start(build=None, path=None, firmware=False, m_profile="auto", fresh_state=False, state=None,
              dang_nhap=None, o_dang_nhap="$955", cho_s=None):
    import t_exact
    from otl_emu import Emu
    import run_system
    emu_stop()
    d = t_exact._resolve(build, path)
    st = state or True
    if firmware:
        s = run_system.System(d)
        s.start(m_profile=m_profile, state=st, fresh_state=fresh_state)
        _S["sys"], _S["emu"] = s, s.emu
    else:
        os.environ.setdefault("OTL_EMU_START_DELAY_MS", "0")
        e = Emu()
        e.prepare(d, model="DOP-110WS", state=st, fresh_state=fresh_state)
        e.start()
        _S["emu"] = e
        if m_profile == "auto":
            m_profile = not e.state_restored
        if m_profile:
            run_system.System._wait_tcp()
            run_system.System(d).load_m(m_profile if isinstance(m_profile, str) else None)
    _S["build"] = d
    import dpa_cin as C
    m = C.load_cin(os.path.join(d, "HMI.cin"))
    _S["ctrl_screen"] = C.decode_addr(m["app"].get("CtrlScreenVar", ""))
    e = _S["emu"]
    ra = {"tieu_de": e.title, "pid": e.proc.pid, "build": d, "firmware": bool(firmware),
          "doi_man_qua": _S["ctrl_screen"], "may": e.state_key,
          "M_da_nho": "khôi phục" if e.state_restored else "mới (nạp bộ giả định)" if m_profile else "mới"}
    if dang_nhap is not None:
        # 12/10/2026: quên đăng nhập sau emu_start làm bài soi web B9 hỏng oan (bấm trúng màn khoá) -> làm luôn ở đây
        time.sleep(float(cho_s) if cho_s is not None else (20.0 if firmware else 8.0))
        emu_write(o_dang_nhap or "$955", [int(dang_nhap)])
        time.sleep(4.0)
        ra["dang_nhap"] = {"o": o_dang_nhap or "$955", "pin": int(dang_nhap)}
    else:
        ra["nho"] = "bản có màn khoá PIN (OTL v28): đăng nhập bằng emu_write $955 = <PIN> hoặc truyền dang_nhap"
    return ra


@tool("emu_state", "BỘ NHỚ GIỮ ĐIỆN ($M) của bộ mô phỏng: action='show' (xem $M đã nhớ của máy), 'save' (cất ngay "
      "khi đang chạy), 'reset' (xoá — lần bật sau như panel mới), 'list' (các máy đã nhớ). "
      "Mặc định máy của phiên đang chạy; truyền 'state' (vd 'OTL-30A-AI-1002') để chọn máy khác.",
      {"action": S, "state": S, "addr": {"type": "array", "items": I}}, [], readonly=False)
def emu_state(action="show", state=None, addr=None):
    import otl_emu as E
    e = _S["emu"]
    key = state or (e.state_key if e else None)
    if action == "list":
        out = {}
        if os.path.isdir(E.STATE_DIR):
            for k in sorted(os.listdir(E.STATE_DIR)):
                p = os.path.join(E.STATE_DIR, k, "MM.db")
                if os.path.exists(p):
                    out[k] = {"so_o_M": len(E.read_mm(p)), "sua_luc": time.strftime(
                        "%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(p)))}
        return {"may": out}
    if not key:
        raise ValueError("chưa có máy — truyền 'state' hoặc emu_start trước")
    p = os.path.join(E.STATE_DIR, key, "MM.db")
    if action == "save":
        if not (e and e.state_key == key):
            raise ValueError("chỉ cất được máy của phiên đang chạy")
        return e.save_state()
    if action == "reset":
        if e and e.alive() and e.state_key == key:
            raise ValueError("đang chạy máy này — emu_stop trước rồi reset (hoặc emu_start fresh_state=true)")
        existed = os.path.exists(p)
        if existed:
            os.remove(p)
        # huỷ cả dấu phiên cũ trong work — không thì lần bật sau _rescue_previous() chép MM.db cũ về lại
        mark = os.path.join(E.WORK, E.STATE_MARK)
        if os.path.exists(mark) and open(mark, encoding="utf-8").read().strip() == key:
            os.remove(mark)
            mm = os.path.join(E.WORK, "MM.db")
            if os.path.exists(mm):
                os.remove(mm)
        return {"may": key, "da_xoa": existed}
    vals = E.read_mm(os.path.join(e.work, "MM.db") if (e and e.alive() and e.state_key == key) else p)
    if addr:
        vals = {k: vals.get(int(k)) for k in addr}
    return {"may": key, "nguon": "đang chạy" if (e and e.alive() and e.state_key == key) else "đã nhớ",
            "so_o_M": len(vals), "M": {"$M%d" % k: v for k, v in sorted(vals.items())}}


@tool("emu_stop", "TẮT bộ mô phỏng (và board ảo nếu có).", {}, [], readonly=False)
def emu_stop():
    for k in ("link", "tcp"):
        try:
            if _S[k]:
                _S[k].close()
        except Exception:  # noqa: BLE001
            pass
        _S[k] = None
    if _S["sys"]:
        _S["sys"].stop()
    elif _S["emu"]:
        _S["emu"].stop()
    _S["sys"] = _S["emu"] = None
    return {"ok": True}


@tool("emu_status", "Trạng thái phiên mô phỏng + board ảo (nhiệt BT/ET, gas, gió, relay, hạt trong lồng...).", {}, [])
def emu_status():
    e = _S["emu"]
    out = {"hmi_song": bool(e and e.alive()), "build": _S["build"]}
    if e and e.alive():
        out["tieu_de"] = e.title
    if _S["sys"]:
        out["firmware_song"] = _S["sys"].fw.poll() is None
        try:
            out["board"] = fw_cmd("status")
        except Exception as exc:  # noqa: BLE001
            out["board_loi"] = str(exc)
        out["log_cuoi"] = _S["sys"].tail(12)
    return out


@tool("emu_screen", "ĐỔI MÀN trên bộ mô phỏng bằng khối điều khiển của project (ghi CtrlScreenVar, OTL-30A = W40050) "
      "— không cần bấm điều hướng.", {"screen_id": I}, ["screen_id"], readonly=False)
def emu_screen(screen_id):
    _need()
    t, n = _parse(_S["ctrl_screen"] or "W40050")
    _link().write_words(n, [int(screen_id)])
    time.sleep(1.2)
    return {"da_ghi": "%s=%d" % (_S["ctrl_screen"], int(screen_id))}


@tool("emu_tap", "CHẠM màn bộ mô phỏng tại (x, y) theo toạ độ panel 1024x600; hold_ms để giữ (nút giữ-1-giây).",
      {"x": I, "y": I, "hold_ms": I}, ["x", "y"], readonly=False)
def emu_tap(x, y, hold_ms=80):
    e = _need()
    e.tap(int(x), int(y), hold=max(20, int(hold_ms)) / 1000.0)
    time.sleep(0.5)
    return {"ok": True}


@tool("emu_shot", "CHỤP màn bộ mô phỏng ra PNG (1024x600) — để người xem/đối chiếu; AI kiểm bố cục bằng dpa_exact_lint.",
      {"out_png": S}, ["out_png"])
def emu_shot(out_png, cho_ve=True, lan=6):
    """Chụp màn HMIApp. 06/11/2026 (máy mới): PrintWindow hay trả về TỜ TRẮNG khi cửa sổ chưa vẽ xong —
    bài soi điểm ảnh ăn tờ trắng rồi kết luận sai (LO113: S2 'còn chấm trắng', G1 'mất chữ gợi ý').
    Nay chụp lại tới khi ảnh KHÔNG còn trắng trơn (tối đa `lan` lượt, mỗi lượt cách 0,4 s — giữ ngắn để không xê dịch
    nhịp của bài đo pha chớp)."""
    e = _need()
    for i in range(lan if cho_ve else 1):
        e.shot(out_png)
        if not cho_ve:
            break
        try:
            from PIL import Image
            with Image.open(out_png) as im:
                dai = im.convert("L").getextrema()
            if dai[0] < 240:                      # có điểm tối -> cửa sổ đã vẽ
                return {"png": out_png, "lan": i + 1}
        except Exception:
            return {"png": out_png, "lan": i + 1}
        time.sleep(0.4)
    return {"png": out_png, "lan": lan, "canh_bao": "anh van trang tron"}


@tool("emu_lint_chu", "SOI TƯƠNG PHẢN CHỮ TRÊN MÀN ĐANG CHẠY (đo điểm ảnh thật của HMIApp, không cần xem ảnh): với mỗi phần tử có "
      "chữ / số của màn screen_id (PHẢI là màn đang hiện), đo màu nền và màu lõi của nét chữ trong hộp phần tử, báo chỗ "
      "tương phản < min_ratio (mặc định 3,0). Bắt loại lỗi 'chữ tối trên MẶT ẢNH đỏ / tối' (12/10/2026: 'Gas shuts off', mã "
      "cảnh báo '414' lọt 4 bản dựng) mà dpa_lint_contrast không thấy vì nó so khoá màu, không phải ảnh. Phần tử đang ẩn "
      "(bit VisibleVar thật) được bỏ. out_png: tờ ghép các hộp yếu phóng 3× — chỉ mở khi có hộp bị báo. "
      "Chạy ở MỖI TRẠNG THÁI đáng kể: rảnh, đang có mẻ, có cảnh báo chờ xác nhận, công nhân / chủ xưởng.",
      {"screen_id": I, "min_ratio": {"type": "number"}, "out_png": S}, ["screen_id"])
def emu_lint_chu(screen_id, min_ratio=3.0, out_png=None):
    import json
    import tempfile
    import soi_chu
    e = _need()
    stamp = os.path.join(_S["build"] or "", "stamp.json")
    dpa = json.load(open(stamp, encoding="utf-8")).get("dpa") if os.path.exists(stamp) else None
    if not dpa or not os.path.exists(dpa):
        raise RuntimeError("bản dựng không ghi đường dẫn .dpa (stamp.json) — chạy: python emu/soi_chu.py <ảnh> <file.dpa> <màn>")
    png = os.path.join(tempfile.gettempdir(), "emu_lint_chu_%d.png" % os.getpid())
    e.shot(png)

    def doc_bit(dia_chi):
        a = dia_chi.strip().split("@")[-1].upper()
        m = re.fullmatch(r"\$(\d+)\.(\d+)", a)
        if m:
            return (_tcp().read_holding(int(m.group(1)), 1)[0] >> int(m.group(2))) & 1
        m = re.fullmatch(r"B(\d+)", a)
        if m:
            return int(_link().read_bits(int(m.group(1)), 1)[0])
        raise ValueError(dia_chi)

    return soi_chu.soi(png, dpa, int(screen_id), float(min_ratio), out_png, doc_bit)


@tool("emu_read", "ĐỌC bộ nhớ HMI đang chạy: W4xxxx/Bn của {Link2} (vùng board ghi), $Mn (cài đặt), $n.",
      {"addr": S, "count": I}, ["addr"])
def emu_read(addr, count=1):
    _need()
    t, n = _parse(addr)
    count = max(1, int(count))
    if t == "W":
        v = _link().read_words(n, count)
    elif t == "B":
        v = _link().read_bits(n, count)
    elif t == "M":
        v = [x - 65536 if x > 32767 else x for x in _tcp().read_M(n, count)]
    else:
        v = _tcp().read_holding(n, count)
    return {"addr": addr, "values": v}


@tool("emu_write", "GHI bộ nhớ HMI đang chạy (giả lập board/người vận hành): W4xxxx, Bn, $Mn, $n.",
      {"addr": S, "values": {"type": "array", "items": {"type": "integer"}}}, ["addr", "values"], readonly=False)
def emu_write(addr, values):
    _need()
    t, n = _parse(addr)
    vals = [int(v) for v in values]
    if t == "W":
        _link().write_words(n, vals)
    elif t == "B":
        _link().write_bits(n, vals)
    elif t == "M":
        _tcp().write_M(n, vals)
    else:
        _tcp().write_registers(n, vals)
    return {"addr": addr, "da_ghi": vals}


@tool("emu_probe_interlock", "ĐO CHIỀU KHOÁ liên động trên runtime thật: đặt từng bit B, xem biển cấm hiện khi bit=0 hay "
      "bit=1 (màn 2 và 1). Tự bật/tắt bộ mô phỏng riêng — phiên emu đang mở sẽ bị tắt.",
      {"build": S, "path": S}, ["path"], readonly=False)
def emu_probe_interlock(path, build=None):
    import t_exact
    import probe_interlock
    emu_stop()
    d = t_exact._resolve(build, path)
    return probe_interlock.probe(path, d, verbose=False)


def fw_cmd(cmd):
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateFileW.restype = wt.HANDLE
    h = k32.CreateFileW(r"\\.\pipe\otl_fw_sim", 0xC0000000, 0, None, 3, 0, None)
    if not h or h == wt.HANDLE(-1).value:
        raise RuntimeError("board ảo chưa chạy (emu_start firmware=true)")
    mode = wt.DWORD(2)
    k32.SetNamedPipeHandleState(h, ctypes.byref(mode), None, None)
    n = wt.DWORD()
    b = cmd.encode()
    k32.WriteFile(h, b, len(b), ctypes.byref(n), None)
    buf = ctypes.create_string_buffer(4096)
    k32.ReadFile(h, buf, 4096, ctypes.byref(n), None)
    k32.CloseHandle(h)
    import json
    return json.loads(buf.raw[:n.value].decode("utf-8", "replace"))


@tool("emu_board", "Điều khiển BOARD ẢO (mô hình máy): lệnh 'status' hoặc 'set <khoa> <so>' với khoa: amb, et, bt, "
      "drum_wall, hopper_kg, beans_kg, flame_fault, bt_fault, et_fault.", {"cmd": S}, ["cmd"], readonly=False)
def emu_board(cmd):
    return fw_cmd(cmd)

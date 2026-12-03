"""Nhom SOAT LOI (chi doc) - tim cho sai/xau/nguy hiem trong project HMI."""
import re

import dpa_parser as dpa
import dpa_writer as dpw
from dpa_core import (tool, group, model, slim, addr_values, macro_blocks, ini_of,
                      contrast, addr_key, _int, I, S, O, A_S, B)

group("soat-loi")
EX = {"path": "{SRC}"}
INTERACTIVE = {"1", "2", "5", "6"}


def _hits(rows, limit=80):
    return {"count": len(rows), "items": rows[:limit]}


@tool("dpa_lint_offscreen", "Doi tuong nam ngoai (hoac tran) khung man hinh.",
      example=EX)
def lint_offscreen(path):
    m = model(path)
    W, H = m["panel"]
    return _hits([slim(r) for r in m["elements"]
                  if r["x"] < 0 or r["y"] < 0 or r["x"] + r["w"] > W or r["y"] + r["h"] > H])


@tool("dpa_lint_overlap", "Cap doi tuong TUONG TAC (nut/den/so/o nhap) de len nhau "
      "tren cung man - de bam nham.", example=EX)
def lint_overlap(path):
    m = model(path)
    out = []
    by = {}
    for r in m["elements"]:
        if r["type"] in INTERACTIVE:
            by.setdefault(r["screen"], []).append(r)
    for sid, rs in by.items():
        for i in range(len(rs)):
            a = rs[i]
            for b in rs[i + 1:]:
                ox = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"])
                oy = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"])
                if ox > 2 and oy > 2:
                    out.append({"screen": sid, "a": a["index"], "b": b["index"],
                                "a_kind": a["kind"], "b_kind": b["kind"],
                                "overlap_px": ox * oy})
    return _hits(sorted(out, key=lambda r: -r["overlap_px"]))


@tool("dpa_lint_touch_size", "Nut/o nhap nho hon kich thuoc bam bang gang tay "
      "(mac dinh 136x76 theo chuan OTL man 10 inch).",
      {"min_w": I, "min_h": I}, example=EX)
def lint_touch_size(path, min_w=136, min_h=76):
    m = model(path)
    return _hits([dict(slim(r), need="%dx%d" % (min_w, min_h)) for r in m["elements"]
                  if r["type"] in ("1", "6") and (r["w"] < min_w or r["h"] < min_h)])


_FONT_CACHE = {}


def be_ngang(txt, size, bold=0):
    """Be ngang THAT cua chuoi, do bang chinh font Arial cua may.

    Truoc day uoc bang len(txt) * size * 0.55. Cong thuc do uoc QUA TAY, nhat la
    voi tieng Viet co dau va voi chu hep (dau ':', so): do tren OTL-30A no bao
    46 cho tran khung ma do bang font that thi chi 14 cho tran - 32 bao oan.
    Khong co Pillow thi quay ve cong thuc cu.
    """
    key = (int(size), int(bold))
    if key not in _FONT_CACHE:
        try:
            from PIL import ImageFont
            _FONT_CACHE[key] = ImageFont.truetype(
                r"C:\Windows\Fonts\%s.ttf" % ("arialbd" if bold else "arial"),
                max(8, int(size)))
        except Exception:
            _FONT_CACHE[key] = None
    f = _FONT_CACHE[key]
    if f is None:
        return int(len(txt) * max(size, 10) * 0.55)
    return int(f.getbbox(txt)[2])


@tool("dpa_lint_text_fit",
      "Nhan chu RONG HON o chua no (chu bi cat). Do bang chinh font Arial cua "
      "may, khong uoc bang he so - cach uoc cu bao oan 32/46 cho tren OTL-30A.",
      example=EX)
def lint_text_fit(path):
    out = []
    for r in model(path)["elements"]:
        for lang in ("label_en", "label_vi"):
            t = r[lang]
            if not t or not r["w"]:
                continue
            dong = max(t.split("\n"), key=len)
            w = be_ngang(dong, max(r["font_size"], 10))
            if w > r["w"] + 4:
                out.append(dict(slim(r), lang=lang, text=t, est_px=w,
                                thieu_px=w - r["w"]))
    return _hits(out)


@tool("dpa_lint_contrast", "Chu va nen tuong phan kem (duoi nguong WCAG, mac "
      "dinh 4.5) o tung trang thai.", {"min_ratio": {"type": "number"}}, example=EX)
def lint_contrast(path, min_ratio=4.5):
    out = []
    for r in model(path)["elements"]:
        if r["type"] not in ("1", "2", "6", "5"):
            continue
        for k, st in enumerate(r["st"]):
            fc = st.get("FontColor")
            bg = st.get("FgFillColor") or st.get("FgColor")
            if fc is None or bg is None or not (st.get("wTextLen0") or st.get("wTextLen1")):
                continue
            c = contrast(fc, bg)
            if c < min_ratio:
                out.append(dict(slim(r), state=k, ratio=c,
                                font=dpw.color_hex(_int(fc)), fill=dpw.color_hex(_int(bg))))
    return _hits(sorted(out, key=lambda x: x["ratio"]))


@tool("dpa_lint_missing_vi", "Nhan co tieng Anh nhung trong tieng Viet.", example=EX)
def lint_missing_vi(path):
    return _hits([slim(r) for r in model(path)["elements"]
                  if r["label_en"].strip() and not r["label_vi"].strip()])


@tool("dpa_lint_unused_screens", "Man hinh khong ai tro toi (khong nut, macro, "
      "khong phai man khoi dong) - co the la man bo quen.", example=EX)
def lint_unused_screens(path):
    head, ini = ini_of(path)
    out = []
    for s in dpw.screen_ids(ini):
        refs = [r for r in dpw._screen_refs(ini, s) if r.get("in_screen") != str(s)]
        if not refs:
            out.append(str(s))
    res = {"count": len(out), "screens": out}
    ctrl = dpw.getk(ini[slice(*dpw._sec(ini, "Application"))], "CtrlScreenVar")
    if ctrl and ctrl != "None":
        # PLC doi man bang cach ghi so man vao thanh ghi nay -> man 'khong ai tro'
        # van co the dang dung. Chi la NGHI VAN, phai doi chieu firmware.
        res["plc_screen_control"] = ctrl
        res["note"] = ("PLC doi man qua %s - cac man tren co the do firmware mo; "
                       "doi chieu firmware truoc khi xoa." % ctrl)
    return res


@tool("dpa_lint_dangling_goto", "Nut chuyen man tro toi man KHONG ton tai.", example=EX)
def lint_dangling_goto(path):
    m = model(path)
    ids = {s["id"] for s in m["screens"]}
    return _hits([slim(r) for r in m["elements"]
                  if r["goto"] not in (None, "", "0") and r["goto"] not in ids])


@tool("dpa_lint_write_conflicts", "Dia chi bi NHIEU doi tuong cung ghi - de ghi de "
      "lan nhau.", example=EX)
def lint_write_conflicts(path):
    by = {}
    for r in model(path)["elements"]:
        if r["write"] != "None":
            by.setdefault(addr_key(r["write"]), []).append(
                {"screen": r["screen"], "index": r["index"], "kind": r["kind"],
                 "label": r["label_vi"] or r["label_en"]})
    rows = [{"addr": a, "writers": w} for a, w in by.items() if len(w) > 1]
    return _hits(sorted(rows, key=lambda r: -len(r["writers"])))


@tool("dpa_lint_buttons_no_action", "Nut khong ghi dia chi, khong chuyen man, "
      "khong macro - bam khong lam gi.", example=EX)
def lint_buttons_no_action(path):
    out = []
    for r in model(path)["elements"]:
        if r["type"] != "1":
            continue
        kv = r["kv"]
        if r["write"] == "None" and r["goto"] in (None, "", "0") and \
                not kv.get("AfterExecMacroLen") and not kv.get("BeforeExecMacroLen"):
            out.append(slim(r))
    return _hits(out)


@tool("dpa_lint_inputs_no_limits", "O nhap so khong dat gioi han Min/Max (thieu "
      "chan nhap sai).", example=EX)
def lint_inputs_no_limits(path):
    out = []
    for r in model(path)["elements"]:
        if r["type"] == "6" and r["sub"] == "1":
            mn, mx = r["kv"].get("MinValue"), r["kv"].get("MaxValue")
            if mn in (None, "") or mx in (None, "") or mn == mx:
                out.append(dict(slim(r), min=mn, max=mx))
    return _hits(out)


@tool("dpa_lint_alarm_dup_addr", "Nhieu canh bao dung chung 1 dia chi kich hoat.",
      example=EX)
def lint_alarm_dup_addr(path):
    by = {}
    for a in dpa.alarms(dpa.load(path)):
        by.setdefault(addr_key(a["addr"]), []).append(a["no"])
    return _hits([{"addr": k, "alarms": v} for k, v in by.items() if len(v) > 1])


@tool("dpa_lint_security", "Soat an toan: dich vu mang bat, mat khau mac dinh "
      "(ca mat khau PLC), Lua debug.", example=EX)
def lint_security(path):
    d = dpa.load(path)
    net = dpa.network(d)
    head, ini = ini_of(path)
    app = ini[slice(*dpw._sec(ini, "Application"))]
    issues = list(net["warnings"])
    if dpw.getk(app, "CommPLCPassword0") == dpa.DEFAULT_PWD:
        issues.append("Mat khau PLC (CommPLCPassword0) la mac dinh 12345678 cua Delta")
    for name, s in net["services"].items():
        if isinstance(s, dict) and s.get("password_is_default") and s.get("enabled") is False:
            issues.append("%s: mat khau mac dinh (dich vu dang tat)" % name)
    return {"issues": sorted(set(issues)), "count": len(set(issues))}


@tool("dpa_lint_palette", "Moi mau dang dung (chu/nen/vien) va so lan; neu dua "
      "'palette' thi liet ke mau NGOAI bang mau.", {"palette": A_S}, example=EX)
def lint_palette(path, palette=None):
    cnt = {}
    for r in model(path)["elements"]:
        for st in r["st"]:
            for k in ("FontColor", "FgFillColor", "FgColor", "BgColor"):
                if st.get(k) not in (None, ""):
                    h = dpw.color_hex(_int(st[k]))
                    cnt[h] = cnt.get(h, 0) + 1
    res = {"colors": dict(sorted(cnt.items(), key=lambda x: -x[1]))}
    if palette:
        pal = {p.upper() if p.startswith("#") else "#" + p.upper() for p in palette}
        res["off_palette"] = {c: n for c, n in cnt.items() if c not in pal}
    return res


@tool("dpa_lint_macro_heavy", "Macro dai (mac dinh > 40 dong) - Background macro "
      "dai lam HMI cham.", {"max_lines": I}, example=EX)
def lint_macro_heavy(path, max_lines=40):
    head, ini = ini_of(path)
    out = []
    for mb in macro_blocks(ini):
        n = len([1 for _, s, _ in mb["lines"] if s is not None])
        if n > max_lines:
            out.append({"key": mb["key"], "lines": n, "bytes": mb["n"],
                        "owner": mb["owner"]})
    return _hits(sorted(out, key=lambda r: -r["lines"]))


@tool("dpa_lint_language", "Ngon ngu cua project: ngon ngu nao dang TAT (vd tieng "
      "Viet co chu nhung khong bat).", example=EX)
def lint_language(path):
    import t_lua_project
    langs = t_lua_project.languages(path)["languages"]
    return {"languages": langs,
            "disabled_with_text": [l["name"] for l in langs if not l["enabled"]]}


@tool("dpa_lint_decimal", "Cung 1 dia chi nhung so le thap phan (DotNum) khac nhau "
      "giua cac o - hien sai gia tri.", example=EX)
def lint_decimal(path):
    by = {}
    for r in model(path)["elements"]:
        if r["type"] in ("5", "6") and r["read"] != "None":
            by.setdefault(addr_key(r["read"]), set()).add(r["kv"].get("DotNum", "?"))
    return _hits([{"addr": a, "dot_nums": sorted(v)} for a, v in by.items() if len(v) > 1])


@tool("dpa_lint_all", "Chay MOI phep soat, tra so luong loi tung muc + vai vi du.",
      example=EX)
def lint_all(path):
    import dpa_core
    res = {}
    for name, t in dpa_core.REG.items():
        if t["group"] != "soat-loi" or name in ("dpa_lint_all", "dpa_lint_score"):
            continue
        try:
            r = t["fn"](path=path)
        except Exception as e:                       # 1 muc hong khong lam do ca
            res[name] = {"error": str(e)}
            continue
        res[name] = {"count": r.get("count")} if "count" in r else {"keys": len(r)}
    return res


@tool("dpa_lint_score", "Diem suc khoe project 0-100 (tru diem theo loi nang/nhe).",
      example=EX)
def lint_score(path):
    # Tru diem theo TI LE loi / so doi tuong lien quan (khong theo so tuyet doi -
    # project lon 1500 doi tuong khong bi tru kich tran). Tran moi muc cong = 100.
    m = model(path)
    els = m["elements"]
    inter = sum(1 for r in els if r["type"] in INTERACTIVE)
    btn = sum(1 for r in els if r["type"] in ("1", "6"))
    lab = sum(1 for r in els if r["label_en"].strip() or r["label_vi"].strip())
    rules = {  # ten: (tran diem, mau so)
        "dpa_lint_dangling_goto": (15, 1), "dpa_lint_security": (10, 1),
        "dpa_lint_write_conflicts": (10, inter), "dpa_lint_offscreen": (10, len(els)),
        "dpa_lint_overlap": (10, inter), "dpa_lint_touch_size": (10, btn),
        "dpa_lint_contrast": (10, lab), "dpa_lint_missing_vi": (10, lab),
        "dpa_lint_inputs_no_limits": (5, btn), "dpa_lint_buttons_no_action": (5, btn),
        "dpa_lint_text_fit": (5, lab)}
    import dpa_core
    score, detail = 100.0, {}
    for name, (cap, pop) in rules.items():
        n = dpa_core.REG[name]["fn"](path=path).get("count", 0)
        lost = cap * min(1.0, 2.0 * n / max(1, pop))
        detail[name] = {"count": n, "of": pop, "minus": round(lost, 1)}
        score -= lost
    return {"score": max(0, round(score)), "detail": detail}


# ------------------------------------------------------------------
# v6.2 (01/10/2026) - SOAT CHE KHUAT + SOAT NHANH
#
# Vi sao them: dpa_lint_overlap cu bao 85 cap tren OTL-30A, soi tay ra chi 6
# cap la loi that. Ba nguon bao nham, nay loc het trong may:
#   (a) hai doi tuong co VisibleVar KHAC nhau (B10 / B11) - khong bao gio hien
#       cung luc, do la hai lop cua cung mot cho;
#   (b) vat NEN (khung chu nhat, vach ke) om lay chu - do la thiet ke;
#   (c) cham mep vai pixel (nut +/- sat o nhap) - duoi nguong nhin thay.
# Doi lai, no BAT duoc loai ma ban cu BO SOT: chu/ky hieu (Type 10) bi vat khac
# phu len, vi ban cu chi xet doi tuong tuong tac.
# ------------------------------------------------------------------

# Vat trang tri: ke, chu nhat, hinh tron. To thi la NEN, nho thi la ky hieu
# (vd hinh tron 8x8 dung lam dau do "°" trong dai moc rang cua OTL-30A).
DECOR = {"10.1", "10.2", "10.3"}
# Nhung thu dang bi che thi la LOI: chu, so, nut, o nhap, ky hieu.
VICTIM = {"1", "2", "5", "6", "10"}


def _area(r):
    return max(0, r["w"]) * max(0, r["h"])


def _overlap(a, b):
    ox = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"])
    oy = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"])
    return ox * oy if ox > 0 and oy > 0 else 0


def _mang_tin(r):
    """Doi tuong nay CO CHO XEM khong - co thi bi che moi la loi.

    Tam lot tron (chu nhat khong chu khong dia chi) nam duoi nut la THIET KE,
    khong phai nan nhan; do la cho bao nham nhieu nhat khi chua loc.
    Nguoc lai hinh tron 8x8 khong chu van la tin: trong dai moc rang cua OTL-30A
    no chinh la dau do "°".
    """
    if (r["label_en"] or "").strip() or (r["label_vi"] or "").strip():
        return True
    if r["read"] not in ("None", "", None) or r["write"] not in ("None", "", None):
        return True
    kind = "%s.%s" % (r["type"], r["sub"])
    return kind == "10.3" and _area(r) <= 2000      # ky hieu nho


def _coexist(a, b):
    """Hai doi tuong co the cung hien tren man mot luc khong."""
    va, vb = a["visible"] or "None", b["visible"] or "None"
    if va == "None" or vb == "None" or va == vb:
        return True
    return False     # hai co dieu kien khac nhau -> coi nhu hai lop loai tru


def _sig(rows):
    """Van tay hinh hoc 1 man - de nhan ra man sinh doi (man 2 / 31 cua OTL-30A
    giong het nhau, chi khac dia chi W40xxx / W41xxx). Bao 1 lan thay vi 2."""
    return tuple(sorted((r["type"], r["sub"], r["x"], r["y"], r["w"], r["h"])
                        for r in rows))


def twin_map(m):
    """{man: [cac man sinh doi voi no]}"""
    by = {}
    for r in m["elements"]:
        by.setdefault(r["screen"], []).append(r)
    groups = {}
    for sid, rows in by.items():
        groups.setdefault(_sig(rows), []).append(sid)
    out = {}
    for sids in groups.values():
        if len(sids) > 1:
            for s in sids:
                out[s] = [x for x in sids if x != s]
    return out


# Cho xem duoc: so, chu, ky hieu. NUT khong nam day - trong kieu dung cua OTL
# thi den bao / icon DAT LEN nut la co y, bao len thanh loi la bao nham.
NAN_NHAN_CHU = {"5", "10.6", "10.3"}
# Vat son kin mot vung - nam de len chu thi chu mat.
VAT_KIN = {"1", "2", "5", "6", "9", "10.2"}
# Vat bam duoc - hai cai chong nhau la bam nham that.
BAM_DUOC = {"1", "6"}


def _kind(r):
    return "%s.%s" % (r["type"], r["sub"])


def _nhan(r):
    return (r["label_vi"] or r["label_en"] or "").strip()


def _la_chu(r):
    """Vat nay la CHU/SO/KY HIEU - bi de len la doc khong ra.

    Phai xet ca Type lan Type.SubType: o hien so la '5.1'/'5.2'... nen so sanh
    bang chuoi 'Type.SubType' voi '5' se truot - dung loi nay da lam bo soat bo
    sot dung cap o nhap de len so phut:giay cua dai moc rang (OTL-30A man 2).
    """
    return r["type"] == "5" or _kind(r) in ("10.6", "10.3")


def _son_kin(r):
    """Vat nay son kin mot vung - nam de len chu thi chu mat."""
    return r["type"] in ("1", "2", "5", "6", "9") or _kind(r) == "10.2"


def _phan_loai(a, b, ty_le, min_ratio=0.25):
    """Cap (a bi b de len) thuoc loai loi nao - None nghia la khong phai loi."""
    ka, kb = _kind(a), _kind(b)
    if (ka == kb and _nhan(a) and _nhan(a) == _nhan(b) and ty_le >= 0.9
            and a["read"] == b["read"] and a["write"] == b["write"]):
        return "trung_lap", "Hai vat GIONG HET nhau chong len nhau - 1 cai thua"
    if _la_chu(a) and _son_kin(b) and ty_le >= min_ratio:
        return "chu_bi_che", "Chu/so bi vat kin de len - doc khong ra"
    if ka == "10.6" and kb == "10.6" and ty_le >= min_ratio:
        return "chu_de_chu", "Hai dong chu cham nhau"
    if (a["type"] in BAM_DUOC and b["type"] in BAM_DUOC and ty_le >= 0.5
            and a["write"] != b["write"]):
        return "nut_chong_nut", "Hai cho bam chong nhau - de bam nham lenh"
    return None, None


def che_khuat_rows(path, min_px=40, gop_sinh_doi=True, min_ratio=0.25):
    """Cac cap A bi B de len THAT SU. Tra (rows, bo_qua, twins)."""
    m = model(path)
    panel = m["panel"][0] * m["panel"][1]
    by = {}
    for r in m["elements"]:
        by.setdefault(r["screen"], []).append(r)
    twins = twin_map(m) if gop_sinh_doi else {}
    da_bao, rows = set(), []
    bo_qua = {"loai_tru_nhau": 0, "vat_nen": 0, "cham_mep": 0,
              "tam_lot_tron": 0, "icon_dat_len_nut": 0, "man_sinh_doi": 0}

    for sid, rs in sorted(by.items()):
        rs = sorted(rs, key=lambda r: r["index"])
        for i, a in enumerate(rs):
            if _area(a) <= 0 or _area(a) > panel * 0.25:
                continue
            if not _mang_tin(a):
                bo_qua["tam_lot_tron"] += 1
                continue
            for b in rs[i + 1:]:            # index lon hon = son de len
                ov = _overlap(a, b)
                if ov <= 0:
                    continue
                if not _coexist(a, b):
                    bo_qua["loai_tru_nhau"] += 1
                    continue
                if (_kind(b) in DECOR and b["read"] == "None"
                        and b["write"] == "None" and _area(b) >= 4 * _area(a)):
                    bo_qua["vat_nen"] += 1
                    continue
                ty_le = 1.0 * ov / _area(a)
                loai, vi_sao = _phan_loai(a, b, ty_le, min_ratio)
                if loai is None:
                    key = ("icon_dat_len_nut" if a["type"] in BAM_DUOC
                           else "cham_mep")
                    bo_qua[key] += 1
                    continue
                if ov < min_px:
                    bo_qua["cham_mep"] += 1
                    continue
                dau = (loai, a["type"], a["sub"], a["x"], a["y"],
                       b["type"], b["sub"], b["x"], b["y"])
                if gop_sinh_doi and dau in da_bao and twins.get(sid):
                    bo_qua["man_sinh_doi"] += 1
                    continue
                da_bao.add(dau)
                rows.append({
                    "loai": loai, "vi_sao": vi_sao, "screen": sid,
                    "cung_loi_o_man": twins.get(sid, []),
                    "bi_de": a["index"], "bi_de_la": a["kind"],
                    "bi_de_chu": _nhan(a),
                    "bi_de_o": [a["x"], a["y"], a["w"], a["h"]],
                    "vat_de": b["index"], "vat_de_la": b["kind"],
                    "vat_de_chu": _nhan(b),
                    "vat_de_o": [b["x"], b["y"], b["w"], b["h"]],
                    "de_px": ov, "de_phan_tram": round(100.0 * ty_le),
                })
    uu_tien = {"chu_bi_che": 0, "nut_chong_nut": 1, "trung_lap": 2,
               "chu_de_chu": 3}
    rows.sort(key=lambda r: (uu_tien[r["loai"]], -r["de_phan_tram"]))
    return rows, bo_qua, twins


def gop_trung_lap(rows):
    """Gop 'trung_lap' theo man thanh 1 dong.

    Mot lan dan chong ca lop sinh ra hang chuc cap trung - bao 78 dong lam nguoi
    doc tuong co 78 loi, trong khi chi co 1 viec phai lam: xoa lop thua. Cac
    loai khac giu nguyen tung dong vi moi cai phai xu ly rieng.
    """
    gop, khac = {}, []
    for r in rows:
        if r["loai"] != "trung_lap":
            khac.append(r)
            continue
        g = gop.setdefault(r["screen"], {
            "loai": "trung_lap", "screen": r["screen"],
            "vi_sao": "Ca mot LOP bi dan chong len chinh no - xoa lop thua",
            "cung_loi_o_man": r["cung_loi_o_man"], "so_cap": 0,
            "vi_du_chu": [], "index_lop_duoi": [], "index_lop_tren": []})
        g["so_cap"] += 1
        g["index_lop_duoi"].append(r["bi_de"])
        g["index_lop_tren"].append(r["vat_de"])
        if r["bi_de_chu"] and len(g["vi_du_chu"]) < 6:
            g["vi_du_chu"].append(r["bi_de_chu"])
    return khac + sorted(gop.values(), key=lambda g: -g["so_cap"])


@tool("dpa_lint_che_khuat",
      "CHE KHUAT THAT - thay cho dpa_lint_overlap. Phan 4 loai: chu_bi_che, "
      "nut_chong_nut, trung_lap (hai vat giong het chong nhau), chu_de_chu. "
      "Da loc 5 nguon bao nham: co hien loai tru nhau (B10/B11), khung nen om "
      "lay chu, tam lot tron duoi nut, ICON/DEN BAO dat len nut (kieu dung co "
      "y cua OTL), va man sinh doi. Bat ca chu/ky hieu bi che - dieu overlap "
      "cu bo sot.",
      {"min_px": I, "gop_sinh_doi": B, "min_ratio": {"type": "number"}},
      example=EX)
def lint_che_khuat(path, min_px=40, gop_sinh_doi=True, min_ratio=0.25):
    rows, bo_qua, twins = che_khuat_rows(path, min_px, gop_sinh_doi, min_ratio)
    theo_loai = {k: sum(1 for x in rows if x["loai"] == k)
                 for k in ("chu_bi_che", "nut_chong_nut", "trung_lap",
                           "chu_de_chu")}
    r = _hits(gop_trung_lap(rows))
    r["theo_loai"] = theo_loai
    r["bo_qua"] = bo_qua
    r["man_sinh_doi"] = {k: v for k, v in sorted(twins.items())}
    return r


@tool("dpa_soat_nhanh",
      "SOAT MOT PHAT - duong nhanh nhat de biet file .dpa co loi trinh bay gi. "
      "Gop che khuat (da loc nham) + tran khung + chu bi cat + nut cut + nut "
      "tro man khong co + o nhap thieu gioi han; gop man sinh doi; xep nang "
      "nhe; kem san lenh ve anh de soi mat. Thay cho viec goi 6 lenh lint roi "
      "tu loc bang script.",
      {"limit": I}, example=EX)
def soat_nhanh(path, limit=25):
    import dpa_core
    rows, bo_qua, twins = che_khuat_rows(path)
    rows = gop_trung_lap(rows)
    muc = [("che_khuat", "NANG", rows)]
    for ten, nang in (("dpa_lint_offscreen", "NANG"),
                      ("dpa_lint_dangling_goto", "NANG"),
                      ("dpa_lint_text_fit", "VUA"),
                      ("dpa_lint_buttons_no_action", "VUA"),
                      ("dpa_lint_inputs_no_limits", "NHE")):
        got = dpa_core.REG[ten]["fn"](path=path)
        muc.append((ten.replace("dpa_lint_", ""), nang, got.get("items", [])))

    man_loi = sorted({str(r.get("screen")) for _, _, rs in muc for r in rs
                      if r.get("screen") is not None})
    return {
        "tong_loi": sum(len(rs) for _, _, rs in muc),
        "man_co_loi": man_loi,
        "man_sinh_doi": {k: v for k, v in sorted(twins.items())},
        "da_loc_bao_nham": bo_qua,
        "muc": [{"ten": t, "muc_do": n, "so_loi": len(rs), "vi_du": rs[:limit]}
                for t, n, rs in muc],
        "buoc_tiep": ("1) Soi mat tung man trong 'man_co_loi': dpa_preview("
                      "path, screen_id, out_png, scale=4, "
                      "hide_types=['9','10.2']) - PHAI giau lop nen vi bo ve "
                      "son theo thu tu index. "
                      "2) Sua man nao thi sua CA man trong 'man_sinh_doi'. "
                      "3) Gop moi thao tac vao 1 dpa_batch, ghi ra file moi. "
                      "4) dpa_validate (can ok + repack_identical) roi dpa_diff "
                      "voi ban cu de chac khong dung dia chi/canh bao/macro."),
    }


# ------------------------------------------------------------------
# v6.3 (01/10/2026) - TIM BAN SAO Y HET
#
# Vi sao tach rieng khoi dpa_lint_che_khuat: cho do loc "tam lot tron" (vat
# khong chu khong dia chi) nen no chi thay 67/80 ban sao tren man 12 - sot het
# khung va vach ke bi dan chong. Cho nay so TOAN BO khoi du lieu nen khong sot.
#
# ⛔ LUAT GIU/BO - sai la man trong hoac:
#    GIU ban INDEX LON NHAT, xoa cac ban truoc no.
#    Hai ban KHONG nam cho tron: thuong co mot tam nen chen GIUA chung theo thu
#    tu index. Ban index nho bi tam nen phu len, ban index lon ve de len tam nen
#    -> ban NHIN THAY la ban index LON. Do tren OTL-30A man 12 ngay 01/10/2026:
#    giu ban dau roi xoa ban sau lam mat trang "Thong ke", cac dong Nap lieu/TP/
#    DE/FCs/Xa lieu/DEV, thanh mau va hai nut Xoa.
# ------------------------------------------------------------------

_BO_QUA_KHI_SO = {"nPartsID", "wDescTextLen0", "wDescTextLen1"}


def ban_sao_cua(path, sid):
    """[(van_tay, [index tang dan])] moi nhom bi lap tren 1 man."""
    import json as _json
    import collections as _c
    head, ini = ini_of(path)
    nhom = _c.defaultdict(list)
    for n, (el, sts) in enumerate(dpw.elements_of(ini, sid)):
        kv = {k: v for k, v in dpw.block_kv(el).items()
              if k not in _BO_QUA_KHI_SO}
        st = [dpw.block_kv(s) for s in sts]
        nhom[_json.dumps([kv, st], sort_keys=True, ensure_ascii=False)].append(n)
    return [(vt, ids) for vt, ids in nhom.items() if len(ids) > 1]


@tool("dpa_lint_ban_sao",
      "BAN SAO Y HET: doi tuong bi dan chong len chinh no (giong nhau TUNG "
      "KHOA, ke ca khung/vach ke khong chu - cho ma dpa_lint_che_khuat bo sot). "
      "Tra 'xoa_index' da xep GIAM DAN, dung thang cho dpa_batch. "
      "LUAT: GIU ban index LON NHAT, xoa cac ban truoc - vi thuong co tam nen "
      "chen giua hai ban, ban nhin thay la ban index lon.",
      {}, example=EX)
def lint_ban_sao(path):
    m = model(path)
    out, tong = [], 0
    for s in m["screens"]:
        sid = s["id"]
        nhom = ban_sao_cua(path, sid)
        if not nhom:
            continue
        thua = sorted((i for _, ids in nhom for i in sorted(ids)[:-1]),
                      reverse=True)
        tong += len(thua)
        byi = {r["index"]: r for r in m["elements"] if r["screen"] == sid}
        out.append({
            "screen": sid, "ten_man": s.get("name", ""),
            "so_nhom": len(nhom), "so_ban_thua": len(thua),
            "giu_lai": sorted(max(ids) for _, ids in nhom),
            "xoa_index": thua,
            "vi_du": [{"index": i, "kind": byi[i]["kind"],
                       "o": [byi[i]["x"], byi[i]["y"], byi[i]["w"], byi[i]["h"]],
                       "chu": byi[i]["label_vi"] or byi[i]["label_en"] or ""}
                      for i in thua[:6] if i in byi],
            "cach_xoa": ("dpa_batch steps=[{op:'delete_element',sid:'%s',"
                         "index:i} for i in xoa_index] - xoa_index DA xep giam "
                         "dan, giu nguyen thu tu do." % sid),
        })
    return {"tong_ban_thua": tong, "so_man_dinh": len(out), "man": out}

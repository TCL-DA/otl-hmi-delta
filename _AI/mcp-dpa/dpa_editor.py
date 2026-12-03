"""Bat cua so DIAScreen dang mo nhan lai file .dpa vua ghi de len.

Nguon goc: repo SangTDH-HT/DIA_MCP_Sever (dpa/editor.py).

DIAScreen doc het file khi mo roi nha handle, nen ghi de duoc, nhung no KHONG
tu biet. Cua so chinh la MFC (lop 'Afx:') va nhan duong dan tren dong lenh, nen
nap lai = dong cua so tai lieu do roi goi lai editor voi chinh file day.

Luat sat: KHONG BAO GIO tu tra loi hop thoai cua DIAScreen khi NAP LAI. Neu
dong cua so lam no hoi 'co luu khong' thi tra loi 'co' se ghi ban CU cua editor
de len file vua sinh -> mat viec. Nen:
  - reload: xem truoc, co hop thoai thi tu choi; giu ban sao de tra lai neu
    editor kip ghi de.
  - close (chay TRUOC khi ghi file): tra loi Yes de viec nguoi dung dang go
    duoc luu xuong dia, roi moi ghi tiep len do. Kieu nao cung khong mat gi.
"""

import ctypes
import os
import re
import subprocess
import time
import winreg
from ctypes import wintypes

user32 = ctypes.WinDLL("user32", use_last_error=True)

WM_CLOSE = 0x0010
BM_CLICK = 0x00F5
IDYES = 6
DIALOG_CLASS = "#32770"
_ENUM_PROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)


class EditorError(Exception):
    pass


def _scan_installs():
    """Moi DIAScreen.exe cai that tren may, ban moi nhat dung truoc.

    Khoa sap xep la bo so cua ten thu muc ('DIAScreen 1.8' -> (1, 8)) nen 1.10
    se dung sau 1.9 chu khong bi so sanh kieu chuoi.
    """
    bases = [os.path.join(os.environ.get(v, ""), "Delta Industrial Automation",
                          "DIAStudio")
             for v in ("ProgramFiles(x86)", "ProgramFiles", "ProgramW6432")]
    found = {}
    for base in bases:
        if not base or not os.path.isdir(base):
            continue
        for name in os.listdir(base):
            exe = os.path.join(base, name, "DIAScreen.exe")
            if not os.path.isfile(exe):
                continue
            ver = tuple(int(n) for n in re.findall(r"\d+", name)) or (0,)
            found[exe] = ver
    return [exe for exe, _ in sorted(found.items(), key=lambda kv: kv[1], reverse=True)]


def editor_path():
    """DIAScreen nam o dau.

    Uu tien lien ket shell cua duoi .dpa, NHUNG phai kiem file co that: go mot
    ban DIAScreen di van de lai lien ket tro vao thu muc da bien mat (do tren
    may chu may 01/10/2026: lien ket con tro 'DIAScreen 1.6' trong khi chi con
    1.7 va 1.8), truoc day loi do noi ra thanh 'WinError 2' kho hieu.
    """
    try:
        with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT,
                            r"dpafile\shell\open\command") as key:
            cmd, _ = winreg.QueryValueEx(key, None)
        exe = cmd.split('"')[1]
        if os.path.isfile(exe):
            return exe
    except (OSError, IndexError):
        exe = None
    installs = _scan_installs()
    if installs:
        return installs[0]
    raise EditorError(
        "Khong tim thay DIAScreen.exe. Lien ket .dpa tro vao %r (khong co that) "
        "va khong quet duoc ban nao trong ...\\DIAStudio\\DIAScreen *"
        % (exe or "(chua dat)"))


def _windows():
    """Moi cua so top-level dang hien: (hwnd, pid, lop, tieu de)."""
    found = []

    def collect(hwnd, _):
        if not user32.IsWindowVisible(hwnd):
            return True
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        title = ctypes.create_unicode_buffer(512)
        user32.GetWindowTextW(hwnd, title, 512)
        klass = ctypes.create_unicode_buffer(256)
        user32.GetClassNameW(hwnd, klass, 256)
        found.append((hwnd, pid.value, klass.value, title.value))
        return True

    user32.EnumWindows(_ENUM_PROC(collect), 0)
    return found


def find_document(path):
    """Cua so DIAScreen dang mo project nay: [(hwnd, pid, tieu de)].

    DIAScreen dat tieu de 'DIAScreen - <project> - [1 - <man hinh>]' nen ten
    file (khong duoi) la thu nhan ra tai lieu.
    """
    stem = os.path.splitext(os.path.basename(path))[0].lower()
    return [(h, p, t) for h, p, k, t in _windows()
            if k.startswith("Afx:") and t.startswith("DIAScreen") and stem in t.lower()]


def windows_list():
    """Moi cua so DIAScreen dang mo, bat ke file nao."""
    return [{"hwnd": h, "pid": p, "title": t} for h, p, k, t in _windows()
            if k.startswith("Afx:") and t.startswith("DIAScreen")]


def _dialogs(pid):
    return [t for _, owner, k, t in _windows() if owner == pid and k == DIALOG_CLASS]


def open_document(path, cho_giay=12.0):
    """Mo file trong DIAScreen - va KIEM xem no co mo that khong.

    Hai luat hoc duoc 02/10/2026:

    1. **Moi lan chi MOT DIAScreen** (chu may chot). Dang co ban nao chay thi
       KHONG bat them ban nua - tra ve 'refused' de nguoi dung tu File > Open.
    2. **DIAScreen 1.8 BO QUA duong dan tren dong lenh.** Bat kem duong dan thi
       app van len nhung project KHONG duoc nap, tieu de chi la 'DIAScreen'.
       Truoc day ham nay bao 'opened' ngay sau Popen nen bao cao SAI.
       Nay phai doi tieu de co ten file moi dam noi la mo duoc.
    """
    if find_document(path):
        return {"action": "none", "detail": "da mo san"}

    dang_chay = windows_list()
    if dang_chay:
        return {"action": "refused",
                "detail": "DIAScreen dang mo san - moi lan chi MOT ban. "
                          "Hay dung File > Open trong app de mo file nay.",
                "path": os.path.abspath(path), "windows": dang_chay}

    # DIAScreen 1.8 VUT BO duong dan tren dong lenh - do 02/10/2026: chay kem
    # path roi cho 60 s, cua so van tro "DIAScreen" o trang Index. Te hon nua,
    # no VAN GIU file -> chu may bam chinh file do trong Recent la dinh
    # "being used by another process". Nen: bat app TRONG, khong kem path,
    # va tra ve ngay chu khong cho vo ich.
    subprocess.Popen([editor_path()])
    for _ in range(20):
        if windows_list():
            break
        time.sleep(0.5)
    try:
        import subprocess as _sp
        _sp.run(["powershell", "-NoProfile", "-Command",
                 "Set-Clipboard -Value " + repr(os.path.abspath(path))],
                capture_output=True, timeout=10)
        clip = True
    except Exception:
        clip = False
    return {"action": "editor_ready",
            "detail": "DIAScreen da mo TRONG (ban 1.8 khong nhan duong dan dong lenh). "
                      "File NAY o dau danh sach 'Recent opened file' - bam 1 phat la xong; "
                      "hoac File > Open roi Ctrl+V.",
            "duong_dan": os.path.abspath(path),
            "da_chep_clipboard": clip,
            "windows": windows_list()}


def close_document(path, timeout=15.0):
    """Dong cua so DIAScreen dang mo project nay, GIU lai viec nguoi dung go.

    Chay buoc nay TRUOC khi ghi de file: neu DIAScreen hoi co luu khong thi tra
    loi Yes, viec dang go xuong dia, roi minh ghi tiep len do.
    Hop thoai da dung san (hop thuoc tinh chang han) = nguoi dung dang sua giua
    dong -> de yen cua so.
    """
    open_windows = find_document(path)
    if not open_windows:
        return {"action": "none", "detail": "khong co cua so nao mo project nay"}
    hwnd, pid, title = open_windows[0]

    standing = _dialogs(pid)
    if standing:
        return {"action": "refused", "dialog": standing,
                "detail": "DIAScreen dang co hop thoai mo - nguoi dung dang sua"}

    user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)
    saved = False
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        time.sleep(0.25)
        if not find_document(path):
            return {"action": "closed", "window": title, "saved_user_edits": saved}
        for dialog, owner, klass, _ in _windows():
            if owner != pid or klass != DIALOG_CLASS:
                continue
            yes = user32.GetDlgItem(dialog, IDYES)
            if not yes:
                return {"action": "stuck",
                        "detail": "co hop thoai khong co nut Yes - xem man hinh"}
            user32.SendMessageW(yes, BM_CLICK, 0, 0)
            saved = True
    return {"action": "timed_out", "window": title, "saved_user_edits": saved}


def reload_document(path, timeout=6.0):
    """Dong cua so dang mo project nay roi mo lai tren byte moi.

    Co hop thoai (nghia la nguoi dung con viec trong editor, dong la mat) thi
    KHONG tra loi gi, KHONG mo lai, va bao de nguoi dung tu xem man hinh.
    """
    path = os.path.abspath(path)
    if not os.path.exists(path):
        raise FileNotFoundError(path)

    open_windows = find_document(path)
    if not open_windows:
        subprocess.Popen([editor_path()])   # KHONG truyen path: 1.8 bo qua ma van GIU file
        return {"action": "opened", "detail": "khong cua so nao dang mo project nay"}

    hwnd, pid, title = open_windows[0]

    # Xem TRUOC khi go cua. Da xin dong thi khong rut lai duoc: hop thoai luu
    # hien ra la nguoi dung phai tra loi cau ho khong he hoi, ma bam 'luu' thi
    # ban CU trong editor de len dung file vua ghi.
    standing = _dialogs(pid)
    if standing:
        return {"action": "refused", "dialog": standing, "window": title,
                "detail": "DIAScreen dang co hop thoai - dong no roi nap lai"}

    # Khong cach nao biet nguoi dung con viec chua luu, ma DIAScreen chi hoi SAU
    # khi bi xin dong. Neu no kip ghi de thi ban sao nay tra file lai nguyen.
    snapshot = open(path, "rb").read()

    user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)

    prompted = False
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        time.sleep(0.25)
        prompted = prompted or bool(_dialogs(pid))
        if find_document(path):
            continue
        restored = False
        if open(path, "rb").read() != snapshot:
            open(path, "wb").write(snapshot)
            restored = True
        subprocess.Popen([editor_path()])   # KHONG truyen path: 1.8 bo qua ma van GIU file
        return {"action": "reloaded", "window": title, "asked_to_save": prompted,
                "restored": restored,
                "detail": ("editor kip ghi ban cu khi dong - da tra file lai "
                           "nguyen nhu vua ghi" if restored else "")}

    return {"action": "timed_out", "window": title, "asked_to_save": prompted,
            "detail": ("cua so con mo sau %gs" % timeout)
                      + (" - co hop thoai luu dang cho, tra loi NO" if prompted else "")}

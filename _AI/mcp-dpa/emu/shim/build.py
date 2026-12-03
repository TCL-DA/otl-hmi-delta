"""Dựng các DLL đệm cho bộ mô phỏng Delta bằng MinGW 4.8.1 32-bit đi kèm DIAScreen.

    python build.py

Tạo:
  shim/otlKernelWin.dll   - thay COMM_* (cổng COM) bằng named pipe
  shim/OTLGD.dll          - chuyển tiếp GDI32, lọc font ISOC* làm Qt 5.5.1 sập
  qtplugins/platforms/qwindows.dll - bản sao qwindows.dll, nhập OTLGD.dll thay GDI32.dll
"""
import os
import shutil
import subprocess
import sys

import pefile

HERE = os.path.dirname(os.path.abspath(__file__))
EMU = os.path.dirname(HERE)
DIA = r"C:\Program Files (x86)\Delta Industrial Automation\DIAStudio\DIAScreen 1.8"
MINGW = DIA + r"\ScrEditApp\MlcSoft_SoftHmi\MinGW\bin"
QWIN = DIA + r"\plugins\platforms\qwindows.dll"


def gcc(*args):
    env = dict(os.environ)
    env["PATH"] = MINGW + os.pathsep + env["PATH"]
    r = subprocess.run([MINGW + r"\gcc.exe"] + list(args), cwd=HERE, env=env,
                       capture_output=True, text=True)
    if r.returncode:
        print(r.stdout, r.stderr)
        sys.exit("gcc lỗi")
    if r.stderr.strip():
        print(r.stderr.strip())


def gdi_imports(dll):
    pe = pefile.PE(dll)
    for d in pe.DIRECTORY_ENTRY_IMPORT:
        if d.dll.lower() == b"gdi32.dll":
            return [i.name.decode() for i in d.imports if i.name]
    return []


def build():
    # 1) DLL thay cổng COM
    gcc("-O2", "-Wall", "-shared", "-o", "otlKernelWin.dll", "otlKernelWin.c", "otlKernelWin.def")
    # 2) DLL lọc font: forwarder cho mọi hàm GDI qwindows.dll dùng, trừ EnumFontFamiliesExW
    names = gdi_imports(QWIN)
    lines = ["LIBRARY OTLGD.dll", "EXPORTS"]
    for n in names:
        if n == "EnumFontFamiliesExW":
            lines.append("    EnumFontFamiliesExW = otl_EnumFontFamiliesExW@20")
        else:
            lines.append("    %s = gdi32.%s" % (n, n))
    open(os.path.join(HERE, "otlgd.def"), "w").write("\n".join(lines) + "\n")
    gcc("-O2", "-Wall", "-shared", "-o", "OTLGD.dll", "otlgd.c", "otlgd.def", "-Wl,--kill-at")
    # 2b) driver link: bọc driver giả lập bộ nhớ OffLine của Delta + pipe điều khiển
    open(os.path.join(HERE, "otl_link.def"), "w").write(
        "LIBRARY otl_link.dll\nEXPORTS\n"
        "    read_command = px_read_command\n"
        "    write_command = px_write_command\n"
        "    force_command = px_force_command\n"
        "    get_DLL_version = px_get_DLL_version\n")
    gcc("-O2", "-Wall", "-shared", "-o", "otl_link.dll", "otl_link.c", "otl_link.def")
    # 3) bản sao qwindows.dll nhập OTLGD.dll
    dst_dir = os.path.join(EMU, "qtplugins", "platforms")
    os.makedirs(dst_dir, exist_ok=True)
    raw = bytearray(open(QWIN, "rb").read())
    pe = pefile.PE(data=bytes(raw))
    n = 0
    for d in pe.DIRECTORY_ENTRY_IMPORT:
        if d.dll.lower() == b"gdi32.dll":
            off = pe.get_offset_from_rva(d.struct.Name)
            assert raw[off:off + 9].lower() == b"gdi32.dll"
            raw[off:off + 9] = b"OTLGD.dll"
            n += 1
    assert n == 1, "qwindows.dll phải có đúng 1 khối nhập GDI32"
    open(os.path.join(dst_dir, "qwindows.dll"), "wb").write(raw)
    # kiểm xuất khẩu
    for f in ("otlKernelWin.dll", "OTLGD.dll", "otl_link.dll"):
        pe = pefile.PE(os.path.join(HERE, f))
        ex = pe.DIRECTORY_ENTRY_EXPORT.symbols
        fwd = sum(1 for e in ex if e.forwarder)
        print("%-16s %d hàm xuất (%d chuyển tiếp)" % (f, len(ex), fwd))
    print("qwindows.dll đã vá ->", dst_dir)


if __name__ == "__main__":
    build()

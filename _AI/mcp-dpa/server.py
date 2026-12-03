"""MCP server doc VA GHI file project Delta DOPSoft/DIAScreen (.dpa).

Doc: dpa_parser.py.  Ghi + ve: dpa_writer.py.
Da go duoc khoa ghi 30/08/2026 - container KHONG co checksum; zlib level 6
tai tao file trung tung byte (38/38 file thu). DIAScreen 1.8.1 mo duoc file sinh ra.

Moi cong cu ghi deu BAT BUOC co tham so 'out' - khong bao gio de len file nguon.

v4.0 (23/09/2026): 27 cong cu. Them doc Lua / dich vu mang / History, kiem file,
xuat CSV; ghi Lua / canh bao / doi dia chi hang loat. Kiem cau truc TRUOC moi
lan ghi. Giao thuc: thuong luong phien ban, ping, annotations, preview tra anh.

v5.0 (23/09/2026): 40 cong cu. Giai ma macro bien dich (557/557 macro dung
cau truc) -> doi dia chi ca trong macro. Them: chep/xoa doi tuong, xoa/doi ten
man, mau State, COM, mang + mat khau, History, cong thuc, va dpa_batch (nhieu
thao tac - ghi 1 lan). Moi thao tac ghi la ham thuan trong dpa_writer.OPS.
"""

import base64
import glob
import io
import json
import os
import sys
import traceback

# Windows: stdio mac dinh cp1252 -> ten man hinh/canh bao tieng Viet lam hong
# luong JSON. Ep UTF-8 ca hai dau.
if hasattr(sys.stdout, "buffer"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8",
                                  errors="replace", newline=chr(10))
if hasattr(sys.stdin, "buffer"):
    sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8",
                                 errors="replace")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import dpa_parser as dpa
import dpa_writer as dpw

VERSION = "6.8.0"

# Giao thuc MCP ho tro - tra lai dung ban client xin neu co trong danh sach.
PROTOCOLS = ("2025-06-18", "2025-03-26", "2024-11-05")

EXPECTED_ERRORS = (dpa.DpaError, dpw.DpaWriteError, ValueError, KeyError, TypeError,
                   FileNotFoundError)

_P = {"path": {"type": "string", "description": "Duong dan file .dpa"}}

TOOLS = [
    {
        "name": "dpa_info",
        "description": ("Thong tin chung project .dpa: ten, model HMI, phien ban, "
                        "cau hinh truyen thong, va so luong man hinh/doi tuong/"
                        "dia chi/canh bao/macro."),
        "inputSchema": {"type": "object", "properties": dict(_P),
                        "required": ["path"]},
    },
    {
        "name": "dpa_screens",
        "description": ("Liet ke man hinh: ID, ten, mo ta, kich thuoc, co phai man "
                        "hinh phu/ban phim/mau khong."),
        "inputSchema": {"type": "object", "properties": dict(_P),
                        "required": ["path"]},
    },
    {
        "name": "dpa_elements",
        "description": ("Liet ke doi tuong tren man hinh: loai, vi tri, kich thuoc, "
                        "dia chi doc/ghi, nhan. CO gan man hinh chua no."),
        "inputSchema": {
            "type": "object",
            "properties": dict(_P, **{
                "screen_id": {"type": "string", "description": "Chi lay 1 man hinh"},
                "limit": {"type": "integer", "description": "Mac dinh 200"},
            }),
            "required": ["path"],
        },
    },
    {
        "name": "dpa_addresses",
        "description": ("Dia chi PLC/thanh ghi duoc dung, kem doi tuong nao doc, "
                        "doi tuong nao ghi, va nam o man hinh nao."),
        "inputSchema": {
            "type": "object",
            "properties": dict(_P, **{
                "filter": {"type": "string", "description": "Loc theo tien to, vd '$M'"},
            }),
            "required": ["path"],
        },
    },
    {
        "name": "dpa_alarms",
        "description": ("Bang canh bao/thong bao: so hieu, dia chi PLC kich hoat, "
                        "va noi dung DA NGON NGU (Anh/Viet). Rat huu ich khi tra "
                        "loi bao tren HMI nghia la gi."),
        "inputSchema": {"type": "object", "properties": dict(_P),
                        "required": ["path"]},
    },
    {
        "name": "dpa_macros",
        "description": ("Ma macro dieu khien HMI (IF/OPENSCREEN/SETB/BMOV...). "
                        "Gom macro khoi tao, nen, dong ho, mo/dong man hinh, "
                        "truoc/sau khi bam nut."),
        "inputSchema": {
            "type": "object",
            "properties": dict(_P, **{
                "kind": {"type": "string",
                         "description": "Loc loai: InitialMacro, OpenMacro, "
                                        "AfterExecMacro..."},
                "limit": {"type": "integer"},
            }),
            "required": ["path"],
        },
    },
    {
        "name": "dpa_macro_calls",
        "description": "Thong ke lenh macro duoc dung nhieu nhat trong project.",
        "inputSchema": {"type": "object", "properties": dict(_P),
                        "required": ["path"]},
    },
    {
        "name": "dpa_comm",
        "description": ("Cau hinh truyen thong day du: COM (baud/parity/timeout), "
                        "Ethernet, Modbus TCP server."),
        "inputSchema": {"type": "object", "properties": dict(_P),
                        "required": ["path"]},
    },
    {
        "name": "dpa_recipes",
        "description": "Cau hinh cong thuc (Recipe / Recipe32 / EnhanceRcp).",
        "inputSchema": {"type": "object", "properties": dict(_P),
                        "required": ["path"]},
    },
    {
        "name": "dpa_sections",
        "description": ("Dem moi section co trong file - dung de biet trong file "
                        "con phan nao chua duoc doc toi."),
        "inputSchema": {"type": "object", "properties": dict(_P),
                        "required": ["path"]},
    },
    {
        "name": "dpa_diff",
        "description": ("So sanh 2 file .dpa: man hinh them/bot/doi ten, dia chi "
                        "them/bot, canh bao doi noi dung, macro khac nhau. Dung khi "
                        "hoi 'ban nay khac ban kia cho nao'."),
        "inputSchema": {
            "type": "object",
            "properties": {"path_a": {"type": "string"},
                           "path_b": {"type": "string"}},
            "required": ["path_a", "path_b"],
        },
    },
    {
        "name": "dpa_find",
        "description": "Tim file .dpa theo mau glob, vd 'F:/File-Manual/**/*.dpa'.",
        "inputSchema": {
            "type": "object",
            "properties": {"pattern": {"type": "string"}},
            "required": ["pattern"],
        },
    },
    {
        "name": "dpa_search",
        "description": ("Tim mot chuoi trong project: ten man hinh, nhan nut, "
                        "noi dung canh bao, dia chi, ma macro. Tra ve cho nao co."),
        "inputSchema": {
            "type": "object",
            "properties": dict(_P, **{
                "query": {"type": "string"},
            }),
            "required": ["path", "query"],
        },
    },
    # ---------------- GHI + VE ----------------
    {
        "name": "dpa_preview",
        "description": ("VE man hinh ra anh PNG de xem truoc - KHONG can mo "
                        "DIAScreen. Dung 'caps' de gia lap co nang luc tat "
                        "(vd {\"40131\":0}) xem may thieu do trong the nao. "
                        "Dung 'lang' de xem tung ngon ngu, 'state' de xem "
                        "nut dang bat. Luu y: no son theo THU TU "
                        "INDEX nen vat nen index lon phu kin chu index nho - "
                        "khong thay chu o dau thi dung 'hide_types' de giau "
                        "lop nen (vd [\"9\",\"10.2\"]) roi ve lai."),
        "inputSchema": {"type": "object", "properties": dict(_P, **{
            "screen_id": {"type": "string", "description": "ID man hinh"},
            "out_png": {"type": "string", "description": "Duong dan anh ra"},
            "caps": {"type": "object", "description": "Gia lap co: {reg: 0/1}"},
            "demo": {"type": "object", "description": "Gia tri mau: {reg: chuoi}"},
            "scale": {"type": "integer", "description": "Phong to, mac dinh 1"},
            "lang": {"type": "integer", "description": "O ngon ngu de ve (0 = thu "
                                                       "nhat). Chu + co phong theo o nay."},
            "state": {"type": "integer", "description": "Trang thai ve (1 = nut dang bat)"},
            "hide_types": {"type": "array", "items": {"type": "string"},
                           "description": "Giau khi VE: \"9\" (do thi rang) hoac "
                                          "\"10.2\" (khung nen). Khong dung file."},
            "hide_indices": {"type": "array", "items": {"type": "integer"},
                             "description": "Giau khi VE theo index cu the."},
        }), "required": ["path", "screen_id", "out_png"]},
    },
    {
        "name": "dpa_list_elements",
        "description": ("Liet ke doi tuong KEM INDEX - dung index nay cho "
                        "dpa_set_text va dpa_set_prop. Co ca so khoi State "
                        "(nut bam thuong co 2: tat/bat)."),
        "inputSchema": {"type": "object", "properties": dict(_P, **{
            "screen_id": {"type": "string"},
            "limit": {"type": "integer", "description": "Mac dinh 200"},
        }), "required": ["path", "screen_id"]},
    },
    {
        "name": "dpa_clone_screen",
        "description": ("Nhan ban 1 man hinh sang ID moi, giu nguyen moi dia chi "
                        "va chuc nang. Dung de lam ban nang cap ma khong dung "
                        "vao man dang chay."),
        "inputSchema": {"type": "object", "properties": dict(_P, **{
            "screen_id": {"type": "string", "description": "Man nguon"},
            "new_id": {"type": "integer", "description": "ID man moi"},
            "out": {"type": "string", "description": "File ra (BAT BUOC)"},
            "name_en": {"type": "string"}, "name_vi": {"type": "string"},
            "bg": {"type": "string", "description": "Mau nen, vd '#EDEFF2'"},
        }), "required": ["path", "screen_id", "new_id", "out"]},
    },
    {
        "name": "dpa_restyle_screen",
        "description": ("Son lai 1 man hinh theo tong mau, GIU NGUYEN vi tri va "
                        "dia chi. Tong: 'industrial-light' (nen sang tuong phan "
                        "cao, hop xuong + man 10 inch) hoac 'dark'."),
        "inputSchema": {"type": "object", "properties": dict(_P, **{
            "screen_id": {"type": "string"},
            "out": {"type": "string", "description": "File ra (BAT BUOC)"},
            "theme": {"type": "string", "description": "industrial-light | dark"},
            "radius": {"type": "integer", "description": "Bo goc the, mac dinh 14"},
            "accent_regs": {"type": "object",
                            "description": "To mau chu theo thanh ghi doc, "
                                           "vd {\"40062\":\"#E5670B\"}"},
        }), "required": ["path", "screen_id", "out"]},
    },
    {
        "name": "dpa_set_text",
        "description": ("Doi nhan hien thi cua 1 doi tuong. Khe 0 = tieng Anh, "
                        "khe 1 = tieng Viet. Tu cap nhat o do dai UTF-16 "
                        "(quen sua o nay la hong man hinh). KHONG truyen state = "
                        "MOI State nhan cung chu; den/nut nhieu State moi State mot "
                        "chu (Invalid/Valid) thi truyen state=k."),
        "inputSchema": {"type": "object", "properties": dict(_P, **{
            "screen_id": {"type": "string"},
            "index": {"type": "integer", "description": "Tu dpa_list_elements"},
            "out": {"type": "string", "description": "File ra (BAT BUOC)"},
            "en": {"type": "string"}, "vi": {"type": "string"},
            "state": {"type": "integer", "description": "Chi dat chu cho State nay (bo trong = moi State)"},
        }), "required": ["path", "screen_id", "index", "out"]},
    },
    {
        "name": "dpa_set_prop",
        "description": ("Dat thuoc tinh doi tuong: X, Y, Width, Height, ReadVar, "
                        "WriteVar, VisibleVar, BorderColor... Khoa ket thuc bang "
                        "'Color' nhan duoc ma hex '#RRGGBB'."),
        "inputSchema": {"type": "object", "properties": dict(_P, **{
            "screen_id": {"type": "string"},
            "index": {"type": "integer"},
            "props": {"type": "object", "description": "{ten_khoa: gia_tri}"},
            "out": {"type": "string", "description": "File ra (BAT BUOC)"},
        }), "required": ["path", "screen_id", "index", "props", "out"]},
    },
    # ---------------- v4: DOC THEM ----------------
    {
        "name": "dpa_lua",
        "description": ("Chuong trinh Lua cua HMI DOP-100/DIAScreen (giai base64): "
                        "ma nguon tung file, dia chi $ dieu khien Lua, co phai "
                        "mau trong mac dinh khong."),
        "inputSchema": {"type": "object", "properties": dict(_P),
                        "required": ["path"]},
    },
    {
        "name": "dpa_network",
        "description": ("Dich vu mang HMI mo ra khi chay: Modbus TCP server (bang "
                        "anh xa thanh ghi), FTP, VNC, Web Monitor (/RemoteMon/), "
                        "Remote Control, Lua debug, DIACloud, MQTT. Canh bao cong "
                        "dang bat ma con mat khau mac dinh. KHONG tra mat khau."),
        "inputSchema": {"type": "object", "properties": dict(_P),
                        "required": ["path"]},
    },
    {
        "name": "dpa_history",
        "description": ("Bo dem ghi du lieu (History/Data log): dia chi doc, so "
                        "word, chu ky lay mau, so mau, dieu kien cho phep, ten cot, "
                        "co xuat CSV khong."),
        "inputSchema": {"type": "object", "properties": dict(_P),
                        "required": ["path"]},
    },
    {
        "name": "dpa_validate",
        "description": ("Kiem file .dpa: giai nen, moi o do dai chuoi UTF-16, trung "
                        "ID man hinh, [END], Lua XML, dong goi lai trung tung byte. "
                        "Chay sau moi lan ghi truoc khi nap HMI."),
        "inputSchema": {"type": "object", "properties": dict(_P),
                        "required": ["path"]},
    },
    {
        "name": "dpa_export",
        "description": ("Xuat bang dia chi / canh bao / doi tuong ra CSV (UTF-8 BOM, "
                        "Excel mo dung tieng Viet). Chi tao file CSV moi, khong dung "
                        "vao .dpa."),
        "inputSchema": {"type": "object", "properties": dict(_P, **{
            "out_dir": {"type": "string", "description": "Thu muc ra"},
            "what": {"type": "array", "items": {"type": "string",
                     "enum": ["addresses", "alarms", "elements"]},
                     "description": "Mac dinh ca 3"},
        }), "required": ["path", "out_dir"]},
    },
    # ---------------- v4: GHI THEM ----------------
    {
        "name": "dpa_set_lua",
        "description": ("Thay ma Lua cua 1 file Lua trong project (mac dinh 'Main'). "
                        "Tu ma hoa base64 va tinh lai o do dai XML. Chua thu nap "
                        "HMI that - mo DIAScreen bam Compile truoc khi nap."),
        "inputSchema": {"type": "object", "properties": dict(_P, **{
            "code": {"type": "string", "description": "Ma Lua moi"},
            "name": {"type": "string", "description": "Ten file Lua, mac dinh Main"},
            "out": {"type": "string", "description": "File ra (BAT BUOC)"},
        }), "required": ["path", "code", "out"]},
    },
    {
        "name": "dpa_set_alarm",
        "description": ("Sua 1 canh bao co san theo so hieu (tu dpa_alarms): noi "
                        "dung tieng Anh/Viet, dia chi kich hoat, bat/tat."),
        "inputSchema": {"type": "object", "properties": dict(_P, **{
            "no": {"type": "integer", "description": "So canh bao"},
            "out": {"type": "string", "description": "File ra (BAT BUOC)"},
            "en": {"type": "string"}, "vi": {"type": "string"},
            "addr": {"type": "string",
                     "description": "Dia chi day du, vd '{Link2}1@W40001'"},
            "enabled": {"type": "boolean"},
        }), "required": ["path", "no", "out"]},
    },
    {
        "name": "dpa_replace_address",
        "description": ("Doi dia chi HANG LOAT tren ca project: moi o *Var* "
                        "(ReadVar, WriteVar, VisibleVar, AlarmVar, History...) VA "
                        "trong macro (cau lenh + toan hang, tu tinh lai do dai). "
                        "Giu tien to {Link2}1@ va bit .n. So tran '40085' = "
                        "'W40085'. Doi cheo A<->B an toan. Mac dinh dry_run."),
        "inputSchema": {"type": "object", "properties": dict(_P, **{
            "mapping": {"type": "object",
                        "description": "{cu: moi}, vd {\"40085\": \"40086\"}"},
            "dry_run": {"type": "boolean", "description": "Mac dinh true"},
            "include_macros": {"type": "boolean", "description": "Mac dinh true"},
            "out": {"type": "string", "description": "File ra, can khi dry_run=false"},
        }), "required": ["path", "mapping"]},
    },
    # ---------------- v5: DOC ----------------
    {
        "name": "dpa_element_detail",
        "description": ("MOI khoa cua 1 doi tuong + tung khoi State (chuoi da giai "
                        "ma). Dung de biet ten khoa truoc khi dpa_set_prop / "
                        "dpa_set_state."),
        "inputSchema": {"type": "object", "properties": dict(_P, **{
            "screen_id": {"type": "string"},
            "index": {"type": "integer", "description": "Tu dpa_list_elements"},
        }), "required": ["path", "screen_id", "index"]},
    },
    {
        "name": "dpa_screen_refs",
        "description": ("Nhung cho tro toi 1 man hinh: nut chuyen man, ban phim, "
                        "man nen, man khoi dong, macro doi man. Xem truoc khi xoa."),
        "inputSchema": {"type": "object", "properties": dict(_P, **{
            "screen_id": {"type": "string"},
        }), "required": ["path", "screen_id"]},
    },
    {
        "name": "dpa_recipe_data",
        "description": "Gia tri bang cong thuc [Recipe]: tung nhom, tung word.",
        "inputSchema": {"type": "object", "properties": dict(_P),
                        "required": ["path"]},
    },
    # ---------------- v5: GHI ----------------
    {
        "name": "dpa_set_state",
        "description": ("Dat khoa trong khoi State cua doi tuong: FontColor, "
                        "FgFillColor, FontSize0, FontBold... Khoa *Color nhan "
                        "'#RRGGBB'. state bo trong = moi trang thai (nut co 2: "
                        "0 tat, 1 bat)."),
        "inputSchema": {"type": "object", "properties": dict(_P, **{
            "screen_id": {"type": "string"}, "index": {"type": "integer"},
            "props": {"type": "object"},
            "state": {"type": "integer", "description": "Bo trong = tat ca"},
            "out": {"type": "string", "description": "File ra (BAT BUOC)"},
        }), "required": ["path", "screen_id", "index", "props", "out"]},
    },
    {
        "name": "dpa_copy_element",
        "description": ("THEM doi tuong bang cach chep 1 doi tuong co san (du moi "
                        "State) sang vi tri moi, cung man hoac man khac. Dat x/y "
                        "tuyet doi hoac dx/dy; props doi them ReadVar/WriteVar..."),
        "inputSchema": {"type": "object", "properties": dict(_P, **{
            "screen_id": {"type": "string"}, "index": {"type": "integer"},
            "to_screen": {"type": "string", "description": "Mac dinh cung man"},
            "x": {"type": "integer"}, "y": {"type": "integer"},
            "dx": {"type": "integer"}, "dy": {"type": "integer"},
            "props": {"type": "object"},
            "out": {"type": "string", "description": "File ra (BAT BUOC)"},
        }), "required": ["path", "screen_id", "index", "out"]},
    },
    {
        "name": "dpa_delete_element",
        "description": "Xoa 1 doi tuong (va moi State cua no). Index sau lui 1.",
        "inputSchema": {"type": "object", "properties": dict(_P, **{
            "screen_id": {"type": "string"}, "index": {"type": "integer"},
            "out": {"type": "string", "description": "File ra (BAT BUOC)"},
        }), "required": ["path", "screen_id", "index", "out"]},
    },
    {
        "name": "dpa_delete_screen",
        "description": ("Xoa 1 man hinh + doi tuong cua no. TU CHOI neu la man "
                        "khoi dong, hoac con cho tro toi (tru khi force=true)."),
        "inputSchema": {"type": "object", "properties": dict(_P, **{
            "screen_id": {"type": "string"},
            "force": {"type": "boolean"},
            "out": {"type": "string", "description": "File ra (BAT BUOC)"},
        }), "required": ["path", "screen_id", "out"]},
    },
    {
        "name": "dpa_set_screen",
        "description": "Doi ten man hinh (Anh/Viet) va mau nen.",
        "inputSchema": {"type": "object", "properties": dict(_P, **{
            "screen_id": {"type": "string"},
            "name_en": {"type": "string"}, "name_vi": {"type": "string"},
            "bg": {"type": "string", "description": "'#RRGGBB'"},
            "out": {"type": "string", "description": "File ra (BAT BUOC)"},
        }), "required": ["path", "screen_id", "out"]},
    },
    {
        "name": "dpa_set_comm",
        "description": ("Cau hinh COM cua HMI: baud, parity(0/1/2), databits, "
                        "stopbits, hmi_station, plc_station, timeout_ms, retry, "
                        "delay_ms. Doi thi phai doi khop phia STM32/PLC."),
        "inputSchema": {"type": "object", "properties": dict(_P, **{
            "link": {"type": "integer", "description": "Mac dinh 0 (Link2 o OTL)"},
            "baud": {"type": "integer"}, "parity": {"type": "integer"},
            "databits": {"type": "integer"}, "stopbits": {"type": "integer"},
            "hmi_station": {"type": "integer"}, "plc_station": {"type": "integer"},
            "timeout_ms": {"type": "integer"}, "retry": {"type": "integer"},
            "delay_ms": {"type": "integer"},
            "out": {"type": "string", "description": "File ra (BAT BUOC)"},
        }), "required": ["path", "out"]},
    },
    {
        "name": "dpa_set_network",
        "description": ("Bat/tat dich vu mang HMI, doi cong, doi mat khau (4-8 chu/"
                        "so). service: vnc | remote | web | lua_debug | ftp."),
        "inputSchema": {"type": "object", "properties": dict(_P, **{
            "service": {"type": "string",
                        "enum": ["vnc", "remote", "web", "lua_debug", "ftp"]},
            "enabled": {"type": "boolean"}, "port": {"type": "integer"},
            "password": {"type": "string"},
            "out": {"type": "string", "description": "File ra (BAT BUOC)"},
        }), "required": ["path", "service", "out"]},
    },
    {
        "name": "dpa_set_history",
        "description": ("Sua bo dem History: read_var, words, sample_cycle (so tho "
                        "nhu file), samples, columns {so_cot: ten}."),
        "inputSchema": {"type": "object", "properties": dict(_P, **{
            "no": {"type": "integer", "description": "Mac dinh 1"},
            "read_var": {"type": "string"}, "words": {"type": "integer"},
            "sample_cycle": {"type": "integer"}, "samples": {"type": "integer"},
            "columns": {"type": "object"},
            "out": {"type": "string", "description": "File ra (BAT BUOC)"},
        }), "required": ["path", "out"]},
    },
    {
        "name": "dpa_set_recipe",
        "description": "Ghi gia tri 1 nhom cong thuc (nhom tinh tu 1).",
        "inputSchema": {"type": "object", "properties": dict(_P, **{
            "group": {"type": "integer"},
            "values": {"type": "array", "items": {"type": "integer"}},
            "out": {"type": "string", "description": "File ra (BAT BUOC)"},
        }), "required": ["path", "group", "values", "out"]},
    },
    {
        "name": "dpa_batch",
        "description": ("Nhieu thao tac ghi, GHI 1 LAN: hong 1 buoc la khong ghi "
                        "gi. Moi buoc {op, ...tham so}; op: clone_screen, "
                        "restyle_screen, set_text, set_prop, set_state, "
                        "copy_element, delete_element, delete_screen, set_screen, "
                        "set_lua, set_alarm, replace_address, set_comm, "
                        "set_network, set_history, set_recipe. Tham so giong cong "
                        "cu cung ten (screen_id -> sid tu doi), bo path/out."),
        "inputSchema": {"type": "object", "properties": dict(_P, **{
            "steps": {"type": "array", "items": {"type": "object"}},
            "out": {"type": "string", "description": "File ra (BAT BUOC)"},
        }), "required": ["path", "steps", "out"]},
    },
]

READ_ONLY = {"dpa_info", "dpa_screens", "dpa_elements", "dpa_addresses",
             "dpa_alarms", "dpa_macros", "dpa_macro_calls", "dpa_comm",
             "dpa_recipes", "dpa_sections", "dpa_diff", "dpa_find", "dpa_search",
             "dpa_list_elements", "dpa_lua", "dpa_network", "dpa_history",
             "dpa_validate", "dpa_element_detail", "dpa_screen_refs",
             "dpa_recipe_data"}

# cong cu ghi don: ten cong cu -> (thao tac trong dpa_writer.OPS, doi ten tham so)
WRITE_OPS = {
    "dpa_set_state": "set_state", "dpa_copy_element": "copy_element",
    "dpa_delete_element": "delete_element", "dpa_delete_screen": "delete_screen",
    "dpa_set_screen": "set_screen", "dpa_set_comm": "set_comm",
    "dpa_set_network": "set_network", "dpa_set_history": "set_history",
    "dpa_set_recipe": "set_recipe",
}

# Gan nhan cho client: cong cu nao chi doc, cong cu nao tao file.
# Cong cu ghi KHONG pha huy: luon ra file moi, cam ghi de file nguon.
for _t in TOOLS:
    _ro = _t["name"] in READ_ONLY
    _t["annotations"] = {
        "title": _t["name"].replace("dpa_", "DPA ").replace("_", " "),
        "readOnlyHint": _ro,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,
    }

# v6: cong cu dang ky theo nhom trong t_*.py (xem dpa_core.REG)
import dpa_core                                            # noqa: E402
import t_lint, t_addr, t_screen, t_element, t_alarm_macro  # noqa: E402,F401
import t_lua_project, t_misc                               # noqa: E402,F401
import t_anh                                                # noqa: E402,F401
import t_exact, t_emu                                       # noqa: E402,F401  (v7: chính xác điểm ảnh + mô phỏng thật)
import t_lean                                              # noqa: E402,F401  (dọn gọn: phần tử chết, đối chiếu firmware)
import t_trend                                             # noqa: E402,F401  (07/10/2026: đồ thị lịch sử 9.1)

_dup = {t["name"] for t in TOOLS} & set(dpa_core.REG)
if _dup:
    raise RuntimeError("Trung ten cong cu: %s" % sorted(_dup))
TOOLS += dpa_core.tool_defs()


def call(name, a):
    if name in dpa_core.REG:
        return dpa_core.call(name, a)
    if name == "dpa_find":
        fs = sorted(glob.glob(a["pattern"], recursive=True))
        return {"count": len(fs),
                "files": [{"path": p, "size_mb": round(os.path.getsize(p) / 1048576, 2)}
                          for p in fs]}

    if name == "dpa_diff":
        return dpa.diff(a["path_a"], a["path_b"])

    if name == "dpa_preview":
        return dpw.render(a["path"], a["screen_id"], a["out_png"],
                          caps=a.get("caps"), demo=a.get("demo"),
                          scale=a.get("scale", 1),
                          state=a.get("state", 0), lang=a.get("lang", 0),
                          hide_types=a.get("hide_types"),
                          hide_indices=a.get("hide_indices"))

    if name == "dpa_validate":
        return dpw.validate(a["path"])

    if name == "dpa_export":
        return dpw.export_csv(a["path"], a["out_dir"],
                              tuple(a.get("what") or
                                    ("addresses", "alarms", "elements")))

    if name == "dpa_set_lua":
        return dpw.set_lua(a["path"], a["code"], a["out"], a.get("name", "Main"))

    if name == "dpa_set_alarm":
        return dpw.set_alarm(a["path"], a["no"], a["out"], a.get("en"),
                             a.get("vi"), a.get("addr"), a.get("enabled"))

    if name == "dpa_replace_address":
        return dpw.replace_address(a["path"], a["mapping"], a.get("out"),
                                   a.get("dry_run", True),
                                   a.get("include_macros", True))

    if name in WRITE_OPS:
        kw = {k: v for k, v in a.items() if k not in ("path", "out")}
        if "screen_id" in kw:
            kw["sid"] = kw.pop("screen_id")
        return dpw.apply(a["path"], a["out"], WRITE_OPS[name], **kw)

    if name == "dpa_batch":
        return dpw.batch(a["path"], a["steps"], a["out"])

    if name == "dpa_element_detail":
        return dpw.element_detail(a["path"], a["screen_id"], a["index"])

    if name == "dpa_screen_refs":
        return dpw.screen_refs(a["path"], a["screen_id"])

    if name == "dpa_list_elements":
        return dpw.list_elements(a["path"], a["screen_id"], a.get("limit", 200))

    if name == "dpa_clone_screen":
        return dpw.clone_screen(a["path"], a["screen_id"], a["new_id"], a["out"],
                                a.get("name_en"), a.get("name_vi"), a.get("bg"))

    if name == "dpa_restyle_screen":
        return dpw.restyle_screen(a["path"], a["screen_id"], a["out"],
                                  a.get("theme", "industrial-light"),
                                  a.get("radius", 14), a.get("accent_regs"))

    if name == "dpa_set_text":
        return dpw.set_text(a["path"], a["screen_id"], a["index"], a["out"],
                            a.get("en"), a.get("vi"), a.get("state"))

    if name == "dpa_set_prop":
        return dpw.set_prop(a["path"], a["screen_id"], a["index"], a["props"],
                            a["out"])

    data = dpa.load(a["path"])

    if name == "dpa_info":
        return {
            "file": a["path"],
            "app": dpa.app_info(data),
            "counts": {
                "screens": len(dpa.screens(data)),
                "elements": len(dpa.elements(data)),
                "addresses": len(dpa.addresses(data)),
                "alarms": len(dpa.alarms(data)),
                "macros": len(dpa.macros(data)),
            },
        }

    if name == "dpa_screens":
        return {"screens": dpa.screens(data)}

    if name == "dpa_elements":
        rows = dpa.elements(data, a.get("screen_id"))
        lim = a.get("limit", 200)
        return {"total": len(rows), "shown": min(len(rows), lim),
                "elements": rows[:lim]}

    if name == "dpa_addresses":
        rows = dpa.addresses(data, a.get("filter"))
        return {"count": len(rows), "addresses": rows}

    if name == "dpa_alarms":
        rows = dpa.alarms(data)
        return {"count": len(rows), "alarms": rows}

    if name == "dpa_macros":
        rows = dpa.macros(data)
        kind = a.get("kind")
        if kind:
            rows = [r for r in rows if r["kind"].lower() == kind.lower()]
        lim = a.get("limit", 60)
        return {"total": len(rows), "shown": min(len(rows), lim),
                "macros": rows[:lim]}

    if name == "dpa_macro_calls":
        return {"commands": dpa.macro_calls(data)}

    if name == "dpa_comm":
        return dpa.comm_info(data)

    if name == "dpa_recipes":
        return dpa.recipes(data)

    if name == "dpa_lua":
        return dpa.lua(data)

    if name == "dpa_network":
        return dpa.network(data)

    if name == "dpa_history":
        return {"buffers": dpa.history(data)}

    if name == "dpa_recipe_data":
        return dpa.recipe_data(data)

    if name == "dpa_sections":
        return {"sections": dpa.sections_census(data)}

    if name == "dpa_search":
        q = a["query"].lower()
        hits = {"screens": [], "elements": [], "alarms": [], "macros": [],
                "addresses": []}
        for s in dpa.screens(data):
            if q in (s["name"] + s["desc"]).lower():
                hits["screens"].append(s)
        for e in dpa.elements(data):
            if q in (e["label"] + e["read"] + e["write"]).lower():
                hits["elements"].append(e)
                if len(hits["elements"]) >= 40:
                    break
        for al in dpa.alarms(data):
            if q in (" ".join(al["messages"]) + al["addr"]).lower():
                hits["alarms"].append(al)
        for mc in dpa.macros(data):
            if any(q in ln.lower() for ln in mc["lines"]):
                hits["macros"].append(mc)
                if len(hits["macros"]) >= 20:
                    break
        for ad in dpa.addresses(data):
            if q in ad["addr"].lower():
                hits["addresses"].append(ad)
                if len(hits["addresses"]) >= 40:
                    break
        return {"query": a["query"],
                "found": {k: len(v) for k, v in hits.items()}, "hits": hits}

    raise ValueError("Khong co cong cu ten '%s'" % name)


def _send(msg):
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue

        mid, method = req.get("id"), req.get("method")

        if method == "initialize":
            want = (req.get("params") or {}).get("protocolVersion")
            _send({"jsonrpc": "2.0", "id": mid, "result": {
                "protocolVersion": want if want in PROTOCOLS else PROTOCOLS[0],
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": "dpa", "title": "Delta DOPSoft/DIAScreen .dpa",
                               "version": VERSION},
                "instructions": ("Doc/ghi project HMI Delta (.dpa). Cong cu ghi luon "
                                 "ra file moi qua 'out', cam ghi de file nguon, tu "
                                 "kiem cau truc truoc khi ghi. Sau khi ghi: chay "
                                 "dpa_validate, xem dpa_preview."),
            }})
        elif method in ("notifications/initialized", "initialized"):
            pass
        elif method == "ping":
            _send({"jsonrpc": "2.0", "id": mid, "result": {}})
        elif method == "tools/list":
            _send({"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}})
        elif method == "tools/call":
            p = req.get("params", {})
            try:
                name = p.get("name")
                out = call(name, p.get("arguments") or {})
                body = json.dumps(out, ensure_ascii=False, indent=1)
                # Tiết kiệm token (đo 02-03/10/2026: dpa_find_key/dpa_elements/dpa_macros trả 30-50 nghìn ký tự
                # mỗi lần). Quá 20.000 ký tự -> lưu bản đủ ra file, trả phần đầu + đường dẫn. Cần nguyên: day_du=true.
                if len(body) > 20000 and not (p.get("arguments") or {}).get("day_du"):
                    import tempfile
                    import time as _time
                    d_ = os.path.join(tempfile.gettempdir(), "mcp-dpa-ket-qua")
                    os.makedirs(d_, exist_ok=True)
                    full = os.path.join(d_, "%s_%d.json" % (name, int(_time.time())))
                    with open(full, "w", encoding="utf-8") as fh:
                        fh.write(body)
                    body = json.dumps({"cat_bot": True, "tool": name, "ky_tu_goc": len(body), "ban_du": full,
                                       "goi_y": "thu hẹp bằng limit / screen_id / bộ lọc, hoặc đọc file 'ban_du' "
                                                "bằng Grep; truyền day_du=true nếu thật sự cần nguyên",
                                       "dau": body[:6000]}, ensure_ascii=False)
                if len(body) > 190000:
                    # Không cắt giữa JSON: báo thiếu dữ liệu rõ ràng để khách thu hẹp truy vấn.
                    body = json.dumps({"truncated": True, "tool": name,
                                       "original_characters": len(body),
                                       "message": "Kết quả quá lớn; dùng limit, screen_id hoặc bộ lọc để thu hẹp truy vấn."},
                                      ensure_ascii=False)
                content = [{"type": "text", "text": body}]
                # Tra luon anh cho AI nhin - khong phai mo file PNG rieng.
                png = out.get("png") if isinstance(out, dict) else None
                if png and os.path.isfile(png) and os.path.getsize(png) < 4_000_000:
                    with open(png, "rb") as fh:
                        content.append({"type": "image", "mimeType": "image/png",
                                        "data": base64.b64encode(fh.read()).decode()})
                _send({"jsonrpc": "2.0", "id": mid,
                       "result": {"content": content}})
            except EXPECTED_ERRORS as exc:
                # loi da luong truoc -> bao gon, khong lam roi man hinh
                _send({"jsonrpc": "2.0", "id": mid, "result": {
                    "content": [{"type": "text", "text": "Loi: %s" % exc}],
                    "isError": True,
                }})
            except Exception as exc:
                # loi bat ngo -> kem stack trace de con go
                _send({"jsonrpc": "2.0", "id": mid, "result": {
                    "content": [{"type": "text",
                                 "text": "Loi khong luong truoc: %s\n%s"
                                         % (exc, traceback.format_exc()[-900:])}],
                    "isError": True,
                }})
        elif mid is not None:
            _send({"jsonrpc": "2.0", "id": mid,
                   "error": {"code": -32601,
                             "message": "Method khong ho tro: %s" % method}})


if __name__ == "__main__":
    main()

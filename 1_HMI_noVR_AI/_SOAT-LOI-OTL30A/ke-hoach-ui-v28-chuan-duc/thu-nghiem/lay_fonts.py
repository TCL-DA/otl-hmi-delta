# -*- coding: utf-8 -*-
"""AP0 / T-FONT - bien dich 1 file roi CHEP thu muc Fonts cua lan dich TRUOC KHI dong DIAScreen (DIAScreen xoa thu muc out
   khi thoat), in ten tung font duoc dong goi.   python lay_fonts.py <file.dpa> <thu muc ra>"""
import json, os, shutil, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa/emu')
import dia_compile as D
import dia_compile_check as C
from PIL import ImageFont

dpa, ra = sys.argv[1], sys.argv[2]
logs = []
kq = {'dpa': os.path.basename(dpa), 'font': []}
try:
    built = D.compile_dpa(dpa, None, log=logs.append, wait_build=120, close=False)
    fd = os.path.join(built, 'Fonts')
    dst = os.path.join(ra, 'Fonts_bien-dich')
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    shutil.copytree(fd, dst)
    for f in sorted(os.listdir(dst)):
        p = os.path.join(dst, f)
        e = {'file': f, 'bytes': os.path.getsize(p)}
        if f.lower().endswith('.ttf'):
            try:
                e['ten'] = ' / '.join(ImageFont.truetype(p, 20).getname())
            except Exception as ex:      # noqa: BLE001
                e['ten'] = 'khong doc duoc: %s' % ex
        kq['font'].append(e)
        print('%-16s %9d B  %s' % (f, e['bytes'], e.get('ten', '')))
    for f in os.listdir(built):
        if f.lower() in ('fonts.pkg',):
            print('co fonts.pkg', os.path.getsize(os.path.join(built, f)))
finally:
    print('don dep:', C.cleanup(), '| con DIAScreen:', D.dia_pids())
json.dump(kq, open(os.path.join(ra, 'fonts-dong-goi.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

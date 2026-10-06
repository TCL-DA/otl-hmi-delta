# -*- coding: utf-8 -*-
"""AP0 - buoc chuan bi: khao sat cac project MAU (Delta + may nay) de tim phan tu mau cho tung thu nghiem.
   python khao_sat_mau.py <thu muc ra>            -> khao-sat-mau.json + in tom tat
   Khong sua file nao. Chi doc."""
import collections, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import dpa_writer as W

OUT = sys.argv[1]
EX = 'C:/ProgramData/Delta Industrial Automation/DIAStudio/DIAScreen 1.8/ScrEditApp/Example/'
FILES = [
    EX + '1/Example2_Full_Element_Demo/Full_Element_Demo.dpa',
    EX + '1/Alarm function/Alarm function - EN.dpa',
    EX + '1/History function/History function.dpa',
    EX + '1/Example3_Temperature_Control_Demo/Temperature_Control_Demo.dpa',
    EX + '2/Labeling machine/Labeling machine - EN.dpa',
    EX + '2/Electrical industry/Electrical industry - EN.dpa',
    EX + '2/Extrusion rubber plate machine/Extrusion rubber plate machine - EN.dpa',
    EX + '3/Example1_CODESYS_Data_Exchange_Demo/CODESYS_Data_Exchange_Demo.dpa',
    EX + '4/Application toolbar/Application toolbar - EN.dpa',
    EX + '4/Start interface template/Start interface template  - EN.dpa',
    'C:/ProgramData/Delta Industrial Automation/HMI/DOPSoft 4.00.10/ScrEditApp/Example/DOP100_FullDemo.dpa',
    'F:/HMI/2025/1_Sang/HMI_AThanh.dpa',
    'F:/HMI/2025/1_Silo_120kg/HMI_AThanh_1112.dpa',
    'F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1002-v26.dpa',
]
# khoa dang quan tam (phan tu) -> thu nghiem
KEY_EL = re.compile(r'^(PosVary|SizeVary|ColorVary|RadiusVary|CenterVary|PositionOffsetVar|CtrlCurve\w*|RefereceCurve|'
                    r'StartAngle|EndAngle|InnerRadius\w*|opacity|nAngle|LineStyle|BdrDashType|Style|'
                    r'MonitorLine\w*|MonitoringLine\w*|WriteAddr\w*|Cursor\w*|KeyPad\w*|Keypad\w*|InputMode|'
                    r'UserName\w*|ShowUser\w*|HoldTime|MinHoldTime|PushTime|ConfirmScreenID|EnableShadowEffect)$')

tong = collections.Counter()
mau = collections.defaultdict(list)          # 'T.S' -> [(file, man, idx, w, h)]
khoa = collections.defaultdict(collections.Counter)      # key -> Counter(value)
khoa_mau = collections.defaultdict(list)     # key -> [(file, man, idx, loai, value)]
font = collections.Counter()
ket = {}
for f in FILES:
    ten = os.path.basename(f)
    try:
        head, ini = W.decode(f)
    except Exception as e:      # noqa: BLE001
        print('KHONG DOC DUOC', ten, e)
        continue
    theo = collections.Counter()
    for sid in W.screen_ids(ini):
        for idx, (el, sts) in enumerate(W.elements_of(ini, sid)):
            kv = W.block_kv(el)
            t = '%s.%s' % (kv.get('Type'), kv.get('SubType'))
            theo[t] += 1
            tong[t] += 1
            if len(mau[t]) < 4:
                mau[t].append((ten, sid, idx, kv.get('Width'), kv.get('Height')))
            for k, v in kv.items():
                if KEY_EL.match(k) and v not in ('', 'None', None):
                    if k == 'Style' and kv.get('Type') != '10':
                        continue
                    khoa[k]['%s|%s' % (t, v)] += 1
                    if len(khoa_mau[k + '=' + str(v)[:20]]) < 2:
                        khoa_mau[k + '=' + str(v)[:20]].append((ten, sid, idx, t))
            for st in sts:
                sk = W.block_kv(st)
                for k, v in sk.items():
                    if re.match(r'^FontName\d*$', k) or k == 'FontName':
                        font[W.getstr(st, k) if False else str(v)] += 1
    svg = ini.count(b'.svg') + ini.count(b'.SVG') + ini.count(b'.\x00s\x00v\x00g')
    ket[ten] = {'so_man': len(W.screen_ids(ini)), 'loai': dict(theo), 'svg': svg, 'bytes': len(ini)}
    print('%-52s man %-3d phan tu %-5d svg %-3d loai %d' % (ten[:52], len(W.screen_ids(ini)), sum(theo.values()), svg, len(theo)))

print('\n== LOAI PHAN TU (tong) + mau:')
for t, n in sorted(tong.items(), key=lambda kv: [int(x) if x.isdigit() else 999 for x in kv[0].split('.')]):
    print('  %-7s x%-5d %s' % (t, n, ' ; '.join('%s m%s#%s %sx%s' % (a[:22], b, c, d, e) for a, b, c, d, e in mau[t][:2])))
print('\n== KHOA QUAN TAM (gia tri hay gap):')
for k in sorted(khoa):
    print('  %-20s %s' % (k, ', '.join('%s x%d' % (v, n) for v, n in khoa[k].most_common(10))))
json.dump({'file': ket, 'mau': {k: v for k, v in mau.items()}, 'khoa': {k: dict(v) for k, v in khoa.items()},
           'khoa_mau': khoa_mau}, open(os.path.join(OUT, 'khao-sat-mau.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# -*- coding: utf-8 -*-
"""AP0 - bien dich lan luot cac ban thu bang chinh DIAScreen 1.8 (qua ham dpa_build cua bo cong cu; chi 1 DIAScreen moi luc).
   python bien_dich.py <ma> [<ma> ...]        -> emu/builds/OTL30A-T-<ma>/ ; in 1 dong tom tat moi ban.
   Sau moi ban: chep them thu muc Fonts + fonts.pkg cua lan dich (de biet DIAScreen dong goi font nao)."""
import glob, json, os, shutil, sys, time
sys.stdout.reconfigure(encoding='utf-8')
MCP = 'F:/Project/112_Quanly/mcp-dpa'
sys.path.insert(0, MCP)
sys.path.insert(0, MCP + '/emu')
import t_exact

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
OUT_ROOT = 'C:/ProgramData/Delta Industrial Automation/DIAStudio/DIAScreen 1.8/ScrEditApp/out'
kq = {}
# --cho N : gioi han cho ket qua bien dich N giay (ban thu de treo: khoi doi 420 s mac dinh); het gio thi DON DIAScreen
CHO = None
args = sys.argv[1:]
if '--cho' in args:
    CHO = int(args[args.index('--cho') + 1])
    del args[args.index('--cho'):args.index('--cho') + 2]
for ma in args:
    p = '%s/OTL30A-T-%s.dpa' % (HERE, ma)
    t0 = time.time()
    if CHO:
        import dia_compile, dia_compile_check
        d = t_exact.build_dir_for(p)
        logs = []
        try:
            dia_compile.compile_dpa(p, d, log=logs.append, wait_build=CHO)
            json.dump({'dpa': p, 'sha1': t_exact._sha(p)}, open(os.path.join(d, 'stamp.json'), 'w'))
            r = {'build': d, 'cache': False, 'log': logs, 'sap_khi_dong': dia_compile.LAST['sap'],
                 'canh_bao_kho_anh': dia_compile.LAST['canh_bao_kho_anh']}
        except RuntimeError as e:
            # giu lai ban trung gian cua man thu truoc khi dong (DIAScreen xoa thu muc out khi thoat)
            outs = sorted(glob.glob(OUT_ROOT + '/out*'), key=os.path.getmtime)
            giu = '%s/T-%s_bien-dich-do' % (HERE, ma)
            if outs:
                os.makedirs(giu, exist_ok=True)
                for f in glob.glob(outs[-1] + '/Screen_00090.*'):
                    shutil.copy2(f, giu)
            r = {'build': None, 'loi': str(e), 'log': logs, 'don': dia_compile_check.cleanup()}
    else:
        r = t_exact.dpa_build(p)
    dt = time.time() - t0
    b = r.get('build')
    tom = {'build': b, 'cache': r.get('cache'), 'giay': round(dt, 1), 'sap_khi_dong': r.get('sap_khi_dong'),
           'canh_bao_kho_anh': r.get('canh_bao_kho_anh'), 'loi': r.get('loi_cau_truc') or r.get('loi')}
    log = r.get('log') or []
    hop = [l for l in log if 'hộp thoại' in l or 'sập' in l.lower() or 'lỗi' in l.lower()]
    tom['hop_thoai'] = hop[:4]
    # thu muc out moi nhat -> Fonts
    if b and not r.get('cache'):
        outs = sorted(glob.glob(OUT_ROOT + '/out*'), key=os.path.getmtime)
        if outs:
            src = outs[-1]
            tom['out'] = os.path.basename(src)
            fd = os.path.join(src, 'Fonts')
            if os.path.isdir(fd):
                dst = os.path.join(b, 'Fonts')
                if os.path.isdir(dst):
                    shutil.rmtree(dst)
                shutil.copytree(fd, dst)
                tom['fonts'] = sorted(os.listdir(dst))
            pk = os.path.join(src, 'fonts.pkg')
            if os.path.isfile(pk):
                shutil.copy2(pk, os.path.join(b, 'fonts.pkg'))
    kq[ma] = tom
    print('T-%-7s %s' % (ma, json.dumps(tom, ensure_ascii=False)))
    if not b:
        print('   LOG:', json.dumps(r, ensure_ascii=False)[:1500])
json.dump(kq, open('%s/bien-dich_%s.json' % (HERE, time.strftime('%H%M%S')), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

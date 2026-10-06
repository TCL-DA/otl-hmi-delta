import sys, os, json, copy, re
sys.dont_write_bytecode=True
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_guard2 as G
K,W=G.K,G.W
A,ini=G.chup(K.SRC)
ds=json.load(open(G.DS_CHO_PHEP,encoding='utf8'))
print('baseline',G.so_chuc_nang(A,A,ds,'AP3')[0])
def probe(name,mutate,goi='AP3'):
    try:
        k=K.Kit28(); mutate(k); k.flush()
        path=os.path.join(os.path.dirname(__file__),name+'.dpa')
        open(path,'wb').write(W.encode(k.head,k.ini))
        B,_=G.chup(path); vp,ok=G.so_chuc_nang(A,B,ds,goi)
        print('PROBE',name,'VIOLATIONS',vp,'ACCEPTED',str(ok)[:320])
    except Exception as e: print('ERROR',name,repr(e))
probe('arbitrary_start_macro',lambda k:k.op('macro_write',sid='2',index=k.idx('2','10'),kind='AfterExecMacro',code='{Link2}1@W40001 = 1\n'))
probe('delete_screen_dangling',lambda k: k.op('delete_screen',sid='3',force=True))
probe('new_profile_unlocked',lambda k:k.op('copy_element',sid='2',index=k.idx('2','74'),to_screen='6',x=10,y=10,props={'GoToScreenID':0,'InterLockVar':'None','InterLockLevel':1}),goi='AP4')
for field,val in [('ValueCopyAddr10','{Link2}1@W40001'),('MemPos1','20'),('CurveEnable1','0')]:
    probe('chart_'+field,lambda k,f=field,v=val:k.op('set_prop',sid='2',index=k.idx('2','77'),props={f:v}),goi='AP2')
probe('trigger_address',lambda k:k.op('set_prop',sid='2',index=k.idx('2','108'),props={'TriggerVar':'{Link2}1@W40001'}),goi='AP2')
probe('write_link',lambda k:k.op('set_prop',sid='2',index=k.idx('2','10'),props={'WriteLink':'0'}),goi='AP2')
rule=next(m for m in ds['macro'] if m['ma']=='MOD-07b')
bg=A['mac_chu']['Application.BackgroundMacroLen']
base=[ln for ln in bg if not re.match(r'^\s*\{Link2\}1@W40001\s*=',ln)]+['BITON ({Link2}1@B12)','BITON ({Link2}1@B13)']
for name,line in [('assign',' {link2}1@w40001  = 0'),('fill','fill ( {link2}1@w40001, 0, 1)'),('range_fill','FILL({Link2}1@W40000, 0, 2)'),('mov','MOV({Link2}1@W40001, 0)'),('inline','IF $0 == 0 THEN {Link2}1@W40001 = 0')]:
    print('RULE',name,G._luat_macro(rule,bg,base+[line]))
probe('bg_range_fill',lambda k:k.op('macro_write',kind='BackgroundMacro',code='\n'.join(base+['FILL({Link2}1@W40000, 0, 2)'])+'\n'))
# Giữ dòng nhưng bỏ mọi điều kiện, điều kiện bắt buộc chỉ xuất hiện trong chú thích.
flat=[ln for ln in base if ln.split(' ')[0].upper() not in ('IF','ELSE','ENDIF','END') and '@B12' not in ln and '@B13' not in ln]+['# {Link2}1@B12 {Link2}1@B13']
probe('bg_no_conditions_comment_coils',lambda k:k.op('macro_write',kind='BackgroundMacro',code='\n'.join(flat)+'\n'))
# Kiểm thứ tự khoá cho các lời gọi Kit thật, không biên dịch.
k=K.Kit28()
for sid,pid in [('2','5'),('2','108')]:
    idx=k.idx(sid,pid); before=k.el(sid,idx)[0]; k.khoa(sid,idx,'{Link2}1@B12'); after=k.el(sid,idx)[0]
    keys=['InterLockLink','InterLockVar','InterLockLevel','InterLockViewMode','antialiasing']
    print('ORDER_LOCK',sid,pid,[(x,before.find(('\r\n'+x+'=').encode()),after.find(('\r\n'+x+'=').encode())) for x in keys])
idx=k.idx('2','77'); k.con_tro_do_thi('2',idx,{1:'$961'}); e=k.el('2',idx)[0]
print('ORDER_CHART',[(x,e.find(('\r\n'+x+'=').encode())) for x in ['EnableAnchorLine','ValueCopyAddr1','antialiasing']])

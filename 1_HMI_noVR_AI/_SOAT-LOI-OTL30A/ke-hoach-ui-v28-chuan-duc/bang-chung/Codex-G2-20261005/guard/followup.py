import sys, os, json
sys.dont_write_bytecode=True
sys.path.insert(0,'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_guard2 as G
K,W=G.K,G.W
_,ini=G.chup(K.SRC)
for sid,pid,keys in [('2','77',['ValueCopyAddr10','MemPos1','CurveEnable1','EnableAnchorLine']),('2','108',['TriggerVar','TriggerLink']),('2','10',['WriteVar','WriteLink'])]:
    el=next(e for e,s in W.elements_of(ini,sid) if W.getk(e,'nPartsID')==pid)
    print('ORIGINAL',sid,pid,{k:W.getk(el,k) for k in keys})
for name,goi in [('arbitrary_start_macro','AP3'),('delete_screen_dangling','AP3'),('new_profile_unlocked','AP4'),('chart_ValueCopyAddr10','AP2'),('chart_MemPos1','AP2'),('chart_CurveEnable1','AP2'),('trigger_address','AP2'),('write_link','AP2'),('bg_range_fill','AP3'),('bg_no_conditions_comment_coils','AP3')]:
    r=G.chay(K.SRC,os.path.join(os.path.dirname(__file__),name+'.dpa'),goi=goi)
    print('FULL_GUARD',name,'functional',r['vi_pham_chuc_nang'],'style',len(r['vi_pham_kieu']))

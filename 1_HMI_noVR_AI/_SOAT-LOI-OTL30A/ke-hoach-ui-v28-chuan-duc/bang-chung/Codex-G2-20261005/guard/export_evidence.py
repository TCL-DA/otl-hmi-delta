import sys,os,json
sys.dont_write_bytecode=True
sys.path.insert(0,'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_guard2 as G
K,W=G.K,G.W
out=os.path.dirname(__file__)
k=K.Kit28(); k.op('set_prop',sid='2',index=k.idx('2','77'),props={'CurveEnable10':1,'EnableAnchorLine':1,'ValueCopyAddr10':'{Link2}1@W40001'}); k.flush()
open(out+'/chart_active_copy10.dpa','wb').write(W.encode(k.head,k.ini))
rows=[]
for name,goi in [('arbitrary_start_macro','AP3'),('delete_screen_dangling','AP3'),('new_profile_unlocked','AP4'),('chart_ValueCopyAddr10','AP2'),('chart_active_copy10','AP2'),('chart_MemPos1','AP2'),('chart_CurveEnable1','AP2'),('trigger_address','AP2'),('write_link','AP2'),('bg_range_fill','AP3'),('bg_no_conditions_comment_coils','AP3')]:
    path=out+'/'+name+'.json'
    r=G.chay(K.SRC,out+'/'+name+'.dpa',goi=goi,ra=path)
    rows.append({'case':name,'method':'G.chay','goi':goi,'functional':len(r['vi_pham_chuc_nang']),'style':len(r['vi_pham_kieu']),'report':path})
json.dump(rows,open(out+'/results.json','w',encoding='utf8'),ensure_ascii=False,indent=2)
print(json.dumps(rows,ensure_ascii=False,indent=2))

# -*- coding: utf-8 -*-
"""Kiem bo cong cu GHI qua dung giao thuc MCP (stdio JSON-RPC)."""
import json, subprocess, sys, os, tempfile

SRC = r'C:\Users\truon\Desktop\GATE_DIASCREEN\HMI_OTL_NANGCAP.dpa'
TMP = tempfile.mkdtemp(prefix='dpatest_')

def rpc(reqs):
    p = subprocess.Popen([sys.executable, 'server.py'], stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         cwd=os.path.dirname(os.path.abspath(__file__)))
    inp = ''.join(json.dumps(r)+'\n' for r in reqs).encode('utf-8')
    out, err = p.communicate(inp, timeout=300)
    res=[]
    for line in out.decode('utf-8','replace').splitlines():
        line=line.strip()
        if line:
            try: res.append(json.loads(line))
            except Exception: pass
    return res, err.decode('utf-8','replace')

def call(i, name, args): return {"jsonrpc":"2.0","id":i,"method":"tools/call",
                                 "params":{"name":name,"arguments":args}}

reqs=[{"jsonrpc":"2.0","id":0,"method":"initialize","params":{}},
      {"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}},
      call(2,'dpa_preview',{"path":SRC,"screen_id":"21",
                            "out_png":os.path.join(TMP,'p21.png')}),
      call(3,'dpa_list_elements',{"path":SRC,"screen_id":"21","limit":3}),
      call(4,'dpa_clone_screen',{"path":SRC,"screen_id":"21","new_id":30,
                                 "out":os.path.join(TMP,'clone.dpa'),
                                 "name_en":"TEST30","name_vi":"THU 30"}),
      call(5,'dpa_set_text',{"path":os.path.join(TMP,'clone.dpa'),"screen_id":"30",
                             "index":1,"out":os.path.join(TMP,'txt.dpa'),
                             "vi":"NHIỆT HẠT ĐỔI"}),
      call(6,'dpa_restyle_screen',{"path":SRC,"screen_id":"2",
                                   "out":os.path.join(TMP,'style.dpa'),
                                   "theme":"industrial-light",
                                   "accent_regs":{"40062":"#E5670B"}}),
      call(7,'dpa_set_prop',{"path":SRC,"screen_id":"21","index":0,
                             "props":{"X":99,"Y":88},
                             "out":os.path.join(TMP,'prop.dpa')}),
      call(8,'dpa_preview',{"path":SRC,"screen_id":"21",
                            "out_png":os.path.join(TMP,'p21_caps.png'),
                            "caps":{"40131":0,"40133":0}}),
      call(9,'dpa_screens',{"path":os.path.join(TMP,'clone.dpa')}),
     ]
res, err = rpc(reqs)
byid={r.get('id'):r for r in res}
print("thu muc thu:", TMP)
tools=byid.get(1,{}).get('result',{}).get('tools',[])
print("so cong cu:", len(tools))
print("cong cu ghi:", [t['name'] for t in tools if t['name'] in
      ('dpa_preview','dpa_list_elements','dpa_clone_screen','dpa_restyle_screen',
       'dpa_set_text','dpa_set_prop')])
LABEL={2:'dpa_preview',3:'dpa_list_elements',4:'dpa_clone_screen',5:'dpa_set_text',
       6:'dpa_restyle_screen',7:'dpa_set_prop',8:'dpa_preview(caps)',9:'dpa_screens'}
ok=0
for i in range(2,10):
    r=byid.get(i,{}).get('result',{})
    bad=r.get('isError')
    txt=(r.get('content') or [{}])[0].get('text','')[:150].replace('\n',' ')
    print("  %-2d %-20s %s  %s" % (i, LABEL[i], 'LOI ' if bad else 'DAT ', txt))
    if not bad: ok+=1
print("\nket qua: %d/8 dat" % ok)
if err.strip(): print("stderr:", err[:400])

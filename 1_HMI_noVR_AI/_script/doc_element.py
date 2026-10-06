import sys, re
sys.path.insert(0, r"C:\Users\truon\.claude\skills\dopsoft-dpa\scripts")
import dpa_parser as P
def kv(block):
    out = {}
    for line in block.split(b"\r\n"):
        if b"=" in line:
            k, _, v = line.partition(b"=")
            out.setdefault(k.strip().decode("latin1","replace"), v.strip().decode("latin1","replace"))
    return out
def hx(v):
    v=int(v); return "#%02X%02X%02X" % (v & 255, (v>>8)&255, (v>>16)&255)
def load(path):
    data = P.load(path)
    marks = [(m.start(), m.group(1).decode()) for m in re.finditer(rb"\[(Screen|Element|State)\]\r\n", data)]
    sid=None; cur=None; items=[]
    for k,(off,kind) in enumerate(marks):
        end = marks[k+1][0] if k+1 < len(marks) else len(data)
        d = kv(data[off:end])
        if kind=="Screen": sid=d.get("ID"); cur=None
        elif kind=="Element": cur={"sid":sid,"el":d,"sts":[]}; items.append(cur)
        elif cur is not None: cur["sts"].append(d)
    return items
if __name__ == "__main__":
    items = load(r"F:\Project\113_HMI\1_HMI_noVR_AI\OTL-30A-AI-1001-v13.dpa")
    for i,e in enumerate([x for x in items if x["sid"]=="1"]):
        d=e["el"]
        if d.get("Type")=="1" and d.get("Height")=="106":
            print("idx=%-3d x=%-4s %s" % (i, d.get("X"),
                [(s.get("Picture Name"), hx(s.get("TransColor",0)), "W%sxH%s"%(s.get("PictureWidth"),s.get("PictureHeight"))) for s in e["sts"]]))

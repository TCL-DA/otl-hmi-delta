# -*- coding: utf-8 -*-
"""MOT nguon so duy nhat cho man 1 (SELECT) cua OTL-30A.

Chay:  python v18.py ghi    -> sinh OTL-30A-AI-1001-v18.dpa tu v17
       python v18.py ve     -> ve ban thiet ke THIET-KE_man1_v6_OFF/ON.png
Cung mot bang G + F nen file va ban thiet ke GIONG NHAU do cau tao.
"""
import sys, os
sys.path.insert(0, r"F:/Project/112_Quanly/mcp-dpa")

# ---------------------------------------------------------------- mau
CARD="#ECEEEF"; PAGE="#C9CCD0"; BLACK="#1A1A1A"; RED="#D32F2F"
INK="#141414"; LBL="#4A4F55"; UNIT="#6E7378"; LINE="#A9ADB2"
WHITE="#FFFFFF"; SUB="#A5A8AC"; HAIR="#CDD0D3"

def rgb(h): h=h.lstrip("#"); return tuple(int(h[i:i+2],16) for i in (0,2,4))

# ---------------------------------------------------------------- bang toa do
TILEX = [12 + 114*i for i in range(6)]
G = {
 "hdr":(0,0,700,56), "hdr_red":(12,10,7,38), "title":(28,10,380,28),
 "sub":(28,38,380,14), "back":(628,10,60,38), "alarm":(12,66,676,56),
 "card_L":(12,190,400,150), "card_P":(420,190,130,150), "card_C":(558,190,130,150),
 "bar_L":(24,199,4,20), "bar_P":(432,199,4,20), "bar_C":(570,199,4,20),
 "ttl_L":(34,197,250,22), "ttl_P":(442,197,100,22), "ttl_C":(580,197,100,22),
 "lbl_net":(24,224,180,18), "num_net":(24,240,86,36), "u_net":(114,244,20,22),
 "lamp":(140,248,24,24),
 "lbl_tgt":(228,224,180,18), "num_tgt":(228,240,86,36), "u_tgt":(318,244,20,22),
 "lbl_auto":(24,288,180,18), "tgl":(24,302,110,36),
 "lbl_fd":(228,288,180,18), "num_fd":(228,304,86,36), "u_fd":(318,308,16,22),
 "div":(216,228,2,102),
 "ico_P":(430,236,110,62), "name_P":(430,302,110,24),
 "lbl_mix":(568,224,112,18), "num_mix":(568,246,86,40), "u_mix":(658,258,16,24),
}
for i,x in enumerate(TILEX):
    G["tile%d"%i]=(x,346,106,140); G["tlbl%d"%i]=(x,350,106,24); G["tico%d"%i]=(x,376,106,106)
for i in range(5):
    G["btn%d"%i]=(12+137*i,128,128,56)

# chu: (co, dam, mau, can le) - 33 = trai, 34 = giua
F = {
 "title":(22,1,WHITE,"33"), "sub":(12,1,SUB,"33"),
 "ttl":(14,1,INK,"33"), "lbl":(12,1,LBL,"33"),
 "num":(26,1,INK,"33"), "num_mix":(30,1,INK,"33"), "unit":(14,1,UNIT,"34"),
 "btn":(14,1,WHITE,"34"), "tile":(14,1,INK,"34"), "name":(14,1,INK,"34"),
}
TXT = {
 "title":"ROASTER CONTROL",
 "sub":"OTL-30A  \u00b7  Main menu",
 "ttl_L":"LOADER & WEIGHT", "ttl_P":"PROFILE", "ttl_C":"COOLING",
 "lbl_net":"Net weight (kg)", "lbl_tgt":"Target weight (kg)",
 "lbl_auto":"Auto loader", "lbl_fd":"Feeder blow time (s)",
 "lbl_mix":"Mix + cool (s)",
 "u_net":"kg", "u_tgt":"kg", "u_fd":"s", "u_mix":"s",
 "btn":["Switch to AUTO","Settings","Preheat","PC Control","Auto mode"],
 "tile":["Loader","Destoner","Afterburner","Drum + Air","Mixer","Cooling"],
}
VAL = {"num_net":"0.0","num_tgt":"0.0","num_fd":"0","num_mix":"0","name_P":"P01 ARABICA"}

# ---------------------------------------------------------------- chi so trong v17
IDX = {
 "hdr":0, "hdr_red":50, "title":55, "sub":56, "back":46, "alarm":28, "alarm2":35,
 "card_L":5, "card_P":3, "card_C":2, "bar_L":51, "bar_P":52, "bar_C":53,
 "ttl_L":57, "ttl_P":45, "ttl_C":58,
 "lbl_net":17, "num_net":16, "u_net":18, "lamp":19,
 "lbl_tgt":15, "num_tgt":23, "lbl_auto":26, "tgl":25,
 "lbl_fd":27, "num_fd":24, "ico_P":44, "name_P":4,
 "lbl_mix":13, "num_mix":12, "u_mix":14,
 "btn0":32, "btn1":34, "btn2":48, "btn3":30, "btn4":49,
 "bg0":31, "bg1":33, "bg2":47, "bg3":29,          # vat nen sau 4 nut dau
}
TILE_IDX = [(6,7,8),(9,10,11),(20,21,22),(38,39,40),(41,42,43),(1,36,37)]
DEL = 54                                          # vach do thua ben trai bang canh bao

FILLK = ("FgColor","BgColor","FgFillColor","FgFillEndColor","FgFillStopColor0","FgFillStopColor1")

# ================================================================ GHI FILE
def ghi(src, out):
    import dpa_writer as dpw
    import t_element, t_anh, t_screen, t_addr, t_lint, t_misc, t_alarm_macro  # noqa
    S=[]
    def pos(idx, key):
        x,y,w,h = G[key]
        S.append({"op":"set_prop","sid":"1","index":idx,
                  "props":{"X":str(x),"Y":str(y),"Width":str(w),"Height":str(h)}})
    def radius(idx, r):
        S.append({"op":"set_prop","sid":"1","index":idx,
                  "props":{"RoundRadius":str(r),"EnableCustomRadius":"1",
                           "RoundRadiusLTVar":str(r),"RoundRadiusRTVar":str(r),
                           "RoundRadiusLBVar":str(r),"RoundRadiusRBVar":str(r)}})
    def font(idx, fkey, state=None):
        sz,bold,col,al = F[fkey]
        p={"FontSize0":str(sz),"FontSize1":str(sz),"FontName0":"Arial","FontName1":"Arial",
           "FontBold":str(bold),"FontColor":col,"FontAlign":al}
        d={"op":"set_state","sid":"1","index":idx,"props":p}
        if state is not None: d["state"]=state
        S.append(d)
    def fill(idx, col, state=None, **extra):
        p={k:col for k in FILLK}; p.update(extra)
        d={"op":"set_state","sid":"1","index":idx,"props":p}
        if state is not None: d["state"]=state
        S.append(d)
    def text(idx, en, vi=None):
        d={"op":"set_text","sid":"1","index":idx,"en":en}
        if vi is not None: d["vi"]=vi          # KHONG dung toi khe tieng Viet neu khong bao
        S.append(d)

    # --- tieu de
    pos(IDX["hdr"],"hdr"); radius(IDX["hdr"],0)
    pos(IDX["hdr_red"],"hdr_red"); radius(IDX["hdr_red"],0)
    pos(IDX["title"],"title"); font(IDX["title"],"title"); text(IDX["title"],TXT["title"])
    pos(IDX["sub"],"sub");   font(IDX["sub"],"sub");       text(IDX["sub"],TXT["sub"])
    pos(IDX["back"],"back"); radius(IDX["back"],6)
    # --- bang canh bao
    pos(IDX["alarm"],"alarm"); pos(IDX["alarm2"],"alarm")
    # --- 5 nut
    for i in range(5):
        pos(IDX["btn%d"%i],"btn%d"%i); radius(IDX["btn%d"%i],4)
        font(IDX["btn%d"%i],"btn")
        text(IDX["btn%d"%i],TXT["btn"][i])
    for i in range(4):                       # vat nen chui dung duoi nut
        pos(IDX["bg%d"%i],"btn%d"%[0,1,2,3][i] if False else "btn%d"%i)
        radius(IDX["bg%d"%i],4)
    # --- 3 the
    for k in ("card_L","card_P","card_C"): pos(IDX[k],k); radius(IDX[k],8)
    for k in ("bar_L","bar_P","bar_C"):    pos(IDX[k],k); radius(IDX[k],0)
    for k in ("ttl_L","ttl_P","ttl_C"):
        pos(IDX[k],k); font(IDX[k],"ttl"); text(IDX[k],TXT[k])
    # --- noi dung the NAP LIEU
    for k in ("lbl_net","lbl_tgt","lbl_auto","lbl_fd","lbl_mix"):
        pos(IDX[k],k); font(IDX[k],"lbl"); text(IDX[k],TXT[k])
    for k in ("num_net","num_tgt","num_fd"): pos(IDX[k],k); font(IDX[k],"num")
    pos(IDX["num_mix"],"num_mix"); font(IDX["num_mix"],"num_mix")
    pos(IDX["u_net"],"u_net"); font(IDX["u_net"],"unit"); text(IDX["u_net"],TXT["u_net"])
    pos(IDX["u_mix"],"u_mix"); font(IDX["u_mix"],"unit"); text(IDX["u_mix"],TXT["u_mix"])
    pos(IDX["tgl"],"tgl"); pos(IDX["lamp"],"lamp")
    # --- the HO SO
    pos(IDX["ico_P"],"ico_P")
    pos(IDX["name_P"],"name_P"); font(IDX["name_P"],"name")
    # --- 6 o thiet bi
    for i,(r,ic,lb) in enumerate(TILE_IDX):
        pos(r,"tile%d"%i); radius(r,8)
        pos(ic,"tico%d"%i); pos(lb,"tlbl%d"%i)
        font(lb,"tile"); font(lb,"tile",1)
        S.append({"op":"set_state","sid":"1","index":lb,"state":1,"props":{"FontColor":RED}})
        text(lb,TXT["tile"][i])
    # --- them 3 chi tiet con thieu (chep tu doi tuong co san)
    x,y,w,h = G["u_tgt"]
    S.append({"op":"copy_element","sid":"1","index":IDX["u_net"],"x":x,"y":y,
              "props":{"Width":str(w),"Height":str(h)}})
    x,y,w,h = G["u_fd"]
    S.append({"op":"copy_element","sid":"1","index":IDX["u_net"],"x":x,"y":y,
              "props":{"Width":str(w),"Height":str(h)}})
    x,y,w,h = G["div"]
    S.append({"op":"copy_element","sid":"1","index":IDX["bar_L"],"x":x,"y":y,
              "props":{"Width":str(w),"Height":str(h)}})
    # chu cho 2 don vi vua chep + mau cho duong ke (chi so moi = cuoi danh sach)
    S.append({"op":"set_text","sid":"1","index":59,"en":TXT["u_tgt"],"vi":TXT["u_tgt"]})
    S.append({"op":"set_text","sid":"1","index":60,"en":TXT["u_fd"], "vi":TXT["u_fd"]})
    r,g,b = rgb(HAIR)                      # Delta luu mau dang so R + G*256 + B*65536
    cv = str(r + g*256 + b*65536)          # chuoi "#RRGGBB" KHONG tu doi khi khoa chua co san
    S.append({"op":"set_state","sid":"1","index":61,
              "props":{k:cv for k in FILLK}})
    # --- xoa vach do thua (LAM CUOI vi xoa lam doi chi so)
    S.append({"op":"delete_element","sid":"1","index":DEL})
    print("so buoc:", len(S))
    res = dpw.batch(src, S, out)
    print("GHI XONG ->", out, "| buoc chay:", len(res["results"]))

# ================================================================ VE THIET KE
def ve(out, on=False):
    from PIL import Image, ImageDraw, ImageFont
    S=2
    FD="C:/Windows/Fonts/"
    def fo(sz,bold): return ImageFont.truetype(FD+("arialbd.ttf" if bold else "arial.ttf"), sz*S)
    im=Image.new("RGB",(700*S,510*S), rgb(PAGE)); d=ImageDraw.Draw(im)
    AS="F:/Project/113_HMI/1_HMI_noVR_AI/Assets/"
    V5=AS+"261001_HMI-Black-From-Image-v5/png-transparent/"
    OF=AS+"261001_HMI-v5-OFF-ON/OFF/png-transparent/"
    ON=AS+"261001_HMI-v5-OFF-ON/ON/png-transparent/"
    def R(key, fill, r=0, outline=None):
        x,y,w,h=G[key]; bb=[x*S,y*S,(x+w)*S-1,(y+h)*S-1]
        if r: d.rounded_rectangle(bb,radius=r*S,fill=fill,outline=outline,width=S)
        else: d.rectangle(bb,fill=fill,outline=outline,width=S)
    def T(key, s, fkey, col=None):
        x,y,w,h=G[key]; sz,bold,c,al=F[fkey]; f=fo(sz,bold)
        bb=d.textbbox((0,0),s,font=f); tw,th=bb[2]-bb[0],bb[3]-bb[1]
        ty=y*S+(h*S-th)//2-bb[1]
        tx=x*S+(w*S-tw)//2 if al=="34" else x*S+S
        d.text((tx,ty),s,font=f,fill=rgb(col or c))
    def ICO(key, path, px):
        x,y,w,h=G[key]
        g=Image.open(path).convert("RGBA"); b=Image.new("RGBA",g.size,rgb(CARD)+(255,))
        g=Image.alpha_composite(b,g).convert("RGB").resize((px*S,px*S), Image.LANCZOS)
        im.paste(g,(x*S+(w*S-px*S)//2, y*S+(h*S-px*S)//2))
    # tieu de
    R("hdr", rgb(BLACK)); R("hdr_red", rgb(RED))
    T("title", TXT["title"], "title"); T("sub", TXT["sub"], "sub")
    R("back", rgb(CARD), r=6, outline=(70,70,70)); ICO("back", V5+"01_back_256.png", 24)
    # bang canh bao
    R("alarm", rgb(CARD), r=6, outline=rgb(LINE))
    x,y,w,h=G["alarm"]
    d.rectangle([(x+1)*S,(y+1)*S,(x+w-2)*S,(y+22)*S], fill=(220,222,224))
    d.line([(x+1)*S,(y+23)*S,(x+w-2)*S,(y+23)*S], fill=rgb(LINE), width=S)
    d.line([(x+1)*S,(y+39)*S,(x+w-2)*S,(y+39)*S], fill=rgb(HAIR), width=S)
    d.line([536*S,(y+1)*S,536*S,(y+h-2)*S], fill=rgb(LINE), width=S)
    d.text((24*S,(y+4)*S),"Message",font=fo(12,1),fill=rgb(INK))
    d.text((548*S,(y+4)*S),"Trigger",font=fo(12,1),fill=rgb(INK))
    d.rectangle([(x+w-14)*S,(y+1)*S,(x+w-2)*S,(y+h-2)*S], fill=(246,247,248), outline=rgb(HAIR))
    d.rectangle([(x+w-12)*S,(y+3)*S,(x+w-4)*S,(y+9)*S], fill=(150,154,158))
    d.rectangle([(x+w-12)*S,(y+h-10)*S,(x+w-4)*S,(y+h-4)*S], fill=(150,154,158))
    # 5 nut
    for i in range(5):
        R("btn%d"%i, rgb(RED) if on else rgb(BLACK), r=4)
        T("btn%d"%i, TXT["btn"][i], "btn")
    # 3 the
    for k,t in (("card_L","ttl_L"),("card_P","ttl_P"),("card_C","ttl_C")):
        R(k, rgb(CARD), r=8, outline=rgb(LINE))
    for k in ("bar_L","bar_P","bar_C"): R(k, rgb(RED))
    for k in ("ttl_L","ttl_P","ttl_C"): T(k, TXT[k], "ttl")
    R("div", rgb(HAIR))
    # the NAP LIEU
    for k in ("lbl_net","lbl_tgt","lbl_auto","lbl_fd","lbl_mix"): T(k, TXT[k], "lbl")
    T("num_net", "61.7" if on else VAL["num_net"], "num")
    T("num_tgt", "60.0" if on else VAL["num_tgt"], "num")
    T("num_fd",  "12"   if on else VAL["num_fd"],  "num")
    T("num_mix", "180"  if on else VAL["num_mix"], "num_mix")
    for k in ("u_net","u_tgt","u_fd","u_mix"): T(k, TXT[k], "unit")
    x,y,w,h=G["tgl"]
    d.rounded_rectangle([(x)*S,(y+4)*S,(x+58)*S,(y+32)*S], radius=14*S,
                        fill=rgb(RED) if on else (150,154,158))
    kx = 32 if on else 2
    d.ellipse([(x+kx)*S,(y+7)*S,(x+kx+22)*S,(y+29)*S], fill=(255,255,255),
              outline=(120,124,128), width=S)
    d.text(((x+66)*S,(y+10)*S), "ON" if on else "OFF", font=fo(14,1),
           fill=rgb(RED) if on else rgb(LBL))
    x,y,w,h=G["lamp"]
    d.ellipse([x*S,y*S,(x+w)*S-1,(y+h)*S-1], fill=rgb(RED) if on else (176,180,184))
    # the HO SO
    ICO("ico_P", V5+"02_profile_256.png", 52)
    T("name_P", VAL["name_P"], "name")
    # 6 o thiet bi
    DEV=["03_loader","04_destoner","05_afterburner","06_drum-air","07_mixer","08_cooling"]
    for i,ic in enumerate(DEV):
        R("tile%d"%i, rgb(CARD), r=8, outline=rgb(RED) if on else rgb(LINE))
        T("tlbl%d"%i, TXT["tile"][i], "tile", RED if on else INK)
        ICO("tico%d"%i, (ON+"%s_ON_256.png"%ic) if on else (OF+"%s_OFF_256.png"%ic), 96)
    im.save(out); print("ve xong", out)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv)>1 else "ve"
    B = r"F:/Project/113_HMI/1_HMI_noVR_AI/"
    if cmd=="ghi":
        ghi(B+"OTL-30A-AI-1001-v17.dpa", B+"OTL-30A-AI-1001-v19.dpa")
    else:
        ve(B+"THIET-KE_man1_v7_OFF.png", on=False)
        ve(B+"THIET-KE_man1_v7_ON.png",  on=True)

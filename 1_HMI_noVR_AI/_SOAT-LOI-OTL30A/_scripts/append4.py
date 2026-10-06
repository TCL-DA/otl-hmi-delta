# -*- coding: utf-8 -*-
import sys, io, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, r"F:/Project/112_Quanly/mcp-dpa")
import dpa_parser as dpa
B=r"F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A"
try: scr={str(s["id"]):(s.get("name") or "") for s in dpa.app_info(r"F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1002-v23.dpa").get("screens",[])}
except Exception: scr={}
def snm(s):
    n=scr.get(str(s),""); return "Man %s%s"%(s,(" - "+n) if n else "")
P=json.load(open(B+"/loi_pass4.json",encoding="utf-8"))
P4b=json.load(open(B+"/loi_pass4b.json",encoding="utf-8"))
L=["\n---\n","# PHAN E — LOI HIEN THI BO SUNG (Pass 4)\n",
   "> E1: chong CHU/SO/ANH (Phan A chi tinh nut-nut) — chac chan. E2: so khong co don vi ke ben (ra lai field thoi gian mm:ss/dem). E7: trung dia chi doc.\n"]
n=[0]
def dump(items,title,fmt):
    L.append("\n## %s (%d)\n"%(title,len(items)))
    for it in items:
        n[0]+=1; L.append("%d. %s"%(n[0],fmt(it)))
dump(P["E1"],"Chong hien thi chu/so/anh",
     lambda it:"%s | el#%s(%s \"%s\") chong el#%s(%s \"%s\") | %s px2"%(
       snm(it["screen"]),it["a"],it["a_kind"],(it["a_lbl"] or "")[:16],it["b"],it["b_kind"],(it["b_lbl"] or "")[:16],it["area"]))
dump(P4b["E7"],"Cung dia chi doc hien nhieu lan tren 1 man",
     lambda it:"%s | doc `%s` hien %s lan (el %s)"%(snm(it["screen"]),it["read"],it["n"],it["els"]))
dump(P["E2"],"[Can ra] Gia tri so KHONG co don vi ke ben",
     lambda e:"%s | el#%s %s"%(snm(e["screen"]),e["index"],e["kind"]))
disp=n[0]

L.append("\n---\n# PHAN F — DIEM THIEU THONG MINH (UX kem khon)\n")
m=[0]
def dumpf(items,title,fmt):
    L.append("\n## %s (%d)\n"%(title,len(items)))
    for it in items:
        m[0]+=1; L.append("%d. %s"%(m[0],fmt(it)))
dumpf(P["S3"],"O NHAP so KHONG co gioi han min/max (nhap bua gia tri nguy hiem)",
     lambda e:"%s | el#%s | ghi `%s`"%(snm(e["screen"]),e["index"],e.get("read")))
dumpf(P["S2"],"Nut PHA HUY (delete/clear/reset)",
     lambda e:"%s | el#%s \"%s\" | goto=%s"%(snm(e["screen"]),e["index"],e.get("label"),e.get("goto")))
# curated
CUR=[
"Man 10 History & man 23 Operation Log de TRONG — khong nap/hien du lieu (thieu xu ly empty-state)",
"Hop thoai Delete (man 8) va Delete all (man 11) KHONG co nut Cancel/No — khong the huy",
"Doi che do Auto/Manual chi bao 'OK' sau khi doi — khong hoi xac nhan TRUOC khi doi",
"RoR hien bang SO (8.2 / 4.1) nhung khong co mui ten xu huong tang/giam — kho doc nhanh",
"So hieu Profile hien dang THAP PHAN (vd 123.4) thay vi so nguyen — vo nghia voi nguoi dung",
"Nut Back/Next/Exit cung 1 icon mui ten 2 chieu — nguoi dung khong doan duoc huong",
"Khong co nut DUNG GAS KHAN CAP noi bat tren man chinh (an toan)",
"Cac trang Setup khong co nut Save ro rang — khong biet da luu hay chua (thieu phan hoi)",
"Nhieu man trung lap (2≈31, 6≈12≈13, 21≈22) thay vi tai dung 1 man — kho bao tri, de lech",
"O nhap 'Target weight' va 'Setup (kg)' khong hien pham vi hop le cho nguoi nhap",
"Toggle (Auto loader, AutoEscape, Premix...) khong co nhan TRANG THAI hien tai (ON/OFF) ro rang",
"Nhan viet tat kho hieu (W ThresHigh, DifHigh, DifMedium) — khong giai thich",
"Hop thoai dinh goc trai-tren, khong noi bat giua man — de bo sot thong bao quan trong",
"Cot Time/Date trong danh sach Profile chong nhieu gia tri — khong the doc tung me",
"Thumbnail Profile (man 7) la hop den 1 vach — khong giup phan biet me nao voi me nao",
"Icon trang thai thiet bi deu DEN-TRANG, khong mau — khong phan biet chay/dung/loi bang mau",
"Khong co xac nhan khi Switch to AUTO giua luc dang co me (rui ro thao tac)",
"Man SELECT nut cam kieu CU (21/22) con sot — nguoi dung co the lac vao giao dien bo hoang",
"Thong bao loi (vd 287 Mb Vacuum Error) nam lan trong bang, khong popup noi bat",
"Khong co chi dan/tooltip cho cac o nhap chuyen mon (gas step %, afterburner delay)",
]
L.append("\n## [Dinh tinh] Diem thiet ke thieu thong minh (%d)\n"%len(CUR))
for c in CUR:
    m[0]+=1; L.append("%d. %s"%(m[0],c))

GT=1245+disp+m[0]
L.append("\n---\n# TONG KET (cap nhat)\n")
L.append("- A (may,dia chi) **548** · B (soi mat) **51** · C (Pass2) **417** · D (Pass3) **229**\n")
L.append("- **E — loi hien thi (Pass4): %d** (chac: E1 %d + E7 %d; can ra: E2 %d)\n"%(disp,len(P["E1"]),len(P4b["E7"]),len(P["E2"])))
L.append("- **F — thieu thong minh: %d** (S3 %d + S2 %d + dinh tinh %d)\n"%(m[0],len(P["S3"]),len(P["S2"]),len(CUR)))
L.append("- **GRAND TOTAL: %d loi/van de**\n"%GT)
open(B+"/bao_cao_loi.md","a",encoding="utf-8").write("\n".join(L))
print("E(hien thi)=",disp," F(thieu thong minh)=",m[0]," GRAND TOTAL=",GT)

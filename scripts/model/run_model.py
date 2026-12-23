# Oyuncu deger modeli (GitHub Actions'ta her guncellemede calisir).
# Ciktilar: ozel-x7k2m9/degerler.json, degerler.json (genel site), ozel-x7k2m9/model.json (motor icin projeksiyon)
# Model dosyalari (fitpre*, h2h*, inseason, fix*, allv3) sezon icinde gelistirilen zincirdir; burada yollar repoya yonlendirilir.
import builtins, os, sys, json, datetime, unicodedata, re
MD = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(MD, "..", ".."))
SCR = "/tmp/model_scratch"; os.makedirs(SCR, exist_ok=True)
TODAY = os.environ.get("MODEL_TODAY") or (datetime.datetime.utcnow() + datetime.timedelta(hours=3)).date().isoformat()
_open = builtins.open

def remap(p):
    s = str(p)
    for pre in ("/tmp/claude-0/repo/", "/tmp/chk/"):
        if s.startswith(pre): return os.path.join(REPO, s[len(pre):])
    if s.startswith("/mnt/user-data/") or s.startswith("/tmp/n_"): return os.path.join(MD, os.path.basename(s))
    if not os.path.isabs(s): return os.path.join(MD, s)
    return s

def patch(path, txt):
    b = os.path.basename(path)
    if b in ("fixI.py", "fixI_r.py"):
        txt = txt.replace("today='2026-11-28';END", "today='" + TODAY + "';END")
        i = txt.rindex("exec(src)")
        txt = txt[:i] + ("src=src.replace(\"  if x is None:continue\\n  team=BU.get(n,{}).get('nba');tg\","
                         "\"  if x is None:continue\\n  XP[n]=x\\n  team=BU.get(n,{}).get('nba');tg\",1)\n") + txt[i:]
    if b == "inseason.py":
        # form: Yahoo'nun son 14 gunu yerine mac kayitlarindan son FORM_DAYS gun (kaydi bulunmayan oyuncuda Yahoo 14 gun)
        txt = txt.replace("S14=load('son14_ort')\n", "S14=load('son14_ort')\n" + FORM, 1)
        # form payi: caylaklarda (NBA'de ilk sezon) %20, digerlerinde %10
        txt = txt.replace("base=0.9*base+0.1*v11(S14[n])", "base=(1-FW(n))*base+FW(n)*v11(S14[n])", 1)
    if b == "allv3.py":
        # On sezon listesinde olmayan oyuncular (caylaklar, sonradan yukselenler): kalan agirlik yedek oyuncu
        # istatistigine degil, kurala gore gecen sezon : projeksiyon = 25:30'a gider; + son 21 gun formu (caylak %20, diger %10).
        txt = txt.replace("EX={};RAWX={}\n", EX_PRE + "EX={};RAWX={}\n", 1)
        txt = txt.replace("  x=ws*b+(1-ws)*repl\n", EX_BLEND + "  XP.setdefault(n,x)\n")
    return txt

FORM_DAYS = int(os.environ.get("FORM_DAYS", "21"))
FORM = (
    "def _form():\n"
    "  import datetime as _dt\n"
    "  ix=dict(pts=5,reb=6,ast=7,st=8,blk=9,to=10,tpm=11,fgm=12,fga=13,ftm=14,fta=15)\n"
    "  lo=(_dt.date.fromisoformat('" + TODAY + "')-_dt.timedelta(days=" + str(FORM_DAYS) + ")).isoformat()\n"
    "  for k,v in json.load(open(RPX+'gamelog.json'))['p'].items():\n"
    "    n=nm(k)\n"
    "    if n not in BU:continue\n"
    "    r=[x for x in v if lo<=x[0]<'" + TODAY + "' and x[0]!='2026-12-11' and len(x)>5 and x[4]>0]\n"  # 11 Aralik: NBA Cup finali, istatistige sayilmaz
    "    if len(r)>=5:S14[n]=dict({c:sum(x[i] for x in r)/len(r) for c,i in ix.items()},g=float(len(r)),nba=BU[n].get('nba'))\n"
    "    else:S14.pop(n,None)\n"
    "_form()\n"
    "def FW(n):return 0.20 if AG.get(n,[28,8])[1]==1 else 0.10\n")

EX_PRE = (
    "ROOKF=float(__import__('os').environ.get('ROOKF','0.20'))\n"
    "_PJT=load('projeksiyon_kalan');PJX={}\n"
    "for _k,_d in _PJT.items():\n"
    "  _g=_d['g']\n"
    "  if _g>=5:PJX[_k]={kk:(_d[kk]/_g if kk in K11 else _d[kk]) for kk in _d}\n"
    "LSX=load('gecen_sezon_ort')\n")
EX_BLEND = (
    "  _pv=v11(PJX[n]) if n in PJX else repl\n"
    "  _lv=v11(LSX[n]) if n in LSX and LSX[n]['g']>=10 else None\n"
    "  if _lv is not None:_wb,_wl,_wp=ws,(1-ws)*25/55,(1-ws)*30/55\n"
    "  else:_wb,_wl,_wp=ws+(1-ws)*25/110,0.0,(1-ws)*30/55+(1-ws)*25/110\n"
    "  _wf=0.0;_s=S14.get(n);_rk=_lv is None and n not in L\n"
    "  if _s and _s['g']>=3:\n"
    "    _wf=(ROOKF if _rk else 0.10);_wp=max(0,_wp-_wf/2);_wb=max(0,_wb-_wf*(0.3 if _lv is not None else 0.5))\n"
    "    if _lv is not None:_wl=max(0,_wl-0.02)\n"
    "  _t=_wb+_wl+_wp+_wf\n"
    "  x=(_wb*b+_wp*_pv+(_wl*_lv if _lv is not None else 0)+(_wf*v11(_s) if _wf else 0))/_t\n"
    "  if _rk:x=x*(1+GR1)\n")

class _PF:
    def __init__(self, f, path): self._f, self._p = f, path
    def read(self, *a): return patch(self._p, self._f.read(*a))
    def __enter__(self): return self
    def __exit__(self, *a): self._f.close()
    def __getattr__(self, k): return getattr(self._f, k)

def hopen(file, mode="r", *a, **k):
    if isinstance(file, int): return _open(file, mode, *a, **k)
    if any(c in mode for c in "wax"):
        return _open(os.path.join(SCR, os.path.basename(str(file))), mode, *a, **k)
    p = remap(file); f = _open(p, mode, *a, **k)
    return _PF(f, p) if p.endswith(".py") and "b" not in mode else f
builtins.open = hopen
import openpyxl
_lw = openpyxl.load_workbook
openpyxl.load_workbook = lambda f, *a, **k: _lw(remap(f), *a, **k)
sys.path.insert(0, MD); os.chdir(MD)

def run(fn):
    g = {"__name__": "model_run", "XP": {}}
    exec(hopen(fn).read(), g)
    return g

g1 = run("fixI.py")                       # eski egri
O = {}
for r in g1["out"]: O.setdefault(r[0], r[1])
g2 = run("allv3.py")                      # 165. sira egrisi (+ modelde olmayanlar)
V = g2["V"]; XP = g2["XP"]; AVI = g2.get("AVI", {}); nm = g2["nm"]
VMAX = {k: max(v, (O[k] - 1) if k in O else 0.0) for k, v in V.items()}

# --- isim -> Yahoo id / takim / draft
ros = json.load(_open(os.path.join(REPO, "rosters.json")))
bu = json.load(_open(os.path.join(REPO, "players", "bu_sezon_ort.json")))["players"]
DR = {nm(k): v for k, v in g2.get("DR", {}).items() if isinstance(v, (int, float))}
P = {}
for t, pl in ros["teams"].items():
    for p in pl:
        P[nm(p["name"])] = {"n": p["name"], "id": p["id"], "t": t, "d": p["draft"] if isinstance(p.get("draft"), (int, float)) else DR.get(nm(p["name"]))}
for p in bu:
    k = nm(p["name"])
    if k in P: continue
    st = p.get("Roster Status", "")
    P[k] = {"n": p["name"], "id": p["id"], "t": st if st in ros["teams"] else "FA", "d": DR.get(k)}

GUN = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
td = datetime.date.fromisoformat(TODAY); upd = f"{td.day} {GUN[td.month - 1]} {td.year}"
priv = []
for k, v in VMAX.items():
    if k not in P or k in ("alexandre sarr", "nicolas claxton"): continue
    priv.append(dict(P[k], v=int(round(max(0.0, v)))))
priv.sort(key=lambda x: -x["v"])
PUB_ADJ = {"shai gilgeous-alexander": 3, "luka doncic": 2}   # genel sitede elle verilen ek
pub = [dict(x, v=x["v"] + PUB_ADJ.get(nm(x["n"]), 0)) for x in priv]; pub.sort(key=lambda x: -x["v"])
dump = lambda o, f: json.dump(o, _open(os.path.join(REPO, f), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
dump({"updated": upd, "players": priv}, "ozel-x7k2m9/degerler.json")
dump({"updated": upd, "players": pub}, "degerler.json")

# --- motor icin projeksiyon: mac basi (saglikli) + sakatlik bilgisi
K11 = ["pts", "reb", "ast", "st", "blk", "tpm", "to", "fgm", "fga", "ftm", "fta"]
INJ = g2.get("INJ", {}); mp = {}
for k, x in XP.items():
    if k not in P: continue
    o = {"pg": {c: round(float(x[i]), 3) for i, c in enumerate(K11)}}
    ij = INJ.get(k)
    if ij and str(ij.get("status", "")).lower().startswith("out"):
        stt = (str(ij.get("status", "")) + " " + str(ij.get("note", ""))).lower(); ret = ij.get("return")
        if "out for" in stt and "season" in stt: o["ret"] = "2027-12-31"
        elif ret:
            rd = datetime.date.fromisoformat(ret[:10])
            if (rd - td).days >= 80: o["ret"] = (rd + datetime.timedelta(days=14)).isoformat(); o["unc"] = 1
            else: o["ret"] = ret[:10]
    if k in ("kristaps porzingis",): o["ret"] = "2027-12-31"
    mp[str(P[k]["id"])] = o
dump({"updated": upd, "today": TODAY, "players": mp}, "ozel-x7k2m9/model.json")
print(f"Deger modeli: {len(priv)} oyuncu, projeksiyon {len(mp)} oyuncu ({TODAY}). Ilk 5:",
      [(x["n"], x["v"]) for x in priv[:5]])

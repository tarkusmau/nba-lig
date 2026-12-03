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
    if b == "allv3.py":
        txt = txt.replace("  x=ws*b+(1-ws)*repl\n", "  x=ws*b+(1-ws)*repl\n  XP.setdefault(n,x)\n")
    return txt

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

# Sicak haber: ESPN sakatlik notlari + ESPN haberleri + RotoWire ilk 5'ler -> haber.json (ve injuries.json tazelenir)
import json, re, datetime, urllib.request
NOW = datetime.datetime.utcnow()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0 Safari/537.36",
      "Accept-Language": "en-US,en;q=0.9"}
LOG = []
def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode("utf-8", "replace")

out = {"updated": (NOW + datetime.timedelta(hours=3)).strftime("%Y-%m-%d %H:%M"), "inj": [], "news": [], "lineups": {}}

# 1) ESPN sakatliklar (tarihli notlar)
try:
    d = json.loads(get("https://site.api.espn.com/apis/site/v2/sports/basketball/nba/injuries"))
    inj = []
    for team in d.get("injuries", []):
        for i in team.get("injuries", []):
            a = i.get("athlete", {}) or {}
            ret = (i.get("details", {}) or {}).get("returnDate")
            inj.append({"name": a.get("displayName", ""), "team": team.get("displayName", ""), "status": i.get("status", ""),
                        "date": i.get("date", ""), "return": ret, "type": ((i.get("details", {}) or {}).get("type") or ""),
                        "note": i.get("shortComment") or i.get("longComment") or ""})
    if inj:
        json.dump({"updated": (NOW + datetime.timedelta(hours=3)).strftime("%Y-%m-%d %H:%M"), "source": "ESPN", "injuries": inj},
                  open("injuries.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    lim = (NOW - datetime.timedelta(hours=48)).strftime("%Y-%m-%dT%H:%M")
    out["inj"] = sorted([x for x in inj if x["date"][:16] >= lim], key=lambda x: x["date"], reverse=True)
    LOG.append("ESPN sakatlik: %d kayit, son 48 saat %d" % (len(inj), len(out["inj"])))
except Exception as e:
    LOG.append("ESPN sakatlik olmadi: %s" % e)

# 2) ESPN haberleri
try:
    d = json.loads(get("https://site.api.espn.com/apis/site/v2/sports/basketball/nba/news?limit=60"))
    for a in d.get("articles", []):
        ppl = [c.get("description") or (c.get("athlete") or {}).get("description", "") for c in a.get("categories", []) if c.get("type") == "athlete"]
        out["news"].append({"date": a.get("published", ""), "title": a.get("headline", ""), "txt": a.get("description", ""), "players": [p for p in ppl if p]})
    LOG.append("ESPN haber: %d" % len(out["news"]))
except Exception as e:
    LOG.append("ESPN haber olmadi: %s" % e)

# 3) RotoWire ilk 5'ler (beklenen / kesin) ve "oynamayabilir" listesi
try:
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(get("https://www.rotowire.com/basketball/nba-lineups.php"), "html.parser")
    n = 0
    for box in soup.select("div.lineup.is-nba"):
        abbr = [x.get_text(strip=True) for x in box.select(".lineup__abbr")]
        lists = box.select("ul.lineup__list")
        for side, ul in enumerate(lists[:2]):
            if side >= len(abbr): break
            stt = ul.select_one(".lineup__status"); st = stt.get_text(" ", strip=True) if stt else ""
            starters, mnp = [], []; cur = starters
            for li in ul.find_all("li"):
                cls = " ".join(li.get("class", []))
                if "lineup__title" in cls: cur = mnp; continue
                if "lineup__player" not in cls: continue
                a = li.find("a"); nmv = (a.get("title") or a.get_text(strip=True)) if a else li.get_text(strip=True)
                tag = li.select_one(".lineup__inj"); tg = tag.get_text(strip=True) if tag else ""
                (cur).append({"n": nmv, "s": tg})
            out["lineups"][abbr[side]] = {"st": st, "start": starters[:5], "mnp": mnp}; n += 1
    LOG.append("RotoWire ilk 5: %d takim" % n)
except Exception as e:
    LOG.append("RotoWire olmadi: %s" % e)

json.dump(out, open("haber.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("\n".join(LOG))

# Saatlik tetiklemede Yahoo'lu tam guncelleme gerekli mi? (TR saatiyle 01, 08, 10, 20 dilimleri; her dilim icin tek deneme)
import json, os, datetime
SLOTS = [1, 8, 10, 20]
now = datetime.datetime.utcnow() + datetime.timedelta(hours=3)
slot = max(datetime.datetime.combine(now.date() - datetime.timedelta(days=d), datetime.time(h))
           for d in (0, 1) for h in SLOTS
           if datetime.datetime.combine(now.date() - datetime.timedelta(days=d), datetime.time(h)) <= now)
try: st = json.load(open("gate.json"))
except Exception: st = {}
manual = os.environ.get("EVENT") == "workflow_dispatch"
full = manual or st.get("try", "") < slot.isoformat(timespec="minutes")
if full:
    st["try"] = now.isoformat(timespec="minutes"); st["slot"] = slot.isoformat(timespec="minutes")
    json.dump(st, open("gate.json", "w"))
print(("TAM guncelleme" if full else "Sadece haber") + f" (simdi {now:%d.%m %H:%M}, dilim {slot:%d.%m %H:%M}, son deneme {st.get('try','-')})")
with open(os.environ.get("GITHUB_OUTPUT", "/dev/null"), "a") as f: f.write(f"full={'true' if full else 'false'}\n")

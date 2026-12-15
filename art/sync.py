"""Rebuild art/bank.json from the approved ids (art/approved_ids.txt) and art/catalog.json."""
import json, re
from pathlib import Path
A = Path(__file__).resolve().parent
SHORT = {"Turkey, Ottoman period, reign of Sultan Mehmed IV, 1648–87)": "Ottoman", "Turkey, Iznik, Ottoman period (1299–1922)": "Iznik",
         "Turkey (Iznik), Ottoman Period": "Iznik", "Yi Ha-eung": "Yi Ha-eung", "Sakai Hōitsu": "Sakai Hōitsu"}
TITLE = {"cma-124041": "Tughra of Sultan Mehmed IV", "aic-27992": "A Sunday on La Grande Jatte"}
cat = {i["id"]: i for i in json.loads((A / "catalog.json").read_text())}
ids = (A / "approved_ids.txt").read_text().split()
bank = []
for i in ids:
    c = cat[i]
    m = re.search(r"\b(\d{3,4}s?)\b", c["date"] or "")
    year = m.group(1) if m else ""
    short = SHORT.get(c["artist"]) or (c["artist"].split(",")[0] if "," in c["artist"] else c["artist"].split()[-1])
    bank.append({"id": i, "title": TITLE.get(i, c["title"]), "artist": c["artist"], "short": short, "year": year,
                 "museum": c["museum"], "link": c["link"], "img": c["img"]})
(A / "bank.json").write_text("[\n" + ",\n".join(json.dumps(b, ensure_ascii=False) for b in bank) + "\n]\n")
print(len(bank), "works in the bank")
for b in bank:
    if not b["year"] or len(f"{b['short']}, {b['year']}") > 30: print("check:", b["short"], b["year"], b["title"])

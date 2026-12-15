"""Rebuild art/bank.json from the approved ids (art/approved_ids.txt) and art/catalog.json."""
import json, re
from pathlib import Path
A = Path(__file__).resolve().parent
SHORT = {"Turkey, Ottoman period, reign of Sultan Mehmed IV, 1648–87)": "Ottoman", "Turkey, Iznik, Ottoman period (1299–1922)": "Iznik",
         "Turkey (Iznik), Ottoman Period": "Iznik", "Yi Ha-eung": "Yi Ha-eung", "Sakai Hōitsu": "Sakai Hōitsu"}
TITLE = {"cma-124041": "Tughra of Sultan Mehmed IV", "aic-27992": "A Sunday on La Grande Jatte",
         "met-892571": "Marbled paper", "met-359318": "Shawl motif", "wc-67606564": "Church at Yuquot Village",
         "met-448525": "Printed cotton fragment", "met-13891": "Quilt, Center Square and Bars"}
# id: (short name for the caption, year text)
OVERRIDE = {"cma-124740": ("Paracas", "c. 300 BCE"), "met-308258": ("Javanese", "1800s"), "met-448525": ("Found in Egypt", "1500s"),
            "met-675980": ("Wari", "650–1000 CE"), "met-13891": ("Amish", "1892"), "met-359318": ("Kashmir", "1822"),
            "cma-142716": ("Tiffany", "c. 1900"), "cma-124041": ("Ottoman", "c. 1648–87")}
cat = {i["id"]: i for i in json.loads((A / "catalog.json").read_text())}
ids = (A / "approved_ids.txt").read_text().split()
bank = []
for i in ids:
    c = cat[i]
    m = re.search(r"\b(\d{3,4}s?)\b", c["date"] or "")
    year = m.group(1) if m else ""
    short = SHORT.get(c["artist"]) or (c["artist"].split(",")[0] if "," in c["artist"] else c["artist"].split()[-1])
    short, year = OVERRIDE.get(i, (short, year))
    img = c["img"].replace("/CRDImages/", "/CRDImages/").replace("/original/", "/web-large/") if "metmuseum" in c["img"] else c["img"]
    bank.append({"id": i, "title": TITLE.get(i, c["title"]), "artist": c["artist"], "short": short, "year": year,
                 "museum": c["museum"], "link": c["link"], "img": img})
(A / "bank.json").write_text("[\n" + ",\n".join(json.dumps(b, ensure_ascii=False) for b in bank) + "\n]\n")
print(len(bank), "works in the bank")
for b in bank:
    if not b["year"] or len(f"{b['short']}, {b['year']}") > 30: print("check:", b["short"], b["year"], b["title"])
